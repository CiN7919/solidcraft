//! LOCAL PROTOTYPE (#32446), never committed. An index of the inner loops of each plane face
//! a point classification asks about: each loop's 3D box in a uniform grid, so the classifier
//! walks the outer loop and the one inner loop whose box holds the point instead of all of them.
//!
//! Kept current without scanning the face: the B-rep notes the id of every record its
//! accessors write (loops, loop uses, edge uses, vertex uses, edges, vertices, face uses,
//! faces) in a [`WriteLog`] per arena; at the next query the index re-boxes only the loops
//! those ids reach. The arenas' stamps prove the logs whole: a write the logs did not see
//! (an accessor not hooked) drops the index, so a stale box is never used.
//!
//! `SC_LOOPIDX`: 0 off, 1 use the candidates, 2 shadow (classify both ways, count differences).
#![allow(clippy::all, clippy::pedantic, clippy::nursery, clippy::restriction, missing_docs)]

use std::cell::Cell;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::sync::Mutex;

use super::stamped::WriteLog;
use super::{
    Brep, EdgeId, EdgeuseId, EdgeuseOwner, FaceId, FaceuseId, LoopId, LoopuseId, VertexId,
    VertexuseId, VertexuseOwner,
};
use crate::error::Result;
use crate::geom::extent3d::Extent3d;
use crate::kernel::Kernel;
use crate::math::Point3;
use crate::surface::surface::SurfaceKind;

thread_local! {
    static MODE: Cell<Option<u8>> = const { Cell::new(None) };
    pub(crate) static BYPASS: Cell<bool> = const { Cell::new(false) };
}

static STATS: Mutex<[u64; 9]> = Mutex::new([0; 9]);
const NAMES: [&str; 9] = [
    "queries", "used", "multi", "none", "rebuilds", "boxed", "mismatch", "busy", "face_builds",
];

pub(crate) fn mode() -> u8 {
    MODE.with(|m| {
        if let Some(v) = m.get() {
            return v;
        }
        let v = std::env::var("SC_LOOPIDX")
            .ok()
            .and_then(|s| s.parse().ok())
            .unwrap_or(0);
        m.set(Some(v));
        v
    })
}

pub(crate) fn stat(i: usize, by: u64) {
    if let Ok(mut s) = STATS.lock() {
        if let Some(x) = s.get_mut(i) {
            *x += by;
        }
        let q = s[0];
        if (i == 0 && q % 5000 == 0) || i == 6 {
            let line: Vec<String> = NAMES.iter().zip(s.iter()).map(|(n, v)| format!("{n} {v}")).collect();
            eprintln!("LOOPIDX {}", line.join(" "));
        }
    }
}

pub(crate) fn report() {
    if let Ok(s) = STATS.lock() {
        let line: Vec<String> = NAMES.iter().zip(s.iter()).map(|(n, v)| format!("{n} {v}")).collect();
        eprintln!("LOOPIDX {}", line.join(" "));
    }
}

/// The write logs, one per arena a loop's box depends on.
struct Logs {
    loops: WriteLog<LoopId>,
    loopuses: WriteLog<LoopuseId>,
    edgeuses: WriteLog<EdgeuseId>,
    vertexuses: WriteLog<VertexuseId>,
    edges: WriteLog<EdgeId>,
    vertices: WriteLog<VertexId>,
    faceuses: WriteLog<FaceuseId>,
    faces: WriteLog<FaceId>,
}

impl Logs {
    fn now(b: &Brep) -> Self {
        Self {
            loops: WriteLog::new(b.loops.stamp()),
            loopuses: WriteLog::new(b.loopuses.stamp()),
            edgeuses: WriteLog::new(b.edgeuses.stamp()),
            vertexuses: WriteLog::new(b.vertexuses.stamp()),
            edges: WriteLog::new(b.edges.stamp()),
            vertices: WriteLog::new(b.vertices.stamp()),
            faceuses: WriteLog::new(b.faceuses.stamp()),
            faces: WriteLog::new(b.faces.stamp()),
        }
    }
}

struct FaceIdx {
    outer: Option<LoopId>,
    members: BTreeSet<LoopId>,
    boxes: BTreeMap<LoopId, Extent3d>,
    /// Loops without a box (an edge without curve): always candidates.
    unboxed: BTreeSet<LoopId>,
    cell: f64,
    grid: HashMap<(i64, i64, i64), Vec<LoopId>>,
    big: BTreeSet<LoopId>,
}

const MAX_CELLS: i64 = 64;

impl FaceIdx {
    fn cells(&self, bx: &Extent3d) -> Option<Vec<(i64, i64, i64)>> {
        let c = self.cell;
        let lo = |i: usize| (bx.min_at(i) / c).floor() as i64;
        let hi = |i: usize| (bx.max_at(i) / c).floor() as i64;
        let (x0, x1, y0, y1, z0, z1) = (lo(0), hi(0), lo(1), hi(1), lo(2), hi(2));
        let n = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1);
        if !(1..=MAX_CELLS).contains(&n) {
            return None;
        }
        let mut out = Vec::new();
        for x in x0..=x1 {
            for y in y0..=y1 {
                for z in z0..=z1 {
                    out.push((x, y, z));
                }
            }
        }
        Some(out)
    }

    fn unplace(&mut self, l: LoopId) {
        if let Some(bx) = self.boxes.remove(&l) {
            if let Some(cells) = self.cells(&bx) {
                for c in cells {
                    if let Some(v) = self.grid.get_mut(&c) {
                        v.retain(|&x| x != l);
                    }
                }
            }
        }
        self.big.remove(&l);
        self.unboxed.remove(&l);
    }

    fn place(&mut self, l: LoopId, bx: Option<Extent3d>) {
        self.unplace(l);
        let Some(bx) = bx else {
            self.unboxed.insert(l);
            return;
        };
        match self.cells(&bx) {
            Some(cells) => {
                for c in cells {
                    self.grid.entry(c).or_default().push(l);
                }
            }
            None => {
                self.big.insert(l);
            }
        }
        self.boxes.insert(l, bx);
    }
}

pub(crate) struct LoopIndex {
    logs: Logs,
    faces: BTreeMap<FaceId, Option<FaceIdx>>,
    /// The face each indexed loop was placed in.
    loop_face: BTreeMap<LoopId, FaceId>,
}

/// The slot a [`Brep`] holds its index in. A copy of the B-rep copies the index, which then
/// logs the copy's writes.
#[derive(Default)]
pub(crate) struct LoopIndexSlot(Mutex<Option<Box<LoopIndex>>>);

impl core::fmt::Debug for LoopIndexSlot {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        f.write_str("LoopIndexSlot")
    }
}

macro_rules! note_fn {
    ($name:ident, $field:ident, $id:ty) => {
        pub(crate) fn $name(&mut self, id: $id, slots: usize) {
            if let Ok(Some(ix)) = self.0.get_mut().map(|o| o.as_mut()) {
                ix.logs.$field.note(id, slots);
            }
        }
    };
}

impl LoopIndexSlot {
    note_fn!(note_loop, loops, LoopId);
    note_fn!(note_loopuse, loopuses, LoopuseId);
    note_fn!(note_edgeuse, edgeuses, EdgeuseId);
    note_fn!(note_vertexuse, vertexuses, VertexuseId);
    note_fn!(note_edge, edges, EdgeId);
    note_fn!(note_vertex, vertices, VertexId);
    note_fn!(note_faceuse, faceuses, FaceuseId);
    note_fn!(note_face, faces, FaceId);

    /// The index for `copy`, a fresh copy of the B-rep this slot belongs to.
    pub(crate) fn copied_for(&self, copy: &Brep) -> Self {
        let Ok(g) = self.0.try_lock() else {
            return Self::default();
        };
        let Some(ix) = g.as_ref() else {
            return Self::default();
        };
        // the source's own unread writes must be read first: copy only a synced index
        if !logs_empty(ix) {
            return Self::default();
        }
        let faces = ix
            .faces
            .iter()
            .map(|(f, x)| {
                (
                    *f,
                    x.as_ref().map(|x| FaceIdx {
                        outer: x.outer,
                        members: x.members.clone(),
                        boxes: x.boxes.clone(),
                        unboxed: x.unboxed.clone(),
                        cell: x.cell,
                        grid: x.grid.clone(),
                        big: x.big.clone(),
                    }),
                )
            })
            .collect();
        Self(Mutex::new(Some(Box::new(LoopIndex {
            logs: Logs::now(copy),
            faces,
            loop_face: ix.loop_face.clone(),
        }))))
    }
}

fn logs_empty(ix: &LoopIndex) -> bool {
    let l = &ix.logs;
    l.loops.noted() == 0
        && l.loopuses.noted() == 0
        && l.edgeuses.noted() == 0
        && l.vertexuses.noted() == 0
        && l.edges.noted() == 0
        && l.vertices.noted() == 0
        && l.faceuses.noted() == 0
        && l.faces.noted() == 0
}

const REQ: crate::nurbs::b_spline_curve::BoundingBoxRequest =
    crate::nurbs::b_spline_curve::BoundingBoxRequest {
        normal: true,
        pseudo: false,
        polar: false,
    };

fn loop_box(k: &Kernel, b: &Brep, l: LoopId) -> Result<Option<Extent3d>> {
    stat(5, 1);
    let mut bx = Extent3d::new();
    let mut tol: f64 = 0.0;
    for e in crate::topology::loopuse::loop_edges(b, l)? {
        let Some(e) = e else { return Ok(None) };
        let edge = b.edge(e)?;
        tol = tol.max(edge.tolerance);
        if edge.curve.is_none() {
            return Ok(None);
        }
        let boxes = crate::query::edge::calculate_bounding_box(k, b, e, REQ, false)?;
        let Some(n) = boxes.normal else { return Ok(None) };
        if !n.is_defined() {
            return Ok(None);
        }
        bx = if bx.is_defined() { bx.union(&n) } else { n };
        for v in crate::topology::edge::vertices(b, e, None)?.into_iter().flatten() {
            let vx = b.vertex(v)?;
            tol = tol.max(vx.tolerance);
            bx.add_point(vx.point);
        }
    }
    if !bx.is_defined() {
        return Ok(None);
    }
    bx.expand_absolute(tol);
    Ok(Some(bx))
}

/// The face's loops in its primary face use's order (outer first).
fn face_loops(b: &Brep, f: FaceId) -> Result<Option<Vec<LoopId>>> {
    let Some(fu) = b.face(f)?.faceuse else {
        return Ok(None);
    };
    let mut out = Vec::new();
    for &lu in &b.faceuse(fu)?.loopuses {
        let Some(l) = b.loopuse(lu)?.loop_ else {
            return Ok(None);
        };
        out.push(l);
    }
    Ok(Some(out))
}

fn is_plane(k: &Kernel, b: &Brep, f: FaceId) -> Result<bool> {
    let Some(s) = b.face(f)?.surface.as_ref() else {
        return Ok(false);
    };
    Ok(matches!(s.kind_with_nurb(k)?, SurfaceKind::Plane(_)))
}

fn build_face(k: &Kernel, b: &Brep, f: FaceId) -> Result<Option<FaceIdx>> {
    stat(8, 1);
    if !is_plane(k, b, f)? {
        return Ok(None);
    }
    let Some(loops) = face_loops(b, f)? else {
        return Ok(None);
    };
    if loops.len() < 8 {
        return Ok(None);
    }
    let mut boxes = Vec::new();
    for &l in loops.iter().skip(1) {
        boxes.push((l, loop_box(k, b, l)?));
    }
    // cell: twice the median inner box size
    let mut sizes: Vec<f64> = boxes.iter().filter_map(|(_, x)| x.map(|x| x.max_length())).collect();
    sizes.sort_by(|a, c| a.total_cmp(c));
    let cell = sizes.get(sizes.len() / 2).copied().unwrap_or(1.0).max(1e-6) * 2.0;
    let mut x = FaceIdx {
        outer: loops.first().copied(),
        members: loops.iter().copied().collect(),
        boxes: BTreeMap::new(),
        unboxed: BTreeSet::new(),
        cell,
        grid: HashMap::new(),
        big: BTreeSet::new(),
    };
    for (l, bx) in boxes {
        x.place(l, bx);
    }
    Ok(Some(x))
}

fn loop_of_loopuse(b: &Brep, lu: LoopuseId) -> Option<LoopId> {
    b.loopuses.get(lu).and_then(|r| r.loop_)
}

fn loop_of_edgeuse(b: &Brep, eu: EdgeuseId) -> Option<LoopId> {
    match b.edgeuses.get(eu)?.owner {
        EdgeuseOwner::Loopuse(Some(lu)) => loop_of_loopuse(b, lu),
        _ => None,
    }
}

impl LoopIndex {
    /// Reads the logged writes: re-boxes the loops they reach, re-reads the loop lists of the
    /// faces whose face uses changed. `false` when the logs missed a write.
    fn sync(&mut self, k: &Kernel, b: &Brep) -> Result<bool> {
        let l = &self.logs;
        let (Some(loops), Some(lus), Some(eus), Some(vus), Some(es), Some(vs), Some(fus), Some(fs)) = (
            l.loops.written(&b.loops.stamp()),
            l.loopuses.written(&b.loopuses.stamp()),
            l.edgeuses.written(&b.edgeuses.stamp()),
            l.vertexuses.written(&b.vertexuses.stamp()),
            l.edges.written(&b.edges.stamp()),
            l.vertices.written(&b.vertices.stamp()),
            l.faceuses.written(&b.faceuses.stamp()),
            l.faces.written(&b.faces.stamp()),
        ) else {
            return Ok(false);
        };
        self.logs = Logs::now(b);
        let mut dirty: BTreeSet<LoopId> = loops.into_iter().collect();
        let mut faces: BTreeSet<FaceId> = fs.into_iter().collect();
        for lu in lus {
            if let Some(r) = b.loopuses.get(lu) {
                dirty.extend(r.loop_);
                if let Some(fu) = r.faceuse.and_then(|fu| b.faceuses.get(fu)) {
                    faces.extend(fu.face);
                }
            }
        }
        for eu in eus {
            dirty.extend(loop_of_edgeuse(b, eu));
        }
        for vu in vus {
            match b.vertexuses.get(vu).map(|r| r.owner) {
                Some(VertexuseOwner::Edgeuse(Some(eu))) => dirty.extend(loop_of_edgeuse(b, eu)),
                Some(VertexuseOwner::Loopuse(Some(lu))) => dirty.extend(loop_of_loopuse(b, lu)),
                _ => {}
            }
        }
        for e in es {
            if let Some(r) = b.edges.get(e) {
                for &eu in &r.edgeuses {
                    dirty.extend(loop_of_edgeuse(b, eu));
                }
            }
        }
        for v in vs {
            if let Some(r) = b.vertices.get(v) {
                for &vu in &r.vertexuses {
                    if let Some(VertexuseOwner::Edgeuse(Some(eu))) = b.vertexuses.get(vu).map(|r| r.owner) {
                        dirty.extend(loop_of_edgeuse(b, eu));
                    }
                }
            }
        }
        for fu in fus {
            if let Some(r) = b.faceuses.get(fu) {
                faces.extend(r.face);
            }
        }
        // faces whose loop list or surface may have changed: re-read their lists (ids only)
        for f in faces {
            let Some(Some(_)) = self.faces.get(&f) else {
                continue;
            };
            let keep = b.faces.get(f).is_some() && is_plane(k, b, f)?;
            let list = if keep { face_loops(b, f)? } else { None };
            let Some(list) = list else {
                self.drop_face(f);
                continue;
            };
            let now: BTreeSet<LoopId> = list.iter().copied().collect();
            let Some(Some(x)) = self.faces.get_mut(&f) else { continue };
            let gone: Vec<LoopId> = x.members.difference(&now).copied().collect();
            for g in gone {
                x.unplace(g);
                x.members.remove(&g);
                self.loop_face.remove(&g);
            }
            let outer = list.first().copied();
            let x = match self.faces.get_mut(&f) {
                Some(Some(x)) => x,
                _ => continue,
            };
            if x.outer != outer {
                if let Some(o) = outer {
                    x.unplace(o);
                }
                if let Some(old) = x.outer {
                    if now.contains(&old) {
                        dirty.insert(old);
                    }
                }
                x.outer = outer;
            }
            for &l in &list {
                if x.members.insert(l) {
                    dirty.insert(l);
                }
                self.loop_face.insert(l, f);
            }
        }
        for l in dirty {
            let Some(&f) = self.loop_face.get(&l) else {
                continue;
            };
            let Some(Some(x)) = self.faces.get_mut(&f) else {
                continue;
            };
            if b.loops.get(l).is_none() || !x.members.contains(&l) {
                x.unplace(l);
                x.members.remove(&l);
                self.loop_face.remove(&l);
                continue;
            }
            if x.outer == Some(l) {
                continue;
            }
            let bx = loop_box(k, b, l)?;
            if let Some(Some(x)) = self.faces.get_mut(&f) {
                x.place(l, bx);
            }
        }
        Ok(true)
    }

    fn drop_face(&mut self, f: FaceId) {
        if let Some(Some(x)) = self.faces.remove(&f) {
            for l in x.members {
                self.loop_face.remove(&l);
            }
        }
    }
}

/// The outer loop and the one inner loop whose box may hold `p` (within `tol`), in the face's
/// order, or `None` for the full walk (not a plane face, few loops, several inner loops).
pub(crate) fn candidates(
    k: &Kernel,
    b: &Brep,
    f: FaceId,
    p: Point3,
    tol: f64,
) -> Result<Option<Vec<LoopId>>> {
    stat(0, 1);
    let Ok(mut g) = b.loop_index.0.try_lock() else {
        stat(7, 1);
        return Ok(None);
    };
    let ix = match g.as_mut() {
        Some(ix) => {
            if !ix.sync(k, b)? {
                stat(4, 1);
                **ix = LoopIndex { logs: Logs::now(b), faces: BTreeMap::new(), loop_face: BTreeMap::new() };
            }
            ix
        }
        None => g.insert(Box::new(LoopIndex {
            logs: Logs::now(b),
            faces: BTreeMap::new(),
            loop_face: BTreeMap::new(),
        })),
    };
    if !ix.faces.contains_key(&f) {
        let built = build_face(k, b, f)?;
        if let Some(x) = &built {
            for &l in &x.members {
                ix.loop_face.insert(l, f);
            }
        }
        ix.faces.insert(f, built);
    }
    let Some(Some(x)) = ix.faces.get(&f) else {
        stat(3, 1);
        return Ok(None);
    };
    let mut hits: BTreeSet<LoopId> = x.unboxed.clone();
    for &l in &x.big {
        if x.boxes.get(&l).is_some_and(|bx| bx.contains_point(p, tol)) {
            hits.insert(l);
        }
    }
    let c = x.cell;
    let key = ((p.x / c).floor() as i64, (p.y / c).floor() as i64, (p.z / c).floor() as i64);
    // a point within tol of a cell's side may lie in the next cell's boxes
    let mut keys = vec![key];
    for (axis, v) in [(0usize, p.x), (1, p.y), (2, p.z)] {
        let r = v / c - (v / c).floor();
        let step = if r * c < tol { -1 } else if (1.0 - r) * c < tol { 1 } else { 0 };
        if step != 0 {
            let more: Vec<_> = keys
                .iter()
                .map(|&(a, b2, d)| match axis {
                    0 => (a + step, b2, d),
                    1 => (a, b2 + step, d),
                    _ => (a, b2, d + step),
                })
                .collect();
            keys.extend(more);
        }
    }
    for key in keys {
        if let Some(v) = x.grid.get(&key) {
            for &l in v {
                if x.boxes.get(&l).is_some_and(|bx| bx.contains_point(p, tol)) {
                    hits.insert(l);
                }
            }
        }
    }
    if hits.len() > 1 {
        stat(2, 1);
        return Ok(None);
    }
    let mut out: Vec<LoopId> = x.outer.into_iter().collect();
    out.extend(hits);
    stat(1, 1);
    Ok(Some(out))
}

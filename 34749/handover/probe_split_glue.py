"""#34749 probe (never committed): SPLITSHORT prints every edge split that leaves a piece under
1e-3 mm, GLUE every stitch glue across a gap over 1e-3 mm, each with its solidcore callers
(14 frames), so one run names the source of the dome's slivers and of the wide tolerances.
Usage: split_glue.py apply|revert, run in the probe worktree."""
import sys

P9 = "solidcore/crates/solidcore-kernel/src/topology/brep/p9.rs"
P7 = "solidcore/crates/solidcore-kernel/src/topology/brep/p7.rs"
FRAMES = '''let bt = std::backtrace::Backtrace::force_capture().to_string();
        let frames: Vec<String> = bt.lines().filter(|l| l.contains("solidcore_offset::") || l.contains("solidcore_kernel::") || l.contains("solidcore_ops::")).map(|l| l.trim().to_string()).filter(|l| !l.contains("backtrace")).take(14).collect();'''
A9 = """    curve_ref: &dyn Fn(EdgeId, i64) -> Result<crate::geom::object::ObjectRef>,
) -> Result<SplitEdgeOutput> {
    make_vertex_split_edge_with_curve_identity_state("""
P9_PATCH = '''    if std::env::var_os("SLIVER_PROBE").is_some() {
        let ends = (crate::topology::edge::start_vertex(b, edge_id), crate::topology::edge::end_vertex(b, edge_id));
        let at = b.edge(edge_id).ok().and_then(|x| x.curve.clone()).and_then(|c| c.evaluate_point(k, parameter).ok());
        if let (Ok(Some(s)), Ok(Some(t)), Some(at)) = (ends.0, ends.1, at) {
            if let (Ok(ps), Ok(pt)) = (b.vertex(s).map(|v| v.point), b.vertex(t).map(|v| v.point)) {
                let d = at.distance(ps).min(at.distance(pt));
                if d < 1e-3 {
                    ''' + FRAMES + '''
                    let faces = crate::topology::edge::faces(b, edge_id, None).unwrap_or_default();
                    eprintln!("SPLITSHORT {edge_id:?} piece {d:e} at {at:?} faces {faces:?} :: {}", frames.join(" | "));
                }
            }
        }
    }
'''
A7 = """    if surv == del {
        return Ok(());
    }
"""
P7_PATCH = '''    if edge_gap > 1e-3 && std::env::var_os("SLIVER_PROBE").is_some() {
        ''' + FRAMES + '''
        let fs = crate::topology::edge::faces(b, surv, None).unwrap_or_default();
        let fd = crate::topology::edge::faces(b, del, None).unwrap_or_default();
        let mid = |e: EdgeId| b.edge(e).ok().and_then(|x| x.curve.clone().map(|c| (c, x.interval))).and_then(|(c, i)| c.evaluate_point(k, i.evaluate(0.5)).ok());
        eprintln!("GLUE gap {edge_gap:e} keep {surv:?} {fs:?} {:?} del {del:?} {fd:?} {:?} :: {}", mid(surv), mid(del), frames.join(" | "));
    }
'''


def edit(path, anchor, patch, mode, before):
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\\r\\n" if "\\r\\n" in s else "\\n"
    nl = "\r\n" if "\r\n" in s else "\n"
    a = anchor.replace("\n", nl)
    p = patch.replace("\n", nl)
    if mode == "apply":
        if s.count(a) != 1 or p in s:
            print("STOP apply", path, s.count(a)); sys.exit(1)
        if before:
            # the patch goes after the signature's `{` line: split anchor at its last line
            head, tail = a.rsplit(nl, 1)
            s = s.replace(a, head + nl + p + tail)
        else:
            s = s.replace(a, a + p)
    else:
        if p not in s:
            print("STOP revert", path); sys.exit(1)
        s = s.replace(p, "")
    return s


mode = sys.argv[1]
out = {P9: edit(P9, A9, P9_PATCH, mode, True), P7: edit(P7, A7, P7_PATCH, mode, False)}
for p, s in out.items():
    open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", mode)

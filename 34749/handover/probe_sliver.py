"""#34749 probe (never committed): SLIVER lists the offset body's edges shorter than 1e-3 mm and
its edges wider than 0.01 before the merge; WIDETOL prints the caller of every edge tolerance set
above 0.01. Usage: sliver.py apply|revert, run in the probe worktree."""
import sys

M = "solidcore/crates/solidcore-offset/src/offset/offset_executive/merge.rs"
E = "solidcore/crates/solidcore-kernel/src/topology/edge.rs"
A_M = "    let identities = OffsetMergeIdentities {\n        result_brep: notifications.result_brep,"
P_M = '''    if std::env::var_os("SLIVER_PROBE").is_some() {
        let b = &offset;
        for e in b.edges().ids() {
            let ends = (crate::topology::edge::start_vertex(b, e), crate::topology::edge::end_vertex(b, e));
            let (Ok(Some(s)), Ok(Some(t))) = ends else { continue };
            let (Ok(ps), Ok(pt)) = (b.vertex(s).map(|v| v.point), b.vertex(t).map(|v| v.point)) else { continue };
            let d = ps.distance(pt);
            let tol = b.edge(e).map(|x| x.tolerance).unwrap_or(-1.0);
            if (d < 1e-3 && s != t) || tol > 0.01 {
                let faces = crate::topology::edge::faces(b, e, None).unwrap_or_default();
                eprintln!("SLIVER {e:?} len {d:e} tol {tol:e} {ps:?} -> {pt:?} faces {faces:?}");
            }
        }
    }
'''
A_E = "    // set tolerances - when asked skip shrinking tolerances\n    if new_tolerance <= b.edge(e)?.tolerance && update_only_if_larger {\n        return Ok(());\n    }\n"
P_E = '''    if new_tolerance > 0.01 && std::env::var_os("SLIVER_PROBE").is_some() {
        let bt = std::backtrace::Backtrace::force_capture().to_string();
        let frames: Vec<&str> = bt.lines().filter(|l| l.contains("solidcore_offset::") || l.contains("solidcore_kernel::")).take(8).collect();
        eprintln!("WIDETOL {e:?} {new_tolerance:e} {}", frames.join(" | "));
    }
'''


def edit(path, anchor, patch, mode):
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    a = anchor.replace("\n", nl)
    p = patch.replace("\n", nl)
    if mode == "apply":
        if s.count(a) != 1 or p in s:
            print("STOP apply", path, s.count(a)); sys.exit(1)
        if path == E:
            s = s.replace(a, a + p)
        else:
            s = s.replace(a, p + a)
    else:
        if p not in s:
            print("STOP revert", path); sys.exit(1)
        s = s.replace(p, "")
    return s


mode = sys.argv[1]
out = {M: edit(M, A_M, P_M, mode), E: edit(E, A_E, P_E, mode)}
for p, s in out.items():
    open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", mode)

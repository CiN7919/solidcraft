"""#32446 local instrumentation (never committed): a profile scope at the start of each step of
the blend's face splits, to read each step's growth from the stage profiler.
usage: instr_insert.py <root>"""
import re
import sys

ROOT = sys.argv[1]
K = "solidcore/crates/solidcore-kernel/src"
B = "solidcore/crates/solidcore-blend/src"
SPECS = [
    (f"{K}/topology/brep/p9.rs", "make_edge_in_face_with_vu_with_curve_identity", "crate"),
    (f"{K}/topology/brep/p9.rs", "redistribute_inner_loops", "crate"),
    (f"{K}/topology/brep/p9.rs", "compute_loop_orientation", "crate"),
    (f"{K}/topology/brep/p9.rs", "drop_edge_curve_in_face", "crate"),
    (f"{K}/topology/brep/p9.rs", "classify_with_retries", "crate"),
    (f"{K}/topology/loopuse.rs", "is_missing_seam_at_vertices", "crate"),
    (f"{K}/topology/face/p1.rs", "calculate_uv_domain_from_uv_trim_curves_into", "crate"),
    (f"{K}/query/face/p3.rs", "check_face_coordinates", "crate"),
    (f"{K}/query/face/p2.rs", "point_classify_with_topology", "crate"),
    (f"{B}/blend/fillet_geom/p6.rs", "should_swap_faces_apart_from", "crate"),
    (f"{B}/blend/fillet_geom/p1.rs", "classify_face_point_in", "crate"),
    (f"{B}/blend/fillet_geom/p1.rs", "normalized_drop", "crate"),
    (f"{B}/blend/fillet_geom/p1.rs", "face_trim_domain", "crate"),
]

for path, name, _ in SPECS:
    p = f"{ROOT}/{path}"
    s = open(p, encoding="utf-8", newline="").read()
    hits = [m.start() for m in re.finditer(r"\bfn " + re.escape(name) + r"\s*[<(]", s)]
    if len(hits) != 1:
        print(f"STOP {name}: {len(hits)} definitions in {path}")
        sys.exit(1)
    body = s.index("{", s.index(")", hits[0]))
    # the first `{` after the parameter list opens the body unless a where-clause or return
    # type holds one; these signatures have neither
    nl = "\r\n" if "\r\n" in s else "\n"
    line = f"{nl}    crate::profile::profile_scope!(k, \"instr::{name}\");"
    s = s[: body + 1] + line + s[body + 1 :]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print(f"ok {name}")

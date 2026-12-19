"""LOCAL probe (#34749), never committed: why mate_wide_seams keeps or drops each wide edge. usage: probe_ws.py apply|revert <dir>"""
import sys
p=sys.argv[2]+"/solidcore/crates/solidcore-offset/src/offset/offset_executive/wide_seams.rs"
s=open(p,encoding="utf-8",newline="").read()
pairs=[
("    for e in wide {\n","    eprintln!(\"WIDE n={} limit={limit}\", wide.len());\n    for e in wide {\n"),
("    let Some(((f0, f1), (s0, s1))) = seam_faces(b, e)? else {\n        return Ok(None);","    let Some(((f0, f1), (s0, s1))) = seam_faces(b, e)? else {\n        eprintln!(\"WIDE {e:?} not a seam: uses {}\", b.edge(e)?.edgeuses.len());\n        return Ok(None);"),
("        else {\n            return Ok(None);\n        };\n        if !(bound.is_finite() && bound * HEADROOM < limit) {\n            return Ok(None);","        else {\n            eprintln!(\"WIDE {e:?} no bound on a surface\");\n            return Ok(None);\n        };\n        eprintln!(\"WIDE {e:?} bound {bound} on a surface\");\n        if !(bound.is_finite() && bound * HEADROOM < limit) {\n            return Ok(None);"),
("    if !(gap.is_finite() && tolerance < limit) {","    eprintln!(\"WIDE vertex {v:?} gap {gap} edge_tol {edge_tol}\");\n    if !(gap.is_finite() && tolerance < limit) {"),
]
nl="\r\n" if "\r\n" in s else "\n"
for a,b in pairs:
    a=a.replace("\n",nl); b=b.replace("\n",nl)
    if sys.argv[1]=="revert": a,b=b,a
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)
open(p,"w",encoding="utf-8",newline="").write(s); print("ok",sys.argv[1])

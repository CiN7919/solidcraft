"""LOCAL probe (#34749), never committed: what replace_implicit_offsets does to the mated wide
seams: the wide edges after shrink, per offset face the trims held and kept on the new net, and
the wide edges after the raise. apply|revert <dir>"""
import sys

p = sys.argv[2].rstrip("/") + "/solidcore/crates/solidcore-offset/src/offset/offset_executive/p1.rs"
s = open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
WIDE = """{ let w: Vec<String> = bp1::edges(brep, None)?.into_iter().filter_map(|e| brep.edge(e).ok().filter(|d| d.tolerance > 0.01).map(|d| format!("{e:?}={:.4}", d.tolerance))).collect(); w.join(" ") }"""
R = [
    ("""        shrink_geometry(kernel, brep)?;
""", """        eprintln!("RIO start wide [{}]", """ + WIDE + """);
        shrink_geometry(kernel, brep)?;
        eprintln!("RIO shrunk wide [{}]", """ + WIDE + """);
"""),
    ("""                let kept = held_uv_trims(brep, f)?;
""", """                let kept = held_uv_trims(brep, f)?;
                let probe_held = kept.len();
"""),
    ("""                        .filter(|(_, trim)| keeps_trim_on_net(kernel, trim, net))
                        .collect::<Vec<_>>()
                };
""", """                        .filter(|(_, trim)| keeps_trim_on_net(kernel, trim, net))
                        .collect::<Vec<_>>()
                };
                eprintln!("RIO face {f:?} held {probe_held} kept {} wide [{}]", kept.len(), """ + WIDE + """);
"""),
    ("""        raise_kept_trims_by_net_bounds(brep, &kept_edges, &kept_vertices)?;
""", """        eprintln!("RIO before raise wide [{}] kept_edges {:?}", """ + WIDE + """, kept_edges.iter().filter(|(_, v)| v.0 > 0.001 || v.1 > 0.001).collect::<Vec<_>>());
        raise_kept_trims_by_net_bounds(brep, &kept_edges, &kept_vertices)?;
        eprintln!("RIO raised wide [{}]", """ + WIDE + """);
"""),
]
for a, b in R:
    a = a.replace("\n", nl)
    b = b.replace("\n", nl)
    if sys.argv[1] == "revert":
        a, b = b, a
    assert s.count(a) == 1, (s.count(a), a[:80])
for a, b in R:
    a = a.replace("\n", nl)
    b = b.replace("\n", nl)
    if sys.argv[1] == "revert":
        a, b = b, a
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", sys.argv[1])

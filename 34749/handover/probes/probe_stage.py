"""LOCAL probe (#34749), never committed: STAGEP markers round the merge's last steps, so the
WIDETOL lines of the sliver probe fall between them and name the step that widens the mated
seams again. apply|revert <dir>"""
import sys

p = sys.argv[2].rstrip("/") + "/solidcore/crates/solidcore-offset/src/offset/offset_executive/p2.rs"
s = open(p, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
WIDE = """{ let w: Vec<String> = bp1::edges(&result, None)?.into_iter().filter_map(|e| result.edge(e).ok().filter(|d| d.tolerance > 0.01).map(|d| format!("{e:?}={:.4}", d.tolerance))).collect(); w.join(" ") }"""
R = [
    ("""            stitch_merged_offset(kernel, &mut result, to_be_solid)?;
""", """            stitch_merged_offset(kernel, &mut result, to_be_solid)?;
            eprintln!("STAGEP stitched wide [{}]", """ + WIDE + """);
"""),
    ("""            let cavities = self.inset_cavities(kernel, original, &mut result)?;
            let select = cavities.is_some();
            // (not upstream, #18570)""", """            eprintln!("STAGEP mated wide [{}] regions {}", """ + WIDE + """, bp1::regions(&result, None)?.len());
            let cavities = self.inset_cavities(kernel, original, &mut result)?;
            let select = cavities.is_some();
            eprintln!("STAGEP cavities {:?} wide [{}]", cavities, """ + WIDE + """);
            // (not upstream, #18570)"""),
    ("""            if manifold_ok {
""", """            eprintln!("STAGEP manifold {manifold_ok} wide [{}]", """ + WIDE + """);
            if manifold_ok {
"""),
]
for a, b in R:
    a = a.replace("\n", nl)
    b = b.replace("\n", nl)
    if sys.argv[1] == "revert":
        a, b = b, a
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", sys.argv[1])

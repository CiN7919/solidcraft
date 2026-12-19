"""#34749 wide_seams v6b: a face whose surface the kernel cannot extend (a blend extended along its
spine only on its whole section: the cone with a variable rim round of #29727) leaves its seam as
the stitch made it, instead of failing the shell with that refusal. Checks every anchor first.

python -I ws_v6b.py <worktree>
"""
import sys

W = sys.argv[1].rstrip("/")
P = W + "/solidcore/crates/solidcore-offset/src/offset/offset_executive/wide_seams.rs"
s = open(P, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
E = []


def edit(a, b):
    E.append((a.replace("\n", nl), b.replace("\n", nl)))


edit("""/// not bring it under (the caller rolls back). A face in `extended` already holds its
/// extension by `margin`; any other is extended here.""", """/// not bring it under, or a face's surface cannot be extended (the caller rolls back). A face
/// in `extended` already holds its extension by `margin`; any other is extended here.""")

edit("""    let extend = |f: FaceId, s: Surface| -> Result<Surface> {
        if extended.contains(&f) {
            Ok(s)
        } else {
            super::p1::extension_of(k, &s, margin)
        }
    };
    let surfaces = (extend(f0, s0)?, extend(f1, s1)?);""", """    // A surface the kernel does not extend (a blend extended along its spine only on its whole
    // section, the cone with a variable rim round of #29727) leaves the seam as the stitch made
    // it: the shell is then refused as it was before, not for the extension.
    let extend = |f: FaceId, s: Surface| -> Result<Option<Surface>> {
        if extended.contains(&f) {
            return Ok(Some(s));
        }
        match super::p1::extension_of(k, &s, margin) {
            Ok(made) => Ok(Some(made)),
            Err(SolidError::Unsupported { .. } | SolidError::ExtendRefused { .. }) => Ok(None),
            Err(e) => Err(e),
        }
    };
    let (Some(e0), Some(e1)) = (extend(f0, s0)?, extend(f1, s1)?) else {
        return Ok(None);
    };
    let surfaces = (e0, e1);""")

edit("""use crate::error::{EntityRef, Result};""", """use crate::error::{EntityRef, Result, SolidError};""")

for a, b in E:
    assert s.count(a) == 1, (s.count(a), a[:90])
for a, b in E:
    s = s.replace(a, b)
open(P, "w", encoding="utf-8", newline="").write(s)
print("ok v6b", len(E), "edits")

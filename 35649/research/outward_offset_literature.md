# Outward offsetting and shelling of B-rep solids with freeform faces: the literature

Reading status is marked on every source: **[READ, full text]**, **[READ, section]** or **[NOT READ: abstract/snippet/catalogue only]**. Only READ sources are cited for content. Sources were found by web search on 2026-12-20. No code of OCCT, FreeCAD, CGAL or any other copyleft project was opened. A GitHub PR of the `gbs` library (ssg-aero), which came up in a search, was not opened either, because its licence was not checked.

Reading log (what was read, where):
- Rossignac & Requicha 1986. The full scanned PDF from the first author's Georgia Tech page, https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf, turned to text with pdftotext. Read: §1, §2.1, §2.5, §2.6 (pp. 129–135), §4.1 to §4.2 (pp. 139–141), §6.1 (p. 146).
- Chen & McMains 2005. The full PDF from the author's Berkeley page, https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf. Read: abstract, §3, §4, §4.1, §4.2 (pp. 1–7).
- Patrikalakis, Maekawa & Cho, *Shape Interrogation for CAD and Manufacturing* (free online hyperbook edition, MIT, Dec 2009), https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/. Read: §11.1.1 (node212), §11.1.4 (node217), §11.3.1 (node224), §11.3.2 (node225), §11.3.7 (node230). Section titles of nodes 210–236 were checked.
- IntegrityWare SOLIDS++ feature page, http://www.integrityware.com/solids_features.html. Read (product documentation, not a paper).
- SolidCraft hub issue #13827 (the repo's own approved design), https://github.com/tangency-labs/solidcraft/issues/13827. Read: §1.2 and its sources list.

---

## Q1. What do Rossignac & Requicha 1986, Forsyth 1995, Chen & McMains 2005 and the offset surveys say about outward offsets, convex edges, face extension and validity?

### Takeaway
The classical theory (Rossignac & Requicha) defines the outward ("grown") offset as the rounded Minkowski offset. Its boundary lies inside the union of the face offsets, canal (pipe) surfaces of radius r about the **convex** edges, and spheres about the vertices. It is computed by generating that superset and classifying the pieces against the solid. Concave edges and tangent edges need no pipe for growing. None of the sources read gives a theory of the sharp, extended-face ("mitred") offset. It appears only as an engineering convention: in product documentation (SOLIDS++: "extends and re-intersects surfaces at convex edges"), and in 2D as Chen & McMains' rule of joining offset segments by straight segments at the vertices where the offsets overlap. Forsyth 1995 could not be read.

### Cited findings

**Rossignac & Requicha 1986, "Offsetting operations in solid modelling", CAGD 3(2), 129–148, doi:10.1016/0167-8396(86)90017-8 [READ, full text]**
- §2.1, p. 131: the regularized positive offset ("growing or expanding") is S↑r = {p : ∃q∈S, ‖p−q‖ ≤ r}, equivalently "the volume swept by a solid sphere of radius r as its center moves throughout the set S", equivalently {p : d(p,S) ≤ r}. The negative offset is the complement of the expanded complement (p. 131–132). This is the **rounded** offset by definition. A sharp (mitred) offset is not an S↑r. — [Rossignac & Requicha 1986](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §2.5, p. 133: R_r rounds the convex edges and vertices of a solid, and F_r fillets the concave ones (blending by grow-then-shrink and shrink-then-grow). — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §2.6, pp. 133–135: ∂(S↑r) ⊂ {p : d(p,S) = r}, and Fig. 3 shows that the inclusion is generally not an equality. The closest point q of an outside point lies in (1) the smooth faces F, (2) the singular curves E (the edges), or (3) the singular points V (the vertices). For q on E, p lies on a circle of radius r in the normal plane of E at q. Their union is the "n-offset" of the edge, a **canal or tubular surface** about the spine E. For q in V it is a sphere of radius r. "The n-offset of ∂S contains all points at distance r from S, and therefore is a superset of the boundary of the offset solid." — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §2.6, p. 135: natural quadrics and tori offset to surfaces of the same type, and an edge between two standard surfaces offsets to a canal surface with that edge as its spine. "Closed form equations for canal surfaces can be obtained readily only in very simple special cases." — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §4.1, pp. 139–140 ("Tentative face generation"): generate "a sufficient set of tentative faces, whose union is guaranteed to include the boundary of the offset object", by n-offsetting the smooth faces, singular curves and singular points. Singular points that are not explicit in the B-rep, such as a cone's apex, must be added (through "dummy edges"). One may offset **superfaces** (simpler sets that contain the faces) and still get a superset. Pruning rules: for growing, only the outward offsets of faces are needed. "Concave edges need not be n-offset for S↑r … BRep edges that separate tangent faces are not singular curves … and therefore never need to be n-offset." — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §4.2, p. 141: n-offsets of cones, tori or canal surfaces "may produce self-intersecting surfaces, and the resulting singular curves must be computed". — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- §3.2 and §4.3, pp. 138–143: the boundary is assembled by **generate and classify**. Tentative faces are intersected, edge segments of constant classification are kept by classifying their midpoints against the offset solid, and points are classified as "on" by the distance to S equalling r. The extra faces are not trimmed by local rules. — [same](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- No sharp or mitred variant is discussed in the sections read.

**Chen & McMains 2005, "Polygon offsetting by computing winding numbers", ASME IDETC/CIE, DETC2005-85513 [READ, full text, pp. 1–7]**
- Abstract and §4: conventional methods offset each edge, insert arcs at the vertices between non-tangent offset segments to get a "raw offset curve", and then find and remove the invalid loops. — [Chen & McMains 2005](https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf)
- §4, Fig. 10, p. 5: taking the positive-winding region of the **conventional** raw offset curve is **wrong** for large distances. For an inner offset that should be empty, a positive-winding area remains. So they change how the raw curve is built. — [same](https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf)
- §4.1, pp. 5–6, the **outer offset**: each edge is offset along its normal. At a **convex** vertex the offset ends are joined by a counter-clockwise arc centred on the vertex, which gives the rounded offset. At a **concave** vertex the offset ends are joined to the vertex itself by straight segments. The regions with positive winding number then form the offset polygon. — [same](https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf)
- §4.2, pp. 6–7, the correctness proof: the raw curve is equivalent to a Boolean union of the original polygon with a "rectangular area" swept by each edge and a "fan-shaped area" at each convex vertex (for the outer offset). The positive winding rule implements that union. Cost: O((n+k) log n) time, where k is the number of self-intersections. — [same](https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf)
- 2D only. The method computes the rounded offset. No mitred (extended-edge) variant is given.

**Patrikalakis, Maekawa & Cho, *Shape Interrogation for CAD and Manufacturing*, ch. 11, "Offset Curves and Surfaces" (MIT hyperbook, 2009 edition of the 2002 Springer book) [READ, the sections listed]**
- §11.1.1: if the progenitor is a rational B-spline, its offset is usually not one (exceptions include PH curves and surfaces, cyclides and simple solids). "Another difficulty arises when the progenitor has a tangent discontinuity. Then its exterior and interior offsets will become discontinuous or have self-intersections … discontinuity in offsets must be filled in and the loops arising from self-intersections must be trimmed off." The pointers are to the surveys by Pham [313] and Maekawa [250]. — [§11.1.1](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node212.html)
- §11.1.4: tolerance regions of solids follow Rossignac's ball-offset model. Farouki handled tangent discontinuities at edges and vertices of simple convex solids "by using the rolling ball offset definition". Patrikalakis & Bardis bound the tolerance region of a quadrilateral patch with ten surfaces: four pipe or canal surfaces (the edge offsets), two normal offsets and four spherical patches (the corners). — [§11.1.4](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node217.html)
- §11.3.1, Eqs. 11.20–11.27: Ŝ = S·|(1+dκmax)(1+dκmin)|. The offset's principal curvatures are κ̂ = eκ/(1+dκ), where e = ±1 is the sign of (1+dκmax)(1+dκmin). The normal flips where 1+dκ changes sign. The critical curvature is κcrit = −1/d, and there are three cases. In machining, the cutter radius must not exceed the smallest concave principal radius. — [§11.3.1](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node224.html)
- §11.3.2: the offset surface is singular where κmin or κmax = −1/d (cuspidal edges are lines of constant principal curvature −1/d, and there are cusps at umbilics with d = −1/κumb). Self-intersections are pairs (σ,t) ≠ (u,v) with r(σ,t)+dN(σ,t) = r(u,v)+dN(u,v) (Eq. 11.29). The section lists marching (Chen & Ravani; Aomura & Uehara) and an IPP solver for start points (Maekawa et al.). — [§11.3.2](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node225.html)
- The chapter's section list (nodes 210–236) has **no section on solid or B-rep offsetting**, and none on extending faces to sharp edges. Its topics are curves, surfaces, singularities, self-intersections, approximation, PH, general offsets and pipe surfaces. — [chapter index](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node210.html)

**SOLIDS++ (IntegrityWare, the vendor of SMLib) feature page [READ; product documentation, not a paper]**
- "SOLIDS++ can shell (hollow out) or offset objects using both an extended surface or rounding algorithm." "The extended surface algorithm extends and re-intersects surfaces at convex edges." "the extended offset of a box is a bigger box." "The rounding algorithm produces a precise offset volume." "the rounded offset of a box is a filleted box." The page also says the tool supports "extended shelling of open objects". — [IntegrityWare](http://www.integrityware.com/solids_features.html)

**SolidCraft's own approved design, hub issue #13827 §1.2 [READ]**
- It adopts the sharp convention ("O_f and O_g, extended as themselves, intersected near the image of e"), with special rows for tangent edges with equal distances (the shared curve e + d·n, no SSI needed), the step wall for unequal distances, free edges, and the k ≥ 4 vertex graph. It states that sharp and rounded differ only where displaced faces separate, which for an outward offset means the convex edges. It lists Forsyth 1995 as "Not read (no open copy)", Maekawa 1999 and Pham 1992 as not read, and Chen & McMains as not read at the time it was written. — [#13827](https://github.com/tangency-labs/solidcraft/issues/13827)

**Not read (only listed so a later reader knows they exist):**
- Forsyth, M. 1995, "Shelling and offsetting bodies", Proc. 3rd ACM Symp. Solid Modeling and Applications (SMA '95), Salt Lake City, pp. 373–381, doi:10.1145/218013.218088, D-Cubed Ltd. **NOT READ**: no open copy was found, and only the ACM catalogue entry was seen. — [ACM DL](https://dl.acm.org/doi/10.1145/218013.218088)
- Maekawa, T. 1999, "An overview of offset curves and surfaces", CAD 31(3), 165–173; Pham, B. 1992, "Offset curves and surfaces: a brief survey", CAD 24(4), 223–229. **NOT READ**: their existence is known only from the hyperbook's references and #13827. — [hyperbook §11.1.1](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node212.html)

### Inferences
- For an **outward** offset, the rounded and the sharp result differ only at the convex edges and the convex or saddle vertices. That is where R&R add pipes and spheres and where SOLIDS++ "extends and re-intersects". At concave edges the two face offsets overlap: both conventions trim them against each other, and R&R prune the concave pipes (§4.1). This follows from R&R §4.1 together with the SOLIDS++ wording.
- R&R's assembly (a superset of tentative faces, then classification) and Chen & McMains' (a raw boundary, then the positive-winding region) are the same pattern: build an immersed raw boundary that is a union of swept pieces, then keep what the Boolean union keeps. Chen & McMains' Fig. 10 warns that the raw boundary must be built so that the winding rule gives the right answer. Arcs at convex vertices plus links to the vertex at concave ones work for the rounded offset. A raw boundary built from naive pairwise joins does not.
- A **sharp** outward offset is not a Minkowski sum. Its region is the rounded offset plus, at each convex edge, the "corner wedge" between the pipe and the two extended offset faces. So R&R's validity results (regularity, ∂ ⊂ {d = r}) do not carry over: points of the sharp offset's corner lie farther than r from S.

### Gaps
- Forsyth 1995 is the most likely published statement of the sharp, extended-face shell for B-reps (a commercial-kernel author), but no open text was found.
- The Maekawa 1999 and Pham 1992 surveys were not read. The hyperbook chapter, written by the same group, was read instead, and has no solid-offset section.

---

## Q2. Which papers (especially 2010–2025) describe outward offsets of B-spline B-reps with sharp edges (face extension plus intersection), and what failures do they report?

### Takeaway
No 2010–2025 paper with an open full text was found that describes sharp outward offsetting of freeform B-reps by face extension and intersection. The published line is face-by-face offsetting followed by gap and overlap repair and sewing (Ravi Kumar, Shastry & Prakash 2003), shelling as an initial offset plus self-intersection correction (a CIS 2004 chapter), and non-manifold offsetting (S. H. Lee 1999, 2009). For all of these only the abstracts or catalogue records were seen. Recent offset research (2023–2025) is mesh-based ("topological offsets").

### Cited findings
- **Ravi Kumar, G.V.V., Shastry, K.G. & Prakash, B.G. 2003, "Computing constant offsets of a NURBS B-Rep", CAD 35(10), 935–944, doi:10.1016/S0010-4485(02)00210-5 [NOT READ: catalogue abstract via search snippet].** The snippet says it offsets each trimmed face, then removes gaps and intersections between offset faces automatically, and sews them into an offset B-rep. It assumes faces at least G1, each edge with at most two faces, the same face count after offsetting, and no self-intersection after offsetting. The application is composite lay-up surfaces. ScienceDirect refused the fetch (403). — [catalogue record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_28782169); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0010448502002105)
- **"Shelling Algorithm in Solid Modeling", CIS 2004, LNCS, doi:10.1007/978-3-540-30497-5_46; Semantic Scholar lists the authors as Yan and Zhang [NOT READ: search snippet only].** The snippet says it generates an initial offset solid, corrects the self-intersecting offset solid if necessary, and finishes with a regularized Boolean. A ResearchGate snippet mentions marking faces "undesired or reserved" by the parity of loop intersections. Springer and ResearchGate refused the fetch. — [Springer](https://link.springer.com/chapter/10.1007/978-3-540-30497-5_46); [Semantic Scholar](https://www.semanticscholar.org/paper/Shelling-Algorithm-in-Solid-Modeling-Yan-Zhang/335cb2cdaeac7fda215e8ae683caa2531e787764)
- **S. H. Lee 2009, "Offsetting operations on non-manifold topological models", CAD 41, 830–846, doi:10.1016/j.cad.2009.05.001 [NOT READ].** Only the title and the ScienceDirect entry were seen. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0010448509001523)
- **Zint et al., "Topological Offsets", arXiv 2407.07725 (ACM TOG 44(4), 2025) [NOT READ: search snippet].** The method is mesh and tetrahedral, not B-rep. It reports that an earlier finite-offset method produced intersecting offsets on about 5 % of models. — [arXiv](https://arxiv.org/pdf/2407.07725)
- **Self-intersection trimming of a single offset surface** (the failure mode named in every source): marching and IPP methods are listed in Patrikalakis–Maekawa §11.3.2 [READ]. Seong, Elber & Kim 2006 (distance maps) is in #13827's list, but was not read here. — [§11.3.2](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node225.html)

Failure cases stated in the sources that were read:
- An offset surface folds (a cuspidal edge or swallowtail) where 1 + dκ = 0. For an outward offset this happens only on faces that are concave across some direction (κ < 0 with the outward normal), at d ≥ 1/|κ|. — [§11.3.1–2](https://web.mit.edu/hyperbook/Patrikalakis-Maekawa-Cho/node225.html)
- Offsets of cones, tori and canal surfaces self-intersect, and the singular curves must be computed. — [R&R §4.2, p. 141](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- A cone's apex is a singular point that most B-reps do not hold explicitly, so it is missed unless it is added. — [R&R §4.1, p. 139](https://faculty.cc.gatech.edu/~jarek/papers/Offsets.pdf)
- Conventional raw offsets give the wrong region under a winding rule at large distances. — [Chen & McMains Fig. 10](https://mcmains.me.berkeley.edu/pubs/DAC05OffsetPolygon.pdf)

### Inferences
- Since no open paper describes sharp extension for freeform faces, a clean-room design has to derive its own extension bound (see Q3) and keep the generate-and-classify, or winding, assembly that is proven for the rounded case.
- The repo's approved design (#13827) already reached the same structure: offset sheets, mitres, an arrangement and a winding rule.

### Gaps
- Searches for 2010–2025 papers on B-rep "solid offset", "thickening" or "shelling" with B-spline faces and sharp edges by Kim, Lee, Hur, Elber, Kumar, Shapiro, Zhuang, Chen or Hu turned up no open full text. Paywalled entries (ScienceDirect, Springer, ResearchGate) refused automated fetches. A library or Google Scholar PDF search by hand may find copies of Ravi Kumar et al. 2003 and Lee 2009.
- No source read reports the specific failure "extension too short", nor how near-tangent faces break the sharp mitre.

---

## Q3. Does any paper state how far a face's offset must be extended past its edge to meet its neighbour's offset?

### Takeaway
**No source read states an extension bound.** The closed form below is our own derivation, not a citation. Any Sources line must call it "follows from …", not attribute it to a paper.

### Cited findings
- None. R&R, Chen & McMains and the hyperbook chapter (all read) give no extension length. SOLIDS++ says only "extends and re-intersects".

### Inferences (own derivation; check before use)
- **Two planes.** Take a convex edge whose outward face normals n₁, n₂ make an angle θ, with θ = 0 for tangent faces and θ = π − (interior dihedral angle). Work in the 2D section normal to the edge, with n₁ = (0,1) and n₂ = (sin θ, cos θ). Offset 1 is y = d, and offset 2 is x sin θ + y cos θ = d. They meet at x = d(1 − cos θ)/sin θ = **d·tan(θ/2)** from the image of the edge (e + d·n₁), measured within offset plane 1. By symmetry the same holds on plane 2. The mitre point is e + d(n₁ + n₂)/(1 + cos θ), at a distance d/cos(θ/2) from the edge.
  - Check: θ = 90° (a box edge) gives an extension of d, so the extended offset of a box is a bigger box, as SOLIDS++ says.
  - The bound goes to infinity as θ → π (a knife edge, interior angle → 0), and is 0 at tangency, where the two offsets share e + d·n.
  - Concave edges of an outward offset need no extension: the two offsets cross and are trimmed.
- **Curvature correction (second order).** A face curving away from the mitre (convex across the edge, κ > 0 with the outward normal) has an offset whose curvature across the edge is κ/(1 + dκ) (Patrikalakis–Maekawa Eq. 11.24, read). Over an arc length s, that offset falls away from its tangent plane by about κ s²/(2(1 + dκ)). The other face's offset must then be followed further, so the tangent-plane value d·tan(θ/2) is a **lower** bound when both faces are convex across the edge, and an upper bound when both are concave across it. A safe bound needs a curvature (or second-derivative) bound on the extension strip, and the angle θ taken along the whole edge (θ varies along a freeform edge, so take its maximum).
- **Near-tangent faces.** Where θ is small, the mitre lies within d·θ/2 of the edge image, but the two offset surfaces meet at a small angle (about θ), so the surface intersection is ill-conditioned there. This explains the special tangent row in #13827 (no SSI: share the curve e + d·n).
- **Vertices.** At a vertex where k ≥ 3 faces meet, each face's extension must reach the common point of the k offsets. For k = 3 planes that is one point solving three linear equations, and its distance from the vertex image grows without bound as the three normals approach coplanarity.

### Gaps
- No published bound to cite. If one is needed, Forsyth 1995 is the most likely source (not read). Otherwise the PR must present the bound as its own derivation, with a test that checks it on planes (d·tan(θ/2)) and on a cylinder beside a plane.

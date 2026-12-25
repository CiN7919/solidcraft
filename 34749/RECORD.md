# #34749: the longer record

Moved here from the pull request, whose description has a length limit. Newest facts first in each table's own order; commits are those of the branch `shell-loft-gap-20595`.

## Test runs in order, and what each one broke

| Run | What ran | What failed, and why | What was done |
|---|---|---|---|
| 1 (12-18) | The 9 dome cases on `main` and the first fix | Nothing new; the dome at 1 and 0.5 mm builds. The issue's file at 2.5, 3 and 4 mm still refused | The second cause was found |
| 2 (12-19) | Area tests after the start moved onto the surface | The cone test meets SMLib's test #59 instead of "cavity" | Its expectation accepts either refusal |
| 3 (12-19) | The loft after the review's certified checks | 3.5 mm refused again | Only the rail's start caused it; fixed |
| 4 (12-19) | The loft at every wall | 3.8 and 4 mm refused: one section returned twice was taken as two candidates | `same_piece` |
| 5 (12-19) | Every case, with each refusal's place printed | The file at 3.5 mm, the loft at 5 mm, the dome's large end and side | The wide seams and the slivers were found |
| 6 (12-19) | Unit and engine tests with slivers closed by the vertex's tolerance | The loft at 1, 3.8 and 4 mm and two pyramid tests | The threshold is taken from the body's tolerance |
| 7 (12-19) | All 24 cases | The file at 3.5 mm and the loft at 5 mm still refused: the seam step counted edge uses and did nothing | It counts faces |
| 8 (12-19) | The new tests, both suites, the 24 cases | Every wide seam had no bound on its offset faces | The bound is taken against the surfaces |
| 9 (12-19) | The same | The loft from 2.5 to 5 mm and the file from 2.5 to 4 mm refused; caught before the push | A vertex's gaps were measured without a list to hold them; fixed |
| 10 (12-19) | The same, fixed | The file at 3 mm refused (a near-cusp), the loft at 5 mm still refused | The bound is taken against the extended surfaces |
| 11 (12-19) | A review round, all cases and the engine suite | The loft and the file at 4 mm refused again: the control-point proof bounded two copies 9e-5 mm apart by 2.9e-4 against a tolerance of 2e-4 | The proof halves a piece wherever the bound is over the tolerance |
| 12 (12-21) | A review round, the shell suite and 170 cases | The loft at 5 mm refused | The one change that caused it was dropped (2c6f4f069b) |
| 13 (12-22) | `main` merged, 170 cases | One of this PR's tests needed another example of a refusal; three volumes moved | Checked against the fitted curve |
| 14 (12-23) | The four corners fixed, 170 cases and 41 walls with each opening | 168 cases keep their volumes and two were corrected (the 3.75 mm walls). 4.15 and 4.2 mm with both ends open, outside the 170, are refused; seen after the push | Item 10 |
| 15 (12-23) | The sideways steps bridged: 170 cases, the 123 walls, and the 60 walls of the issue's file | Every wall builds, and no volume moves by more than 0.002 mm³ | Pushed (88d253a0d5) |
| 16 (12-23) | The dome's 75 walls, from recorded kernel calls | 26 refused, all but two from 2.999 mm up | Items 11 to 13, one measure after another (the attempts above) |
| 17 (12-23) | `main` of 12-23 merged; the whole offset suite and 755 shells: the dome's 75 walls as saved and rebuilt, the 123 walls, 312 walls of the file, the loft and the dome inward and outward, and the 170 cases | 598 build and 157 are refused. Against the head before: 54 more, none lost, no volume moved. 156 of the refused ones are outward shells (#21312), and one is a wall thicker than its body | Pushed (13e76d5b6c) |

## Other open Shell issues, checked against this PR

Each issue's own script, plus the walls and directions its latest comments name, was run on `main` (6f619f5a38) and on this PR. Every result was the same on both builds, so this PR closes none of them:

| Issue | Case | `main` and this PR |
|---|---|---|
| #20539 | loft from a circle to a slot, 2 mm | builds on both (already fixed on `main`) |
| #21312 | loft from a rounded rectangle to a circle, 3 mm inside / outside / both | inside builds; outside and both are refused on both |
| #18803 | cone frustum with a notch, 1 and 1.5 mm | 1 mm builds; 1.5 mm is refused on both ("a gap in the outline … cannot be bridged") |
| #12343 | open face tangent to an 8 mm fillet, 2 mm | builds on both |
| #25733 | 0.5 mm round cut by a second pocket, 0.5 to 4 mm | the same result on both at each wall (3 mm builds; the others are refused as the 0.5 mm round collapses) |
| #31615 | drafted L with a bottom round, 2.5 mm | refused on both ("a wall of 1.25 mm builds") |
| #34220 | capsule with a flat side | 344.67 mm³ on both, the rim still lost |

## More pictures: the walls of the loft, the issue's file and the dome

The scripts of these pictures: [`cases/examples2`](https://github.com/CiN7919/solidcraft/tree/pr-34749-media/34749/cases/examples2), [`cases/examples3`](https://github.com/CiN7919/solidcraft/tree/pr-34749-media/34749/cases/examples3).

### The loft at 5 mm

Shelled with its round end open, then cut in half. `main` refuses the shell, so the cut shows the solid body:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/loft_5_main.png" width="100%">

This PR: one closed body, 38,350.1 mm³ after the cut, 14 faces.

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/loft_5_pr.png" width="100%">

### The issue's file at 5 mm, with holes cut through the shell

Three holes of 8 mm across both side walls and one of 10 mm through the top and bottom, across the nearly tangent seams, then the cut. `main`:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/file_5_holes_main.png" width="100%">

This PR: one closed body, 36,738.2 mm³ after the cut, 19 faces.

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/file_5_holes_pr.png" width="100%">

### The dome with its large end open, 2.75 mm

The thickest wall that builds with that end open, cut along its length. `main`:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/dome_large_2.75_main.png" width="100%">

This PR: one closed body, 54,920.8 mm³ after the cut, 12 faces.

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples3/dome_large_2.75_pr.png" width="100%">

### The dome with its small end open, 1 and 0.5 mm

`main` refuses both, so the cut shows the solid body:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/dome_start_main.png" width="100%">

This PR at 1 mm:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/dome_start_1mm_pr.png" width="100%">

This PR at 0.5 mm:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/dome_start_0.5mm_pr.png" width="100%">

### The loft at 4.5 mm

`main`:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples2/loft_4.5_main.png" width="100%">

This PR, 35,030.1 mm³ for the half:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples2/loft_4.5_pr.png" width="100%">

### The issue's file at 3 mm, with holes cut through the shell

`main`:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples2/file_3_holes_main.png" width="100%">

This PR, 23,434.1 mm³ for the half:

<img src="https://raw.githubusercontent.com/CiN7919/solidcraft/pr-34749-media/34749/images/examples2/file_3_holes_pr.png" width="100%">

## For whoever continues this work: inputs, probes and the code involved

[`34749/handover`](https://github.com/CiN7919/solidcraft/tree/pr-34749-media/34749/handover) on the media branch holds the refusing cases, the dome design of #25995 (`dome_25995.sc`), two probe patches (`probe_sliver.py` prints short and wide edges before the merge and who calls for each wide tolerance; `probe_split_glue.py` prints every split that leaves a piece under 1e-3 mm and every stitch join across a gap over 1e-3 mm) and a README with the commands. The issue's file is the attachment of #20595; the loft is [`tests/step-regressions/shell_ruled_loft_circle_to_slot.step`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/tests/step-regressions/shell_ruled_loft_circle_to_slot.step). The outward shells' 337 cases with their results are in [`35649/kit`](https://github.com/CiN7919/solidcraft/tree/pr-35649-media/35649/kit).

| Where | What it does here |
|---|---|
| [`glue_edges_general_searching`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/topology/brep/p7.rs#L2065), called from [`heal/stitch/p1.rs`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/heal/stitch/p1.rs#L2745) | joins two offset edges and widens the edge's tolerance to the gap: the source of most wide tolerances |
| [`raise_kept_trims_by_net_bounds`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-offset/src/offset/offset_executive/p1.rs#L5617) | adds the net's certified bound to a kept trim's edge; carries the wide values on, does not make them |
| [`stitch_merged_offset`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-offset/src/offset/offset_executive/p2.rs) | stitches the merged offset |
| [`certified_vertex_gaps`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/boolean/topology_intersector/p1.rs#L1367) | the merge's check that refuses a sliver |
| [`merge_offset`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-offset/src/offset/offset_executive/merge.rs#L108) → [`piecewise_merge_skipping`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/sweep/topology_sweep/store.rs#L622) → [`piecewise_merge_related`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/boolean/merge/p3.rs#L652) | the path from the offset to that check |
| [`make_vertex_split_edge_with_state`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/topology/brep/p9.rs#L1162) | splits an edge; called at six places of the offset, the slivers came from the one in [`close_loop_gap`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-offset/src/offset/offset_executive/step_gaps.rs#L1460) |

Run the tests with `cargo test -p solidcraft-engine --test integration -- shell_regressions` and, inside `solidcore/`, `cargo test --profile goldens -p solidcore-offset --lib` and `-p solidcore-kernel --lib`.

## What the merge of `main` of 12-22 changed

**What the merge of `main` of 12-22 changed** (29f5b23724 and 96548a7231). All 170 cases still built. Eleven volumes moved, by 1.9 to 12.6 mm³ (at most 0.02 %), with the same face count. To tell which value is right, the volume of the loft with its round end open was fitted against the wall over its 20 walls from 0.25 to 5 mm (a quartic; residuals within 1.5 mm³ apart from 3.75 mm):

| Case | Before the merge | After the merge | Off the fitted curve, before → after |
|---|---|---|---|
| The issue's file, 3.5 mm | 56,126.7 mm³ | 56,114.1 mm³ | +12.1 → −0.4 mm³ |
| The loft, round end open, 3.75 mm | 59,722.5 mm³ | 59,710.0 mm³ | +37.1 → +24.5 mm³ |
| The loft, round end open, 4.5 mm | 70,062.2 mm³ | 70,060.2 mm³ | +0.8 → −1.2 mm³ |

How to read it: the issue's file and the loft of its shape are the same solid, and after the merge they give the same volume at 3.5 mm. The loft at 3.75 mm stayed 24.5 mm³ above the curve on both sides of the merge: that was the fault of item 9, not of the fit.

## The causes in detail (items 1, 2, 4, 6, 7 and 8 of the Findings)

**1. The dome's gaps.** With the small end open at 1 mm, four mitres per trial failed at that end. Each was the intersection of the open face's plane (x = 0) with the 1 mm offset of a spline wall. The true intersection is the segment x = 0, y = ±17.757, z from −22.241 to −14.759. The intersector returned only its two end points, 2.8 µm off the plane. The start came from the wall's boundary curve at t = −0.0034872, where the curve lies on the plane, but the surface at the same parameter lies at x = −0.005616. The point was classified rightly as a crossing; only its parameter was wrong.

**2 and 6. The seams.** A run that prints every stitch join across a gap over 0.001 mm names the source of the wide tolerances:

| Case | Faces of each pair | Gap between the two edges | Tolerance the stitch gives |
|---|---|---|---|
| The issue's file, 3.5 mm | the long side faces (4 pairs) | 0.0109 mm | 0.0218 mm |
| The issue's file, 3.5 mm | a side face and the end face at y = 76.5 | 0.0162 mm | 0.0325 mm |
| The loft, 5 mm | the long side faces (5 pairs) | 0.0157–0.0159 mm | 0.031–0.032 mm |

The stitch ([`glue_edges_general_searching`](https://github.com/tangency-labs/solidcraft/blob/2c55d23d5d/solidcore/crates/solidcore-kernel/src/topology/brep/p7.rs#L2361), as upstream) gives the kept edge the larger of the gap plus the edges' tolerance and twice the gap, which is exactly the refused values. So the edges are not joined wrongly, only by the stitch alone. The fix belongs after it, in the offset, and not in the kernel's stitch, which every import shares. Intersecting the two offset faces again would not help: they meet at 0.18°, and near-tangent intersections are unstable (Jackson, §4.3).

The faces are much closer to each other than their two edges are. At a distance `s` across from where two surfaces meet at an angle `θ` they are only `s·θ` apart, so a curve midway between the two edges lies within about `g²/(4d)` of both faces, where `g` is the gap and `d` the wall: about 2e-5 mm for the gap of 0.016 mm at 3.5 mm. That is our own first-order estimate; the code proves the distance on each case. So each edge at or past the body's limit gets one curve through the points midway between its projections on its two faces, both trims are rebuilt on it, and the edge's tolerance becomes the certified distance. If any tolerance would still be at or past the limit, the edge is put back as the stitch left it. Edges under the limit are never touched.

This follows Jackson's tolerant edge (§3.1), which needs a tolerance only as large as the tube around one curve that holds the edge's curve on each face, and Rossignac and Requicha: an edge between tangent faces needs no offset surface of its own.

**4. The slivers.** At the open wall's face the gap between an edge's end and the loop's vertex is only 1.2e-4 to 2.3e-4 mm, over the body's 1e-5 mm, so the gap closing joined a bridge of that length and split the edge at the joint. The merge (`certified_vertex_gaps`) then grows the vertex's tolerance until it covers the ends of every edge at it, and for such a short edge that growth also covers its other end. A gap of at most 64 times the body's tolerance is now covered by the vertex's tolerance instead. This is Jackson's tolerant vertex (§3.1): its tolerance is at least that of every edge at it, and the ends of a face's boundary curves need only lie within it.

**7. The tube.** Of the start point fix's 50 corrections in the 2 mm tube, one moves its start by about 1e-9, which shifts a loop gap of 0.39 mm on face 9. The straight bridge across it lies 1e-8 mm off the face (tolerance 2e-4 mm), but the bound that has to prove it could not be enclosed: two nearest points on the face fell 1e-13 apart on both sides of a corner where two knot lines meet, and a piece that runs past knot lines in both directions is refused. Thresholds on the start corrections only moved the refusal to the file at 3 mm. The fix is in the bound: a nearest point within a billionth of the knot range of a knot line is taken onto that line, which is sound because any point of the surface is a witness of the upper bound.

**8. The curled trims at 5 mm.** They are the trims of two long edges where the side faces meet, one on each side of the slot. Each crosses its face's knot line 2.7 µm short of its end vertex, because the joined seam put that vertex just past the face's edge, into its extension. The surface is smooth across that line (the same speed on both sides, 10.23), so the curl comes from the fit. Inside the offset the kernel's own healing (`heal_curve_cusps`) could not rebuild them within tolerance:

| Case | Trims the healing inside the offset could not rebuild | Shell |
|---|---|---|
| The loft, 4 and 4.5 mm | 2 | builds: these trims pass SMLib's final check |
| The loft, 5 mm | 2 (two others it did rebuild, within 7.8e-5 and 9.9e-6 mm) | refused by test #13 |
| The issue's file, 4 mm | 1 | builds |
| Every other case | none | builds |

| Attempt at 5 mm | Result | Why |
|---|---|---|
| Split each edge where its trim crosses a knot line | worse: 5 failed tests instead of 2 | the pieces still curl, by 7.3e-6 mm against a tolerance of 8.1e-6 mm |
| The healing that STEP import uses, on the finished body | both trims rebuilt within 3.9e-5 mm, and the check accepts the shell | it rebuilds a trim within its edge's own tolerance, raises none and splits no edge |
| The same, with the planar faces merged afterwards as on `main` | refused by test #13 on the merged edge | the merge fits the joined edge's trim with the same kind of curl |
| The same, with a planar merge that the check refuses not kept | **builds** | the merge is a tidy-up; skipping it loses nothing the shell built |

## The attempts that were used, one by one

The description holds the table of changes; this is the order in which each was found to be needed.

- Moving the boundary start onto the surface: the dome at 1 and 0.5 mm.
- Dropping repeated mitre pieces before the join (Krishnan's endpoint matching, Sources): the join through the tangent point then sees one piece per branch.
- The iso-line bridge and the end-pole move at a step down: they closed all four corner gaps at 2.5 and 3 mm.
- Joining nearly tangent edges where their copies part, first as a change of the default path, then as a second try.
- Taking a second candidate bridge that runs along the first within the tolerance as the same bridge: 3.8 and 4 mm build. At both walls the two candidates were one section returned twice, 5e-7 and 9e-5 mm apart.
- Covering a gap of at most 64 times the body's tolerance by the vertex's tolerance: the dome with any face open.
- Joining the seams that the stitch leaves wider than the body's limit: the issue's file at 3.5 mm, the loft at 5 mm.
- Starting the bridge's rail at the vertex's own (u, v), found by turning each certified-check change of a review round off in turn: only the rail's start made 3.5 mm refuse.
- Taking the crossing nearest the edge's own copies: the four corners.
- Splitting the dome's foot where its inset closes, with one corner for all three insets there: from 49 to 69 of its 75 walls.
- Counting an open part thinner than the tolerance as closed, and intersecting the edges that end at such a corner 64 times finer: 72 of 75.
- Taking one branch traced twice as one curve: all 75.
- Leaning the sections onto the foot's ends, and cutting in the section of the corner itself: found on the flat block, whose answer is known by hand; the dome builds without the lean.

## More attempts that were dropped

| Attempt | Why it was dropped |
|---|---|
| Keep or replace both offset edges together | No effect: the failing edges never pass through it |
| Average the two copies' control points | 3 mm went from 0.0200 to 0.0100 mm, still not under the body's tolerance; 2.5 mm was untouched (40 and 43 poles) |
| The same after refining the knots to a common basis | 2.5 mm then failed in the face-use merge |
| Find the seams to join by counting an edge's uses (two expected) | Every edge of a solid has four uses, two per face, so no seam was ever found. It counts faces now, and a test pins it |
| Bound the seam's middle curve against each face | It gives no bound on an offset face, so every wide seam was left as it was. It is bounded against the face's surface now |
| Join a straight piece at a step down | It takes half the curve's parameter range, and the stitch cannot merge the edge's two copies |
| Heal cusps on every shell | It would change bodies that need no change |
| Pass the switch as one of SMLib's opt-in `UpstreamFixes` | Those are fixes of upstream defects; this is a choice of construction for one retry |
| Refuse every edge that runs along the raised edge from their common end, in the tube's clearance check | The loft at 5 mm was refused again, because the neighbouring faces' own copies of the raised edge run along it. Such an edge now passes only where it is proved to lie on the raised edge |
| Refuse a vertex's growth for every edge within reach that ends at no copy of that vertex | 36 of the 755 shells were refused again (the dome and the loft): the edge that got in the way ends at a vertex already lying on the one to be grown. Such an edge now counts as meeting it |
| Let a tolerance grow no farther than 0.00064 mm, or than a trim lay off its edge before | The loft with both ends open was refused again at 4.15 and 4.35 mm: edges there came with a wider tolerance than the body's and need up to 0.00114 mm. An edge may now take up to 64 times the tolerance stored on it, never a working tolerance of the offset, once that is found clear. A gap of 0.01 mm or more never passes: the check refuses an edge that wide (`Test #59`) |
| Take the crossing whose curve is bounded at both ends (the choice before 5f95483bd7) | It builds 4.15 and 4.2 mm with both ends open, but takes the wrong curve at the four walls of item 9 |
| Take them as one where the middles between them, or the whole band, lie on both surfaces | Two real curves can have a third midway between them, or next to nothing between them (both found by CodeRabbit) |
| Take no bridge through any offset whose base has a fitted net | `main`'s test of a coiled rounded square with a chamfered rim was refused. A chamfer's net is fitted too, but its offset is bounded from the chamfer's definition (#20432), so a blend evaluated by its definition is left out of the rule |
| Allow a larger gap where a collapsed edge is closed to a point | It hides a real gap |
| Take the 64-times threshold from the loop's working tolerance | That is ten times the edges' own: vertices covered gaps of millimetres, the merge asked for tolerances of up to 2 mm, and the 1, 3.8 and 4 mm walls and two pyramid tests failed |
| Tell repeats apart by sampling their distance | A sampled match is no proof |

## The proof of item 13, and the first try of item 3, counted

The proof that two traces are one curve was counted over all 755 shells, with the old way of asking and the new one side by side in one program:

| | Before | Now |
|---|---:|---:|
| Questions asked, each with the same answer | 1,895 | 1,895 |
| Gaps between a trace and a surface worked out | 707,081 | 12,188 |
| Pieces of traces halved for them | 22,666,220 | 509,114 |

Every nearly tangent edge joined on the first try, with no second one, over the same 755 shells: 544 build in place of 548. The four lost ones have a wall of 0.25 mm (two of the loft, two of the issue's file). 186 shells get another volume, by at most 4.1e-7 of it.

## Ten shells timed again after `main` got a second try of its own

Since then `main` tries a refused shell once more with its curves drawn the other way (#36869), and that try now comes before this PR's own. Ten of these shells were timed again, the head before that change and the one after it in turn, three runs each: six take at most 8 % longer or less time than before, and four that only this PR builds take longer. These are the loft at 4.2 mm with both ends open (7.0 s, now 18.3 s), at 3.75 mm (11.2 s, now 16.3 s) and at 3.8 mm (5.8 s, now 8.5 s) with the round end open, and the issue's file at 3.5 mm (12.6 s, now 16.6 s). Taken before 6925a20f2f.

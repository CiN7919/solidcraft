# 180 harder loft shells, built from scratch

Five lofted bodies, each shelled open at the bottom, open at the top and closed, outward, to both sides and inward, at 0.5, 1, 2 and 3 mm: 5 x 3 x 3 x 4 = 180 cases. `gen_cases.py` writes them; each `<case>.json` is a `solidcraft-cli run` script, and `<body>_body.json` builds the body alone.

| Body | What it is |
|---|---|
| `issue` | #21312's own stand-in: a 70 x 50 rounded rectangle (r 12) lofted to a 40 mm circle 17.5 mm above |
| `spline3` | a closed fit spline, an ellipse and a circle: three sections, every wall a B-spline |
| `hex` | a hexagon to a circle: six convex edges running into a smooth top |
| `lean` | an ellipse to a smaller circle off to one side: a leaning loft |
| `waist` | a rounded rectangle through a circle to a rounded square: a waist |

`results.tsv` holds each case's outcome on `main` (fb44228194) and on #34749 (11c87c8534), with the refusal. Run them with `../kit/run_cases.py new_open.txt <cli>` from the folder above (`new_open.txt` lists them as `any`).

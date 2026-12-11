# #29725 examples: plain clicks with Add mode off (main) and on (this PR)

Each example builds a part in a separate SolidCraft instance (`--new-instance --control`), clicks
the same model points one after another with no modifier key, and reads the selection count after
every click (`ui.selection`); the script stops on the first count that differs from the expected
one. `main` is b79d178d5e with default settings (a click replaces the selection); the PR build is
the branch head with Preferences > Selection > "A plain click adds to the selection" on.

| Folder | What it holds |
|---|---|
| `images/` | `<example>.main.png` and `<example>.pr.png`: the same camera and the same 4:3 frame (the union of the model in both captures), cropped from 4K captures |
| `scripts/` | `cases.json` (the parts and the clicked points), `drive.py` (runs a build and checks each click), `crop.py`, `cap.ps1` and `resize.ps1` (capture without taking the focus) |

Selection counts after each click (main / PR):

| Example | Clicks | main | PR |
|---|---|---|---|
| plate_holes | 6 | 1 1 1 1 1 1 | 1 2 3 4 5 6 |
| bodies | 5 | 1 1 1 1 1 | 1 2 3 4 5 |
| curved | 4 | 1 1 1 1 | 1 2 3 4 |
| toggle | 7 (the 6th repeats the 2nd, the 7th is on empty space) | 1 1 1 1 1 1 0 | 1 2 3 4 5 4 4 |

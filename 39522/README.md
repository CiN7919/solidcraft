# The 48 dome shells of #39522

`cases/` holds the dome of #25995 (`dome_25995.sc`) and one command file per shell. `volumes.txt` gives the volume each shell has to come out with, in mm³, as one closed solid.

- `end`: the wide end is open. `start`: the small end is open.
- `saved`: the shell is made on the body as saved in the design. `rebuilt`: the design is computed again from its sketches first.
- The number is the wall in millimetres.

`main` at 684b27326a refuses all of them. #34749 at 1f246a6828 builds all of them; the volumes are from that run.

Run one with:

```
solidcraft-cli run cases/dome_saved_end_3.json --in cases/dome_25995.sc --results
```

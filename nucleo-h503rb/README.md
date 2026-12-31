# ST NUCLEO-H503RB

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`hardware-hash`](hardware-hash) | A chip peripheral | hashes typed lines with the HASH peripheral | digests of unseen lines, against Python's own SHA-256 |

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.

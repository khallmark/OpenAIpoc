# Archived rendering experiments

These historical snapshots are for comparison only. They do not run in the game or CI.

* `model-validation.patch` applies to `da8f90d13cd880e4c6fb31d9842a00aa502cd8a6`. The floor rules reject some airborne clips. Prefer the narrower pose checks in #251.
* `metal-reflection.patch` applies to `047720773e5fa53c39f1fca9cfd2b0d2fc12ebf5`. The City shader experiment showed little benefit over the material changes alone.
* `webcity/` contains the paired City camera captures and occlusion probe missing from #451. The historical server injects an evaluation hook, accepts writes without authentication and binds to all interfaces. Keep it offline as text. Do not run or deploy it.

# sceneforge

CPU-first, AI-friendly scene building for Blender. An AI writes a few lines of scene script, a Rattle program turns it into one OBJ using every CPU core, and Blender imports it in one native step.

This is a companion tool. It does not modify or include Blender's source.

## Quick start (x86-64 Linux with AVX2, git, curl)

```sh
sh build.sh
./build/sceneforge scene.txt out.obj
blender -b -P blender/sceneforge_load.py -- out.obj
```

The loader does not save a .blend; run it without -b to see the result.

## Scene script

| Line | Meaning |
|---|---|
| `cube X Y Z SIZE` | one cube |
| `grid NX NY GAP SIZE` | NX by NY cubes on the ground |
| `stack X Y N SIZE` | tower of N cubes |
| `# text` | comment |

All cubes become ONE mesh object. Use the data API if you need separate objects.

## Where Blender spends time

Every `bpy.ops` call from Python runs a view layer (depsgraph) update before it and, if it finishes, after it. See `bpy_op_view_layer_update` in `source/blender/python/intern/bpy_operator_function.cc` (read at commit c35d1796). Each update costs more as the scene grows, so adding objects with `bpy.ops` in a loop slows down much faster than linearly.

Measured with the `bpy` 4.5 module, headless, in a small cloud sandbox:

| Objects | `bpy.ops` loop | data API |
|---|---|---|
| 500 | 4.635 s | 0.027 s |
| 1000 | 23.157 s | 0.067 s |
| 2000 | 123.930 s | 0.129 s |
| 10000 | not run | 0.851 s |

sceneforge, 10,000 cubes: 0.026 s to write the OBJ (1 thread) and 0.034 s to import it, as one mesh object (not comparable one-to-one with separate objects).

**Rule for AI-written scripts:** create with `bpy.data`, link objects, call `view_layer.update()` once.

## The unofficial Rattle compiler

- Rattle is a Rust-like, dependently typed language. Upstream: https://github.com/anthropics/rattle (research preview, not maintained, not security audited).
- We use an **unofficial prebuilt binary** from a third party: https://github.com/irhamuba/rattle-prebuilt, release `v0.0.0-3237c1496`. That repo says it is compiled from unmodified upstream commit `3237c1496` (Apache-2.0). We have not verified that claim.
- `build.sh` checks the download against `rattle.sha256`. This detects a changed file; it does not prove the binary matches the source.
- `build.sh` builds the standard library from source and uses `--unproved`: **no proofs are checked**, so there are no correctness or memory-safety guarantees.
- Upstream warns against using Rattle for deployment or untrusted code.
- `#![dialect(Rust)]` in `src/main.rt` lets the file use ordinary Rust-style code.
- A clean build took about 14 s in the sandbox.

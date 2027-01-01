# sceneforge

## Goal
Read the whole Blender source, find where it is slow, and make it fast: scripts, editing, loading and rendering. Keep every feature, the same depth and the same output quality, and make it easy for AI to use. Method: patch a Blender fork (not a rewrite), measure before and after, and compare renders to prove they match. New techniques are welcome if measured.

## Status: about 15/100
**Blender itself is not faster yet.** Only the Python operator path was analysed; the window manager and OBJ I/O were barely searched. Cycles, modifiers, geometry, drawing and file loading are unread.

## What exists
A Rattle program turns a short scene script into an OBJ, which Blender imports in one step.

```sh
sh build.sh   # x86-64 Linux, AVX2, git, curl
./build/sceneforge scene.txt out.obj
blender -b -P blender/sceneforge_load.py -- out.obj   # drop -b to view
```

Script lines: `cube X Y Z SIZE`, `grid NX NY GAP SIZE`, `stack X Y N SIZE`, `# comment`. Output is one mesh object.

## Finding
Each Python `bpy.ops` call updates the view layer before it and, if it finishes, after it (`bpy_op_view_layer_update` in `source/blender/python/intern/bpy_operator_function.cc`, commit c35d1796). Loops slow down badly as scenes grow.

Measured with `bpy` 4.5, headless, small sandbox (`bench/bench.py`):

| Cubes | `bpy.ops` loop | `bpy.data` |
|---|---|---|
| 500 | 4.635 s | 0.027 s |
| 1000 | 23.157 s | 0.067 s |
| 2000 | 123.930 s | 0.129 s |

sceneforge, 10,000 cubes, 1 thread: 0.026 s to write, 0.034 s to import as one object.

**AI scripts should create with `bpy.data` and call `view_layer.update()` once.**

## Render profile (bpy 4.5, 1 core, 5,000 linked cubes, Cycles 16 samples, 640x360)
Create via `bpy.data` 0.35 s, save 0.008 s, load 0.28 s, render 5.1 s. Persistent data: 4.4-4.7 s (small gain). So rendering dominates this scene. Blender's C++ is not patched yet; building it needs a bigger machine than this 1-core, 3 GB sandbox.

## Next
1. Analyse the unread areas, one folder at a time. Profile first, then record findings here.
2. Patch Blender to batch updates across operator calls; build it and measure.
3. Check whether Rattle code can be called from Blender's C++ before planning rewrites.
4. More shapes, materials, separate objects, shortcuts.
5. Test multi-core scaling.

## Rattle compiler (unofficial)
Upstream: https://github.com/anthropics/rattle (research preview, not security audited). We use a third-party prebuilt binary: https://github.com/irhamuba/rattle-prebuilt, release `v0.0.0-3237c1496`. Its match to upstream source is unverified. `build.sh` checks its hash and builds with `--unproved`, so no proofs are checked. It builds and runs our program; don't spend time re-testing the compiler.

## Rules for the next session
Commit small working steps to `main`, update this file, keep it under 500 words, and report only measured numbers.

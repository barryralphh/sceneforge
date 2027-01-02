# sceneforge

## What we are doing
Making Blender faster and easier for AI to use, without losing any feature or picture quality. The goal: read the whole Blender source code, find where it is slow, and make it fast (scripts, editing, loading, rendering). We change real Blender instead of writing a cheap copy. New speed tricks are welcome if measured.

## Where we are
**First real engine speedup is measured.** Only a few parts of Blender's code have been read.

Patched Blender built from source on GitHub (run "blender-bench"), 2,000 `bpy.ops` cubes:

| | normal | patched |
|---|---|---|
| create | 65.5 s | 0.21 s |
| render | 1.66 s | 1.67 s |

Object positions matched and max pixel difference was 0. This speeds up script creation only, not rendering. The fix is C++, not Rattle.

Use it: `with fast():` from `blender/sceneforge_fast.py`. `bench/safety.py` checks which operators behave differently inside it (result: see the latest run).

## Profile (official Blender 5.3.1, "blender-swarm")
| Area, size 0.5 / 1 / 2 | seconds |
|---|---|
| operators | 12 / 102 / 317 |
| render | 8.4 / 7.6 / 13.9 |
| files | 1.7 / 3.6 / 7.3 |
| modifiers | 2.7 / 2.9 / 6.0 |
| animation | 0.4 / 0.9 / 2.2 |
| geometry | 0.2 / 0.3 / 1.0 |

Modifiers spend about 30-38% in OpenSubdiv `EvalPatches`.

## What is in here
- `.github/workflows/blender.yml`: builds normal Blender, times it, patches it, times it again, compares pictures.
- `patches/lazy_update.py`: experiment. Stops Blender refreshing the scene after every script command. Off unless `SCENEFORGE_LAZY_UPDATE=1`. A script must refresh once before reading results, and some commands may misbehave.
- `bench/`: the timing and picture checks.
- Older tool: `sh build.sh` makes simple cube scenes from a text file, written in Rattle (unofficial prebuilt compiler, unverified, no proofs checked). It makes one joined object.

## What YOU do
Nothing to code. Start a new chat and say: "check the blender-bench run in barryralphh/sceneforge and continue."

## The engine redo
New target: redo the whole engine. A one-shot rewrite is not realistic for a codebase this big, so we replace one part at a time inside real Blender. Each new part must give the same results or pictures as the old one, pass a speed test, and have an off switch.

Order: script operators and scene update (running now), rendering, modifiers and geometry, viewport drawing, loading.

## Next
1. Read the safety result; fix or document differing operators.
2. OpenSubdiv `EvalPatches`: check whether it runs on one thread.
3. Profile rendering with symbols.

## Rules for the next session
Small commits, keep this file under 500 words, report only measured numbers.

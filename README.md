# sceneforge

## What we are doing
Making Blender faster and easier for AI to use, without losing any feature or picture quality. The goal: read the whole Blender source code, find where it is slow, and make it fast (scripts, editing, loading, rendering). We change real Blender instead of writing a cheap copy. 

## Where we are
**First real engine speedup is measured.** Only a few parts of Blender's code have been read.

Patched Blender built from source on GitHub (run "blender-bench"), 2,000 `bpy.ops` cubes:

| | normal | patched |
|---|---|---|
| create | 65.5 s | 0.21 s |
| render | 1.66 s | 1.67 s |

Object positions matched and max pixel difference was 0. This speeds up script creation only, not rendering. The fix is C++, not Rattle.

Use it: `with fast():` from `blender/sceneforge_fast.py`. `bench/safety.py` checked 8 operators inside it: 8/8 gave the same result (later run: create 47.2 s to 0.28 s, pixel diff 0).

## Profile (Blender 5.3.1, GitHub runners)
Script operators are the big cost (1000 cubes: 15-20 s, barely helped by more threads). Modifiers spend 30-38% in OpenSubdiv `EvalPatches`.

## Lab: 20 parallel jobs (`results/lab.txt`)
Machines have different CPUs, so compare across jobs roughly.
- Render, 1 vs 4 threads, same CPU model: 29.6 s vs 14.0 s.
- Subdivision already uses threads (3.0 s on 1, 1.1 s on 4, different CPUs). `use_limit_surface` off was not faster.

Same-machine render test (`pair.yml`), base 7.2-7.6 s:
- denoise off 6.5 s (changes the picture)
- persistent data 6.8 s
- adaptive threshold 0.05 6.6 s (changes the picture)

So render settings give only about 10%.

Web: an unmerged Blender PR (projects.blender.org/blender/blender/pulls/113382) threads more of subdivision; its author says the evaluator swap alone had little effect.

## What is in here
- `blender.yml`: builds Blender, patches it, compares times and pictures.
- `patches/lazy_update.py`: the speedup, off unless `SCENEFORGE_LAZY_UPDATE=1`.
- `bench/`, `lab/`: timing and checks.
- `sh build.sh`: older Rattle cube-scene tool (unofficial compiler, unverified, no proofs checked).

## The engine redo
New target: redo the whole engine. A one-shot rewrite is not realistic for a codebase this big, so we replace one part at a time inside real Blender. Each new part must give the same results or pictures as the old one, pass a speed test, and have an off switch.

Order: script operators and scene update (running now), rendering, modifiers and geometry, viewport drawing, loading.

## Next
1. Dead end, do not retry: threaded subdivision. The TBB build failed (no `tbbEvaluator.h` in Blender's OpenSubdiv), and `subdiv_mesh.cc` already evaluates faces in `threading::parallel_for`, so splitting `EvalPatches` again is unlikely to help.
2. Heavy scenes done (`results/heavy.txt`): loads under 0.6 s; many lights is the top render hotspot (unnamed); subdivision spends time building OpenSubdiv tables. Next: profile with symbols.
3. Do not copy PR 113382's loop threading without checking for race conditions.

## Rules for the next session
Small commits, keep this file under 500 words, report only measured numbers.

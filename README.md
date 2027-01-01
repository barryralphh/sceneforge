# sceneforge

## What we are doing
Making Blender faster and easier for AI to use, without losing any feature or picture quality. The goal: read the whole Blender source code, find where it is slow, and make it fast (scripts, editing, loading, rendering). We change real Blender instead of writing a cheap copy. New speed tricks are welcome if measured.

## Where we are
**Blender itself is not proven faster yet.** Only a few parts of its code have been read. The first real engine test is on GitHub Actions (Actions tab, "blender-bench").

## What we learned
- Making shapes the slow way (`bpy.ops`) vs the fast way (`bpy.data`), 2,000 cubes: 124 s vs 0.13 s. This speeds up scripts, not rendering.
- 5,000 cubes on a 1-core machine: placing 0.35 s, opening 0.28 s, rendering 5.1 s. Keeping render data in memory: 4.4-4.7 s.

## Hurdles
- The chat sandbox (1 core, 3 GB) is too small to build Blender, so GitHub builds it.
- This repo is private, so builds use your free monthly Actions minutes and a smaller machine.
- The first build may fail (disk space, downloads, time limit).

## What is in here
- `.github/workflows/blender.yml`: builds normal Blender, times it, patches it, times it again, compares pictures.
- `patches/lazy_update.py`: experiment. Stops Blender refreshing the scene after every script command. Off unless `SCENEFORGE_LAZY_UPDATE=1`. A script must refresh once before reading results, and some commands may misbehave.
- `bench/`: the timing and picture checks.
- Older tool: `sh build.sh` makes simple cube scenes from a text file, written in Rattle (unofficial prebuilt compiler, unverified, no proofs checked). It makes one joined object.

## What YOU do
Nothing to code. Start a new chat and say: "check the blender-bench run in barryralphh/sceneforge and continue." If GitHub says you are out of Actions minutes, tell the chat.

## The engine redo
New target: redo the whole engine. A one-shot rewrite is not realistic for a codebase this big, so we replace one part at a time inside real Blender. Each new part must give the same results or pictures as the old one, pass a speed test, and have an off switch.

Order: script operators and scene update (running now), rendering, modifiers and geometry, viewport drawing, loading.

## Next
1. Check the run; fix build errors.
2. Keep the patch only if it is faster and pictures match.
3. Profile rendering (the slow part in our 5,000-cube test), then redo its slowest piece. Record results here.

## Rules for the next session
Small commits, keep this file under 500 words, report only measured numbers.

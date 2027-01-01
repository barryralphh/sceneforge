# Handoff (read this first)

## Goal (from the owner)
Take open-source Blender, read its code, find where time goes, make it CPU-oriented and easy for AI to create with, add shortcuts and faster processing, using Rattle. Write code directly in this repo so another session can resume.

Owner's note: the prebuilt compiler works; don't spend usage re-testing the compiler itself.

## Done
- Rattle generator (`src/main.rt`), `build.sh`, Blender loader, benchmark, README.
- Built and run: 10,000 cubes generated, OBJ imported with the bpy 4.5 module.
- Found the bpy.ops depsgraph cost (see README).

## Not done / next
1. More primitives: sphere, cylinder, plane, translate/repeat blocks.
2. Materials (MTL) and named objects (`o` lines) so objects stay separate.
3. Python helper with short commands over bpy.data, plus keymap shortcuts.
4. Patch Blender itself: an option to defer view layer updates across a batch of operator calls. Needs a Blender build to measure.
5. Profile other paths (modifiers, Cycles CPU render). Not looked at yet.
6. Measure thread scaling on a multi-core machine.

## Rules
- Commit small, working steps straight to `main`, and update this file in the same commit.
- Report only numbers that were measured.

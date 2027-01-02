"""Which operators give different results inside fast()? Compares with normal mode."""
import contextlib
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "blender"))
from sceneforge_fast import fast

def cube(x=0, **kw):
    bpy.ops.mesh.primitive_cube_add(location=(x, 0, 0), **kw)
    return bpy.context.object

def translate():
    cube(); bpy.ops.transform.translate(value=(1, 2, 3))

def duplicate():
    cube(); bpy.ops.object.duplicate(); bpy.ops.transform.translate(value=(3, 0, 0))

def join():
    cube(0); cube(3); bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.join()

def apply_transform():
    cube(2, rotation=(0, 0, 1), scale=(2, 1, 1))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def origin():
    cube(2); bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

def parent():
    a = cube(0, rotation=(0, 0, 1)); cube(3); a.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.parent_set(type="OBJECT", keep_transform=True)

def modifier():
    cube(); bpy.ops.object.modifier_add(type="SUBSURF")
    bpy.ops.object.modifier_apply(modifier="Subdivision")

def delete():
    cube(0); cube(3); bpy.ops.object.delete()

def snapshot():
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        verts = []
        if o.type == "MESH":
            verts = sorted(tuple(round(c, 3) for c in o.matrix_world @ v.co)
                           for v in o.evaluated_get(deps).data.vertices)
        out.append((o.name, verts))
    return out

def run(case, mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        with mode():
            case()
        return snapshot()
    except Exception as e:
        return "error: " + str(e).strip()

cases = [translate, duplicate, join, apply_transform, origin, parent, modifier, delete]
bad = []
for case in cases:
    normal, quick = run(case, contextlib.nullcontext), run(case, fast)
    ok = normal == quick and not isinstance(normal, str)
    print("SAFETY", case.__name__, "same" if ok else "DIFFERENT", flush=True)
    if not ok:
        bad.append(case.__name__)
print(f"SAFETY total {len(cases) - len(bad)}/{len(cases)} same; check: {bad}")

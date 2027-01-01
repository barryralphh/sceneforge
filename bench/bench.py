"""bpy.ops loop vs data API vs OBJ import. Usage: python bench.py [OBJ_FOR_10K]"""
import sys, time
import bpy

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def ops(n):
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 2, 0, 0))

def data(n):
    bpy.ops.mesh.primitive_cube_add(size=1)
    mesh = bpy.context.object.data
    link = bpy.context.collection.objects.link
    for i in range(n - 1):
        o = bpy.data.objects.new("c", mesh)
        o.location = (i * 2 + 2, 0, 0)
        link(o)
    bpy.context.view_layer.update()

def timed(name, f):
    reset()
    t = time.perf_counter()
    f()
    print(f"RESULT {name}: {time.perf_counter() - t:.3f}s", flush=True)

for n in (500, 1000, 2000):
    timed(f"ops loop {n}", lambda: ops(n))
    timed(f"data API {n}", lambda: data(n))
timed("data API 10000", lambda: data(10000))
if len(sys.argv) > 1:
    timed("OBJ import 10000 cubes (one mesh object)", lambda: bpy.ops.wm.obj_import(filepath=sys.argv[-1]))

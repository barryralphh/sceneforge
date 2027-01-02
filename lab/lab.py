"""One experiment per job: python lab.py AREA-MODE. Prints best of 2 runs."""
import os
import sys
import time

import bpy

NAME = sys.argv[-1]
K = float(os.environ.get("K", "1"))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def grid(n, shared=True):
    bpy.ops.mesh.primitive_cube_add(size=1)
    first = bpy.context.object
    for i in range(1, n):
        mesh = first.data if shared else first.data.copy()
        o = bpy.data.objects.new("c", mesh)
        o.location = (i % 50 * 2, i // 50 * 2, 0)
        bpy.context.collection.objects.link(o)

def camera(sc, samples):
    for name, data, loc in (("cam", bpy.data.cameras.new("cam"), (49, 39, 200)),
                            ("sun", bpy.data.lights.new("sun", "SUN"), (0, 0, 10))):
        o = bpy.data.objects.new(name, data)
        o.location = loc
        sc.collection.objects.link(o)
        if name == "cam":
            sc.camera = o
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.render.resolution_x, sc.render.resolution_y = 640, 360

def operators(mode):
    reset()
    def run():
        for i in range(max(2, int(1000 * K))):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 2, 0, 0))
    return run

def subdiv(mode):
    reset()
    bpy.ops.mesh.primitive_monkey_add()
    o = bpy.context.object
    m = o.modifiers.new("s", "SUBSURF")
    m.levels = m.render_levels = 5 if K >= 1 else 2
    m.use_limit_surface = mode == "limit"
    def run():
        for i in range(10):
            o.data.vertices[0].co.x += 0.001
            o.data.update()
            dg = bpy.context.evaluated_depsgraph_get()
            count = len(o.evaluated_get(dg).to_mesh().vertices)
            o.evaluated_get(dg).to_mesh_clear()
        print("VERTS", count)
    return run

def render(mode):
    sc = reset()
    grid(max(2, int(5000 * K)), shared=mode != "unique")
    camera(sc, 64 if K >= 1 else 1)
    sc.cycles.use_denoising = mode != "nodenoise"
    sc.render.use_persistent_data = mode == "persist"
    if mode == "adaptive":
        sc.cycles.adaptive_threshold = 0.05
    def run():
        for i in range(3):
            bpy.ops.render.render()
    return run

def files(mode):
    reset()
    grid(max(2, int(20000 * K)), shared=False)
    path = os.path.abspath("lab.blend")
    def run():
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=mode == "compress")
        print("SIZE_MB", round(os.path.getsize(path) / 1e6, 1))
        bpy.ops.wm.open_mainfile(filepath=path)
    return run

def geometry(mode):
    reset()
    def run():
        n = int(1000 * K) + 2
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.subdivide()
        bpy.ops.object.mode_set(mode="OBJECT")
    return run

def animation(mode):
    sc = reset()
    grid(max(2, int(3000 * K)))
    for i, o in enumerate(sc.collection.all_objects):
        for f in (1, 20):
            o.location.z = (f + i) % 7
            o.keyframe_insert("location", frame=f)
    def run():
        for f in range(1, 21):
            sc.frame_set(f)
    return run

area, mode = NAME.split("-")[:2]
setup = {f.__name__: f for f in (operators, subdiv, render, files, geometry, animation)}[area]
times = []
for _ in range(1 if area == "operators" else 2):
    run = setup(mode)
    t = time.perf_counter()
    run()
    times.append(time.perf_counter() - t)
print(f"LAB {NAME} {min(times):.3f}", flush=True)

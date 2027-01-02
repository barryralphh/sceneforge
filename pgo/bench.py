"""python bench.py train|test TAG : render scenes. test also times them and saves pictures."""
import sys, time
import bpy
import numpy as np

mode, tag = sys.argv[-2:]

def build(kind):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    def add(data, loc):
        o = bpy.data.objects.new("o", data)
        o.location = loc
        sc.collection.objects.link(o)
        return o
    op = bpy.ops.mesh.primitive_monkey_add if kind in ("subsurf", "glass") else bpy.ops.mesh.primitive_cube_add
    op()
    me = bpy.context.object.data
    bpy.data.objects.remove(bpy.context.object)
    mats = []
    for i in range(16):
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (i % 5 / 5, i % 3 / 3, i % 7 / 7, 1)
        b.inputs["Roughness"].default_value = i / 16
        if kind == "glass":
            b.inputs["Transmission Weight"].default_value = 1.0
        if kind == "transparent":
            b.inputs["Alpha"].default_value = 0.3
        mats.append(m)
    n = 60 if kind in ("subsurf", "glass") else 1500
    side = int(n ** 0.5)
    for i in range(n):
        d = me.copy()
        d.materials.clear()
        d.materials.append(mats[i % 16])
        o = add(d, (i % side * 2.5, i // side * 2.5, 0))
        if kind == "subsurf":
            mod = o.modifiers.new("s", "SUBSURF")
            mod.levels = mod.render_levels = 2
    if kind == "lights":
        for i in range(400):
            add(bpy.data.lights.new("l", "POINT"), (i % 20 * 5, i // 20 * 5, 4)).data.energy = 40
    mid = side * 1.25
    sc.camera = add(bpy.data.cameras.new("c"), (mid, mid, side * 4.5))
    add(bpy.data.lights.new("s", "SUN"), (0, 0, 10))
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.seed = 1
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    sc.render.image_settings.file_format = "PNG"
    return sc

kinds = ["cubes", "lights", "glass"] if mode == "train" else ["cubes", "lights", "glass", "subsurf", "transparent"]
for kind in kinds:
    sc = build(kind)
    times = []
    for _ in range(1 if mode == "train" else 3):
        t = time.perf_counter()
        bpy.ops.render.render()
        times.append(time.perf_counter() - t)
    if mode == "test":
        path = "/tmp/%s_%s.png" % (tag, kind)
        bpy.data.images["Render Result"].save_render(path)
        img = bpy.data.images.load(path)
        px = np.empty(len(img.pixels), dtype=np.float32)
        img.pixels.foreach_get(px)
        np.save("/tmp/%s_%s.npy" % (tag, kind), px)
        print("PGO %s %s best_s %.3f" % (tag, kind, min(times)), flush=True)
        if tag == "pgo":
            diff = np.abs(px - np.load("/tmp/normal_%s.npy" % kind))
            print("PGO diff %s max %.5f mean %.7f" % (kind, diff.max(), diff.mean()), flush=True)

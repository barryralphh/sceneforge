"""python run.py load|render KIND : build a heavy test scene, then time and profile one stage."""
import os, signal, subprocess, sys, time
import bpy
import numpy as np

stage, kind = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def add(name, data, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    o.location = loc
    sc.collection.objects.link(o)
    return o

def template(op, **kw):
    op(**kw)
    o = bpy.context.object
    m = o.data
    bpy.data.objects.remove(o)
    return m

def spot(i, z=0):
    return (i % 70 * 1.4, i // 70 * 1.4, z)

def material(i, alpha=1.0, image=None):
    m = bpy.data.materials.new("m%d" % i)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (i % 7 / 7, i % 11 / 11, i % 13 / 13, 1)
    b.inputs["Alpha"].default_value = alpha
    if image:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m

def cubes(n, unique=False, mats=(), z=0):
    base = template(bpy.ops.mesh.primitive_cube_add, size=1)
    for i in range(n):
        me = base.copy() if unique or mats else base
        if mats:
            me.materials.append(mats[i % len(mats)])
        add("c", me, spot(i, z))

def instances(k): cubes(int(5000 * k))
def unique(k): cubes(int(5000 * k), unique=True)
def dense(k):
    n = int(1000 * k ** 0.5)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=90, location=(49, 49, -2))
def subsurf(k):
    me = template(bpy.ops.mesh.primitive_monkey_add)
    for i in range(int(150 * k)):
        o = add("m", me, (i % 15 * 6, i // 15 * 6, 0))
        mod = o.modifiers.new("s", "SUBSURF")
        mod.levels = mod.render_levels = 2
def materials(k): cubes(int(2000 * k), mats=[material(i) for i in range(int(1000 * k))])
def textures(k):
    mats = []
    for i in range(int(12 * k)):
        img = bpy.data.images.new("t%d" % i, 2048, 2048)
        img.pixels.foreach_set(np.random.default_rng(i).random(2048 * 2048 * 4, dtype=np.float32))
        img.pack()
        mats.append(material(i, image=img))
    cubes(500, mats=mats)
def lights(k):
    cubes(1000)
    for i in range(int(500 * k)):
        add("l", bpy.data.lights.new("l", "POINT"), (i % 25 * 4, i // 25 * 4, 3)).data.energy = 20
def transparent(k):
    mats = [material(i, alpha=0.3) for i in range(8)]
    for z in range(6):
        cubes(int(800 * k), mats=mats, z=z * 1.2)
def mixed(k):
    for f in (unique, subsurf, textures, lights):
        f(k * 0.3)
    dense(k * 0.25)

K = 2 if kind == "mixedbig" else 1
{"mixedbig": mixed, **{f.__name__: f for f in (instances, unique, dense, subsurf, materials, textures, lights, transparent, mixed)}}[kind](K)
cam = add("cam", bpy.data.cameras.new("cam"), (49, 49, 220))
sc.camera = cam
add("sun", bpy.data.lights.new("sun", "SUN"), (0, 0, 10))
sc.render.engine = "CYCLES"
sc.cycles.samples = 32
sc.render.resolution_x, sc.render.resolution_y = 640, 360
path = os.path.abspath("heavy.blend")
bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
size = os.path.getsize(path) / 1e6

p = subprocess.Popen(["perf", "record", "-e", "cpu-clock", "-F", "499", "-g", "-o", "perf.data", "-p", str(os.getpid())])
time.sleep(2)
assert p.poll() is None, "perf did not start"
times = []
for _ in range(5 if stage == "load" else 2):
    t = time.perf_counter()
    if stage == "load":
        bpy.ops.wm.open_mainfile(filepath=path)
        bpy.context.evaluated_depsgraph_get()
    else:
        bpy.ops.render.render()
    times.append(time.perf_counter() - t)
print("RESULT %s %s best_s %.3f file_MB %.1f" % (stage, kind, min(times), size), flush=True)
p.send_signal(signal.SIGINT)
p.wait()

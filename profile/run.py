import bpy, sys, os, time, signal, subprocess

area = sys.argv[-1]
S = float(os.environ.get("SCALE", "1"))
sc = bpy.context.scene

def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)

def cube_mesh():
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    m = o.data
    bpy.data.objects.remove(o)
    return m

def many(n, unique=False):
    m = cube_mesh()
    out = []
    for i in range(n):
        o = bpy.data.objects.new("c", m.copy() if unique else m)
        o.location = (i % 100 * 2, i // 100 * 2, 0)
        sc.collection.objects.link(o)
        out.append(o)
    bpy.context.view_layer.update()
    return out

def grid(n):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=10)
    return bpy.context.object

clear()
if area == "operators":
    def work():
        for i in range(int(2000 * S)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 2, 0, 0))
elif area == "render":
    many(int(5000 * S))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.location = (99, 49, 300)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    def work():
        for _ in range(3):
            bpy.ops.render.render()
elif area == "modifiers":
    o = grid(int(200 * S ** 0.5))
    o.modifiers.new("s", "SUBSURF").levels = 2
    d = o.modifiers.new("d", "DISPLACE")
    def work():
        for i in range(20):
            d.strength = i * 0.05
            bpy.context.view_layer.update()
elif area == "geometry":
    o = grid(10)
    g = bpy.data.node_groups.new("g", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    src = N("GeometryNodeMeshGrid")
    dist = N("GeometryNodeDistributePointsOnFaces")
    cube = N("GeometryNodeMeshCube")
    inst = N("GeometryNodeInstanceOnPoints")
    real = N("GeometryNodeRealizeInstances")
    end = N("NodeGroupOutput")
    src.inputs["Size X"].default_value = 10
    src.inputs["Size Y"].default_value = 10
    cube.inputs["Size"].default_value = (0.05, 0.05, 0.05)
    L = g.links.new
    L(src.outputs["Mesh"], dist.inputs["Mesh"])
    L(dist.outputs["Points"], inst.inputs["Points"])
    L(cube.outputs["Mesh"], inst.inputs["Instance"])
    L(inst.outputs["Instances"], real.inputs["Geometry"])
    L(real.outputs["Geometry"], end.inputs[0])
    o.modifiers.new("g", "NODES").node_group = g
    def work():
        for i in range(20):
            dist.inputs["Density"].default_value = (500 + i) * S
            bpy.context.view_layer.update()
elif area == "files":
    many(int(5000 * S), unique=True)
    path = os.path.abspath("scene.blend")
    def work():
        for _ in range(5):
            bpy.ops.wm.save_as_mainfile(filepath=path)
            bpy.ops.wm.open_mainfile(filepath=path)
elif area == "animation":
    for i, o in enumerate(many(int(2000 * S))):
        o.keyframe_insert("location", frame=1)
        o.location.z = i % 7
        o.keyframe_insert("location", frame=100)
    def work():
        for f in range(1, 101):
            bpy.context.scene.frame_set(f)
else:
    raise SystemExit("unknown area")

p = subprocess.Popen(["perf", "record", "-e", "cpu-clock", "-F", "499", "-g", "-o", "perf.data", "-p", str(os.getpid())])
time.sleep(2)
assert p.poll() is None, "perf did not start"
t = time.perf_counter()
work()
print("RESULT", area, "scale", S, round(time.perf_counter() - t, 3), "s", flush=True)
p.send_signal(signal.SIGINT)
p.wait()

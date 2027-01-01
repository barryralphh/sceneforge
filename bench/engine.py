import bpy, sys, time, json
name = sys.argv[-1]
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
t = time.perf_counter()
for i in range(2000):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i % 50 * 2, i // 50 * 2, 0))
bpy.context.view_layer.update()
create = time.perf_counter() - t
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.location = (49, 39, 200)
sc.collection.objects.link(cam)
sc.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.rotation_euler = (0.6, 0.3, 0)
sc.collection.objects.link(sun)
sc.render.engine = "CYCLES"
sc.cycles.samples = 16
sc.cycles.seed = 0
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.filepath = "//result_%s.png" % name
sc.render.filepath = __import__("os").path.abspath("result_%s.png" % name)
t = time.perf_counter()
bpy.ops.render.render(write_still=True)
render = time.perf_counter() - t
meshes = sorted(tuple(round(v, 4) for v in o.location) for o in sc.objects if o.type == "MESH")
out = {"create_s": round(create, 3), "render_s": round(render, 3), "objects": len(meshes), "places": hash(tuple(meshes))}
json.dump(out, open("result_%s.json" % name, "w"))
print("RESULT", name, out, flush=True)

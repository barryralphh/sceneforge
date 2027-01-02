"""python check.py normal|patched : time subdivision; patched also compares vertex positions."""
import sys
import time

import bpy
import numpy as np

mode = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
o = bpy.context.object
m = o.modifiers.new("s", "SUBSURF")
m.levels = m.render_levels = 5
times = []
for i in range(15):
    o.data.vertices[0].co.x += 0.001
    o.data.update()
    t = time.perf_counter()
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    times.append(time.perf_counter() - t)
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    e.to_mesh_clear()
print(f"SUBDIV {mode} median_s {sorted(times)[7]:.4f} verts {len(co) // 3}", flush=True)
if mode == "normal":
    np.save("normal.npy", co)
else:
    ref = np.load("normal.npy")
    assert ref.shape == co.shape
    print(f"SUBDIV max_position_diff {float(np.abs(ref - co).max()):.9f}")

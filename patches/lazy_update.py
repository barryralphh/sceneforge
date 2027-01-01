import sys, pathlib
p = pathlib.Path(sys.argv[1]) / "source/blender/python/intern/bpy_operator_function.cc"
s = p.read_text()
old = "  BKE_main_view_layers_synced_ensure(bmain);\n"
new = old + """
  /* sceneforge experiment: skip the per-operator depsgraph update when asked.
   * The script must call view_layer.update() itself before reading results. */
  if (getenv("SCENEFORGE_LAZY_UPDATE")) {
    return;
  }
"""
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text("#include <cstdlib>\n" + s)

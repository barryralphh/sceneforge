"""Run in Blender: load a sceneforge OBJ in one native import.
blender -b -P blender/sceneforge_load.py -- out.obj"""
import sys
import bpy

def load(path):
    bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")

if __name__ == "__main__" and "--" in sys.argv:
    load(sys.argv[sys.argv.index("--") + 1])

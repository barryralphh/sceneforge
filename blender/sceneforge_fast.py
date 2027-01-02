"""with fast(): many bpy.ops calls. Needs Blender built with patches/lazy_update.py."""
import contextlib
import os

import bpy

FLAG = "SCENEFORGE_LAZY_UPDATE"

@contextlib.contextmanager
def fast():
    old = os.environ.get(FLAG)
    os.environ[FLAG] = "1"
    try:
        yield
    finally:
        if old is None:
            del os.environ[FLAG]
        else:
            os.environ[FLAG] = old
        bpy.context.view_layer.update()

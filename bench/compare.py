import bpy, json, os
def px(n):
    return list(bpy.data.images.load(os.path.abspath("result_%s.png" % n)).pixels)
a, b = px("normal"), px("patched")
x, y = (json.load(open("result_%s.json" % n)) for n in ("normal", "patched"))
diff = max(abs(i - j) for i, j in zip(a, b))
print("COMPARE normal", x, "patched", y, "max_pixel_diff", diff)
assert len(a) == len(b) and x["objects"] == y["objects"] == 2000 and x["places"] == y["places"]
assert diff <= 2 / 255, "pictures differ"

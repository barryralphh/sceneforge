"""Best of 10 per program, random order each round."""
import random, subprocess, time
names = ["c_gcc", "c_clang", "cpp_gcc", "rattle", "blood", "zig", "cpp_simd", "ispc"]
best, out = {}, {}
for r in range(10):
    for n in random.sample(names, len(names)):
        t = time.perf_counter()
        o = subprocess.check_output(["./bin/" + n]).decode().strip()
        d = time.perf_counter() - t
        best[n] = min(best.get(n, 9e9), d)
        out[n] = o
cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0]
for n in names:
    print("BENCH %s %.4f %s %s | %s" % (n, best[n], best[n] / best["c_gcc"], out[n].replace(" ", ","), cpu))

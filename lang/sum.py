"""Median over all machines."""
import glob, statistics as S
rows = [l.split() for f in glob.glob("parts/*.txt") for l in open(f) if l.startswith("BENCH")]
names = sorted({r[1] for r in rows}, key=lambda n: S.median(float(r[3]) for r in rows if r[1] == n))
print("name median_seconds median_vs_c_gcc min_vs max_vs machines")
for n in names:
    t = [float(r[2]) for r in rows if r[1] == n]
    v = [float(r[3]) for r in rows if r[1] == n]
    print("%s %.4f %.3f %.3f %.3f %d" % (n, S.median(t), S.median(v), min(v), max(v), len(v)))
print("distinct answers:", sorted({r[4] for r in rows}))

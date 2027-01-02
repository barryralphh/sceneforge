const std = @import("std");
const Tri = struct { ax: f32, ay: f32, az: f32, bx: f32, by: f32, bz: f32, cx: f32, cy: f32, cz: f32 };
var tris: [1024]Tri = undefined;
var seed: u64 = 12345;
fn rnd() f32 {
    seed = (seed * 1664525 + 1013904223) % 4294967296;
    return @as(f32, @floatFromInt(seed >> 8)) / 16777216.0;
}
pub fn main() void {
    for (&tris) |*t| {
        t.ax = rnd() * 10.0; t.ay = rnd() * 10.0; t.az = rnd() * 10.0;
        t.bx = rnd() * 2.0 - 1.0; t.by = rnd() * 2.0 - 1.0; t.bz = rnd() * 2.0 - 1.0;
        t.cx = rnd() * 2.0 - 1.0; t.cy = rnd() * 2.0 - 1.0; t.cz = rnd() * 2.0 - 1.0;
    }
    var hits: u64 = 0;
    var sum: u64 = 0;
    var r: usize = 0;
    while (r < 50000) : (r += 1) {
        const ox = rnd() * 10.0; const oy = rnd() * 10.0; const oz: f32 = -5.0;
        const dx = rnd() - 0.5; const dy = rnd() - 0.5; const dz: f32 = 1.0;
        var best: f32 = 1e30;
        for (&tris) |*t| {
            const px = dy * t.cz - dz * t.cy; const py = dz * t.cx - dx * t.cz; const pz = dx * t.cy - dy * t.cx;
            const det = t.bx * px + t.by * py + t.bz * pz;
            if (det < 1e-7 and det > -1e-7) continue;
            const inv = 1.0 / det; const sx = ox - t.ax; const sy = oy - t.ay; const sz = oz - t.az;
            const u = (sx * px + sy * py + sz * pz) * inv;
            if (u < 0.0 or u > 1.0) continue;
            const qx = sy * t.bz - sz * t.by; const qy = sz * t.bx - sx * t.bz; const qz = sx * t.by - sy * t.bx;
            const v = (dx * qx + dy * qy + dz * qz) * inv;
            if (v < 0.0 or u + v > 1.0) continue;
            const d = (t.cx * qx + t.cy * qy + t.cz * qz) * inv;
            if (d > 0.0 and d < best) best = d;
        }
        if (best < 1e30) { hits += 1; sum += @intFromFloat(best * 1000.0); }
    }
    var buf: [64]u8 = undefined;
    const out = std.fmt.bufPrint(&buf, "{d} {d}\n", .{ hits, sum }) catch unreachable;
    _ = std.os.linux.write(1, out.ptr, out.len);
}

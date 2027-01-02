#!/bin/sh
# run inside lang/. needs RATTLE, RLIB (rattle library dir), BLOOD, ISPCBIN
set -e
H=$(pwd); mkdir -p bin; F="-O3 -march=x86-64-v3 -ffp-contract=off"
gcc $F tri.c -o bin/c_gcc
clang $F tri.c -o bin/c_clang
g++ $F -x c++ tri.c -o bin/cpp_gcc
g++ $F host.cpp -o bin/cpp_simd
$ISPCBIN -O3 --target=avx2-i32x8 --opt=disable-fma --pic tri.ispc -o bin/tri_ispc.o -h tri_ispc.h
g++ $F -I. -DISPC host.cpp bin/tri_ispc.o -o bin/ispc
python3 -m ziglang build-exe tri.zig -O ReleaseFast -mcpu=x86_64_v3 -femit-bin=bin/zig
rm -rf blp; $BLOOD new blp >/dev/null; cp tri.blood blp/main.blood; (cd blp && $BLOOD build -o $H/bin/blood)
(cd $RLIB/..; L=library; $RATTLE build -O3 --whole-program --unproved --crate-name tri --output $H/bin/rattle --library-crates core,os,access,heap,global,alloc,std \
 core=$L/core/src/lib.rt os=$L/os/src/lib.rt,core access=$L/access/src/lib.rt,core,os heap=$L/heap/src/lib.rt,core,os,access \
 global=$L/global/src/lib.rt,core,os,access,heap alloc=$L/alloc/src/lib.rt,core,global std=$L/std/src/lib.rt,core,os,access,heap,global,alloc tri=$H/main.rt,core,std)

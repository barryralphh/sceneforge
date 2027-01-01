#!/bin/sh
# usage: sh build.sh   (x86-64 Linux with AVX2). Fetches the unofficial compiler and Rattle's library.
set -e
R=https://github.com/irhamuba/rattle-prebuilt
V=v0.0.0-3237c1496
mkdir -p .tools build
[ -d .tools/repo ] || git clone -q --depth 1 $R .tools/repo
if [ ! -x .tools/rattle ]; then
  curl -sSfL -o .tools/rattle $R/releases/download/$V/rattle
  echo "$(cat rattle.sha256)  .tools/rattle" | sha256sum -c -
  chmod +x .tools/rattle
fi
OUT="$PWD/build/sceneforge"; SRC="$PWD/src/main.rt"; BIN="$PWD/.tools/rattle"
cd .tools/repo/rattle
L=library
"$BIN" build --unproved --crate-name sceneforge --output "$OUT" \
  --library-crates core,os,access,heap,global,alloc,std \
  core=$L/core/src/lib.rt os=$L/os/src/lib.rt,core access=$L/access/src/lib.rt,core,os \
  heap=$L/heap/src/lib.rt,core,os,access global=$L/global/src/lib.rt,core,os,access,heap \
  alloc=$L/alloc/src/lib.rt,core,global std=$L/std/src/lib.rt,core,os,access,heap,global,alloc \
  sceneforge="$SRC",core,std

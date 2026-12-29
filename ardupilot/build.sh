#!/bin/bash
# usage: build.sh OUTDIR   (builds ACROXAR-V6X-FMUM copter from ~/acroxar_src/ACROXAR-V6X-9a0141ae)
set -e
export PATH=$HOME/acroxar_src/fakegit:$HOME/toolchains/gcc-arm-none-eabi-10-2020-q4-major/bin:$PATH
cd $HOME/acroxar_src/ACROXAR-V6X-9a0141ae
rm -rf build
./waf configure --board ACROXAR-V6X-FMUM --no-submodule-update > "$1/configure.log" 2>&1
./waf copter > "$1/build.log" 2>&1
cp build/ACROXAR-V6X-FMUM/bin/arducopter.apj build/ACROXAR-V6X-FMUM/bin/arducopter.bin build/ACROXAR-V6X-FMUM/bin/arducopter "$1/"

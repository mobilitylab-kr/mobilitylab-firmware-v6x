#!/bin/bash
# usage: px4/build.sh WORKDIR   (needs arm-none-eabi-gcc 13.2 on PATH)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
git clone --branch v1.18.0 --recurse-submodules https://github.com/PX4/PX4-Autopilot.git "$1"
cd "$1"
git apply --whitespace=nowarn "$HERE/acroxar-px4-v1.18.0.patch"
make mobilitylab_acroxar-v6x_default

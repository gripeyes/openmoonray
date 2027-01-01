#!/bin/bash
set -euo pipefail
probe=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
root=$(cd "$probe/.." && pwd -P)
obj="$root/obj"
paths=(
    arras/arras4_core/arras4_core_impl/lib/message_impl
    arras/arras4_core/arras4_core_impl/lib/computation_impl
    arras/arras4_core/arras4_client/lib/client/api
    arras/arras4_core/arras4_client/lib/sdk
    arras/arras4_core/arras4_core_impl/cmd/execComp
    arras/arras4_core/arras4_core_impl/cmd/runComp
    moonray/hydra/hdMoonray/plugin/hd_moonray
    moonray/hydra/hdMoonray/plugin/hd_moonray_debug
)
for part in "${paths[@]}"; do
    cmake -DCMAKE_INSTALL_PREFIX="$root/install" -DCMAKE_INSTALL_CONFIG_NAME=Release \
        -P "$obj/$part/cmake_install.cmake"
done

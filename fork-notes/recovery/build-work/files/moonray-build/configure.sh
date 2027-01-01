#!/bin/bash
# Configure the snapshot using the existing third-party dependencies and Houdini SDK.
set -eu

MOONRAY_WORK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
deps=/Applications/MoonRay/installs
houdini_current="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current"
vulkan_include="$houdini_current/Resources/toolkit/include"
vulkan_library="$houdini_current/Libraries/libvulkan.dylib"
ISPC="$deps/bin/ispc"
SDKROOT=$(xcrun --show-sdk-path)
export MOONRAY_WORK_ROOT HOUDINI_INSTALL_DIR ISPC SDKROOT

for required in "$MOONRAY_WORK_ROOT/src/CMakeLists.txt" \
    "$MOONRAY_WORK_ROOT/context-installed.cmake" "$ISPC" \
    "$vulkan_include/vulkan/vulkan.h" "$vulkan_library"; do
    if [[ ! -r "$required" ]]; then
        printf 'Missing configure input: %s\n' "$required" >&2
        exit 1
    fi
done

exec cmake -S "$MOONRAY_WORK_ROOT/src" -B "$MOONRAY_WORK_ROOT/obj" -G "Unix Makefiles" \
    -DCMAKE_BUILD_TYPE=Release \
    -DMOONRAY_DEPENDENCY_CONTEXT="$MOONRAY_WORK_ROOT/context-installed.cmake" \
    -DCMAKE_INSTALL_PREFIX="$MOONRAY_WORK_ROOT/install" \
    -DCMAKE_INSTALL_RPATH="@loader_path;@loader_path/../lib;$deps/lib;$houdini_current/Libraries" \
    -DCMAKE_FIND_NO_INSTALL_PREFIX=ON \
    -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF \
    -DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF \
    -DCMAKE_ISPC_COMPILER="$ISPC" \
    -DCMAKE_CXX_STANDARD=17 \
    -DBUILD_QT_APPS=OFF \
    -DBUILD_MATERIALX_SHADERS=ON \
    -DMOONRAY_USE_METAL=ON \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DVulkan_INCLUDE_DIR="$vulkan_include" \
    -DVulkan_LIBRARY="$vulkan_library"

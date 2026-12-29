#!/bin/bash
# Keep the host's OIDN and TBB search paths intact. Bind only the staged MoonRay denoiser.
set -eo pipefail
source "$(dirname "$0")/env.sh"
sdk=${1:?pass the extracted official oidn-2.5.1.arm64.macos directory}
sdk=$(cd "$sdk" && pwd -P)
[[ $(uname -m) == arm64 && "$INST" == "$MOONRAY_BUILD/install" && -d "$MOONRAY_BUILD/obj" ]]
cd "$INST/lib"
root=oidn-2.5.1
mkdir -p "$root/lib" "$root/doc"
for name in OpenImageDenoise OpenImageDenoise_core OpenImageDenoise_device_cpu OpenImageDenoise_device_metal; do
    file=lib$name.2.5.1.dylib
    lipo "$sdk/lib/$file" -verify_arch arm64
    if [ ! "$sdk" -ef "$root" ]; then cp "$sdk/lib/$file" "$root/lib/$file"; fi
done
if [ ! "$sdk" -ef "$root" ]; then cp "$sdk/doc/"*.txt "$root/doc/"; fi
# The official install name ends in .2, which can resolve to Houdini's 2.3.3.
# Use an exact path and let the SDK's own rpath find its matching core and devices.
file=libOpenImageDenoise.2.5.1.dylib
target="@loader_path/$root/lib/$file"
if [ ! "$sdk" -ef "$root" ]; then
    install_name_tool -id "@rpath/$file" "$root/lib/$file"
    codesign -f -s - "$root/lib/$file"
fi
old=$(otool -L libdenoiser.dylib | awk '/libOpenImageDenoise\./ {print $1}')
case "$old" in
    "$target") exit 0 ;;
    @rpath/libOpenImageDenoise.2.3.3.dylib|@rpath/libOpenImageDenoise.2.dylib) ;;
    *) echo "Unexpected OIDN dependency: $old" >&2; exit 1 ;;
esac
tmp=$(mktemp ./denoiser.XXXXXX)
trap 'rm -f "$tmp"' EXIT
cp -p libdenoiser.dylib "$tmp"
install_name_tool -change "$old" "$target" "$tmp"
codesign -f -s - "$tmp"
otool -L "$tmp" | grep -F "$target"
mv "$tmp" libdenoiser.dylib

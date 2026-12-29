#!/usr/bin/env bash
# Fetch optional ANGLE for the separate voxel mod on an Apple silicon Mac. Live3D uses Metal.
#
#   tools/fetch_angle.sh [DIR]     # default: build/angle
#
# macOS has no EGL, and nobody publishes ANGLE on its own. Every Electron release
# up to 43 carries a standalone build, so take the two libraries from a pinned one. The C
# headers come from Khronos, pinned by commit. Pass DIR to CMake as -DANGLE_DIR.
set -euo pipefail

electron=43.8.13
sha256=82ed76b2e3e1c8c670e135e081aa6e3b72015e72b3829cc88427c272e5489d5e
egl=https://raw.githubusercontent.com/KhronosGroup/EGL-Registry/aa39a34729e6d20b0b982e279c351976a5c91075/api
gles=https://raw.githubusercontent.com/KhronosGroup/OpenGL-Registry/6af574a14089ccfee87efe230ebcdd8742859813/api

if [[ "$(uname -sm)" != "Darwin arm64" ]]; then
	echo "This fetches the macOS arm64 build of ANGLE only." >&2
	exit 1
fi

dir="${1:-$(cd "$(dirname "$0")/.." && pwd)/build/angle}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

curl -fL --retry 3 -o "$work/electron.zip" \
	"https://github.com/electron/electron/releases/download/v$electron/electron-v$electron-darwin-arm64.zip"
echo "$sha256  $work/electron.zip" | shasum -a 256 -c -
unzip -qj "$work/electron.zip" '*/Versions/A/Libraries/libEGL.dylib' \
	'*/Versions/A/Libraries/libGLESv2.dylib' LICENSES.chromium.html -d "$work/lib"

mkdir -p "$dir/lib" "$dir/include/EGL" "$dir/include/GLES3" "$dir/include/KHR"
for name in libEGL libGLESv2; do
	# The published name is relative to the current directory. Changing it breaks the signature.
	install_name_tool -id "@rpath/$name.dylib" "$work/lib/$name.dylib" 2>/dev/null
	codesign --force --sign - "$work/lib/$name.dylib"
	mv -f "$work/lib/$name.dylib" "$dir/lib/"
done
mv -f "$work/lib/LICENSES.chromium.html" "$dir/"
curl -fsS --retry 3 -o "$dir/include/EGL/egl.h" "$egl/EGL/egl.h"
curl -fsS --retry 3 -o "$dir/include/EGL/eglplatform.h" "$egl/EGL/eglplatform.h"
curl -fsS --retry 3 -o "$dir/include/KHR/khrplatform.h" "$egl/KHR/khrplatform.h"
curl -fsS --retry 3 -o "$dir/include/GLES3/gl3.h" "$gles/GLES3/gl3.h"
curl -fsS --retry 3 -o "$dir/include/GLES3/gl3platform.h" "$gles/GLES3/gl3platform.h"
echo "ANGLE from Electron $electron is in $dir"

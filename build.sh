#!/bin/sh
# Builds Marrow. pkg/ui only builds on Linux from inside Blood's own repo,
# so the sources are copied into a checkout of it under ~/.cache.
#   ./build.sh        -> build/marrow
#   ./build.sh test   -> run the tests
set -eu
here=$(cd "$(dirname "$0")" && pwd)
repo="${XDG_CACHE_HOME:-$HOME/.cache}/marrow/blood-v0.0.23"
[ -d "$repo/pkg/ui" ] ||
    git clone -q -c advice.detachedHead=false --depth 1 --branch v0.0.23 https://github.com/anomalyco/blood.git "$repo"
# Our changes to Blood's own C code, applied to a clean checkout every time.
git -C "$repo" checkout -q -- pkg
for patch in "$here"/patches/*.patch; do
    git -C "$repo" apply "$patch"
done
rm -rf "$repo/pkg/marrow"
mkdir -p "$repo/pkg/marrow" "$here/build"
cp "$here"/*.blood "$repo/pkg/marrow/"
cd "$repo"
export BLOOD_CC="$here/wgpu-cc"
case "${1:-build}" in
    test) blood test pkg/marrow/*_tests.blood ;;
    check) blood check pkg/marrow && blood lint pkg/marrow/*.blood ;;
    *) blood build marrow.main -o "$here/build/marrow" --release ;;
esac

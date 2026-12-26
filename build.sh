#!/bin/sh
# Builds Artery. pkg/ui only builds on Linux from inside Blood's own repo,
# so the sources are copied into a checkout of it under ~/.cache.
#   ./build.sh        -> build/artery
#   ./build.sh test   -> run the tests
set -eu
here=$(cd "$(dirname "$0")" && pwd)
repo="${XDG_CACHE_HOME:-$HOME/.cache}/artery/blood-v0.0.23"
[ -d "$repo/pkg/ui" ] ||
    git clone -q -c advice.detachedHead=false --depth 1 --branch v0.0.23 https://github.com/anomalyco/blood.git "$repo"
# Our changes to Blood's own C code, applied to a clean checkout every time.
git -C "$repo" checkout -q -- pkg
for patch in "$here"/patches/*.patch; do
    git -C "$repo" apply "$patch"
done
rm -rf "$repo/pkg/artery"
mkdir -p "$repo/pkg/artery" "$here/build"
cp "$here"/*.blood "$repo/pkg/artery/"
cd "$repo"
export BLOOD_CC="$here/wgpu-cc"
case "${1:-build}" in
    test) blood test pkg/artery/*_tests.blood ;;
    check) blood check pkg/artery && blood lint pkg/artery/*.blood ;;
    *) blood build artery.main -o "$here/build/artery" --release ;;
esac

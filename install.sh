#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
ROOT=$PWD
PREFIX=${TUX_BCI_PREFIX:-$HOME/.local/etracer-0.8.4-bci}
LSL=${TUX_BCI_LSL_PREFIX:-$HOME/.local/liblsl-modern}
JOBS=${JOBS:-4}
source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || { echo 'Supported target: Ubuntu 24.04' >&2; exit 1; }
[[ $PREFIX == /* && $LSL == /* && $PREFIX != *[[:space:]]* && $LSL != *[[:space:]]* ]] || { echo 'Use absolute prefixes without whitespace' >&2; exit 1; }
for f in configure Makefile.in src/Makefile.in data/courses/default/bci_original/Makefile.in data/courses/default/bci_calibration/Makefile.in data/courses/default/bci_short/Makefile.in; do
  test -f "$f" || { echo "Missing $f" >&2; exit 1; }
done
sudo apt-get update
sudo apt-get install -y build-essential cmake git pkg-config libsfml-dev libgl-dev libopengl-dev libglu1-mesa-dev ca-certificates
if [[ ! -f $LSL/lib/liblsl.so.1.17.5 || ! -f $LSL/include/lsl_cpp.h || ! -e $LSL/lib/liblsl.so ]]; then
  WORK=$(mktemp -d)
  trap 'rm -rf -- "$WORK"' EXIT
  git clone --depth 1 --branch v1.17.5 https://github.com/sccn/liblsl.git "$WORK/liblsl"
  cmake -S "$WORK/liblsl" -B "$WORK/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$LSL" -DCMAKE_INSTALL_LIBDIR=lib
  cmake --build "$WORK/build" --parallel "$JOBS"
  cmake --install "$WORK/build"
fi
test -f "$LSL/lib/liblsl.so.1.17.5"
CPPFLAGS="-I$LSL/include" LDFLAGS="-L$LSL/lib -Wl,-rpath,$LSL/lib" LIBS=-llsl \
  bash ./configure --prefix="$PREFIX"
make -j"$JOBS" AUTOMAKE=true ACLOCAL=true AUTOCONF=true AUTOHEADER=true
make install AUTOMAKE=true ACLOCAL=true AUTOCONF=true AUTOHEADER=true
DATA="$PREFIX/share/etr"
for name in fish squid run_start run_stop trial_start trial_stop; do
  cmp "data/objects/bci_$name.png" "$DATA/objects/bci_$name.png"
done
for name in course.dim items.lst elev.png preview.png terrain.png trees.png trial_sequence.json; do
  for course in bci_original bci_calibration bci_short; do
    cmp "data/courses/default/$course/$name" "$DATA/courses/default/$course/$name"
  done
done
cmp data/objects/object_types.lst "$DATA/objects/object_types.lst"
cmp data/courses/default/courses.lst "$DATA/courses/default/courses.lst"
cmp data/char/characters.lst "$DATA/char/characters.lst"
test -x "$PREFIX/bin/etr"
DEPS=$(ldd "$PREFIX/bin/etr")
printf '%s\n' "$DEPS"
if grep -q 'not found' <<< "$DEPS"; then exit 1; fi
echo "Installation verified: $PREFIX/bin/etr"

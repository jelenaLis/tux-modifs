#!/usr/bin/env bash
set -euo pipefail
PREFIX=${TUX_BCI_PREFIX:-$HOME/.local/etracer-0.8.4-bci}
unset TUX_BCI_STREAM
export TUX_BCI_MARKERS=1
exec "$PREFIX/bin/etr" "$@"

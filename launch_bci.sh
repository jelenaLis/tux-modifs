#!/usr/bin/env bash
set -euo pipefail
PREFIX=${TUX_BCI_PREFIX:-$HOME/.local/etracer-0.8.4-bci}
export TUX_BCI_STREAM=${1:-hyperplane}
if (( $# )); then shift; fi
export TUX_BCI_STEERING=${TUX_BCI_STEERING:-historical}
export TUX_BCI_MARKERS=1
exec "$PREFIX/bin/etr" "$@"

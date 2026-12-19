#!/usr/bin/env bash
set -euo pipefail

# Repository directory
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# Game installation
PREFIX="${TUX_BCI_PREFIX:-$HOME/.local/etracer-0.8.4-bci}"

# LSL steering configuration
export TUX_BCI_STREAM="${1:-hyperplane}"

if (( $# )); then
    shift
fi

export TUX_BCI_STEERING="${TUX_BCI_STEERING:-historical}"
export TUX_BCI_MARKERS=1

# Historical BCI physics configuration
export TUX_BCI_FIXED_TERRAIN="${TUX_BCI_FIXED_TERRAIN:-1}"
export TUX_BCI_FAST_CENTER="${TUX_BCI_FAST_CENTER:-1}"

# Automatic course randomization
export TUX_BCI_COURSE_GENERATOR="${TUX_BCI_COURSE_GENERATOR:-$ROOT/tools/course-generator/main.py}"

# Permanent storage of generated trial sequences
export TUX_BCI_RANDOM_RUNS="${TUX_BCI_RANDOM_RUNS:-$HOME/Documents/tux3-runs}"

mkdir -p "$TUX_BCI_RANDOM_RUNS"

# Verify the installation
if [[ ! -x "$PREFIX/bin/etr" ]]; then
    echo "ERROR: Tux Racer executable not found."
    exit 1
fi

if [[ ! -f "$TUX_BCI_COURSE_GENERATOR" ]]; then
    echo "ERROR: BCI course generator not found."
    exit 1
fi

# Verify Python dependencies
if ! (
    cd "$(dirname "$TUX_BCI_COURSE_GENERATOR")"
    python3 -c 'import elev, terrain, trees, course'
); then
    echo "ERROR: Missing course generator dependencies."
    exit 1
fi

echo "=========================================="
echo "TUX3 BCI"
echo "=========================================="
echo "LSL stream: $TUX_BCI_STREAM"
echo "Automatic course randomization: enabled"
echo "Generated courses: $TUX_BCI_RANDOM_RUNS"
echo "=========================================="

exec "$PREFIX/bin/etr" "$@"

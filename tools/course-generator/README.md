# TUX3 — BCI course generator

This directory contains the Python 3 implementation of the historical BCI course generator, adapted to Extreme Tux Racer (ETR) 0.8.4. It produces balanced, randomized motor imagery trial sequences, places trial cues and collectibles along a bobsleigh track, and exports the resulting course to the format used by TUX3.

For game installation, LSL communication and steering, see the [main TUX3 README](../../README.md). The generator does not process EEG, implement feedback bias or communicate with OpenViBE; these responsibilities belong to the game and the external BCI application.

## 1. Installation and usage

The generator requires Python 3, NumPy and Pillow. From the repository root on Ubuntu:

```bash
sudo apt install python3-numpy python3-pil
```

Alternatively, use a Python virtual environment and install the packages listed in [requirements.txt](requirements.txt). For standalone generation, activate that environment before running Python. The game invokes `python3` from its launch environment, so that interpreter must also have the required packages.

### Automatic generation (normal experimental use)

From the repository root:

```bash
./launch_bci.sh
```

Select **Practice**, then the appropriate BCI course. A new balanced sequence is generated when the game loads a BCI race. No manual generation, seed schedule or seed manager is required.

### Standalone generation (development and inspection)

From this directory:

```bash
# 40-trial calibration course
python3 main.py --preset calibration --output /tmp/tux3-calibration

# 20-trial experimental course
python3 main.py --preset short --output /tmp/tux3-short
```

The destination must not already exist. Use a fresh directory name for each invocation. To reproduce a particular generated layout for debugging, the optional `--seed` argument accepts an unsigned 32-bit integer:

```bash
python3 main.py --preset short --seed 42 --output /tmp/tux3-short-42
```

Fixed seeds are **not** part of the current experimental protocol. Normal game launches omit `--seed`.

## 2. Presets

Presets are defined in [config.py](config.py) and selected before the generation modules are imported.

| Preset | Reference course directory | Map length (rows) | Left | Right | Total |
|---|---|---:|---:|---:|---:|
| `original` | `bci_original` | 3600 | 20 | 20 | 40 |
| `calibration` | `bci_calibration` | 3600 | 20 | 20 | 40 |
| `short` | `bci_short` | 1762 | 10 | 10 | 20 |

All three presets use a map width of 81 pixels. The historical `original` and `calibration` presets currently have the same generator parameters. The shorter experimental track reduces the number of trials while retaining approximately the same longitudinal spacing between successive trials.

The generator specifies positions, not a fixed duration in seconds. Actual trial and run durations depend on movement in the game.

## 3. Code architecture

| File | Responsibility |
|---|---|
| [main.py](main.py) | Command-line entry point; select preset, initialize random generators, coordinate generation and export. |
| [config.py](config.py) | Dimensions, presets, trial counts, spacing, colors and historical course parameters. |
| [elev.py](elev.py) | Grayscale height map and bobsleigh cross-section. |
| [terrain.py](terrain.py) | RGB terrain material map. |
| [trees.py](trees.py) | Balanced class sequence, longitudinal trial positions, lateral placement, cue flags and collectibles. |
| [course.py](course.py) | Historical TCL course description. |
| [export_modern.py](export_modern.py) | Translate the historical representation into ETR 0.8.4 assets, validate the layout and write metadata. |
| [requirements.txt](requirements.txt) | Python dependencies. |
| [../../src/course.cpp](../../src/course.cpp) | C++ integration: invoke the generator and load the randomized item list. |

```mermaid
flowchart TD
    A[main.py: preset and random seed] --> B[config.py]
    B --> C[elev.py]
    B --> D[terrain.py]
    B --> E[trees.py]
    B --> F[course.py]
    C --> G[Historical intermediate files]
    D --> G
    E --> G
    F --> G
    G --> H[export_modern.py]
    H --> I[ETR 0.8.4 course assets]
    H --> J[trial_sequence.json]
    I --> K[Game: load generated items.lst]
    L[Installed reference geometry and terrain] --> K
```

`main.py` creates intermediate files in a temporary working directory, invokes the exporter in a separate Python process, copies the reference preview and removes the temporary directory. The output directory is separate from the installed game assets.

## 4. Trial randomization and placement

### 4.1 Balanced class sequence

`get_trials()` constructs a class array with exactly the requested numbers of left and right labels (0 and 1 respectively), then shuffles it with NumPy. This ensures balance within each course, unlike drawing each label independently from a Bernoulli distribution.

When no seed is specified, `main.py` obtains a random 32-bit value and initializes both NumPy's and Python's random generators. A seed records the generation state; it is not a participant identifier. Identical seeds can reproduce a layout with the same code and compatible dependencies. Different races are not guaranteed unique sequences, and there is no constraint on the maximum number of consecutive same-class trials.

`terrain.py` calls `get_trials()` for inter-trial positions before `trees.py` generates the final object layout. Consequently, the random state has already advanced when the final trial sequence is drawn. The terrain computation uses the longitudinal positions, which are independent of class order. The exporter recovers the final class sequence from the actual object map, not from an earlier intermediate shuffle.

### 4.2 Longitudinal coordinates

Let `L` be the map length, `N` the total trial count, `F` the number of collectibles per row in a trial, and `d` their longitudinal spacing. Define `a` and `b` as the run-start and run-stop pixel rows, and `m` as the endpoint margin in pixels.

The current implementation computes:

- `a = floor(L × START_Y_POS / 100)`
- `b = floor(L × STOP_Y_POS / 100)`
- `m = L × DIST_FROM_ENDPOINTS / 100`
- `first = a + m`
- `last = b − m − (F − 1) × d` (for `F > 0`)
- `spacing = (last − first) / (N − 1)`
- `trial_start[i] = first + i × spacing`, for `i = 0, …, N − 1`

Current values: start 1%, stop 99%, margin 4%, `F = 8`, `d = 2` pixels. Positions are converted to integer pixels when drawing the object map.

| Quantity | Calibration | Short |
|---|---:|---:|
| Run-start row | 36 | 17 |
| Run-stop row | 3564 | 1744 |
| First trial start (before integer conversion) | 180.00 | 87.48 |
| Last trial start (before integer conversion) | 3406.00 | 1659.52 |
| Trial-start spacing (pixels) | 82.72 | 82.74 |
| Start-to-stop trial extent (pixels) | 32 | 32 |

These are spatial distances, not time intervals. In particular, the 4% margin is part of the positioning formula, not a guarantee of exactly 4% empty track after the final trial flag.

### 4.3 Layout within a trial

With the current settings, the first collectible is 10 pixels after the start cue. Eight collectibles in each of two parallel rows are placed every 2 pixels; the stop cue is 8 pixels after the last collectible.

```text
Longitudinal direction of travel (increasing image row)

  0   Start cue
      | 10 pixels
 10   squid + fish
 12   squid + fish
 14   squid + fish
 16   squid + fish
 18   squid + fish
 20   squid + fish
 22   squid + fish
 24   squid + fish
      | 8 pixels
 32   Stop cue
      |
      | inter-trial region
      v
      Next trial start (~83 pixels after previous start)
```

The two collectible rows share longitudinal positions but differ laterally. This diagram abstracts away their distinct lateral positions.

### 4.4 Lateral coordinates and cue encoding

The image coordinate `(u, v)` represents the horizontal column and longitudinal row. The configuration names ending in `_Y_POS` below are historical: these particular parameters actually determine the **horizontal** position.

| Parameter | Left trial | Right trial |
|---|---:|---:|
| Squid row percentage (`TRIAL_L_Y_POS`, `TRIAL_R_Y_POS`) | 52 | 47 |
| Fish row percentage (`TRIAL_L2_Y_POS`, `TRIAL_R2_Y_POS`) | 51 | 49 |
| Resulting squid column | 43 | 39 |
| Resulting fish column | 42 | 40 |
| Trial-start cue column | 42 | 40 |

The collectible columns use integer division: `floor(TRACK_WIDTH × percentage / 100) + TREES_SHIFT`, where `TREES_SHIFT = 1`. The start cue sits near the center, displaced according to class; the stop cue uses the squid row's column. In the historical coordinate convention, the left-class start cue lies at a larger image column than the right-class cue. Do not infer the in-game direction from the image alone; the exporter and game loader reverse the lateral coordinate.

### 4.5 Number of objects

For `N` trials and `F = 8` collectibles per row:

| Object | Count formula | Calibration | Short |
|---|---|---:|---:|
| Fish | `N × F` | 320 | 160 |
| Squid | `N × F` | 320 | 160 |
| Trial-start cues | `N` | 40 | 20 |
| Trial-stop cues | `N` | 40 | 20 |
| Run-start and run-stop cues | 2 | 2 | 2 |
| Total | `2NF + 2N + 2` | 722 | 362 |

Balance refers to the intended motor imagery directions, not to the number of objects actually collected by the participant.

## 5. Elevation and terrain generation

### Elevation map (`elev.py`)

The height map combines a longitudinal gradient with a symmetric depression across the track. The longitudinal gradient decreases from top to bottom; the depression is greatest near the center, forming the bobsleigh channel. An exponential easing function shapes the cross-section. The resulting values are rescaled to the grayscale interval 0–255 before writing `elev.png`.

The `BOB_RANGE` parameter controls the depth contribution of the cross-section before normalization; it is not directly a depth in world units. The course angle and elevation scale are passed separately through the course description. ETR applies its own height conversion in `LoadElevMap()`.

### Terrain map (`terrain.py`)

The RGB image assigns materials to the course surface. The current base and inter-trial strip colors are both white, and the optional starting ramp is disabled (`TRACK_SPEED_RAMP = 0`). The historical code retains the ability to define a differently colored ramp and inter-trial strips.

### Object map (`trees.py`)

Despite its historical name, `trees.png` is the BCI object placement map. Black pixels are empty; distinct RGB values identify trial and run boundaries and collectible types.

| Object | RGB |
|---|---|
| Fish | `(28, 185, 204)` |
| Squid | `(188, 79, 105)` |
| Trial start | `(0, 0, 255)` |
| Trial stop | `(194, 40, 40)` |
| Run start | `(128, 128, 0)` |
| Run stop | `(255, 255, 0)` |

These values must remain consistent between the generator and the exporter. The colors encode object types; they are not necessarily the visible colors of the in-game textures.

## 6. Export to Extreme Tux Racer 0.8.4

The exporter reads the historical `course.tcl` description and converts colored pixels into named ETR objects. It checks the requested track length, map dimensions, recognized colors, expected object counts and balance of the recovered trial sequence.

### Coordinate transformation

For an image of width `nx` and height `ny`, the exported item coordinates for a pixel `(u, v)` are:

```text
item_x = u
item_z = ny − 1 − v
```

With course world dimensions `W` and `L`, the ETR item loader calculates:

```text
world_x = (nx − item_x) / (nx − 1) × W
world_z = −(ny − item_z) / (ny − 1) × L
```

These expressions preserve the existing historical convention, including its offsets. They match the formulas in `CCourse::LoadItemList()` in the game. The game determines the vertical world coordinate from the loaded terrain and the object type.

The exporter also records the pixel and world coordinates in JSON. The world values match the loaded positions when the installed geometry matches the generated dimensions, which is why modifying map dimensions requires particular care.

### Generated files

| File | Purpose |
|---|---|
| `elev.png` | Grayscale elevation map. |
| `terrain.png` | RGB terrain map. |
| `trees.png` | RGB object map. |
| `course.dim` | ETR course dimensions and physical parameters. |
| `items.lst` | Named object instances and item coordinates. |
| `preview.png` | Copied reference course preview. |
| `trial_sequence.json` | Random seed, source checksums, object counts, ordered trial boundaries and object metadata. |

The intermediate `course.tcl` is not needed by ETR 0.8.4 and is not included in the final output directory.

## 7. Integration into the game

The repository's [BCI launcher](../../launch_bci.sh) sets `TUX_BCI_COURSE_GENERATOR` to `main.py` and selects a directory for retaining the generated run metadata. In [src/course.cpp](../../src/course.cpp), `GenerateBCIRun()` launches a Python subprocess using the selected course preset and a fresh destination. `CCourse::LoadCourse()` waits for successful generation and loads the new item list.

**Only the item layout is regenerated for use during a normal BCI race.** The game retains the installed course geometry, terrain, elevation and physical configuration. The generated maps and `course.dim` are available for standalone generation and inspection, but they do not replace the installed reference files at runtime. Course mirroring is disabled for randomized BCI races to preserve the intended class labels.

| Environment variable | Purpose |
|---|---|
| `TUX_BCI_COURSE_GENERATOR` | Path to the Python entry point. |
| `TUX_BCI_RANDOM_RUNS` | Root directory for generated courses and metadata; defaults to `~/Documents/tux3-runs` in the launcher. |
| `TUX_BCI_KEEP_COURSE=1` | Retain all generated assets for debugging. |

Example (from repository root):

```bash
TUX_BCI_KEEP_COURSE=1 ./launch_bci.sh
```

A successful load normally leaves `run-XXXXXX/course/trial_sequence.json` in the output root and removes the six other generated files. Standalone generation retains all seven files. These metadata folders are created at course load, not at race completion: their presence alone does not prove that an EEG acquisition or a complete run took place. The generator does not associate them automatically with participant IDs or OpenViBE recordings.

## 8. Modifying the implementation

| Desired change | Relevant code | Additional considerations |
|---|---|---|
| Trial count or balance | `config.py`: `PRESETS` | Update expected trial counts in the BCI application and verify available spacing. |
| Track length or width | `config.py`, `course.py` | Regenerate and install matching reference course assets; keep game dimensions consistent. |
| Trial spacing | `trees.py`: `get_trials()`; endpoint and spacing settings | Ensure no trial overlap and leave enough inter-trial recovery distance. |
| Collectible count and separation | `FISH_PER_TRIAL`, `FISH_INTERSPACE` | Check object counts, reward/score interpretation and classifier evaluation. |
| Cue positions or lateral distance | `trees.py`: `get_fishes()` and lateral parameters | Verify cues, class decoding, steering reachability and actual trial timing. |
| Channel profile and slope | `elev.py`, `BOB_RANGE`, `COURSE_ANGLE`, `COURSE_SCALE` | Rebuild the reference course assets; changing the generator alone does not change the runtime surface. |
| Object types or RGB encoding | `trees.py`, `export_modern.py` | Keep names and object definitions compatible with the game's installed assets. |
| New preset | `config.py`, `src/course.cpp` and course/menu configuration | Register a corresponding reference course and configure the BCI application. |

After altering any experimental geometry or timing, check the actual race and its LSL markers. Equal spatial spacing does not imply equal temporal spacing. For example, shortening a course by reducing its trial count should not inadvertently reduce the inter-trial interval needed for recentering.

## 9. Validation and debugging

Generate a standalone course with a new destination and inspect its metadata:

```bash
OUT=$(mktemp -d)/course
python3 main.py --preset short --output "$OUT"
python3 - "$OUT/trial_sequence.json" <<'PY'
import json
import sys
from collections import Counter

with open(sys.argv[1]) as f:
    data = json.load(f)

trials = data['trials']
print('Seed:', data['random_seed'])
print('Trial count:', len(trials))
print('Classes:', dict(Counter(t['side'] for t in trials)))
print('Sequence:', ' '.join(t['side'][0].upper() for t in trials))
print('Object counts:', data['object_counts'])
assert len(trials) == 20
assert Counter(t['side'] for t in trials) == {'left': 10, 'right': 10}
assert sum(data['object_counts'].values()) == 362
PY
```

For calibration, use the `calibration` preset and expect 40 trials, 20 per class and 722 objects. The exporter already checks its expected counts; this example independently inspects the written JSON.

If the generator fails, inspect the Python traceback or the game terminal log. Typical causes include a pre-existing destination, unavailable Python packages, inconsistent map dimensions, object collisions in the pixel map, or an incompatible reference course. For game-side debugging, retain the assets with `TUX_BCI_KEEP_COURSE=1` and compare generated `items.lst` with the selected reference geometry. Verify the complete race's emitted LSL markers separately using the main repository's marker protocol.

## 10. Provenance

The course-generation logic is derived from the historical BCI track generator by jfrey. The Python 3 adaptation and ETR 0.8.4 exporter preserve the historical experimental object layout while allowing TUX3 to generate new balanced sequences automatically. See the [main README](../../README.md) for project attribution and licensing information.

# Tux BCI Modern

A research-oriented adaptation of Extreme Tux Racer 0.8.4 for motor imagery brain–computer interface (MI-BCI) experiments. This project migrates the historical Tux Racer BCI environment to a modern Linux platform and replaces virtual joystick communication with direct Lab Streaming Layer (LSL) integration.

## Project status

Experimental software under development. The BCI course and texture installation have been tested in the existing Ubuntu development environment. Fresh-clone installation, complete run-level marker validation and end-to-end EEG integration remain to be validated. This software is not a validated clinical device.

## Features

- Direct LSL steering input and experimental marker output.
- Historical-compatible steering mode alongside native steering.
- Restored BCI course geometry and target placement.
- Course-specific mass and longitudinal speed parameters.
- Fish and squid scoring (1 and 5 points respectively).
- Trial-specific steering control and physics debugging.
- Automatic installation of the BCI course and textures through the build system.

## Installation

The initial target platform is Ubuntu 24.04 LTS, with Extreme Tux Racer 0.8.4, SFML 2.x and liblsl 1.17.5. 

```bash
git clone -b tux3-bci-game git@github.com:jelenaLis/tux-modifs.git
cd tux-modifs
```

Run the installer (fresh-clone validation pending):

```bash
chmod +x install.sh launch_bci.sh launch_keyboard.sh
./install.sh
```

The installer uses sudo only for Ubuntu packages, builds liblsl v1.17.5 if absent, and installs the game locally. It checks the executable and compares all BCI assets byte for byte. Internet access and a graphical Linux session for gameplay are required.

Defaults: `TUX_BCI_PREFIX=$HOME/.local/etracer-0.8.4-bci`, `TUX_BCI_LSL_PREFIX=$HOME/.local/liblsl-modern`, `JOBS=4`. Use the same game prefix when launching. To test without overwriting the working installation:

```bash
export TUX_BCI_PREFIX="$HOME/.local/etracer-bci-portable-test"
export TUX_BCI_LSL_PREFIX="$HOME/.local/liblsl-portable-test"
./install.sh
./launch_keyboard.sh
```

The installer uses committed generated build templates and suppresses automatic Autotools regeneration because Automake crashed on the development machine. Maintainers must regenerate these templates when changing build manifests. The dependency list and clean build have not yet been tested on a fresh system.

## Running the game

Use `./launch_keyboard.sh` for manual testing or `./launch_bci.sh hyperplane` for OpenViBE (start the producer first). For synthetic steering use `./launch_bci.sh BCI_Steering_Test`.

### Keyboard testing

```bash
env -u TUX_BCI_STREAM TUX_BCI_MARKERS=1 \
  "$HOME/.local/etracer-0.8.4-bci/bin/etr"
```

Select Original Tux, then **Practice → BCI Short**.
For calibration, select Calibration Tux, then **Practice → BCI Calibration**.
BCI Original remains available as the historical 40-trial course.

### LSL steering

Start the steering stream producer first. For example, for the synthetic test stream:

```bash
TUX_BCI_STREAM=BCI_Steering_Test \
TUX_BCI_STEERING=historical \
TUX_BCI_MARKERS=1 \
  "$HOME/.local/etracer-0.8.4-bci/bin/etr"
```

Set `TUX_BCI_STREAM` to the actual classifier output stream name for live experiments. Steering values are normalized to [-1, 1]. The implementation accepts one-channel input or four-channel input, using the fourth channel in the latter case. The planned OpenViBE integration must be validated separately.

### Debugging

| Variable | Purpose |
|---|---|
| `TUX_BCI_STREAM` | LSL steering stream name |
| `TUX_BCI_STEERING=historical` | Historical-compatible steering mode |
| `TUX_BCI_MARKERS=1` | Enable experimental LSL markers |
| `TUX_BCI_MARKER_DEBUG=1` | Enable marker debug output |
| `TUX_BCI_DEBUG=1` | Enable physics logging to `/tmp/tux-084-physics.csv` |

Physics logs may be overwritten on subsequent launches; preserve them after each test.

## Experimental course

The restored course is stored in `data/courses/default/bci_original/`. It contains 40 trials (20 left and 20 right), 320 fish and 320 squid targets. The preserved trial order and object metadata are recorded in `trial_sequence.json`. Course parameters include mass 100, longitudinal velocity -10 m/s and playable width 4 m. The historical random seed is unknown.

## LSL marker protocol

The marker outlet is named `Tuxracer`, with type `Markers` and string-valued samples.

| Marker | Meaning |
|---|---|
| `ExperimentStart` | Experiment initialization |
| `SegmentStart`, `SegmentStop` | Run boundaries |
| `Start_Of_Trial`, `End_Of_Trial` | Trial boundaries |
| `Left`, `Right` | Trial direction |
| `Up`, `Down` | Historical trial-end labels |
| `01`, `02` | Fish passed, left/right |
| `03`, `04` | Fish collected, left/right |
| `05`, `06` | Squid passed, left/right |
| `07`, `08` | Squid collected, left/right |
| `Train` | Completed run notification |

This table describes intended marker semantics, not a completed validation of timing or delivery. Start the receiver before experimental runs. Startup marker delivery and full-run completeness remain to be tested.

## Scientific scope

The goal is to support prospective validation of adaptive BCI feedback, including the SOFA model. This repository contains the game component; EEG acquisition, CSP/SVM calibration, feedback bias manipulation and SOFA integration are separate components. Game score must not be interpreted as unbiased neural classification accuracy.

Historical-compatible steering does not establish quantitative equivalence between the original and modern physics engines. The modern implementation should be piloted and its experimental configuration frozen before data collection.

## Development and reproducibility

The active development branch is `tux3-bci-game`. Existing milestones are `bci-lsl-v0.1` and `bci-experimental-v0.2`. Record the exact Git commit, liblsl version, course metadata, classifier configuration and experimental settings for each study.

Remaining work: portable installer and launch scripts, fresh-clone testing, complete marker validation, OpenViBE integration and prospective SOFA evaluation.

## Attribution and licensing

Based on Extreme Tux Racer 0.8.4 and the historical Tux Racer BCI modifications and course-generation work. Preserve upstream copyright notices and license files. Verify attribution and licensing of all migrated BCI-specific assets before public distribution. A complete contributor list and research references will be added before release.


## TUX3 experimental protocol

| Character | Default course | Trials per run |
|---|---|---:|
| Original Tux | BCI Short | 20 |
| Calibration Tux | BCI Calibration | 40 |

BCI Short contains 10 left and 10 right motor imagery trials,
160 fish and 160 squid targets. The trial sequence was generated
with random seed 42 and is recorded in `trial_sequence.json`.

Each session comprises:
- 2 calibration runs of 40 trials;
- 12 experimental runs of 20 trials;
- 240 experimental trials in total.

Calibration Tux appears immediately after Original Tux
in the character selection menu.

All three BCI courses are included in the standard installation.


## TUX3 automatic course randomization

Launch the BCI game with:

    ./launch_bci.sh

A new balanced trial sequence is generated automatically
before each BCI race, without restarting the game.

- Experimental runs: 20 trials (10 left, 10 right).
- Calibration runs: 40 trials (20 left, 20 right).
- Historical reference courses remain unchanged.
- Random seeds and trial metadata are retained.

Generated courses are saved by default in
`~/Documents/tux3-runs/`.

Override this directory using `TUX_BCI_RANDOM_RUNS`.

See `tools/course-generator/README.md` for manual generation
and reproducibility instructions.

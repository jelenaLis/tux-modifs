# TUX3 — BCI game implementation

TUX3 adapts Extreme Tux Racer 0.8.4 to provide continuous visual feedback in motor imagery brain–computer interface (MI-BCI) experiments. The game receives a scalar steering command through Lab Streaming Layer (LSL) and publishes experimental events through a separate LSL stream. EEG acquisition, classifier training, sham generation, feedback bias and SOFA adaptation belong to the external BCI application, not to the game engine.

This guide describes the `tux3-bci-game` branch of `jelenaLis/tux-modifs`.

## 1. Installation

The target platform is Ubuntu 24.04 LTS, with SFML 2.x and liblsl 1.17.5. A graphical Linux session is required for gameplay. Repository access and Internet access are required for installation.

```bash
git clone -b tux3-bci-game git@github.com:jelenaLis/tux-modifs.git
cd tux-modifs
chmod +x install.sh launch_bci.sh launch_keyboard.sh
./install.sh
sudo apt-get install -y python3-numpy python3-pil
```

[`install.sh`](install.sh) installs the C++ build prerequisites, builds liblsl if the specified version is absent, configures and compiles the game, installs its assets, and checks the executable's library dependencies and the installed BCI files. The Python packages are additionally required by the randomized course generator.

Default locations:

| Setting | Default |
|---|---|
| `TUX_BCI_PREFIX` | `$HOME/.local/etracer-0.8.4-bci` |
| `TUX_BCI_LSL_PREFIX` | `$HOME/.local/liblsl-modern` |
| `JOBS` | `4` |
| Executable | `$TUX_BCI_PREFIX/bin/etr` (using the default prefix if unset) |
| Installed assets | `<game-prefix>/share/etr/` |

To test installation separately from an existing working installation, set alternative absolute prefixes before running the installer and use the same game prefix when launching. The installer uses the checked-in generated Autotools files; if build manifests change, maintainers must regenerate the corresponding build templates. A fresh-system installation has not yet been independently validated.

After editing C++ source in an already configured checkout, rebuild and install with:

```bash
make -j4 AUTOMAKE=true ACLOCAL=true AUTOCONF=true AUTOHEADER=true
make install AUTOMAKE=true ACLOCAL=true AUTOCONF=true AUTOHEADER=true
```

Changes to the Python generator and shell launchers do not require recompiling C++.

## 2. Run the game

### BCI mode

Start the external LSL steering producer (for example OpenViBE in real-time mode), then run:

```bash
./launch_bci.sh hyperplane
```

The stream name is optional and defaults to `hyperplane`. The launcher checks the executable and generator dependencies, enables markers and randomized courses, and selects the historical steering and centering configuration.

Select the appropriate character and course:

| Character | Course | Trials | Left / right |
|---|---|---:|---:|
| Calibration Tux | BCI Calibration | 40 | 20 / 20 |
| Original Tux | BCI Short | 20 | 10 / 10 |
| Historical reference | BCI Original | 40 | 20 / 20 |

Choose **Practice** to access the course selection. The calibration character is available after Original Tux. The two main experimental presets are `calibration` and `short`.

### Keyboard mode

```bash
./launch_keyboard.sh
```

The keyboard launcher unsets the LSL steering stream and enables marker emission. Left/right arrows or A/D control steering where allowed. In a clean shell it uses the installed course assets; unlike the BCI launcher it does not enable the generator or historical physics options by default.

## 3. Architecture and data flow

```mermaid
flowchart LR
    EEG[EEG acquisition and classifier] --> FB[External feedback processing]
    SHAM[External sham generator] --> FB
    FB -->|LSL: hyperplane| IN[Game LSL inlet]
    IN --> CTRL[Steering and trial gating]
    CTRL --> PHY[Physics and rendering]
    GEN[Python course generator] -->|items.lst| COURSE[C++ course loader]
    COURSE --> PHY
    PHY --> EVT[Game event markers]
    EVT -->|LSL: Tuxracer| REC[External recording and analysis]
    GEN --> META[trial_sequence.json]
```

The generator defines the spatial experiment; the game engine turns its layout into steering opportunities and event markers. OpenViBE or another compatible application determines what feedback is transmitted. No EEG samples or SOFA state are processed by TUX3 itself.

## 4. Source code map

| File or directory | Responsibility |
|---|---|
| [`launch_bci.sh`](launch_bci.sh) | Set runtime configuration and launch the game |
| [`install.sh`](install.sh) | Build and install the game and liblsl |
| [`src/bci_lsl.cpp`](src/bci_lsl.cpp) | LSL input, event generation and run/trial state |
| [`src/bci_lsl.h`](src/bci_lsl.h) | Steering interface |
| [`src/bci_markers.h`](src/bci_markers.h) | Marker and trial-state interface |
| [`src/racing.cpp`](src/racing.cpp) | Translate steering input into game controls |
| [`src/physics.cpp`](src/physics.cpp) | Movement, forces, collision/collection and inter-trial centering |
| [`src/course.cpp`](src/course.cpp) | Select, generate and load courses; clean up generated assets |
| [`src/race_select.cpp`](src/race_select.cpp) | Race selection |
| [`data/courses/default/`](data/courses/default/) | Installed reference courses and course list |
| [`data/char/`](data/char/) | Character configuration |
| [`data/objects/`](data/objects/) | Object definitions and textures |
| [`tools/course-generator/`](tools/course-generator/) | Python randomization and modern course export |

The original Extreme Tux Racer rendering, audio, menu and simulation subsystems remain part of the C++ application.

## 5. Course generation

### Presets and randomization

The BCI launcher configures the path to `tools/course-generator/main.py`. At each BCI course load, `GenerateBCIRun()` in `src/course.cpp` creates a unique directory and invokes the Python generator with the selected preset and output path. The generator chooses a random 32-bit seed when none is supplied. It uses this seed internally for Python and NumPy randomization; the study does not prescribe a seed schedule. The balanced trial order is shuffled, rather than independently sampling the class of each trial.

The loader bypasses the normal course cache for randomized BCI races and disables mirroring to preserve the generated class labels. **The installed reference course supplies elevation, terrain and geometry. The newly generated `items.lst` supplies the randomized objects.** Editing the generated terrain alone therefore does not change the terrain of a normal randomized race.

### Python pipeline

| File | Function |
|---|---|
| [`main.py`](tools/course-generator/main.py) | Parse arguments, apply preset, initialize randomness, orchestrate generation/export |
| [`config.py`](tools/course-generator/config.py) | Dimensions, trial counts, spacing, colors and preset definitions |
| [`elev.py`](tools/course-generator/elev.py) | Generate the elevation image |
| [`terrain.py`](tools/course-generator/terrain.py) | Generate the terrain image |
| [`trees.py`](tools/course-generator/trees.py) | Generate the balanced trial sequence, flags and target positions |
| [`course.py`](tools/course-generator/course.py) | Build legacy course configuration |
| [`export_modern.py`](tools/course-generator/export_modern.py) | Convert legacy images and configuration into ETR 0.8.4 objects, geometry and metadata |

Generate a standalone course for development:

```bash
RUN=$(mktemp -d)
python3 tools/course-generator/main.py --preset calibration --output "$RUN/course"
```

Use `--preset short` for the 20-trial configuration. The output directory must not already exist. The optional `--seed` argument is useful for reproducing a recorded course manually; it is not needed for normal gameplay.

Each generation produces `course.dim`, `elev.png`, `terrain.png`, `trees.png`, `items.lst`, `preview.png` and `trial_sequence.json`. During normal gameplay the game retains the JSON metadata and removes the six other generated files after loading. The installed reference files are not overwritten.

The default metadata directory is `~/Documents/tux3-runs/`, with a separate `run-*` directory for each generated race. Set `TUX_BCI_RANDOM_RUNS` to associate metadata with a particular study/run directory. Set `TUX_BCI_KEEP_COURSE=1` to retain all generated files for development. Store the JSON with its corresponding EEG/feedback recordings; the game does not associate participant IDs with the recordings on its own.

## 6. LSL interface

### Steering input

| Property | Specification |
|---|---|
| Stream name | Configurable; default `hyperplane` |
| Channels | 1 or 4 |
| Selected channel | First for 1-channel input; fourth for 4-channel input |
| Values | Finite numeric commands, clamped to [-1, 1] |
| Sign | Negative = left; positive = right; zero = neutral |

`BciLsl::connect()` resolves the stream by name and opens an inlet. `BciLsl::steering()` retrieves queued samples without blocking the simulation, retains the latest usable command, and returns neutral if no recent value is available (0.5 s timeout). The inlet has an enlarged buffer to accommodate OpenViBE streams advertising a low nominal sampling rate. Use one uniquely named steering producer per game instance.

### Experimental marker output

The outlet uses the name `Tuxracer`, type `Markers`, one string channel and an irregular sampling rate. The marker values below are the actual strings sent to LSL, not numeric OpenViBE identifiers.

| Exact LSL marker | Meaning |
|---|---|
| `OVTK_StimulationId_ExperimentStart` | Experiment initialization |
| `OVTK_StimulationId_SegmentStart` | Run start |
| `OVTK_GDF_Start_Of_Trial` | Trial start |
| `OVTK_GDF_Left` / `OVTK_GDF_Right` | Left/right trial cue |
| `OVTK_GDF_End_Of_Trial` | Trial end |
| `OVTK_GDF_Up` / `OVTK_GDF_Down` | Historical left/right trial-end markers |
| `OVTK_StimulationId_Label_01` / `OVTK_StimulationId_Label_02` | Fish passed on left/right |
| `OVTK_StimulationId_Label_03` / `OVTK_StimulationId_Label_04` | Fish collected on left/right |
| `OVTK_StimulationId_Label_05` / `OVTK_StimulationId_Label_06` | Squid passed on left/right |
| `OVTK_StimulationId_Label_07` / `OVTK_StimulationId_Label_08` | Squid collected on left/right |
| `OVTK_StimulationId_Beep` | Beep event when invoked during a run |
| `OVTK_StimulationId_SegmentStop` | Run end |
| `OVTK_StimulationId_Train` | Non-aborted run completion |

`BciMarkers::runStart()` detects the BCI layout, establishes its lateral reference, and orders trial flags and targets along the downhill axis. `update()` emits passage events as the player crosses their longitudinal thresholds; `collected()` emits collection events separately. Start/stop flags control trial state. `runStop()` emits the segment-end marker and sends `Train` only for a non-aborted run.

Start and verify the marker receiver before the race. Outlet startup messages can precede receiver connection; validate events in the actual recording, not only in the game log.

## 7. Steering and physics

The game obtains the LSL command in `CalcSteeringControls()` in `src/racing.cpp`. Historical mode applies a dead zone of magnitude 0.1 and uses direction-based turn animation, while native mode uses magnitude-based animation. The surviving command is passed to the physics engine as `turn_fact`.

During active BCI runs, trial state gates steering. Between trials, the command is suppressed while incoming LSL samples continue to be drained. With fast centering enabled, `src/physics.cpp` adds a lateral proportional-derivative force that drives the player back toward the center of the course:

```text
F_center = -kp * (x - x_center) - kd * vx
kp = 350; kd = 350
```

The force is active under the conditions checked by the physics implementation (including the course's nonzero configured speed and inactive steering). This separates successive steering opportunities without requiring the external classifier to return the player to the center.

The historical-compatible mode is an implementation choice, not evidence of quantitative equivalence with the old physics engine. Fish and squid collection scores measure game behavior and must not be interpreted as unbiased classifier accuracy.

## 8. Configuration and debugging

| Environment variable | Purpose |
|---|---|
| `TUX_BCI_PREFIX` | Installed game prefix |
| `TUX_BCI_STREAM` | Steering stream name; set by first launcher argument |
| `TUX_BCI_STEERING` | `historical` by default in BCI launcher; other values select native LSL steering |
| `TUX_BCI_MARKERS` | `1` enables the marker outlet |
| `TUX_BCI_MARKER_DEBUG` | Set to log each emitted marker to the terminal |
| `TUX_BCI_FIXED_TERRAIN` | Historical terrain physics option, enabled by BCI launcher |
| `TUX_BCI_FAST_CENTER` | `1` enables automatic inter-trial centering |
| `TUX_BCI_COURSE_GENERATOR` | Generator script path |
| `TUX_BCI_RANDOM_RUNS` | Directory for randomized race metadata |
| `TUX_BCI_KEEP_COURSE` | `1` retains generated assets |

For a technical test:

```bash
TUX_BCI_MARKER_DEBUG=1 TUX_BCI_KEEP_COURSE=1 ./launch_bci.sh hyperplane
```

Confirm the reported LSL connection, generated preset, random seed and metadata location. For a complete calibration race, expect 40 trial starts/ends, 20 left/right cues of each type and one segment start, segment stop and train marker. For a short race, expect 20 trial starts/ends and 10 cues of each type. Compare the actual direction order with the generated JSON and inspect the external recording for marker delivery. Collection counts vary with steering performance.

If the launcher reports missing dependencies, verify the Python packages and that the configured generator exists. If a course fails to load, inspect the terminal for generator errors and confirm the installed reference assets are present. If steering remains neutral, check stream name, channel count, sample values and whether a trial is active.

## 9. Extending the implementation

| Desired modification | Starting point |
|---|---|
| Trial numbers, spacing, target placement | `tools/course-generator/config.py`, `trees.py`, `export_modern.py` |
| New course preset | Generator configuration/export, installed course assets/list, preset mapping in `src/course.cpp` and selection logic |
| New target type or appearance | `data/objects/`, generator export and marker logic |
| Change input format or timeout | `src/bci_lsl.cpp` |
| Change marker names or event conditions | `src/bci_lsl.cpp`, `src/bci_markers.h`, matching external receiver |
| Change steering dead zone or animation | `src/racing.cpp` |
| Change inter-trial centering or movement | `src/physics.cpp` |
| Change classifier, sham, bias or SOFA | External OpenViBE/BCI application |

When changing geometry or course length, update the installed reference course and its build/install configuration as well as the generator. Changing only a preset's dimensions may leave the generated layout inconsistent with the reference geometry used by the game.

After changes, test the generator independently, test game loading with a compatible steering producer, then validate marker order and recording integrity end to end. Record the Git revision and configuration used in each study.

## 10. Research configuration and scope

The planned TUX3 study uses two 40-trial calibration runs and twelve 20-trial experimental runs per session (240 experimental trials). The course generator provides a new balanced randomized sequence for each race. Random seeds are recorded for traceability, not fixed in advance. The game does not manage study sessions, group allocation, classifier training, run acceptance or SOFA decisions; those responsibilities reside outside this repository.

The development environment has been used for technical course-generation, LSL and full-run marker tests. Fresh-clone installation and final real-EEG end-to-end validation remain to be completed. This is research software, not a validated clinical device.

## 11. Attribution and licensing

Based on Extreme Tux Racer 0.8.4 and the historical Tux Racer BCI modifications and course-generation work. Preserve upstream copyright and license notices; see the repository's license files and source headers. The original and migrated BCI assets and contributions must be appropriately attributed before public release.

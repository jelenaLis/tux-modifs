Generating bobsleigh fishy tracks for the lazy.

Dependencies:

> pip install pytweening
> sudo apt get install python-pil

Run `python main.py` to gerenate a new track.

How to add tracks to extreme tux racer:

> mkdir ~/.ppracer
> mkdir ~/.ppracer/contrib
> ln -n PATH_TO_REPO/out ~/.ppracer/contrib/tux_generated

## TUX3 — Automatic course generation

The Python 3 generator supports three course presets:

| Preset | Track length | Left trials | Right trials |
|---|---:|---:|---:|
| original | 3600 | 20 | 20 |
| calibration | 3600 | 20 | 20 |
| short | 1762 | 10 | 10 |

### Dependencies

- Python 3
- NumPy
- Pillow
- PyTweening

### Automatic randomization

The standard launch_bci.sh launcher enables automatic
course generation before each BCI race.

The generator creates a new random seed, a balanced trial
sequence and a unique output directory for each race.

The generated items.lst is loaded directly by Tux Racer.
The installed reference terrain and course geometry remain
unchanged.

The random seed and trial metadata are saved in
trial_sequence.json.

### Manual generation

Randomized experimental course:

    python3 main.py --preset short --output /tmp/bci-short

Reproducible experimental course:

    python3 main.py --preset short --seed 42 --output /tmp/bci-short-42

Randomized calibration course:

    python3 main.py --preset calibration --output /tmp/bci-calibration

The output directory must not already exist.


#!/usr/bin/env python3

"""
Export an existing historical BCI course to ETR 0.8.4.

Preserves the original elevation, terrain and object maps.
Does not regenerate or randomize the trial sequence.
"""

from pathlib import Path
from collections import Counter
from PIL import Image
import argparse
from config import PRESETS, FISH_PER_TRIAL
import hashlib
import shutil
import json
import re

parser = argparse.ArgumentParser()

parser.add_argument("source", type=Path)
parser.add_argument("destination", type=Path)

parser.add_argument(
    "--preset", choices=PRESETS, default="original"
)
parser.add_argument("--seed", type=int, default=None)

args = parser.parse_args()

track_length, left_trials, right_trials = PRESETS[args.preset]
total_trials = left_trials + right_trials

src = args.source
dst = args.destination

# --------------------------------------------------
# 1. Read the original course parameters
# --------------------------------------------------

tcl = (src / "course.tcl").read_text()

def get_param(name):
    match = re.search(
        rf"^\s*{re.escape(name)}\s+([^;\n]+)",
        tcl,
        re.MULTILINE
    )

    if match is None:
        raise ValueError(f"Missing parameter: {name}")

    return match.group(1).strip()

width, length, play_width, play_length = \
    get_param("tux_course_dim").split()

if float(length) != track_length:
    raise ValueError(
        f"Track length {length} does not match preset {args.preset}"
    )

startx, starty = get_param("tux_start_pt").split()

angle = get_param("tux_angle")
scale = get_param("tux_elev_scale")
mass = get_param("tux_mass")
speed = get_param("tux_speed")
base_height = get_param("tux_base_height_value")

# --------------------------------------------------
# 2. Define historical object properties
# --------------------------------------------------

objects = {
    (28, 185, 204): ("bci_fish", 1.0, 1.0, 1),
    (188, 79, 105): ("bci_squid", 1.0, 1.0, 5),
    (0, 0, 255): ("bci_trial_start", 1.0, 1.0, 0),
    (194, 40, 40): ("bci_trial_stop", 1.0, 1.0, 0),
    (128, 128, 0): ("bci_run_start", 6.0, 9.0, 0),
    (255, 255, 0): ("bci_run_stop", 6.0, 9.0, 0),
}

# --------------------------------------------------
# 3. Read the original object map
# --------------------------------------------------

image = Image.open(src / "trees.png").convert("RGB")

nx, ny = image.size

for filename in ("elev.png", "terrain.png"):
    with Image.open(src / filename) as im:
        if im.size != (nx, ny):
            raise ValueError(f"Invalid dimensions: {filename}")

items = []
metadata = []

# Preserve the historical bottom-up traversal order.
for v in range(ny - 1, -1, -1):
    for u in range(nx):

        color = image.getpixel((u, v))

        if color == (0, 0, 0):
            continue

        if color not in objects:
            raise ValueError(
                f"Unknown object color {color} at {(u, v)}"
            )

        name, height, diameter, score = objects[color]

        x = u
        z = ny - 1 - v

        world_x = (nx - x) / (nx - 1) * float(width)
        world_z = -(ny - z) / (ny - 1) * float(length)

        items.append(
            f"*[name]{name}"
            f"[x]{x}[z]{z}"
            f"[height]{height}[diam]{diameter}"
        )

        metadata.append({
            "name": name,
            "pixel_x": u,
            "pixel_y": v,
            "item_x": x,
            "item_z": z,
            "world_x": world_x,
            "world_z": world_z,
            "height": height,
            "diameter": diameter,
            "score": score
        })

# --------------------------------------------------
# 4. Validate the original experimental structure
# --------------------------------------------------

counts = Counter(item["name"] for item in metadata)

expected = {
    "bci_fish": total_trials * FISH_PER_TRIAL,
    "bci_squid": total_trials * FISH_PER_TRIAL,
    "bci_trial_start": total_trials,
    "bci_trial_stop": total_trials,
    "bci_run_start": 1,
    "bci_run_stop": 1
}

if dict(counts) != expected:
    raise ValueError(
        f"Unexpected object counts: {dict(counts)}"
    )

# --------------------------------------------------
# 5. Recover the actual trial sequence
# --------------------------------------------------

starts = sorted(
    (m for m in metadata if m["name"] == "bci_trial_start"),
    key=lambda m: m["pixel_y"]
)

stops = sorted(
    (m for m in metadata if m["name"] == "bci_trial_stop"),
    key=lambda m: m["pixel_y"]
)

trials = []

for i, (start, stop) in enumerate(zip(starts, stops), 1):

    side = "left" if start["pixel_x"] > nx // 2 else "right"

    trials.append({
        "trial": i,
        "side": side,
        "start": start,
        "stop": stop
    })

assert Counter(t["side"] for t in trials) == {
    "left": left_trials,
    "right": right_trials
}

# --------------------------------------------------
# 6. Export the modern course
# --------------------------------------------------

dst.mkdir(parents=True, exist_ok=True)

for filename in ("elev.png", "terrain.png", "trees.png"):
    shutil.copy2(src / filename, dst / filename)

config = (
    f"*[width]{width}[length]{length}"
    f"[play_width]{play_width}[play_length]{play_length}"
    f"[startx]{startx}[starty]{starty}"
    f"[angle]{angle}[scale]{scale}"
    f"[base_height]{base_height}"
    f"[tux_mass]{mass}[tux_speed]{speed}"
    "[env]etr[author]jfrey\n"
)

(dst / "course.dim").write_text(config)

(dst / "items.lst").write_text(
    "\n".join(items) + "\n"
)

# --------------------------------------------------
# 7. Save reproducibility information
# --------------------------------------------------

checksums = {
    filename: hashlib.sha256(
        (src / filename).read_bytes()
    ).hexdigest()
    for filename in (
        "course.tcl", "elev.png",
        "terrain.png", "trees.png"
    )
}

record = {
    "random_seed": args.seed,
    "source_checksums": checksums,
    "object_counts": dict(counts),
    "trials": trials,
    "objects": metadata
}

(dst / "trial_sequence.json").write_text(
    json.dumps(record, indent=2)
)

print("Export complete:", dst)
print("Image dimensions:", nx, ny)

for name, count in sorted(counts.items()):
    print(name, count)

print("Total objects:", len(items))

print("Trial sequence:")
print(" ".join(t["side"][0].upper() for t in trials))

print("\nCourse configuration:")
print(config)


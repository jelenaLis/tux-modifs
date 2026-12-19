#!/usr/bin/env python3

import argparse
import os
import random
import secrets
import subprocess
import sys
import tempfile
import shutil

from pathlib import Path

import numpy as np
import config


def main():

    parser = argparse.ArgumentParser(
        description="Generate a TUX3 BCI course for ETR 0.8.4"
    )

    parser.add_argument(
        "--preset",
        choices=config.PRESETS,
        required=True
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True
    )

    args = parser.parse_args()

    if args.seed is None:
        args.seed = secrets.randbits(32)

    if not 0 <= args.seed < 2**32:
        parser.error("Seed must be between 0 and 2**32 - 1")

    generator_dir = Path(__file__).resolve().parent
    destination = args.output.resolve()

    # Prevent accidental replacement of an existing course
    if destination.exists():
        raise FileExistsError(destination)

    # Select course parameters before importing generator modules
    config.apply_preset(args.preset)

    # Reproducible randomization
    np.random.seed(args.seed)
    random.seed(args.seed)

    from elev import generate_elevation
    from terrain import generate_terrain
    from trees import generate_trees
    from course import get_infos

    print("Course preset:", args.preset)
    print("Random seed:", args.seed)
    print("Track length:", config.TRACK_LENGTH)
    print("Left trials:", config.TRIAL_L_NB)
    print("Right trials:", config.TRIAL_R_NB)

    # Intermediate historical files are generated temporarily
    with tempfile.TemporaryDirectory() as temporary:

        source = Path(temporary)
        previous_directory = Path.cwd()

        try:
            os.chdir(source)

            print("Generating elevation")
            generate_elevation().save("elev.png")

            print("Generating terrain")
            generate_terrain().save("terrain.png")

            print("Generating trees")
            generate_trees().save("trees.png")

            Path("course.tcl").write_text(get_infos())

        finally:
            os.chdir(previous_directory)

        # Convert to the modern ETR format
        subprocess.run(
            [
                sys.executable,
                str(generator_dir / "export_modern.py"),
                str(source),
                str(destination),
                "--preset", args.preset,
                "--seed", str(args.seed)
            ],
            check=True
        )

    # Reuse the existing BCI course preview
    preview = (
        generator_dir.parents[1]
        / "data/courses/default/bci_original/preview.png"
    )

    shutil.copy2(preview, destination / "preview.png")

    print("\nCourse generated successfully:", destination)


if __name__ == "__main__":
    main()

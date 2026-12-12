import csv
import time
import argparse
from pathlib import Path

from pylsl import (
    StreamInfo,
    StreamOutlet,
    StreamInlet,
    resolve_byprop,
    local_clock
)

# Identify the character being tested.
parser = argparse.ArgumentParser()
parser.add_argument(
    "character",
    choices=["tux", "blue"]
)
args = parser.parse_args()

# Output directory.
output_dir = Path.home() / "Documents/bci-equivalence"
output_dir.mkdir(exist_ok=True)

output = output_dir / f"{args.character}_markers.csv"

# Identical steering sequence for both characters.
sequence = [
    0.0,
    0.2,
    -0.2,
    0.5,
    -0.5,
    0.7,
    -0.7,
    1.0,
    -1.0,
    0.0
] * 4

# Create the steering stream.
info = StreamInfo(
    name="BCI_Equivalence_Test",
    type="BCI",
    channel_count=4,
    nominal_srate=20,
    channel_format="float32",
    source_id="tux_equivalence_test"
)

outlet = StreamOutlet(info)

print("Steering stream created.", flush=True)
print("Waiting for Tuxracer markers...", flush=True)

# Discover the game marker stream.
streams = resolve_byprop(
    "name",
    "Tuxracer",
    minimum=1,
    timeout=120
)

if not streams:
    raise RuntimeError("Tuxracer marker stream not found")

inlet = StreamInlet(streams[0])
inlet.open_stream(timeout=10)

print("Connected to Tuxracer.", flush=True)

trial = 0
steering = 0.0
running = True

# Steering transmission interval: 20 Hz.
interval = 1.0 / 20.0
next_sample = local_clock()

try:
    with output.open("w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "lsl_timestamp",
            "receipt_timestamp",
            "marker",
            "trial",
            "steering"
        ])

        while running:

            # Process available markers without blocking.
            while True:

                sample, timestamp = inlet.pull_sample(
                    timeout=0.0
                )

                if sample is None:
                    break

                marker = sample[0]
                receipt = local_clock()

                if marker == "SegmentStart":

                    trial = 0
                    steering = 0.0

                    print("Run started", flush=True)

                elif marker == "Start_Of_Trial":

                    trial += 1

                    if trial > len(sequence):
                        raise RuntimeError(
                            "Unexpected additional trial"
                        )

                    steering = sequence[trial - 1]

                    print(
                        f"Trial {trial:02d}: "
                        f"steering = {steering:+.2f}",
                        flush=True
                    )

                elif marker == "End_Of_Trial":

                    steering = 0.0

                elif marker == "SegmentStop":

                    steering = 0.0

                    print(
                        f"Run ended after {trial} trials",
                        flush=True
                    )

                elif marker == "Train":

                    steering = 0.0
                    running = False

                # Record every marker, including collections.
                writer.writerow([
                    timestamp,
                    receipt,
                    marker,
                    trial,
                    steering
                ])

                f.flush()

            # Transmit steering at approximately 20 Hz.
            now = local_clock()

            if now >= next_sample:

                outlet.push_sample([
                    0.0,
                    0.0,
                    0.0,
                    steering
                ])

                next_sample += interval

                # Avoid bursts after scheduling delays.
                if next_sample <= now:
                    next_sample = now + interval

            time.sleep(0.001)

except KeyboardInterrupt:

    print("Test interrupted.")

finally:

    # Return steering to neutral.
    for _ in range(10):
        outlet.push_sample([0.0, 0.0, 0.0, 0.0])
        time.sleep(interval)

    inlet.close_stream()

    print("Trials detected:", trial)
    print("Saved:", output)

    if trial != 40:
        print("WARNING: incomplete test run.")

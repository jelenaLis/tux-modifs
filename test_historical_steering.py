import time
from pylsl import StreamInfo, StreamOutlet

SAMPLING_RATE = 20
HOLD_DURATION = 3

info = StreamInfo(
    name="BCI_Steering_Test",
    type="BCI",
    channel_count=4,
    nominal_srate=SAMPLING_RATE,
    channel_format="float32",
    source_id="tux_historical_test"
)

outlet = StreamOutlet(info)

commands = [
     0.00,
     0.05,
     0.09,
     0.10,
     0.11,
     0.20,
     0.50,
     1.00,
     0.00,
    -0.05,
    -0.09,
    -0.10,
    -0.11,
    -0.20,
    -0.50,
    -1.00,
     0.00
]

print("Waiting for Tux Racer connection...")

outlet.wait_for_consumers(120)

print("Starting test.")

try:
    while True:
        for command in commands:

            print(
                f"Time: {time.monotonic():.3f} | "
                f"Classifier output: {command:+.2f}",
                flush=True
            )

            for _ in range(SAMPLING_RATE * HOLD_DURATION):

                outlet.push_sample([
                    0.0,
                    0.0,
                    0.0,
                    command
                ])

                time.sleep(1 / SAMPLING_RATE)

except KeyboardInterrupt:
    print("\nTest stopped.")

import time
from pylsl import StreamInfo, StreamOutlet

info = StreamInfo(
    name="BCI_Steering_Test",
    type="BCI",
    channel_count=4,
    nominal_srate=20,
    channel_format="float32",
    source_id="tux_bci_test"
)

outlet = StreamOutlet(info)

print("BCI test stream started")

try:
    while True:
        for steering in [-1.0, 0.0, 1.0, 0.0]:

            print("Steering:", steering, flush=True)

            for _ in range(60):
                outlet.push_sample([
                    0.0,       # Original classifier
                    0.0,       # Centered classifier
                    0.0,       # Biased classifier
                    steering   # Enabled classifier
                ])

                time.sleep(0.05)

except KeyboardInterrupt:
    print("Test stopped")

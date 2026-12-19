#include "bci_lsl.h"
#include <lsl_cpp.h>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <iostream>
#include <memory>
#include <vector>
namespace BciLsl {
static std::unique_ptr<lsl::stream_inlet> inlet;
static std::vector<float> sample;
static double value = 0, last = 0;
static unsigned channel = 0;
bool enabled() { return std::getenv("TUX_BCI_STREAM") != nullptr; }
void disconnect() { inlet.reset(); value = last = 0; }
void connect() {
    disconnect();
    if (!enabled()) return;
    try {
        auto streams = lsl::resolve_stream("name", std::getenv("TUX_BCI_STREAM"), 1, 3.0);
        if (streams.size() != 1) { std::cerr << "BCI: stream unavailable or ambiguous\n"; return; }
        int n = streams[0].channel_count();
        if (n != 1 && n != 4) { std::cerr << "BCI: expected 1 or 4 channels\n"; return; }
        channel = n == 4 ? 3 : 0;
        sample.resize(n);
        // Ensure adequate queue capacity even when OpenViBE
        // advertises a nominal sampling frequency of 1 Hz.
        inlet.reset(new lsl::stream_inlet(streams[0], 64));
        inlet->open_stream(3.0);
        std::cout << "BCI: connected, channel " << channel+1 << std::endl;
    } catch (const std::exception& e) { std::cerr << e.what() << std::endl; disconnect(); }
}
double steering() {
    if (!inlet) return 0;
    try {
        for (int i=0; i<1024; ++i) {
            double ts = inlet->pull_sample(sample, 0.0);
            if (ts == 0) break;
            if (std::isfinite(sample[channel])) {
                value = std::max(-1.0, std::min(1.0, double(sample[channel])));
                last = lsl::local_clock();
            } else { value = last = 0; }
        }
        return last && lsl::local_clock()-last <= 0.5 ? value : 0;
    } catch (const std::exception& e) { std::cerr << e.what() << std::endl; disconnect(); return 0; }
}
}


// ==================================================
// BCI experimental event markers
// ==================================================

#include "bci_markers.h"
#include "course.h"

#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

namespace BciMarkers {

namespace {

    std::unique_ptr<lsl::stream_outlet> marker_outlet;

    bool experiment_started = false;
    bool run_active = false;
    bool trial_active = false;

    double center_x = 0.0;
    double previous_z = 0.0;

    std::vector<std::size_t> event_order;
    std::size_t next_event = 0;

    bool enabled() {

        const char* value =
            std::getenv("TUX_BCI_MARKERS");

        return value &&
               std::string(value) == "1";
    }

    void send(const char* marker) {

        if (!enabled())
            return;

        if (!marker_outlet) {

            lsl::stream_info info(
                "Tuxracer",
                "Markers",
                1,
                lsl::IRREGULAR_RATE,
                lsl::cf_string,
                "myuniquetuxsourceid23443"
            );

            marker_outlet.reset(
                new lsl::stream_outlet(info)
            );

            std::cout
                << "BCI marker outlet created"
                << std::endl;
        }

        std::string sample(marker);

        marker_outlet->push_sample(&sample);

        if (std::getenv("TUX_BCI_MARKER_DEBUG")) {

            std::cout
                << "BCI marker: "
                << marker
                << std::endl;
        }
    }

    bool isEvent(const std::string& name) {

        return name == "bci_fish" ||
               name == "bci_squid" ||
               name == "bci_trial_start" ||
               name == "bci_trial_stop";
    }

    bool isLeft(const TItem& item) {

        return item.pt.x <= center_x;
    }

    void passed(const TItem& item) {

        const std::string& name = item.type.name;

        const bool left = isLeft(item);

        if (name == "bci_fish") {

            send(left
                ? "OVTK_StimulationId_Label_01"
                : "OVTK_StimulationId_Label_02");

        } else if (name == "bci_squid") {

            send(left
                ? "OVTK_StimulationId_Label_05"
                : "OVTK_StimulationId_Label_06");

        } else if (name == "bci_trial_start") {

            trial_active = true;

            send("OVTK_GDF_Start_Of_Trial");

            send(left
                ? "OVTK_GDF_Left"
                : "OVTK_GDF_Right");

        } else if (name == "bci_trial_stop") {

            trial_active = false;

            send("OVTK_GDF_End_Of_Trial");

            send(left
                ? "OVTK_GDF_Up"
                : "OVTK_GDF_Down");
        }
    }
}

void experimentStart() {

    if (!enabled() || experiment_started)
        return;

    send("OVTK_StimulationId_ExperimentStart");

    experiment_started = true;
}

bool steeringAllowed() {
    return !run_active || trial_active;
}

void runStart() {

    run_active = false;
    trial_active = false;

    event_order.clear();
    next_event = 0;

    bool found_start_flag = false;

    // Recover the historical lateral reference.
    for (const auto& item : Course.NocollArr) {

        if (item.type.name == "bci_run_start") {

            center_x = item.pt.x;
            found_start_flag = true;
            break;
        }
    }

    // Do not emit BCI run markers on standard courses.
    if (!found_start_flag)
        return;

    for (std::size_t i = 0;
         i < Course.NocollArr.size(); ++i) {

        if (isEvent(Course.NocollArr[i].type.name))
            event_order.push_back(i);
    }

    // Sort events in downhill order.
    // Stable sorting preserves the original item
    // order for targets at the same z coordinate.
    std::stable_sort(
        event_order.begin(),
        event_order.end(),

        [](std::size_t a, std::size_t b) {

            return Course.NocollArr[a].pt.z >
                   Course.NocollArr[b].pt.z;
        }
    );

    previous_z = Course.GetStartPoint().y;

    // Ignore objects already beyond the starting point.
    while (next_event < event_order.size()) {

        const auto& item =
            Course.NocollArr[event_order[next_event]];

        if (item.pt.z + 0.6 <= previous_z)
            break;

        ++next_event;
    }

    experimentStart();

    run_active = true;

    send("OVTK_StimulationId_SegmentStart");
}

void update(double z) {

    if (!run_active)
        return;

    // Only process downhill movement.
    if (z >= previous_z) {

        previous_z = z;
        return;
    }

    while (next_event < event_order.size()) {

        const auto& item =
            Course.NocollArr[event_order[next_event]];

        // Historical 0.6 m detection margin.
        const double threshold = item.pt.z + 0.6;

        if (z > threshold)
            break;

        passed(item);

        ++next_event;
    }

    previous_z = z;
}

void collected(std::size_t index) {

    if (!run_active ||
        index >= Course.NocollArr.size())
        return;

    const auto& item = Course.NocollArr[index];

    const bool left = isLeft(item);

    if (item.type.name == "bci_fish") {

        send(left
            ? "OVTK_StimulationId_Label_03"
            : "OVTK_StimulationId_Label_04");

    } else if (item.type.name == "bci_squid") {

        send(left
            ? "OVTK_StimulationId_Label_07"
            : "OVTK_StimulationId_Label_08");
    }
}

void beep() {

    if (run_active)
        send("OVTK_StimulationId_Beep");
}

void runStop(bool aborted) {

    if (!run_active)
        return;

    send("OVTK_StimulationId_SegmentStop");

    if (!aborted)
        send("OVTK_StimulationId_Train");

    run_active = false;
    trial_active = false;

    event_order.clear();
    next_event = 0;
}

}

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
        inlet.reset(new lsl::stream_inlet(streams[0], 1));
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

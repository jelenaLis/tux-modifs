
#ifndef BCI_MARKERS_H
#define BCI_MARKERS_H

#include <cstddef>

namespace BciMarkers {

    void experimentStart();
    void runStart();
    bool steeringAllowed();
    void update(double z);
    void collected(std::size_t index);
    void beep();
    void runStop(bool aborted);

}

#endif

#!/usr/bin/env python3

# Generating elevation map. Might use more efficient code from numpy in the future...

from PIL import Image
import numpy as np
from config import *
def ease_in_expo(x):
    if x == 0:
        return 0.0
    return 2 ** (10 * (x - 1))


# location: float between 0 (start) and 1 (end)
def get_elevation(v_location):
   return v_location*(TOP_VALUE-BOTTOM_VALUE) + BOTTOM_VALUE

# curve for bobsleigh style, horizontal location between 0 and 1
def get_curvature(h_location):
    # we seek symmetry
    val = h_location * 2
    if val > 1:
        val = 2 - val
    val = ease_in_expo(val)
    return (val) * BOB_RANGE

# will define how to blend depth from elevation map with depth for the track
def merge_values(elevation, curvature):
    return elevation - curvature

# return a PIL image
def generate_elevation():
    elev_tab = np.zeros((TRACK_LENGTH, TRACK_WIDTH))
    # goes down the road
    for i in range(TRACK_LENGTH):
        # starting on top, computing ratio
        v_location = 1 - i/(TRACK_LENGTH-1.)
        elevation = get_elevation(v_location)
        # retrieve curvature
        for j in range(TRACK_WIDTH):
            h_location = j/(TRACK_WIDTH-1.)
            curvature = get_curvature(h_location)
            # blend it
            local_depth = merge_values(elevation, curvature)
            # save value
            elev_tab[i,j] = local_depth
    # now we wanna stay within range
    min_value = np.amin(elev_tab)
    max_value = np.amax(elev_tab)
    in_range = max_value - min_value
    out_range = TOP_VALUE - BOTTOM_VALUE
    elev_tab = (((elev_tab - min_value) * out_range) / in_range) + BOTTOM_VALUE
    im = Image.fromarray(np.uint8(elev_tab), "L")
    return im

if __name__ == "__main__":
    im_elev = generate_elevation()
    im_elev.save("elev.png")

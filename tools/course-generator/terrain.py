#!/usr/bin/env python3

# generating terrain for tux

from PIL import Image
import numpy as np
from config import *
from trees import get_start_pos, get_trials

# return a PIL image
def generate_terrain():
    terrain_tab = np.zeros((TRACK_LENGTH, TRACK_WIDTH, 3))
    terrain_tab[:,:] = TRACK_BASE_COLOR
    # fill with boost at departure point
    if TRACK_SPEED_RAMP > 0:
        ramp_stop = get_start_pos()[1] + TRACK_SPEED_RAMP+1
        terrain_tab[0:ramp_stop,:] = TRACK_SPEED_RAMP_COLOR

    # place rock between trials
    # NB: based only on position of first line of fish, should be consistent with second line
    trials_interspace = (FISH_PER_TRIAL - 1) * FISH_INTERSPACE + FISH_FLAG_START_SPACE + FISH_FLAG_STOP_SPACE
    _, _, trials_pos, _, _ = get_trials()
    for i in range(0, len (trials_pos) - 1):
        start_y = int(trials_pos[i,1] + trials_interspace) + 1
        stop_y = int(trials_pos[i+1,1]) - 1
        
        left_x = TRACK_WIDTH * TRACK_ROCK_L_X_POS // 100 + TREES_SHIFT
        right_x = TRACK_WIDTH * TRACK_ROCK_R_X_POS // 100 + TREES_SHIFT

        terrain_tab[start_y:stop_y,left_x] = TRACK_ROCK_COLOR
        terrain_tab[start_y:stop_y,right_x] = TRACK_ROCK_COLOR
    
    im = Image.fromarray(np.uint8(terrain_tab), "RGB")
    return im

if __name__ == "__main__":
    im_terrain = generate_terrain()
    im_terrain.save("terrain.png")

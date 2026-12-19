#!/usr/bin/env python3

# generating trees for tux. We set number of trials per track instead of timings.

from PIL import Image
import numpy as np
from config import *

# dirty flag to enable verbose output (if standalone) or not (if from main)
trees_debug = 0

# return tuple x,y
def get_start_pos():
    return (TRACK_WIDTH // 2 + TREES_SHIFT, TRACK_LENGTH * START_Y_POS // 100)

# return tuple x,y
def get_stop_pos():
    return (TRACK_WIDTH // 2 + TREES_SHIFT, TRACK_LENGTH * STOP_Y_POS // 100)

# return a randomized list of trials (class, color, position)
# NB: float numpy arrays
def get_trials():
    nb_trials = TRIAL_L_NB + TRIAL_R_NB
    trials_class = np.zeros(nb_trials)
    # set classes with 1/0
    trials_class[:] = TRIAL_L_CODE
    trials_class[0:TRIAL_R_NB] = TRIAL_R_CODE
    # shuffle time
    # FIXME: use seed and/or check duplicates
    trials_class = np.random.permutation(trials_class)   

    if trees_debug:
        print("Trials class:")
        print(trials_class)

    # will return two tables, positions and colors
    trials_pos = np.zeros((nb_trials, 2))
    trials_col = np.zeros((nb_trials, 3))

    # set colors according to class
    trials_col[trials_class == TRIAL_L_CODE,] = TRIAL_L_COLOR
    trials_col[trials_class == TRIAL_R_CODE,] = TRIAL_R_COLOR
    
    # same for second line of fish
    trials_col2 = np.zeros((nb_trials, 3))
    trials_col2[trials_class == TRIAL_L_CODE,] = TRIAL_L2_COLOR
    trials_col2[trials_class == TRIAL_R_CODE,] = TRIAL_R2_COLOR

    if trees_debug:
        print("Trials colors:")
        print(trials_col )

    # computing trials range
    trials_y_start = get_start_pos()[1] + TRACK_LENGTH * DIST_FROM_ENDPOINTS / 100.
    trials_y_stop = get_stop_pos()[1] - TRACK_LENGTH * DIST_FROM_ENDPOINTS / 100.

    # margin for the fishes until the end
    if (FISH_PER_TRIAL > 0):
        trials_y_stop -= (FISH_PER_TRIAL - 1) * FISH_INTERSPACE

    trials_space = float(trials_y_stop - trials_y_start) / (nb_trials - 1)

    if trees_debug:
        print("Y position of first trial:", trials_y_start)
        print("Y position of last trial:", trials_y_stop)
        print("inter trial space:", trials_space)

    # set Y pos
    trials_pos[0,1] = trials_y_start
    trials_pos[-1,1] = trials_y_stop
    trials_pos[1:nb_trials-1,1] = range(1,nb_trials-1)

    trials_pos[1:nb_trials-1,1] *= trials_space
    trials_pos[1:nb_trials-1,1] += trials_y_start
    
    # duplicate Y pos for second line
    trials_pos2 = np.array(trials_pos)

    # set X according to class
    trials_pos[trials_class == TRIAL_L_CODE,0] = TRACK_WIDTH * TRIAL_L_Y_POS // 100 + TREES_SHIFT
    trials_pos[trials_class == TRIAL_R_CODE,0] = TRACK_WIDTH * TRIAL_R_Y_POS // 100 + TREES_SHIFT

    trials_pos2[trials_class == TRIAL_L_CODE,0] = TRACK_WIDTH * TRIAL_L2_Y_POS // 100 + TREES_SHIFT
    trials_pos2[trials_class == TRIAL_R_CODE,0] = TRACK_WIDTH * TRIAL_R2_Y_POS // 100 + TREES_SHIFT

    if trees_debug:
        print("Trials positions:\n", trials_pos)
        print("Trials 2 positions:\n", trials_pos2)


    return trials_class, trials_col, trials_pos, trials_col2, trials_pos2

# format trials for trees  (fish + flags)
# return classes, colors, positions
# NB: float numpy arrays
def get_fishes():
    trials_class, trials_col, trials_pos, trials_col2, trials_pos2 = get_trials()
    nb_trials = TRIAL_L_NB + TRIAL_R_NB

    # two flags and how fish
    nb_items = FISH_PER_TRIAL + 2
    fishes_class = np.zeros(nb_trials*nb_items)
    fishes_col = np.zeros((nb_trials*nb_items,3))
    fishes_pos = np.zeros((nb_trials*nb_items, 2))
    # second line of fish
    fishes_col2 = np.array(fishes_col)
    fishes_pos2 = np.array(fishes_pos)


    for i in range (nb_trials):
        # set fish first
        k = i * (FISH_PER_TRIAL + 2) + 1
        # retrieve class/col
        fishes_class[k:k+FISH_PER_TRIAL] = trials_class[i]
        fishes_col[k:k+FISH_PER_TRIAL] = trials_col[i]
        fishes_col2[k:k+FISH_PER_TRIAL] = trials_col2[i]

        # position slightly more complicated, space fishes, shift because of start flag
        fishes_pos[k:k+FISH_PER_TRIAL] = trials_pos[i]
        fishes_pos[k,1] += FISH_FLAG_START_SPACE
        fishes_pos[k+1:k+FISH_PER_TRIAL,1] += FISH_INTERSPACE * np.array(range(1,FISH_PER_TRIAL)) + FISH_FLAG_START_SPACE
        fishes_pos2[k:k+FISH_PER_TRIAL] = trials_pos2[i]
        fishes_pos2[k,1] += FISH_FLAG_START_SPACE
        fishes_pos2[k+1:k+FISH_PER_TRIAL,1] += FISH_INTERSPACE * np.array(range(1,FISH_PER_TRIAL)) + FISH_FLAG_START_SPACE

        # set flags
        flag_start = i * (FISH_PER_TRIAL + 2)
        flag_stop = (i + 1) * (FISH_PER_TRIAL + 2) - 1 
        fishes_class[flag_start] = trials_class[i]
        fishes_class[flag_stop] = trials_class[i]
        fishes_col[flag_start] = FLAG_START_COL
        fishes_col[flag_stop] = FLAG_STOP_COL
        # position slightly more complicated, want to go along fish direction, NB: in X: slightly on the side for start, same as fish for stop
        if trials_class[i] == TRIAL_R_CODE:
          flag_start_pos_x = (TRACK_WIDTH + TREES_SHIFT)/2. - 1
        else:
          flag_start_pos_x = (TRACK_WIDTH + TREES_SHIFT)/2. + 1
        flag_stop_pos_x = trials_pos[i][0]
        fishes_pos[flag_start] = [flag_start_pos_x,trials_pos[i][1]]
        # most readable line of code ever
        fishes_pos[flag_stop] = [flag_stop_pos_x,trials_pos[i][1] + FISH_FLAG_START_SPACE + FISH_INTERSPACE * (FISH_PER_TRIAL - 1) + FISH_FLAG_STOP_SPACE]

    if trees_debug:
        print("Fishes class:\n", fishes_class)
        print("Fishes colors:\n", fishes_col)
        print("Fishes positions:\n", fishes_pos)
        print("Fishes 2 colors:\n", fishes_col2)
        print("Fishes 2 positions:\n", fishes_pos2)

    return fishes_class, fishes_col, fishes_pos, fishes_col2, fishes_pos2

# return a PIL image
def generate_trees():
    # init all black
    im = Image.new("RGB", (TRACK_WIDTH, TRACK_LENGTH))

    # put start and end
    start_pos = get_start_pos()
    stop_pos = get_stop_pos()
    
    if trees_debug:
        print("Start position:", start_pos)
        print("Stop position:", stop_pos)

    im.putpixel(start_pos, START_COL)
    im.putpixel(stop_pos, STOP_COL)

    fishes_class, fishes_col, fishes_pos, fishes_col2, fishes_pos2 = get_fishes()
    # convert to int the content
    fishes_pos = fishes_pos.astype(int)
    fishes_col = fishes_col.astype(int)
    fishes_pos2 = fishes_pos2.astype(int)
    fishes_col2 = fishes_col2.astype(int)
    for i in range(fishes_col.shape[0]):
        # for a happier putpixel, tuplization
        pos = tuple(fishes_pos[i])
        col = tuple(fishes_col[i].astype(int))
        im.putpixel(pos,col)
    for i in range(fishes_col2.shape[0]):
        # for a happier putpixel, tuplization
        pos2 = tuple(fishes_pos2[i])
        col2 = tuple(fishes_col2[i].astype(int))
        im.putpixel(pos2,col2)

    return im

if __name__ == "__main__":
    trees_debug = 1
    im_trees = generate_trees()
    im_trees.save("trees.png")

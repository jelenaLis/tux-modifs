
## General info for the track elev

# size of the wannabe track
TRACK_WIDTH=81
TRACK_LENGTH=3600
# with wall
TRACK_REAL_WIDTH=4

# start with a boost (length after departure, in pixels)
TRACK_SPEED_RAMP=0
TRACK_SPEED_RAMP_COLOR=(255,255,0)

# regular snow for background
TRACK_BASE_COLOR=(255,255,255)

# some rock to drive back tux in the middle more quickly color and position (in %)
# TRACK_ROCK_COLOR=(128,128,128)
TRACK_ROCK_COLOR=(255,255,255)
TRACK_ROCK_L_X_POS = 50 
TRACK_ROCK_R_X_POS = 20 

# some trees to make the course prettier
TREES_DEAD_COLOR=(255,96,0)
TREES_DEAD_L_X_POS = 50 
TREES_DEAD_R_X_POS = 40 

# gray scale, values for elevation map
BOTTOM_VALUE=0
TOP_VALUE=255

# how deep the bobsleigh track will be
BOB_RANGE = 40 

## General info for trees

# for one reason or another the objects in the trees pictures are off
TREES_SHIFT=1

# in % of the track length, position of endpoints
START_Y_POS = 1
STOP_Y_POS = 99 
# corresponding color
START_COL = (128, 128, 0)
STOP_COL = (255, 255, 0)

# how may trials for each class
TRIAL_L_NB = 20
TRIAL_R_NB = 20
# trials label
TRIAL_L_CODE = 0
TRIAL_R_CODE = 1
# object code for each class
# (28, 185, 204) # regular fish
# (255, 170, 0) # green fish
# (0, 255, 0) # red fish
# (188, 79, 105) # squid
TRIAL_L_COLOR = (188, 79, 105) # star
TRIAL_R_COLOR = (188, 79, 105) # star
# TRIAL_R_COLOR = (255, 170, 0) # green fish
# same for second line of fish
TRIAL_L2_COLOR = (28, 185, 204) # regular fish
TRIAL_R2_COLOR = (28, 185, 204) # regular fish
FISH_PER_TRIAL = 8
# in *pixels*, space between fishes of trial
FISH_INTERSPACE = 2
# horizontal position -- % of track (NB: inverted in file)
TRIAL_L_Y_POS = 52
TRIAL_R_Y_POS = 47
# same for second line of fish
TRIAL_L2_Y_POS = 51
TRIAL_R2_Y_POS = 49 
# in *pixels*, space between fishes and flags that will (eventually) set start and end
FISH_FLAG_START_SPACE = 10 
FISH_FLAG_STOP_SPACE = 8
# horizontal distance, in pixels
FISH_FLAG_HORIZ_SPACE = 2
FLAG_START_COL = (0, 0, 255)
FLAG_STOP_COL = (194, 40, 40)

# percentage of track's length, no man's land between start end first objects (+ last objects and end)
DIST_FROM_ENDPOINTS = 4

## Course info

COURSE_NAME="BCI course"
COURSE_AUTHOR="jfrey"
COURSE_DESC="Automatically generated with love for BCI experiment."

#COURSE_ANGLE=20
COURSE_ANGLE=23.5
COURSE_SCALE=20

TUX_SPEED=-10
TUX_MASS=100


# TUX3 course presets
# Format: (track length, left trials, right trials)

PRESETS = {
    "original":    (3600, 20, 20),
    "calibration": (3600, 20, 20),
    "short":       (1762, 10, 10),
}


def apply_preset(name):
    global TRACK_LENGTH, TRIAL_L_NB, TRIAL_R_NB

    TRACK_LENGTH, TRIAL_L_NB, TRIAL_R_NB = PRESETS[name]

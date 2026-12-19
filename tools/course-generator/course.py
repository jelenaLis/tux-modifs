#!/usr/bin/env python3

# generating course info

from config import *
from trees import get_start_pos
from trees import get_stop_pos

# distance between start and stop
def get_real_length():
    return get_stop_pos()[1] - get_start_pos()[1]

def get_infos():
    # NB: no shift for starting positing in here
    text = ''\
      'tux_course_name        "' + COURSE_NAME + '"\n'\
      'tux_course_author      "' + COURSE_AUTHOR  + '"\n'\
      'tux_course_description "' + COURSE_DESC + '"\n'\
      '\n'\
      'tux_course_dim         ' + str(TRACK_WIDTH) + ' ' + str(TRACK_LENGTH) + ' ' + str(TRACK_REAL_WIDTH) + ' ' + str(get_real_length()) + ' ;\n'\
      'tux_start_pt           ' + str(get_start_pos()[0] - TREES_SHIFT) + ' ' + str(get_start_pos()[1]) + '          ;\n'\
      'tux_angle              ' + str(COURSE_ANGLE) + '             ;\n'\
      'tux_speed              ' + str(TUX_SPEED) + '             ;\n'\
      'tux_mass               ' + str(TUX_MASS) + '             ;\n'\
      'tux_elev_scale         ' + str(COURSE_SCALE) +  '             ;\n'\
      'tux_base_height_value  255            ;\n'\
      'tux_elev               elev.png       ;\n'\
      'tux_terrain            terrain.png    ;\n'\
      'tux_theme_init         ppracer        ;\n'
      
    return text

if __name__ == "__main__":
    text = get_infos()
    print(text)
    text_file = open("course.tcl", "w")
    text_file.write(text)
    text_file.close()

# create_log_map.py
# Standalone script: reads outputs/dfw_session_log.csv and generates
# maps/dfw_logged_locations_map.html showing all logged sessions.
#
# Run from the project root:
#   python src/create_log_map.py

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from map_maker import create_log_map

if __name__ == "__main__":
    create_log_map()

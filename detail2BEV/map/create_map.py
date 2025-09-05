import numpy as np
from scenariogeneration import xodr


# Create Y-junction
junction = xodr.CommonJunctionCreator(100, "Y_junction")
# Create three roads for the Y-intersection
road1 = xodr.create_road([xodr.Line(50)], id=1, left_lanes=1, right_lanes=1)  # South-facing road
road2 = xodr.create_road([xodr.Line(50)], id=2, left_lanes=1, right_lanes=1)  # East-facing road
road3 = xodr.create_road([xodr.Line(50)], id=3, left_lanes=1, right_lanes=1)  # West-facing road

# Add roads to junction connections
junction.add_incoming_road_circular_geometry(road1, 10, 0, "predecessor")   # South-facing
junction.add_incoming_road_circular_geometry(road2, 10, 2*np.pi/3, "predecessor") # East-facing
junction.add_incoming_road_circular_geometry(road3, 10, 4*np.pi/3, "predecessor") # West-facing

# Add road connection relationships
junction.add_connection(2, 1)  # South-East connection
junction.add_connection(3, 1)  # South-West connection
junction.add_connection(2, 3)  # East-West connection

# Create OpenDRIVE object and add all elements
odr = xodr.OpenDrive('Y_junction')
odr.add_road(road1)
odr.add_road(road2)
odr.add_road(road3)
odr.add_junction_creator(junction)

# Adjust roads and lanes, write to file
odr.adjust_roads_and_lanes()
odr.write_xml("Y11.xodr")

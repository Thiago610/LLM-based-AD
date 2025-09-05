import numpy as np
from scenariogeneration import xodr

# Create roads for T-junction: all are straight, 2 lanes per direction, 3.5m width per lane, 50m length each
road1 = xodr.create_road([xodr.Line(50)], id=1, left_lanes=2, right_lanes=2, lane_width=3.5)
road2 = xodr.create_road([xodr.Line(50)], id=2, left_lanes=2, right_lanes=2, lane_width=3.5)
road3 = xodr.create_road([xodr.Line(50)], id=3, left_lanes=2, right_lanes=2, lane_width=3.5)

# Create T-junction (radius 10m, reasonable for city intersection)
junction = xodr.CommonJunctionCreator(10, "junction", startnum=100)

# Connect incoming roads to the junction using polar angles:
# road1: east-west (horizontal), heading 0 (east)
# road2: north-south (vertical, from north), heading π/2 (north)
# road3: south (vertical, from south), heading 3π/2 (south)
junction.add_incoming_road_circular_geometry(road1, 10, 0, "predecessor")         # East
junction.add_incoming_road_circular_geometry(road2, 10, np.pi/2, "predecessor")   # North
junction.add_incoming_road_circular_geometry(road3, 10, 3*np.pi/2, "predecessor") # South

# Connect the roads through the junction (all straight-through connections)
junction.add_connection(1, 2)
junction.add_connection(1, 3)
junction.add_connection(2, 3)

# All roads are flat, so no elevation needed

# Assemble into OpenDrive
odr = xodr.OpenDrive("")
odr.add_road(road1)
odr.add_road(road2)
odr.add_road(road3)
odr.add_junction_creator(junction)
odr.adjust_roads_and_lanes()
odr.write_xml("t_junction_scene.xodr")
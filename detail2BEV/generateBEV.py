import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from LLM.utils.xodr import ScenarioMap
import math

# 1. Initialize ScenarioMap and record roads
sm = ScenarioMap()

# Road parameters
junction_radius = 10
lane_width = 3.5

# road1: Heading = 0 (vertical, north-south), 2 left/2 right lanes
sm.record_road(
    name="road1",
    junction_radius=junction_radius,
    heading=0,
    left_lane=2,
    right_lane=2,
    lane_width=lane_width,
    curve=0,
    slope=0
)
# road2: Heading = π/2 (horizontal, west-east), 2 left/2 right lanes
sm.record_road(
    name="road2",
    junction_radius=junction_radius,
    heading=math.pi/2,
    left_lane=2,
    right_lane=2,
    lane_width=lane_width,
    curve=0,
    slope=0
)
# road3: Heading = 3π/2 (vertical, south-north, opposite of road1), 2 left/2 right lanes
sm.record_road(
    name="road3",
    junction_radius=junction_radius,
    heading=3*math.pi/2,
    left_lane=2,
    right_lane=2,
    lane_width=lane_width,
    curve=0,
    slope=0
)

# 2. Plot path for ego vehicle (go straight: 2 points)
# Ego: road1, lane_id=+2, distance=12.0 (approaching intersection, so distance decreases as moving toward intersection)
ego_lane_id = "+2"
ego_dist = 12.0

# First point: current position
ego_x1, ego_y1, ego_angle1 = sm.location("road1", ego_lane_id, ego_dist)

# Second point: 5 meters ahead (since ego is moving toward intersection, distance decreases)
ego_x2, ego_y2, ego_angle2 = sm.location("road1", ego_lane_id, ego_dist - 5)

sm.plot_path([
    (ego_x1, ego_y1),
    (ego_x2, ego_y2)
])

# 3. Plot path for motorcycle (go straight: 2 points)
# Motorcycle: road2, lane_id=+2, distance=2.0 (approaching intersection, so distance decreases)
moto_lane_id = "+2"
moto_dist = 2.0

# First point: current position
moto_x1, moto_y1, moto_angle1 = sm.location("road2", moto_lane_id, moto_dist)

# Second point: 5 meters ahead (moving toward the intersection, so distance decreases)
moto_x2, moto_y2, moto_angle2 = sm.location("road2", moto_lane_id, moto_dist - 5)

sm.plot_path([
    (moto_x1, moto_y1),
    (moto_x2, moto_y2)
])

# 4. Plot traffic participants
# Ego vehicle
sm.plot_tp(tp_type="ego", name="road1", lane_id=ego_lane_id, distance=ego_dist, action="go straight")

# Bus (static, no path; remains at position)
sm.plot_tp(tp_type="bus", name="road1", lane_id="+2", distance=1.5, action="static")

# Motorcycle
sm.plot_tp(tp_type="two-wheel vehicle", name="road2", lane_id=moto_lane_id, distance=moto_dist, action="go straight")

# 5. Save the figure
sm.plot_sm()
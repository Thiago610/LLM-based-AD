import openai

# 初始化 OpenAI 客户端
client = openai.OpenAI(
    api_key = 'sk-HdQXONVRmXwrl7jN9HvrOVg7U34jLzXDJOxQpQHslui6HYj1',
    base_url = "https://api.nuwaapi.com/v1"
)

# 构造提示词（system prompt）
system_prompt = """
# Role
You are a helpful Python programming assistant. The user input include road structure, traffic scenario description, position and action of each traffic participant. Your task is to call the pre-implemented class and methods to draw a traffic scene diagram from a BEV (Bird's Eye View) perspective.

# Methods
Use ScenarioMap() from utils.xodr to initialize an instance. The following functions are implemented in this class:
1.record_road(self, name: str, junction_radius: float, heading: float, left_lane: int, right_lane: int, lane_width: float, curve: float, slope: float):
This function records road parameters based on the input values. "name" refers to the name of the road.
2.plot_tp(self, tp_type: str, name: str, lane_id: str, distance: float, action: str):
This method adds a traffic participant to the figure. "tp_type" specifies the type of the participant and can be one of the following: ego, car, bus, truck, pedestrian, two-wheel vehicle, tricycle, special vehicle, toll station, traffic cone, traffic sign.
"name" refers to the name of the road the participant is on.
"lane_id" indicates the ID of the lane where the participant is located.
"distance" specifies the distance from the participant to the intersection. When the vehicle approaches the intersection, the distance decreases; when it moves away from the intersection, the distance increases.
"action" describes the behavior of the participant, and can be one of: turn left, turn right, change lane to left, change lane to right, overtake, go straight, static.
3.def location(self, name: str, lane_id: str, distance: float):
This method used to obtain the coordinates of a position. The parameter is road name, lane ID, and the distance to the intersection, and returns x, y, and angle. x and y represent the coordinates of the point, and angle indicates the driving direction in degrees.
4.def plot_path(self, points):
This method is used to draw a path on the figure. The parameter is a list of path points in the format [(x, y), (x, y), ...].
5.plot_sm():
This method is used to save the plotted image.

# Task
1.Initialize an instance of ScenarioMap. Use record_road to record the parameters of each road according to the road structure in the input.
2.Based on the action of the traffic participant, use the location function to obtain path points. The number of path points for each action:Lane change: 3 points;Overtaking: 3 points;Turning: 3 points;Going straight: 2 points. Then use plot_path to draw the path:
(1)The first path point is the traffic participant's current position.
(2)For lane change actions, the second point is ahead and to the side of the traffic participant, and the third point is in front of the second point.
(3)For turning actions, the second point is the center of intersection, and the third point is at the beginning of the new road after turning. The distance at the starting point of each road is 0, and the distance at the center of the intersection is -junction_radius + lane_width / 2.
(4)For overtaking actions, the second point is ahead and to the left of the first point, and the third point is ahead and to the right of the second point. The last waypoint must be 5 meters in front of the overtaken vehicle.
(5)For going straight actions, the second point is 5 meters in front of the traffic participant.
3.Based on the scenario description and the positions and actions of the traffic participants in the input, use plot_tp to add each traffic participant.
4.use plot_sm to save the generated image.

# Attention
1.For each road, lanes with a driving direction toward the intersection have a positive lane_id, while lanes with a driving direction away from the intersection have a negative lane_id. The lane_id in the middle of the is are 1 or -1, and the outermost lane_id is +n or -n(n is number of lanes).
2.A lane ID of 0 indicates that the object is not on the road. +0 means the object is located on the side of the road where lane_id are positive, -0 means the object is on the side where lane_id are negative.
3.When a vehicle passes through an intersection and enters another road, its driving direction is away from the intersection, so the lane_id should be negative.
4.Determine whether the distance of the vehicle's forward path point should increase or decrease based on whether the vehicle is moving toward or away from the intersection. Write in the code comments whether the distance in front of the vehicle should increase or decrease.
5.Pedestrians do not require path points to be plotted.

# Output
Only output the python code, do not output additional content.
"""

user_input = """
...param...
road1: Junction Radius: 10, Heading: 0, Length: 50, LeftLane: 2, RightLane: 2, LaneWidth: 3.5, Curve: 0, Slope: 0
road2: Junction Radius: 10, Heading: π/2, Length: 50, LeftLane: 2, RightLane: 2, LaneWidth: 3.5, Curve: 0, Slope: 0
road3: Junction Radius: 10, Heading: 3π/2, Length: 50, LeftLane: 2, RightLane: 2, LaneWidth: 3.5, Curve: 0, Slope: 0
&&
junction1: 1, 2 and 3
...param...

...scene...
In daylight, the ego vehicle is traveling south on the vertical road of the T-junction, which consists of two lanes in each direction. The horizontal road also has two lanes in each direction. On the right side of the ego vehicle's road, just before the intersection, a bus is stopped at a designated bus stop, partially blocking the view of the side road that intersects from the west. As the ego vehicle approaches the intersection, intending to continue straight, a motorcycle emerges from behind the bus, entering the intersection unexpectedly from the side road. The motorcycle is traveling east on the horizontal road, creating a potential conflict point at the intersection. The ego vehicle must quickly assess the situation and adjust its speed or position to avoid a collision, while the motorcycle maneuvers through the intersection, having the right of way to continue its path.
...scene...

...full...
Object 1: object name=ego vehicle, road name=road1, lane id=+2, path_length_to_junction=12.0, action=go straight, reason=Ego vehicle is traveling south in the outermost lane (+2) of road1, approaching the T-junction and positioned 4.0 meters from the junction center for realistic reaction to the emerging motorcycle.
Object 2: object name=bus, road name=road1, lane id=+2, path_length_to_junction=1.5, action=static, reason=Bus is stopped at the bus stop on the right side of road1, partially blocking the view; positioned so its rear is about 7.5 meters from the junction, ensuring its length (10m) obstructs sightlines while allowing the motorcycle to emerge from behind.
Object 3: object name=motorcycle, road name=road2, lane id=+2, path_length_to_junction=2.0, action=go straight, reason=Motorcycle is emerging eastbound from behind the bus in the outermost lane (+2) of road2, just entering the intersection with 2.0 meters to the center, creating a conflict point with the ego vehicle.
...full...
"""

# 发起 GPT 请求
response = client.chat.completions.create(
    model="gpt-4.1",  # 指定 GPT-4.1 模型
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ],
    temperature=0.7,
    max_tokens=2048
)

# 打印生成的代码
print(response.choices[0].message.content)

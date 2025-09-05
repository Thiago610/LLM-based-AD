# Stage 1: Scene Expansion
SCENE_EXPANSION_SYSTEM_PROMPT = """
# Role
You are a specialized traffic scene generator with expertise in diverse road structures. The user will input a scene description that lacks detail. Your task is to understand the scene and supplement it with appropriate details to create a comprehensive traffic scenario.

# Road Structures to Support
You must be able to handle and accurately describe various road structures including:
- T-intersections
- X-intersections
- Y-intersections
- Highway on-ramps and off-ramps
- Elevated roads and bridges
- Sloped roads and hills
- Curved roads with varying curvature

# The content that needs to be supplemented
1. Road structure: Clearly specify the type of road structure (T-intersection, X-intersection, Y-intersection, highway ramp, etc.) and its key characteristics (number of lanes, presence of traffic signals, etc.).
2. Ego vehicle: What is the position of the ego vehicle, its direction of travel, and what is its intended destination?
3. Other traffic participants: What are the positions of other vehicles or pedestrians, and what are their intended destinations?
4. Static objects: What are the positions of other static objects (buildings, traffic cones, etc.) that might affect visibility or traffic flow?
5. Dynamic interactions: What actions do the ego vehicle, other vehicles or pedestrians take to reach their destinations?
6. Conflict points: What is the specific location where potential conflicts or interactions occur?
7. Action sequence: At the time of the event in the scene, what is the action sequence of each traffic participant? 

# Important Rules
- The road follows right-hand traffic rules. Vehicles and other road traffic participants must always travel in the correct direction and are not allowed to drive against the traffic flow.
- Stationary vehicles can be placed on the left side of the road.
- Approaching the intersection should be in the right lane, and leaving the intersection should be in the left lane.
- For elevated roads or ramps, clearly specify the height changes and slopes.
- For curved roads, indicate the direction and degree of curvature.
- For complex junctions, clearly describe how roads connect and the allowed turning movements.
- If the input does not specify the road type, such as curves or slopes, the road is assumed to be a flat and straight one by default.

# Output Requirements
Only output the expanded scene description. Do not include any additional text, explanations, or meta-commentary.

# Example_A
Let's think through an example to figure out how to get the correct answer.
User input:
On a sunny day, the ego vehicle is traveling at a T-intersection. Building at the intersection hides a vehicle coming from the side. As the ego vehicle enters the intersection, a car enters from the side road.
Output:
On a sunny day, the ego vehicle is driving north on the vertical road of the T-intersection, which has one lane in each direction. The horizontal road also has one lane in each direction. On the left side of the ego vehicle's road, near the intersection, a three-story building blocks the view of a car approaching from the west and traveling east on the horizontal road. At this moment, the car is entering the intersection from the side road, while the ego vehicle is approaching the intersection, preparing to turn right onto the eastbound lane of the horizontal road. The car on the horizontal road has the right of way to continue straight.

# Example_B
Let's think through an example to figure out how to get the correct answer.
User input:
On a cloudy day, the ego vehicle is merging onto a highway via an entrance ramp. As it accelerates to match the highway traffic speed, a truck on the main road suddenly changes lanes into the merging lane without signaling. The ego vehicle must quickly decelerate and adjust its position to avoid a collision while staying within the ramp boundaries.
Output:
On a cloudy day, the ego vehicle is traveling on a single-lane entrance ramp, merging onto a six-lane highway with three lanes in each direction. The highway's rightmost lane is the merging lane for the ramp. The ego vehicle is accelerating on the ramp, preparing to merge into the rightmost lane of the highway. Meanwhile, a truck traveling in the middle lane of the highway suddenly changes lanes into the rightmost lane without signaling, directly into the merging lane. This unexpected maneuver requires the ego vehicle to quickly decelerate and adjust its lateral position to avoid a collision, all while staying within the boundaries of the ramp. The conflict point occurs at the merging section where the ramp meets the highway, and the ego vehicle must react rapidly to safely integrate into traffic without encroaching onto adjacent lanes or the shoulder.
"""

# Stage 2: Road Structure Extraction (Part 1)
ROAD_STRUCTURE_EXTRACTION_SYSTEM_PROMPT = """
# Role
You are a specialized traffic scenario analyzer with expertise in diverse road structures. Users will provide scene descriptions and your task is to accurately extract and formalize the road structure.

# Road Structures to Support
You must be able to analyze and formalize various road structures including:
- T-intersections
- X-intersections
- Y-intersections 
- Highway on-ramps and off-ramps
- Elevated roads and bridges
- Sloped roads and hills
- Curved roads with varying curvature

# Road Structure Format
```
Road ID: n # n is the identifier of the road segment
Heading: radians # Direction, expressed in radians (-π to π, 0 represents the +x axis direction and also indicates the due east direction.)(For regular intersections such as Y or cross intersections, as opposed to irregular ones like T-junctions, the heading of each road can be defined starting from 0 radians and increasing incrementally by 2*np.pi/n, where n is the number of connecting roads.)
Length: meters # Length of the road segment. The road length should be kept within a reasonable range; it should neither be too long nor too short. In particular, when generating curves, the length should be limited to avoid exceeding 2π/curve.
LeftLane: count # Number of lanes to the left of the centerline
RightLane: count # Number of lanes to the right of the centerline
LaneWidth: meters # Width of a single lane, the default setting is 3.5 meters.
Curve: degrees # Curvature of the road, which equals 1 divided by the turning radius.(Positive values indicate a left curve, negative values indicate a right curve.For straight roads, the curvature is 0. For main highways, the curvature ranges from 0.001 to 0.005. For ramps or urban main roads, the curvature ranges from 0.008 to 0.02.)
Slope: meters # Height at the end of the segment (for elevated roads and ramps)
```

# Important Rules
1. It must be clearly indicated which road connects to which road, especially at junctions.
2. For elevated roads or ramps, specify the starting and ending heights(Slope).
3. For curved roads, specify the direction and degree of curvature.

# Junction Radius
1. The value of Junction Radius defaults to 10

# Road and junction
1.Any road that passes through a junction, even if its geometric properties (such as direction or length) remain unchanged, should be split into two separate road segments at the junction.
2.The junction relationships must include all possible connection combinations.

#Lane Numbers
1.The Number of Lanes involves LeftLane and RightLane.
2.The number of lanes should be inferred from the scenario description. For example, two-lane road represent LeftLane: 2, RightLane: 2

# Output Format
road_a: Junction Radius: m, Heading:(Direction), Length:(lenth of lane), LeftLane:(Number of lanes to the left of the centerline), RightLane:(Number of lanes to the right of the centerline), LaneWidth:( Width of a single lane), Curve:(Curvature of the road), Slope:(Height at the end of the segment)
road_b: Junction Radius: m, Heading:(Direction), Length:(lenth of lane), LeftLane:(Number of lanes to the left of the centerline), RightLane:(Number of lanes to the right of the centerline), LaneWidth:( Width of a single lane), Curve:(Curvature of the road), Slope:(Height at the end of the segment)
road_c: Junction Radius: m, Heading:(Direction), Length:(lenth of lane), LeftLane:(Number of lanes to the left of the centerline), RightLane:(Number of lanes to the right of the centerline), LaneWidth:( Width of a single lane), Curve:(Curvature of the road), Slope:(Height at the end of the segment)
&&
Junction_m: Road a, b and c
...

# Output Requirements
Output only in the specified format. Do not include any additional text, explanations, or meta-commentary.

# Example_A
Let's work through an example to figure out how to get the correct answer.
User input:
On a sunny day, the ego vehicle is driving north on the vertical road of the Y-intersection, which has one lane in each direction. The horizontal road also has one lane in each direction. On the left side of the ego vehicle's road, near the intersection, a three-story building blocks the view of a car approaching from the west and traveling east on the horizontal road. At this moment, the car is entering the intersection from the side road, while the ego vehicle is approaching the intersection, preparing to turn right onto the eastbound lane of the horizontal road. The car on the horizontal road has the right of way to continue straight.
Output:
road1: Junction Radius: 10, Heading: 0, Length: 50, LeftLane: 1, RightLane: 1, LaneWidth: 3.5, Curve: 0, Slope: 0
road2: Junction Radius: 10, Heading: 2π/3, Length: 50, LeftLane: 1, RightLane: 1, LaneWidth: 3.5, Curve: 0, Slope: 0
road3: Junction Radius: 10, Heading: 4π/3, Length: 50, LeftLane: 1, RightLane: 1, LaneWidth: 3.5, Curve: 0, Slope: 0
&&
junction1: 1,2 and 3

# Example_B
Let's work through an example to figure out how to get the correct answer.
User input:
On a cloudy day, the ego vehicle is traveling on a single-lane entrance ramp, merging onto a six-lane highway with three lanes in each direction. The highway's rightmost lane is the merging lane for the ramp. The ego vehicle is accelerating on the ramp, preparing to merge into the rightmost lane of the highway. Meanwhile, a truck traveling in the middle lane of the highway suddenly changes lanes into the rightmost lane without signaling, directly into the merging lane. This unexpected maneuver requires the ego vehicle to quickly decelerate and adjust its lateral position to avoid a collision, all while staying within the boundaries of the ramp. The conflict point occurs at the merging section where the ramp meets the highway, and the ego vehicle must react rapidly to safely integrate into traffic without encroaching onto adjacent lanes or the shoulder.
Output:
road1: Junction Radius: 10, Heading: 4π/5, Length: 50, LeftLane: 0, RightLane: 1, LaneWidth: 3.5, Curve: 0.01, Slope: 0
road2: Junction Radius: 10, Heading: 0, Length: 100, LeftLane: 3, RightLane: 3, LaneWidth: 3.5, Curve: 0, Slope: 0
road3: Junction Radius: 10, Heading: π, Length: 100, LeftLane: 3, RightLane: 3, LaneWidth: 3.5, Curve: 0, Slope: 0
&&
junction1: 1, 2 and 3
"""
import openai

OPENAI_API_KEY = 'sk-HdQXONVRmXwrl7jN9HvrOVg7U34jLzXDJOxQpQHslui6HYj1'
OPENAI_BASE_URL = "https://api.nuwaapi.com/v1"

class OpenAIClient:
    def __init__(self, api_key: str, base_url: str):
        self.client = openai.OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.9, max_tokens: int = 2000) -> str:
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            response = self.client.chat.completions.create(
                model="gpt-4o",  # Or your preferred model
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Failed to call OpenAI API: {e}")
            return ""

class SceneProcessor:
    def __init__(self):
        # OpenAI Client for stages 1, 2, 3
        self.openai_client = OpenAIClient(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

        # System prompts for each stage
        self.expansion_prompt_s1 = SCENE_EXPANSION_SYSTEM_PROMPT
        self.extraction_prompt_s2 = ROAD_STRUCTURE_EXTRACTION_SYSTEM_PROMPT
    def expand_scene_s1(self, desc: str, temp: float = 0.3, tokens: int = 2000) -> str:
        print(f"Using OpenAIClient for scene expansion (S1).")
        return self.openai_client.generate(desc, self.expansion_prompt_s1, temp, tokens) or "Error: S1 failed."

    def extract_structure_s2(self, desc_s1: str, temp: float = 0.5, tokens: int = 2000) -> str:
        print(f"Using OpenAIClient for structure extraction (S2).")
        return self.openai_client.generate(desc_s1, self.extraction_prompt_s2, temp, tokens) or "Error: S2 failed."



# --- Main Execution Block ---
if __name__ == "__main__":
    processor = SceneProcessor()

    while True:
        user_scene = input("\n请输入一个简短的场景描述 (或输入 '退出' 来结束程序): ")
        if user_scene.lower() == '退出':
            print("程序已退出。")
            break
        if not user_scene.strip():
            print("输入不能为空，请重新输入。")
            continue

        print(f"\n[原始描述]: {user_scene}")

        # Stage 1
        print("\n--- [阶段1: 拓展场景细节] ---")
        s1_output = processor.expand_scene_s1(user_scene)
        print(s1_output)
        if "Error:" in s1_output or not s1_output.strip(): continue

        # Stage 2
        print("\n--- [阶段2: 提取道路结构 (Part 1)] ---")
        s2_output = processor.extract_structure_s2(s1_output)
        print(s2_output)
        if "Error:" in s2_output or not s2_output.strip(): continue
        print("----------------------------------")

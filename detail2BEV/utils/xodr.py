import csv
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib.patches import FancyArrowPatch
from LLM.utils.util import location, map_point
import numpy as np
from scipy import ndimage


class ScenarioMap:
    def __init__(self, csvf="./map/track.csv"):
        with open(csvf) as f:
            reader = csv.reader(f, skipinitialspace=True)
            positions = list(reader)
        p1 = plt.figure(1)
        self.roads = {}
        self.ax = plt.gca()
        self.ax.set_facecolor('#939393')
        self.used_colors = set()
        ref_x, ref_y, lane_x, lane_y, border_x, border_y, lane_id_list = map_point(positions)
        # 绘制道路中心线
        for i in range(len(ref_x)):
            plt.plot(ref_x[i], ref_y[i], linewidth=0.3, color='yellow', linestyle='-')
        # 绘制车道线
        for i in range(len(lane_x)):
            lane_id = lane_id_list[i]
            same_side = [abs(x) for x in lane_id_list if x * lane_id > 0]
            max_abs = max(same_side) if same_side else abs(lane_id)
            if abs(lane_id) == max_abs:
                # 最外侧车道线
                plt.plot(lane_x[i], lane_y[i], linewidth=0.3, color='white', linestyle='-')
            else:
                # 内部车道线
                plt.plot(lane_x[i], lane_y[i], linewidth=0.2, color='white', linestyle='--')
        # 绘制道路边界
        for i in range(len(border_x)):
            plt.plot(border_x[i], border_y[i], linewidth=0.3, color='white', linestyle='-')

    def record_road(self, name, junction_radius, heading, left_lane, right_lane, lane_width, curve, slope):
        self.roads[name] = {
            "junction_radius": junction_radius,
            "heading": heading,
            "left_lane": left_lane,
            "right_lane": right_lane,
            "lane_width": lane_width,
            "curve": curve,
            "slope": slope,
        }
        if len(self.roads) == 1:
            self.roads[name]["heading"] = 0

    def plot_tp(self, tp_type, name, lane_id, distance, action=""):
        # if action == "overtake":
        #     offset_a = 30
        #     offset_x = - self.roads[name]["lane_width"] / 2
        # elif action == "left_lane_change" or action == "left_turn":
        #     offset_a = 30
        #     offset_x = 0
        # elif action == "right_lane_change" or action == "right_turn":
        #     offset_a = -30
        #     offset_x = 0
        # else:
        #     offset_a = 0
        #     offset_x = 0
        # x, y, angle = self.location(name, lane_id, distance, offset_x)
        # img = mpimg.imread(f'./image/{tp_type}.png')
        # img = ndimage.rotate(img, angle=angle + offset_a, reshape=True, mode='constant', cval=np.nan)
        x, y, angle = self.location(name, lane_id, distance)
        img = mpimg.imread(f'./image/icon/{tp_type}.png')
        img = ndimage.rotate(img, angle=angle, reshape=True, mode='constant', cval=np.nan)
        if tp_type == "bus" or tp_type == "truck" or tp_type == "special vehicle":
            zoom = 1 / 30
        elif tp_type == "car" or tp_type == "ego":
            zoom = 1 / 80
        elif tp_type == "pedestrian":
            zoom = 1 / 200
        else:
            zoom = 1 / 120

        imagebox = OffsetImage(img, zoom=zoom)
        ab = AnnotationBbox(imagebox, (x, y), frameon=False)
        self.ax.add_artist(ab)

    def plot_path(self, points):
        cmap = plt.cm.rainbow
        for i in range(100):
            color = cmap(np.random.rand())
            color_key = tuple(np.round(color[:3], 2))
            if color_key not in self.used_colors:
                self.used_colors.add(color_key)
                break
        for i in range(len(points) - 1):
            start = points[i]
            end = points[i + 1]
            arrow = FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=2, shrinkA=0, shrinkB=0.5,
                                    linestyle="--", color=color, linewidth=0.5)
            self.ax.add_patch(arrow)

    @staticmethod
    def plot_sm(save_path="scene.png"):
        plt.gca().set_aspect('equal', 'datalim')
        plt.savefig(save_path, dpi=800, bbox_inches='tight', pad_inches=0.1)

    def location(self, name, lane_id, distance, offset_x=0):
        x, y, angle = location(self.roads[name]["junction_radius"], self.roads[name]["heading"],
                               self.roads[name]["left_lane"], self.roads[name]["right_lane"], lane_id,
                               self.roads[name]["lane_width"], self.roads[name]["curve"], self.roads[name]["slope"],
                               distance, offset_x)
        first_road = next(iter(self.roads.items()))[1]
        x -= first_road["junction_radius"] * np.cos(first_road["heading"])
        y -= first_road["junction_radius"] * np.sin(first_road["heading"])
        return x, y, angle

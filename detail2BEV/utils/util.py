import math
import numpy as np


def shift_coords(xs, ys, cx, cy):
    return [x - cx for x in xs], [y - cy for y in ys]


def location(junction_radius, heading, left_lane, right_lane, lane_id, lane_width, curve, slope, distance, offset):
    # junction_radius = lane_width * (left_lane + right_lane) / 2
    x, y = 0, 0
    # -π - π to 0 - 2π
    heading = heading if heading >= 0 else np.pi - heading

    # 横向偏移
    if lane_id == "+0" or lane_id == "0":
        lane_count = right_lane + 0.5
    elif lane_id == "-0":
        lane_count = -left_lane - 0.5
    else:
        lane_count = int(lane_id)
        lane_count = lane_count - 0.5 if lane_count > 0 else lane_count + 0.5

    # object heading
    if lane_id == "+0" or lane_id == "0":
        obj_heading = (((heading - np.pi / 2 + 2 * np.pi) / np.pi) * 180) % 360
    elif lane_id == "-0":
        obj_heading = (((heading + np.pi / 2) / np.pi) * 180) % 360
    else:
        obj_heading = ((heading / np.pi) * 180) if lane_count < 0 else (((heading / np.pi) * 180 + 180) % 360)

    # 计算物体对应的道路中心的位置
    delta_theta = curve * distance
    obj_heading = obj_heading + (delta_theta * 180 / np.pi)
    x = x + junction_radius * np.cos(heading)
    y = y + junction_radius * np.sin(heading)
    if np.isclose(curve, 0):
        obj_x = x + distance * np.cos(heading)
        obj_y = y + distance * np.sin(heading)
    else:
        obj_x = x + (np.sin(heading + delta_theta) - np.sin(heading)) / curve
        obj_y = y + (np.cos(heading) - np.cos(heading + delta_theta)) / curve

    # 添加车道的横向偏移
    if lane_count > 0:
        obj_x = obj_x + (lane_count * lane_width + offset) * np.cos(heading + delta_theta + np.pi / 2)
        obj_y = obj_y + (lane_count * lane_width + offset) * np.sin(heading + delta_theta + np.pi / 2)
    else:
        obj_x = obj_x + (-lane_count * lane_width + offset) * np.cos(heading + delta_theta - np.pi / 2 + 2 * np.pi)
        obj_y = obj_y + (-lane_count * lane_width + offset) * np.sin(heading + delta_theta - np.pi / 2 + 2 * np.pi)
    obj_z = 0.1 + slope * distance

    return obj_x, obj_y, obj_heading
    

def map_point(positions):
    ref_x, ref_y, ref_z, ref_h = [], [], [], []
    lane_x, lane_y, lane_z, lane_h = [], [], [], []
    border_x, border_y, border_z, border_h = [], [], [], []
    lane_id_list = []

    for i in range(len(positions) + 1):
        if i < len(positions):
            pos = positions[i]
        # plot road id before going to next road
        if i == len(positions) or (pos[0] == 'lane' and i > 0 and current_lane_id == '0'):
            if current_lane_section == '0':
                index = int(len(ref_x[-1]) / 3.0)
                h = ref_h[-1][index]
        if i == len(positions):
            break
        if pos[0] == 'lane':
            current_road_id = pos[1]
            current_lane_section = pos[2]
            current_lane_id = pos[3]
            if pos[3] == '0':
                ltype = 'ref'
                ref_x.append([])
                ref_y.append([])
                ref_z.append([])
                ref_h.append([])
            elif pos[4] == 'no-driving':
                ltype = 'border'
                border_x.append([])
                border_y.append([])
                border_z.append([])
                border_h.append([])
            else:
                ltype = 'lane'
                lane_x.append([])
                lane_y.append([])
                lane_z.append([])
                lane_h.append([])
                lane_id_list.append(int(pos[3]))
        else:
            if ltype == 'ref':
                ref_x[-1].append(float(pos[0]))
                ref_y[-1].append(float(pos[1]))
                ref_z[-1].append(float(pos[2]))
                ref_h[-1].append(float(pos[3]))
            elif ltype == 'border':
                border_x[-1].append(float(pos[0]))
                border_y[-1].append(float(pos[1]))
                border_z[-1].append(float(pos[2]))
                border_h[-1].append(float(pos[3]))
            else:
                lane_x[-1].append(float(pos[0]))
                lane_y[-1].append(float(pos[1]))
                lane_z[-1].append(float(pos[2]))
                lane_h[-1].append(float(pos[3]))
    # # 平移地图中心到0, 0
    # all_x = []
    # all_y = []
    # for xs in ref_x:
    #     all_x.extend(xs)
    # for ys in ref_y:
    #     all_y.extend(ys)
    # for xs in lane_x:
    #     all_x.extend(xs)
    # for ys in lane_y:
    #     all_y.extend(ys)
    # for xs in border_x:
    #     all_x.extend(xs)
    # for ys in border_y:
    #     all_y.extend(ys)
    # center_x = sum(all_x) / len(all_x)
    # center_y = sum(all_y) / len(all_y)
    # for i in range(len(ref_x)):
    #     ref_x[i], ref_y[i] = shift_coords(ref_x[i], ref_y[i], offset_x, offset_y)
    # for i in range(len(lane_x)):
    #     lane_x[i], lane_y[i] = shift_coords(lane_x[i], lane_y[i], offset_x, offset_y)
    # for i in range(len(border_x)):
    #     border_x[i], border_y[i] = shift_coords(border_x[i], border_y[i], offset_x, offset_y)
    return ref_x, ref_y, lane_x, lane_y, border_x, border_y, lane_id_list

import carla

try:
    print("================ Starting ================")

    client = carla.Client('localhost', 2000)
    client.set_timeout(5)

    xodr_path = 'urban_foggy_intersection.xodr'
    with open(xodr_path, encoding='utf-8') as od_file:
        data = od_file.read()
        vertex_distance = 2.0  # in meters
        max_road_length = 500.0  # in meters
        wall_height = 1      # in meters
        extra_width = 0      # in meters
        world = client.generate_opendrive_world(
            data, carla.OpendriveGenerationParameters(
                vertex_distance=vertex_distance,
                max_road_length=max_road_length,
                wall_height=wall_height,
                additional_width=extra_width,
                smooth_junctions=True,
                enable_mesh_visibility=True))
    print("the current world is:", world)
#
except Exception as e:
    print("Exception detected:", e)
finally:
    pass
    print("================ ending ================")

import sys
from S12 import SceneProcessor as S12SceneProcessor
from S34 import SceneProcessor as S34SceneProcessor

if __name__ == "__main__":
    s12_processor = S12SceneProcessor()
    s34_processor = S34SceneProcessor()

    while True:
        user_scene = input("\ninput a simple scenario (or input 'q' to end): ")
        if user_scene.lower() == 'q':
            print("already end")
            break
        if not user_scene.strip():
            print("input cant be empty")
            continue

        print(f"\n[original scenario]: {user_scene}")

        # Stage 1
        print("\n--- [stage 1] ---")
        s1_output = s12_processor.expand_scene_s1(user_scene)
        print(s1_output)
        if "Error:" in s1_output or not s1_output.strip():
            continue

        # Stage 2
        print("\n--- [stage 2] ---")
        s2_output = s12_processor.extract_structure_s2(s1_output)
        print(s2_output)
        if "Error:" in s2_output or not s2_output.strip():
            continue

        while True:
            proceed = input("\ninput '34' to go on: ").strip()
            if proceed == "34":
                break
            else:
                print("cancel")
                continue

        # Stage 3
        print("\n--- [stage 3] ---")
        s3_output = s34_processor.infer_position_s3(s1_output, s2_output)
        print(s3_output)
        if "Error:" in s3_output or not s3_output.strip():
            continue

        # Stage 4
        print("\n--- [stage 4] ---")
        s4_output = s34_processor.generate_xodr_s4(s1_output, s2_output, s3_output)
        print(s4_output)
        print("----------------------------------")



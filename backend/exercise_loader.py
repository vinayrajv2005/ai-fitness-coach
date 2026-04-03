import os
import pandas as pd

def load_exercise_data(data_folder="data"):
    exercises = {}
    for file in os.listdir(data_folder):
        if file.endswith("_data.csv"):
            name = file.replace("_data.csv", "")
            df = pd.read_csv(os.path.join(data_folder, file))

            # Calculate mean ± std ± 10° buffer dynamically
            ranges = {}
            for joint in ["left_elbow", "right_elbow", "left_knee", "right_knee"]:
                if joint in df.columns:
                    values = df[joint][df[joint] > 0]  # ignore zeroes
                    if len(values) == 0:
                        continue
                    mean = values.mean()
                    std = values.std() if values.std() > 0 else 5
                    ranges[joint] = (mean - std - 10, mean + std + 10)
            exercises[name] = ranges
    return exercises

if __name__ == "__main__":
    exercises = load_exercise_data()
    print("✅ Loaded exercise ranges:")
    for name, ranges in exercises.items():
        print(name, ranges)

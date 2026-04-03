import cv2
import mediapipe as mp
import csv
import os
import math

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

os.makedirs("data", exist_ok=True)

exercise_name = input("Enter exercise name (e.g. squat, pushup, bicep_curl): ").strip().lower()
filename = f"data/{exercise_name}_data.csv"

csv_file = open(filename, mode="w", newline="")
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["frame", "left_elbow", "right_elbow", "left_knee", "right_knee"])

cap = cv2.VideoCapture(0)
frame_count = 0

def get_angle(a, b, c, landmarks):
    ax, ay = landmarks[a].x, landmarks[a].y
    bx, by = landmarks[b].x, landmarks[b].y
    cx, cy = landmarks[c].x, landmarks[c].y
    ab = (ax - bx, ay - by)
    cb = (cx - bx, cy - by)
    dot = ab[0]*cb[0] + ab[1]*cb[1]
    ab_len = (ab[0]**2 + ab[1]**2)**0.5
    cb_len = (cb[0]**2 + cb[1]**2)**0.5
    if ab_len * cb_len == 0:
        return 0
    return int(math.degrees(math.acos(dot / (ab_len * cb_len))))

print("\n📹 Starting data collection...")
print("Press 'q' to stop recording.\n")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark
        left_elbow = get_angle(mp_pose.PoseLandmark.LEFT_SHOULDER.value,
                               mp_pose.PoseLandmark.LEFT_ELBOW.value,
                               mp_pose.PoseLandmark.LEFT_WRIST.value, landmarks)
        right_elbow = get_angle(mp_pose.PoseLandmark.RIGHT_SHOULDER.value,
                                mp_pose.PoseLandmark.RIGHT_ELBOW.value,
                                mp_pose.PoseLandmark.RIGHT_WRIST.value, landmarks)
        left_knee = get_angle(mp_pose.PoseLandmark.LEFT_HIP.value,
                              mp_pose.PoseLandmark.LEFT_KNEE.value,
                              mp_pose.PoseLandmark.LEFT_ANKLE.value, landmarks)
        right_knee = get_angle(mp_pose.PoseLandmark.RIGHT_HIP.value,
                               mp_pose.PoseLandmark.RIGHT_KNEE.value,
                               mp_pose.PoseLandmark.RIGHT_ANKLE.value, landmarks)
        csv_writer.writerow([frame_count, left_elbow, right_elbow, left_knee, right_knee])
        mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    cv2.imshow(f"Recording {exercise_name}", frame)
    frame_count += 1

    if cv2.waitKey(10) & 0xFF == ord('q'):
        print("\n🛑 Recording stopped by user.")
        break

cap.release()
csv_file.close()
cv2.destroyAllWindows()

print(f"✅ Data saved: {filename}")
print(f"🧾 Total frames: {frame_count}")

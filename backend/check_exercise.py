import cv2
import mediapipe as mp
import math
import pygame
import signal
import sys
import time
import requests

# -----------------------
# CONFIG
# -----------------------
REPS_API_URL = "http://127.0.0.1:5001/api/reps"
pygame.mixer.init()

# -----------------------
# POSE SETUP
# -----------------------
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

# -----------------------
# UTILS
# -----------------------
def play_sound(file):
    try:
        pygame.mixer.music.load(file)
        pygame.mixer.music.play()
    except:
        pass


def post_reps(user_id, exercise, correct, incorrect):
    payload = {
        "user_id": str(user_id),
        "exercise": exercise,
        "correct": int(correct),
        "incorrect": int(incorrect),
        "timestamp": time.time()
    }
    try:
        requests.post(REPS_API_URL, json=payload, timeout=1.0)
    except:
        pass


def angle(a, b, c, lm):
    ax, ay = lm[a].x, lm[a].y
    bx, by = lm[b].x, lm[b].y
    cx, cy = lm[c].x, lm[c].y

    ab = (ax - bx, ay - by)
    cb = (cx - bx, cy - by)

    dot = ab[0] * cb[0] + ab[1] * cb[1]
    ab_len = math.sqrt(ab[0]**2 + ab[1]**2)
    cb_len = math.sqrt(cb[0]**2 + cb[1]**2)

    if ab_len == 0 or cb_len == 0:
        return 0

    cosv = max(-1.0, min(1.0, dot / (ab_len * cb_len)))
    return math.degrees(math.acos(cosv))


# -----------------------
# SIGNAL HANDLER
# -----------------------
stop_flag = False
def signal_handler(sig, frame):
    global stop_flag
    stop_flag = True

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


# -----------------------
# MAIN
# -----------------------
def main():
    global stop_flag

    if len(sys.argv) < 2:
        print("Usage: python check_exercise.py <exercise> [user_id]")
        return

    exercise = sys.argv[1].lower()
    user_id = sys.argv[2] if len(sys.argv) > 2 else "0"

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found!")
        return

    stage = None
    reps = 0
    correct_reps = 0
    incorrect_reps = 0

    last_rep_time = 0
    REP_COOLDOWN = 0.6

    last_sent = 0
    SEND_INTERVAL = 2.0

    try:
        while cap.isOpened() and not stop_flag:
            ret, frame = cap.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb)

            rep_done = False
            correct_pose = True
            tips = ""

            if results.pose_landmarks:
                lm = results.pose_landmarks.landmark

                left_elbow = angle(mp_pose.PoseLandmark.LEFT_SHOULDER.value,
                                   mp_pose.PoseLandmark.LEFT_ELBOW.value,
                                   mp_pose.PoseLandmark.LEFT_WRIST.value, lm)

                right_elbow = angle(mp_pose.PoseLandmark.RIGHT_SHOULDER.value,
                                    mp_pose.PoseLandmark.RIGHT_ELBOW.value,
                                    mp_pose.PoseLandmark.RIGHT_WRIST.value, lm)

                left_knee = angle(mp_pose.PoseLandmark.LEFT_HIP.value,
                                  mp_pose.PoseLandmark.LEFT_KNEE.value,
                                  mp_pose.PoseLandmark.LEFT_ANKLE.value, lm)

                right_knee = angle(mp_pose.PoseLandmark.RIGHT_HIP.value,
                                   mp_pose.PoseLandmark.RIGHT_KNEE.value,
                                   mp_pose.PoseLandmark.RIGHT_ANKLE.value, lm)

                torso_angle = angle(mp_pose.PoseLandmark.LEFT_SHOULDER.value,
                                    mp_pose.PoseLandmark.LEFT_HIP.value,
                                    mp_pose.PoseLandmark.LEFT_KNEE.value, lm)

                now = time.time()

                # -----------------------
                # EXERCISE LOGIC
                # -----------------------

                if exercise == "squat":
                    if left_knee > 165 and right_knee > 165:
                        stage = "up"
                    elif left_knee < 95 and right_knee < 95 and stage == "up":
                        if now - last_rep_time > REP_COOLDOWN:
                            stage = "down"
                            rep_done = True
                            last_rep_time = now
                    if torso_angle < 140:
                        correct_pose = False
                        tips = "Keep your back straight"

                elif exercise == "pushup":
                    if left_elbow > 160 and right_elbow > 160:
                        stage = "up"
                    elif left_elbow < 85 and right_elbow < 85 and stage == "up":
                        if now - last_rep_time > REP_COOLDOWN:
                            stage = "down"
                            rep_done = True
                            last_rep_time = now

                    hipline = angle(mp_pose.PoseLandmark.LEFT_SHOULDER.value,
                                    mp_pose.PoseLandmark.LEFT_HIP.value,
                                    mp_pose.PoseLandmark.LEFT_ANKLE.value, lm)

                    if hipline < 165:
                        correct_pose = False
                        tips = "Keep your body straight"

                elif exercise == "bicep_curl":
                    if left_elbow > 160 and right_elbow > 160:
                        stage = "down"
                    elif left_elbow < 60 and right_elbow < 60 and stage == "down":
                        if now - last_rep_time > REP_COOLDOWN:
                            stage = "up"
                            rep_done = True
                            last_rep_time = now

                    shoulder_y = (lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y +
                                  lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y) / 2
                    hip_y = (lm[mp_pose.PoseLandmark.LEFT_HIP.value].y +
                             lm[mp_pose.PoseLandmark.RIGHT_HIP.value].y) / 2

                    if abs(shoulder_y - hip_y) > 0.05:
                        correct_pose = False
                        tips = "Don't swing your body"

                # -----------------------
                # REP COUNTING
                # -----------------------
                if rep_done:
                    reps += 1
                    if correct_pose:
                        correct_reps += 1
                        play_sound("ding.wav.mp3")
                    else:
                        incorrect_reps += 1
                        play_sound("buzz.wav.mp3")

                    if now - last_sent >= SEND_INTERVAL:
                        post_reps(user_id, exercise, correct_reps, incorrect_reps)
                        last_sent = now

                # -----------------------
                # OVERLAY
                # -----------------------
                status = "Correct" if correct_pose else "Incorrect"
                color = (0, 255, 0) if correct_pose else (0, 0, 255)

                cv2.putText(frame, f"Status: {status}", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)

                cv2.putText(frame, f"Reps: {reps}", (20, 80),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

                cv2.putText(frame, f"Correct: {correct_reps}", (20, 120),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

                cv2.putText(frame, f"Incorrect: {incorrect_reps}", (20, 155),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

                if tips:
                    cv2.putText(frame, f"Tip: {tips}", (20, 190),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

                mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            cv2.imshow("AI Exercise Tracker", frame)

            if cv2.waitKey(10) & 0xFF == ord('q'):
                stop_flag = True
                break

    finally:
        post_reps(user_id, exercise, correct_reps, incorrect_reps)
        cap.release()
        cv2.destroyAllWindows()
        pose.close()

        print("Session Over")
        print("Total Reps:", reps)
        print("Correct:", correct_reps)
        print("Incorrect:", incorrect_reps)


if __name__ == "__main__":
    main()

import cv2
import numpy as np
import mediapipe as mp

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

def analyze_pose(image_bytes):
    """
    Takes an image (in bytes) and returns analysis results like keypoints and posture feedback.
    """
    # Convert bytes to image
    np_img = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

    # Initialize Mediapipe Pose
    with mp_pose.Pose(static_image_mode=True, min_detection_confidence=0.5) as pose:
        results = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        if not results.pose_landmarks:
            return {"status": "no_person_detected"}

        # Extract key landmarks
        landmarks = {}
        for id, lm in enumerate(results.pose_landmarks.landmark):
            landmarks[id] = {"x": lm.x, "y": lm.y, "z": lm.z, "visibility": lm.visibility}

        # Optional: you can add posture evaluation logic here (e.g., for squats, planks)
        feedback = "Pose detected successfully"

        # Draw landmarks (optional visualization)
        annotated_image = frame.copy()
        mp_drawing.draw_landmarks(annotated_image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        return {
            "status": "pose_detected",
            "feedback": feedback,
            "keypoints": landmarks
        }

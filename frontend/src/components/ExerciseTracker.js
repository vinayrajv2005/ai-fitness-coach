import React, { useEffect, useRef } from "react";
import * as mp from "@mediapipe/pose";
import "@mediapipe/camera_utils";

function ExerciseTracker() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  useEffect(() => {
    const pose = new mp.Pose.Pose({
      locateFile: file => `https://cdn.jsdelivr.net/npm/@mediapipe/pose/${file}`,
    });

    pose.setOptions({
      modelComplexity: 1,
      smoothLandmarks: true,
      enableSegmentation: false,
      minDetectionConfidence: 0.5,
      minTrackingConfidence: 0.5,
    });

    pose.onResults(results => {
      const canvasCtx = canvasRef.current.getContext("2d");
      canvasCtx.clearRect(0, 0, canvasRef.current.width, canvasRef.current.height);
      canvasCtx.drawImage(results.image, 0, 0, canvasRef.current.width, canvasRef.current.height);
      mp.drawLandmarks(canvasCtx, results.poseLandmarks, mp.POSE_CONNECTIONS, { color: "lime", lineWidth: 3 });
    });

    const camera = new window.Camera(videoRef.current, {
      onFrame: async () => { await pose.send({ image: videoRef.current }); },
      width: 640,
      height: 480,
    });
    camera.start();
  }, []);

  return (
    <div className="tracker-card">
      <h3>Exercise Tracker (Pose Detection)</h3>
      <video ref={videoRef} style={{ display: "none" }}></video>
      <canvas ref={canvasRef} width="640" height="480" className="pose-canvas"></canvas>
    </div>
  );
}

export default ExerciseTracker;

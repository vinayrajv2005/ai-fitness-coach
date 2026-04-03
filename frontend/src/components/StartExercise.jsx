// src/components/StartExercise.js
import React, { useState } from "react";
import API from "../api";

const StartExercise = () => {
  const [exercise, setExercise] = useState("Pushups");
  const [message, setMessage] = useState("");
  const [running, setRunning] = useState(false);

  const token = localStorage.getItem("token");
  const config = { headers: { Authorization: `Bearer ${token}` } };

  // Map frontend names to backend names
  const exerciseMap = {
    Pushups: "pushup",
    Squats: "squat",
    Plank: "plank",
    "Bicep Curl": "bicep_curl"
  };

  const handleStart = async () => {
    if (running) return setMessage("An exercise is already running!");

    try {
      const backendExercise = exerciseMap[exercise];
      const res = await API.post("/api/start_exercise", { exercise: backendExercise }, config);
      setMessage(res.data.msg);
      setRunning(true);
    } catch (err) {
      console.error(err.response?.data || err.message);
      setMessage(err.response?.data?.msg || "Error starting exercise");
      setRunning(false);
    }
  };

  const handleStop = async () => {
    if (!running) return setMessage("No exercise is running!");
    
    try {
      const res = await API.post("/api/stop_exercise", {}, config);
      setMessage(res.data.msg);
      setRunning(false);
    } catch (err) {
      console.error(err.response?.data || err.message);
      setMessage(err.response?.data?.msg || "Error stopping exercise");
    }
  };

  return (
    <div className="p-4 bg-gray-100 rounded shadow mb-6">
      <h2 className="font-bold text-xl mb-2">Start/Stop Exercise</h2>

      <select
        value={exercise}
        onChange={(e) => setExercise(e.target.value)}
        className="p-2 border rounded mr-2"
      >
        <option value="Pushups">Pushups</option>
        <option value="Squats">Squats</option>
        <option value="Plank">Plank</option>
        <option value="Bicep Curl">Bicep Curl</option>
      </select>

      <button
        onClick={handleStart}
        className="bg-green-500 text-white px-4 py-2 rounded mr-2 hover:bg-green-600"
      >
        Start
      </button>

      <button
        onClick={handleStop}
        className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600"
      >
        Stop
      </button>

      {message && <p className="mt-2 font-semibold">{message}</p>}
    </div>
  );
};

export default StartExercise;

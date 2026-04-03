// src/components/GraphTracking.jsx
import React, { useEffect, useState } from "react";
import axios from "axios";
import { Line, Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend);

const API_URL = "http://127.0.0.1:5001/api";

export default function GraphTracking() {
  const [history, setHistory] = useState([]);
  const token = localStorage.getItem("token");

  useEffect(() => {
    if (!token) return;
    const config = { headers: { Authorization: `Bearer ${token}` } };
    axios.get(`${API_URL}/workout_history`, config)
      .then(res => setHistory(res.data || []))
      .catch(err => console.error(err));
  }, [token]);

  // prepare series
  const labels = history.map(h => {
    // show date/time short
    const d = h.started_at ? new Date(h.started_at) : new Date();
    return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")} ${String(d.getHours()).padStart(2,"0")}:${String(d.getMinutes()).padStart(2,"0")}`;
  });

  const correctData = history.map(h => h.correct || 0);
  const incorrectData = history.map(h => h.incorrect || 0);

  // exercise breakdown
  const exerciseCounts = {};
  history.forEach(h => {
    const ex = h.summary?.match(/Correct: (\d+)/) ? h.exercise : h.exercise;
    exerciseCounts[ex] = exerciseCounts[ex] ? exerciseCounts[ex] + (h.correct || 0) : (h.correct || 0);
  });

  const exerciseLabels = Object.keys(exerciseCounts);
  const exerciseValues = exerciseLabels.map(k => exerciseCounts[k]);

  const correctLine = {
    labels,
    datasets: [{
      label: "Correct reps",
      data: correctData,
      borderColor: "#10b981",
      tension: 0.3,
      fill: false
    }]
  };

  const incorrectLine = {
    labels,
    datasets: [{
      label: "Incorrect reps",
      data: incorrectData,
      borderColor: "#ef4444",
      tension: 0.3,
      fill: false
    }]
  };

  const barData = {
    labels: exerciseLabels,
    datasets: [{
      label: "Total correct reps by exercise",
      data: exerciseValues,
      backgroundColor: "#3b82f6"
    }]
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Progress — Correct vs Incorrect</h2>

      <div className="mb-6 p-4 bg-white rounded shadow">
        <h3 className="font-semibold mb-2">Correct reps over time</h3>
        {history.length ? <Line data={correctLine} /> : <p>No history yet.</p>}
      </div>

      <div className="mb-6 p-4 bg-white rounded shadow">
        <h3 className="font-semibold mb-2">Incorrect reps over time</h3>
        {history.length ? <Line data={incorrectLine} /> : <p>No history yet.</p>}
      </div>

      <div className="mb-6 p-4 bg-white rounded shadow">
        <h3 className="font-semibold mb-2">By exercise (total correct reps)</h3>
        {exerciseLabels.length ? <Bar data={barData} /> : <p>No data yet.</p>}
      </div>
    </div>
  );
}

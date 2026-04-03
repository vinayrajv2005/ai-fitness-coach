// src/components/Progress.js
import React, { useState, useEffect } from "react";
import axios from "axios";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const Progress = () => {
  const [history, setHistory] = useState([]);
  const [selectedExercise, setSelectedExercise] = useState("");

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const token = localStorage.getItem("token"); // assuming JWT stored here
      const res = await axios.get("http://localhost:5001/api/workout_history", {
        headers: { Authorization: `Bearer ${token}` },
      });
      setHistory(res.data);
      if (res.data.length > 0) setSelectedExercise(res.data[0].exercise_name);
    } catch (err) {
      console.error(err);
    }
  };

  const exercises = [...new Set(history.map(h => h.exercise_name))]; // unique exercise names

  // filter data by selected exercise
  const filteredData = history.filter(h => h.exercise_name === selectedExercise);

  const chartData = {
    labels: filteredData.map(d => d.started_at),
    datasets: [
      {
        label: "Correct Reps",
        data: filteredData.map(d => d.correct),
        borderColor: "green",
        backgroundColor: "rgba(0,255,0,0.2)",
        tension: 0.3
      },
      {
        label: "Incorrect Reps",
        data: filteredData.map(d => d.incorrect),
        borderColor: "red",
        backgroundColor: "rgba(255,0,0,0.2)",
        tension: 0.3
      }
    ]
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { position: "top" },
      title: { display: true, text: `Progress for ${selectedExercise}` }
    },
    scales: {
      x: { title: { display: true, text: "Date/Time" } },
      y: { title: { display: true, text: "Reps" }, beginAtZero: true }
    }
  };

  return (
    <div style={{ maxWidth: "800px", margin: "0 auto" }}>
      <h2>Workout Progress</h2>

      {exercises.length > 0 ? (
        <>
          <label>
            Select Exercise:{" "}
            <select
              value={selectedExercise}
              onChange={e => setSelectedExercise(e.target.value)}
            >
              {exercises.map((ex, idx) => (
                <option key={idx} value={ex}>{ex}</option>
              ))}
            </select>
          </label>

          <Line data={chartData} options={options} />
        </>
      ) : (
        <p>No workout data yet. Start an exercise to see progress.</p>
      )}
    </div>
  );
};

export default Progress;

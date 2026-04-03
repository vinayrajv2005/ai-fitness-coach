// src/components/Dashboard.js
import React, { useState, useEffect, useRef } from "react";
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
import { useNavigate } from "react-router-dom";
import StartExercise from "../components/StartExercise";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const API_URL = "http://127.0.0.1:5001/api";

function WeightForm({ token, onWeightAdded }) {
  const [weight, setWeight] = useState("");
  const [date, setDate] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!weight || !date) return alert("Weight and date are required");

    const config = { headers: { Authorization: `Bearer ${token}` } };
    axios.post(`${API_URL}/weights`, { weight, date }, config)
      .then(res => {
        alert(res.data.msg);
        setWeight(""); setDate("");
        onWeightAdded();
      })
      .catch(err => console.log(err));
  };

  return (
    <form onSubmit={handleSubmit} className="mb-6 p-4 bg-gray-100 rounded shadow">
      <h2 className="font-bold text-xl mb-2">Log Your Weight</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <input type="number" placeholder="Weight (kg)" value={weight} onChange={e => setWeight(e.target.value)} className="p-2 border rounded" required />
        <input type="date" value={date} onChange={e => setDate(e.target.value)} className="p-2 border rounded" required />
      </div>
      <button type="submit" className="mt-4 bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600">
        Add Weight
      </button>
    </form>
  );
}

function WorkoutForm({ token, onWorkoutAdded }) {
  const [exercise, setExercise] = useState("");
  const [reps, setReps] = useState("");
  const [duration, setDuration] = useState("");
  const [calories, setCalories] = useState("");
  const [date, setDate] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!exercise || !date) return alert("Exercise and date are required");

    const config = { headers: { Authorization: `Bearer ${token}` } };
    axios.post(`${API_URL}/sessions`, { exercise, reps, duration, calories, date }, config)
      .then(res => {
        alert(res.data.msg);
        setExercise(""); setReps(""); setDuration(""); setCalories(""); setDate("");
        onWorkoutAdded();
      })
      .catch(err => console.log(err));
  };

  return (
    <form onSubmit={handleSubmit} className="mb-6 p-4 bg-gray-100 rounded shadow">
      <h2 className="font-bold text-xl mb-2">Log a Workout</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <input type="text" placeholder="Exercise" value={exercise} onChange={e => setExercise(e.target.value)} className="p-2 border rounded" required />
        <input type="number" placeholder="Reps" value={reps} onChange={e => setReps(e.target.value)} className="p-2 border rounded" />
        <input type="number" placeholder="Duration (min)" value={duration} onChange={e => setDuration(e.target.value)} className="p-2 border rounded" />
        <input type="number" placeholder="Calories" value={calories} onChange={e => setCalories(e.target.value)} className="p-2 border rounded" />
        <input type="date" value={date} onChange={e => setDate(e.target.value)} className="p-2 border rounded" required />
      </div>
      <button type="submit" className="mt-4 bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600">
        Add Workout
      </button>
    </form>
  );
}

function Dashboard() {
  const navigate = useNavigate();
  const [userInfo, setUserInfo] = useState({});
  const [weights, setWeights] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [badges, setBadges] = useState([]);
  const token = localStorage.getItem("token");

  const [repHistory, setRepHistory] = useState([]);
  const pollingRef = useRef(null);

  const fetchData = () => {
    if (!token) return;
    const config = { headers: { Authorization: `Bearer ${token}` } };
    axios.get(`${API_URL}/me`, config).then(res => setUserInfo(res.data)).catch(err => console.log(err));
    axios.get(`${API_URL}/weights`, config).then(res => setWeights(res.data)).catch(err => console.log(err));
    axios.get(`${API_URL}/sessions`, config).then(res => setSessions(res.data)).catch(err => console.log(err));
    axios.get(`${API_URL}/badges`, config).then(res => setBadges(res.data)).catch(err => console.log(err));
  };

  useEffect(() => { fetchData(); }, [token]);

  const fetchReps = async () => {
    try {
      const config = token ? { headers: { Authorization: `Bearer ${token}` } } : {};
      const res = await axios.get(`${API_URL}/reps`, config);
      const { correct = 0, incorrect = 0, updated_at = Date.now(), exercise = null } = res.data || {};

      let ts = updated_at;
      if (ts > 1e12) ts = Math.floor(ts / 1000);

      setRepHistory(prev => {
        const last = prev[prev.length - 1];
        // Only add if it's a new exercise or values changed
        if (last && last.correct === correct && last.incorrect === incorrect && last.exercise === exercise) {
          return prev; // no change
        }
        const newArr = [...prev, { ts, correct, incorrect, exercise }];
        if (newArr.length > 60) newArr.shift();
        return newArr;
      });
    } catch (err) {
      console.log(err);
    }
  };

  useEffect(() => {
    fetchReps();
    pollingRef.current = setInterval(fetchReps, 2500);
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, [token]);

  const weightChartData = {
    labels: weights.map(w => w.date),
    datasets: [{
      label: "Weight (kg)",
      data: weights.map(w => w.weight),
      borderColor: "#3b82f6",
      backgroundColor: "#60a5fa",
      tension: 0.4
    }]
  };

  const weightChartOptions = {
    responsive: true,
    plugins: { legend: { labels: { color: "#ffffff" } } },
    scales: {
      x: { ticks: { color: "#ffffff" }, grid: { color: "rgba(255,255,255,0.3)" } },
      y: { ticks: { color: "#ffffff" }, grid: { color: "rgba(255,255,255,0.3)" } },
    },
  };

  // Per-exercise reps chart
  const exercisesMap = {};
  repHistory.forEach(r => {
    if (!r.exercise) return;
    if (!exercisesMap[r.exercise]) exercisesMap[r.exercise] = [];
    exercisesMap[r.exercise].push(r);
  });

  const allTimestamps = Array.from(new Set(repHistory.map(r => r.ts))).sort((a,b)=>a-b);
  const repLabelsByTime = allTimestamps.map(ts => {
    const d = new Date(ts * 1000);
    return `${d.getHours()}:${String(d.getMinutes()).padStart(2,"0")}:${String(d.getSeconds()).padStart(2,"0")}`;
  });

  const repChartDataByExercise = { labels: repLabelsByTime, datasets: [] };

  Object.entries(exercisesMap).forEach(([exercise, records]) => {
    const correctData = allTimestamps.map(ts => {
      const r = records.find(rec => rec.ts === ts);
      return r ? r.correct : null;
    });
    const incorrectData = allTimestamps.map(ts => {
      const r = records.find(rec => rec.ts === ts);
      return r ? r.incorrect : null;
    });
    const color = "#" + Math.floor(Math.random()*16777215).toString(16);
    repChartDataByExercise.datasets.push({
      label: `${exercise} — Correct`,
      data: correctData,
      borderColor: color,
      backgroundColor: "transparent",
      tension: 0.3,
      pointRadius: 3
    });
    repChartDataByExercise.datasets.push({
      label: `${exercise} — Incorrect`,
      data: incorrectData,
      borderColor: color,
      backgroundColor: "transparent",
      tension: 0.3,
      pointRadius: 3,
      borderDash: [5,5]
    });
  });

  const repChartOptions = {
    responsive: true,
    plugins: { legend: { labels: { color: "#ffffff" } } },
    scales: {
      x: { ticks: { color: "#ffffff" }, grid: { color: "rgba(255,255,255,0.3)" } },
      y: { ticks: { color: "#ffffff" }, grid: { color: "rgba(255,255,255,0.3)" } },
    },
  };

  const latest = repHistory.length ? repHistory[repHistory.length-1] : null;

  return (
    <div className="p-6 font-sans bg-gray-900 min-h-screen text-white">
      <h1 className="text-3xl font-bold mb-4">Welcome, {userInfo.username || "User"}!</h1>

      <div className="mb-6 flex items-center gap-4">
        <StartExercise token={token} />
        <button
          onClick={() => {
            const lastExercise = latest?.exercise || "";
            navigate("/progress", { state: { lastExercise } });
          }}
          className="ml-2 h-12 self-start bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700"
        >
          View Progress 📊
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="p-4 bg-blue-800 rounded shadow">
          <h2 className="font-bold text-lg">Latest Weight</h2>
          <p className="text-2xl">{weights.length ? weights[weights.length-1].weight : userInfo.weight_kg || "N/A"} kg</p>
        </div>
        <div className="p-4 bg-green-800 rounded shadow">
          <h2 className="font-bold text-lg">Goal</h2>
          <p className="text-2xl">{userInfo.goal || "N/A"}</p>
        </div>
        <div className="p-4 bg-yellow-800 rounded shadow">
          <h2 className="font-bold text-lg">Workouts Logged</h2>
          <p className="text-2xl">{sessions.length}</p>
        </div>
      </div>

      <WeightForm token={token} onWeightAdded={fetchData} />

      <div className="mb-6 p-4 bg-gray-800 rounded shadow">
        <h2 className="font-bold text-xl mb-2">Weight Progress</h2>
        {weights.length ? <Line data={weightChartData} options={weightChartOptions} /> : <p>No weight data yet.</p>}
      </div>

      <div className="mb-6 p-4 bg-gray-800 rounded shadow">
        <h2 className="font-bold text-xl mb-2">Live Reps — Correct vs Incorrect</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div className="p-3 bg-gray-700 rounded">
            <h3 className="font-semibold">Correct Reps</h3>
            <p className="text-2xl text-green-400">{latest ? latest.correct : 0}</p>
          </div>
          <div className="p-3 bg-gray-700 rounded">
            <h3 className="font-semibold">Incorrect Reps</h3>
            <p className="text-2xl text-red-400">{latest ? latest.incorrect : 0}</p>
          </div>
          <div className="p-3 bg-gray-700 rounded">
            <h3 className="font-semibold">Last update</h3>
            <p>{latest ? new Date(latest.ts * 1000).toLocaleTimeString() : "No data"}</p>
          </div>
        </div>
        {repHistory.length ? <Line data={repChartDataByExercise} options={repChartOptions} /> : <p>No rep data yet. Start an exercise to see live updates here.</p>}
      </div>

      <WorkoutForm token={token} onWorkoutAdded={fetchData} />

      <div className="mb-6 p-4 bg-gray-800 rounded shadow">
        <h2 className="font-bold text-xl mb-2">Workout Sessions</h2>
        {sessions.length ? (
          <table className="w-full border-collapse border border-gray-600 text-white">
            <thead>
              <tr>
                <th className="border p-2">Date</th>
                <th className="border p-2">Exercise</th>
                <th className="border p-2">Reps</th>
                <th className="border p-2">Calories</th>
                <th className="border p-2">Duration (min)</th>
              </tr>
            </thead>
            <tbody>
              {sessions.map((s, index) => (
                <tr key={index}>
                  <td className="border p-2">{s.date}</td>
                  <td className="border p-2">{s.exercise}</td>
                  <td className="border p-2">{s.reps}</td>
                  <td className="border p-2">{s.calories}</td>
                  <td className="border p-2">{s.duration}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : <p>No workout sessions logged yet.</p>}
      </div>

      <div className="p-4 bg-gray-800 rounded shadow">
        <h2 className="font-bold text-xl mb-2">Achievements</h2>
        <div className="flex flex-wrap gap-4">
          {badges.length ? badges.map((b, index) => (
            <div key={index} className="p-3 bg-purple-700 rounded shadow">{b.title} ({b.date})</div>
          )) : <p>No achievements yet.</p>}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

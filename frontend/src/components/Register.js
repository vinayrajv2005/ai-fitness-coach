// src/components/Register.js
import React, { useState } from "react";
import API from "../api";
import { useNavigate } from "react-router-dom";
import "../styles/auth.css";

function Register() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    age: "",
    height_cm: "",
    weight_kg: "",
    goal: "",
    health_issues: "",
    implants: "",
    gym_time: "",
  });
  const [loading, setLoading] = useState(false);

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const dataToSend = {
        username: form.name,
        email: form.email || null,
        password: form.password,
        age: form.age ? parseInt(form.age) : null,
        height_cm: form.height_cm ? parseFloat(form.height_cm) : null,
        weight_kg: form.weight_kg ? parseFloat(form.weight_kg) : null,
        goal: form.goal || null,
        health_issues: form.health_issues || null,
        implants: form.implants || null,
        gym_time: form.gym_time || null,
      };

      const res = await API.post("/register", dataToSend);
      alert(res.data.msg || "Registration successful!");
      navigate("/login");
    } catch (error) {
      alert(error.response?.data?.msg || "Registration failed!");
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  return (
    <div className="fg-auth-page">
      <div className="fg-auth-card neon">
        <h2>Create Account</h2>
        <p className="muted">Join FitnessGuru — track progress & level up</p>

        <form onSubmit={handleRegister} className="fg-form">
          {/* Name, Email & Password */}
          <input
            name="name"
            placeholder="Full Name"
            value={form.name}
            onChange={handleChange}
            required
          />
          <input
            type="email"
            name="email"
            placeholder="Email (optional)"
            value={form.email}
            onChange={handleChange}
          />
          <input
            type="password"
            name="password"
            placeholder="Password"
            value={form.password}
            onChange={handleChange}
            required
          />

          {/* Age & Height */}
          <div className="two-col">
            <div className="col">
              <input
                type="number"
                name="age"
                placeholder="Age"
                value={form.age}
                onChange={handleChange}
              />
            </div>
            <div className="col">
              <input
                type="number"
                step="0.1"
                name="height_cm"
                placeholder="Height (cm)"
                value={form.height_cm}
                onChange={handleChange}
              />
            </div>
          </div>

          {/* Weight & Goal */}
          <div className="two-col">
            <div className="col">
              <input
                type="number"
                step="0.1"
                name="weight_kg"
                placeholder="Weight (kg)"
                value={form.weight_kg}
                onChange={handleChange}
              />
            </div>
            <div className="col">
              <select
                name="goal"
                value={form.goal}
                onChange={handleChange}
                required
              >
                <option value="">Select Fitness Goal</option>
                <option value="slim">Slim</option>
                <option value="bulk">Bulk</option>
                <option value="maintain">Maintain</option>
              </select>
            </div>
          </div>

          {/* Gym Time */}
          <select
            name="gym_time"
            value={form.gym_time}
            onChange={handleChange}
            required
          >
            <option value="">Preferred Gym Time</option>
            <option value="morning">Morning</option>
            <option value="evening">Evening</option>
          </select>

          {/* Health Issues & Implants */}
          <textarea
            name="health_issues"
            placeholder="Health Issues"
            value={form.health_issues}
            onChange={handleChange}
          />
          <textarea
            name="implants"
            placeholder="Implants (if any)"
            value={form.implants}
            onChange={handleChange}
          />

          <button className="fg-btn" type="submit" disabled={loading}>
            {loading ? "Creating..." : "Register"}
          </button>
        </form>

        <p className="small">
          Already have an account?{" "}
          <span className="link" onClick={() => navigate("/login")}>
            Login
          </span>
        </p>
      </div>
    </div>
  );
}

export default Register;

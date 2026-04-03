// src/components/Login.js
import React, { useState } from "react";
import API from "../api";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import "../styles/auth.css";

function Login() {
  const [form, setForm] = useState({ username: "", password: "" });
  const navigate = useNavigate();
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e?.preventDefault();
    setLoading(true);
    try {
      const res = await API.post("/login", form);
      login(res.data.token, res.data.username);
      navigate("/dashboard");
    } catch (error) {
      alert(error.response?.data?.msg || "Login failed!");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fg-auth-page">
      <div className="fg-auth-card neon">
        <h2>Welcome Back</h2>
        <p className="muted">Sign in to continue to FitnessGuru</p>

        <form onSubmit={handleLogin} className="fg-form">
          <input type="text" name="username" placeholder="Username" value={form.username}
            onChange={e => setForm({ ...form, username: e.target.value })} required />
          <input type="password" name="password" placeholder="Password" value={form.password}
            onChange={e => setForm({ ...form, password: e.target.value })} required />
          <button type="submit" className="fg-btn" disabled={loading}>{loading ? "Signing in..." : "Login"}</button>
        </form>

        <p className="small">Don't have an account? <span className="link" onClick={() => navigate("/register")}>Create one</span></p>
      </div>
    </div>
  );
}

export default Login;

// src/components/Navbar.js
import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import "../styles/auth.css";

const Navbar = () => {
  const { token, logout } = useAuth();
  const nav = useNavigate();

  return (
    <nav className="fg-nav">
      <div className="fg-brand" onClick={() => nav("/")}>
        <div className="fg-logo"></div>
        <div>
          <div className="fg-title">FitnessGuru</div>
          <div className="fg-sub">AI Fitness Coach</div>
        </div>
      </div>

      <div className="fg-links">
        {token ? (
          <>
            <span className="fg-welcome">Welcome!</span>
            <button className="fg-btn ghost" onClick={logout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <Link className="fg-btn" to="/login">Login</Link>
            <Link className="fg-btn ghost" to="/register">Sign Up</Link>
          </>
        )}
      </div>
    </nav>
  );
};

export default Navbar;

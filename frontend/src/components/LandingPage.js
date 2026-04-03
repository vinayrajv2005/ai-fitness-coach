// src/components/LandingPage.js
import React from "react";
import { useNavigate } from "react-router-dom";
import "./../styles/auth.css";

const LandingPage = () => {
  const nav = useNavigate();

  return (
    <div
      className="fg-landing"
      style={{
        backgroundImage: "url('/images/hero.jpg')", // this works now
        backgroundSize: "cover",
        backgroundPosition: "center",
        backgroundRepeat: "no-repeat",
      }}
    >
      <div className="fg-hero-overlay" />
      <div className="fg-hero-inner">
        <div className="fg-hero-left">
          <h1 className="fg-hero-title">FitnessGuru</h1>
          <p className="fg-hero-sub">
            Train smarter with AI — track reps, get feedback, earn badges & level up.
          </p>
          <div className="fg-hero-cta">
            <button className="fg-btn" onClick={() => nav("/register")}>
              Get Started
            </button>
            <button className="fg-btn ghost" onClick={() => nav("/login")}>
              Sign In
            </button>
          </div>
        </div>

        <div className="fg-hero-right">
          <div className="fg-stat-card">
            <div className="stat-row">
              <div className="stat-value">XP</div>
              <div className="stat-num">1,420</div>
            </div>
            <div className="stat-row">
              <div className="stat-value">Level</div>
              <div className="stat-num">5</div>
            </div>
            <div className="stat-row">
              <div className="stat-value">Streak</div>
              <div className="stat-num">4d</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LandingPage;

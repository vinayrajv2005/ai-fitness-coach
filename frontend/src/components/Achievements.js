import React from "react";

function Achievements({ sessions }) {
  const badges = [];
  if (sessions >= 5) badges.push("🔥 5-Workout Streak");
  if (sessions >= 10) badges.push("💪 10-Workout Champion");
  if (sessions >= 20) badges.push("🏅 Fitness Master");

  return (
    <div className="badge-card">
      <h3>Achievements</h3>
      {badges.length ? badges.map(b => <div key={b} className="badge">{b}</div>) : <p>No badges yet!</p>}
    </div>
  );
}

export default Achievements;

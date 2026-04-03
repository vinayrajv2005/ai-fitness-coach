import React from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

function WeightChart({ data }) {
  return (
    <div className="chart-card">
      <h3>Weight Progress</h3>
      <Line
        data={{
          labels: data.map(d => d.date),
          datasets: [
            {
              label: "Weight (kg)",
              data: data.map(d => d.weight),
              borderColor: "rgb(75,192,192)",
              tension: 0.2,
            },
          ],
        }}
      />
    </div>
  );
}

export default WeightChart;

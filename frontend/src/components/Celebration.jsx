import { useEffect } from "react";

const colors = [
  "#f43f5e",
  "#f97316",
  "#eab308",
  "#22c55e",
  "#06b6d4",
  "#8b5cf6",
  "#ec4899",
];

export default function Celebration({ score, total, percentage, rank }) {
  useEffect(() => {
    const timeout = setTimeout(() => {
      document.querySelector(".quiz-celebration")?.classList.add("finished");
    }, 4500);

    return () => clearTimeout(timeout);
  }, []);

  return (
    <div className="quiz-celebration" role="status" aria-live="polite">
      <div className="celebration-cannon celebration-cannon-left">
        {Array.from({ length: 24 }, (_, i) => (
          <span
            key={`left-${i}`}
            style={{
              "--particle-color": colors[i % colors.length],
              "--particle-index": i,
            }}
          />
        ))}
      </div>

      <div className="celebration-cannon celebration-cannon-right">
        {Array.from({ length: 24 }, (_, i) => (
          <span
            key={`right-${i}`}
            style={{
              "--particle-color": colors[(i + 3) % colors.length],
              "--particle-index": i,
            }}
          />
        ))}
      </div>

      <div className="celebration-content">
        <div className="celebration-trophy" aria-hidden="true">
          🏆
        </div>

        <p className="celebration-eyebrow">YOU DID IT!</p>
        <h2>Quiz Completed!</h2>
        <p className="celebration-rank">{rank}</p>

        <div className="celebration-score">
          {score}/{total}
        </div>

        <p className="celebration-percentage">{percentage}% correct</p>

        <p className="celebration-message">
          Every question is a step forward. Keep learning!
        </p>
      </div>
    </div>
  );
}

import { useEffect, useState } from "react";
import Icon from "./Icons";
import DashboardCards from "./DashboardCards";
import { getQuizAnalytics } from "../api/quiz";

const actions = [
  ["chat", "chat", "AI Tutor", "Ask questions about your study materials."],
  ["upload", "upload", "Upload PDF", "Add your study documents."],
  [
    "quiz",
    "brain",
    "Create a Quiz",
    "Test your understanding with AI-generated questions.",
  ],
  [
    "documents",
    "folder",
    "My Documents",
    "Browse your uploaded study materials.",
  ],
];

export default function Home({ name, documents, quizzes, onNavigate, onAsk }) {
  const [text, setText] = useState("");
  const [analytics, setAnalytics] = useState(null);
  const [analyticsLoading, setAnalyticsLoading] = useState(true);
  const [analyticsError, setAnalyticsError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadAnalytics() {
      setAnalyticsLoading(true);
      setAnalyticsError("");

      try {
        const data = await getQuizAnalytics();

        if (!cancelled) {
          setAnalytics(data);
        }
      } catch (error) {
        if (!cancelled) {
          setAnalyticsError(error.message || "Could not load quiz analytics.");
        }
      } finally {
        if (!cancelled) {
          setAnalyticsLoading(false);
        }
      }
    }

    loadAnalytics();

    return () => {
      cancelled = true;
    };
  }, [quizzes]);

  function submit(event) {
    event.preventDefault();
    if (!text.trim()) return;
    onAsk(text.trim());
    setText("");
  }

  return (
    <div className="dash">
      <header className="greeting">
        <h2>Welcome back, {name}!</h2>
        <p className="muted">Your personal AI-powered study workspace.</p>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <h2 className="hero-title">
            <span className="hero-line hero-line-one">Learn smarter.</span>
            <span className="hero-line hero-line-two">Study deeper.</span>
          </h2>

          <p className="hero-description">
            Your personal AI study companion. Turn lecture notes into
            understanding, practice, and progress.
          </p>

          <div className="hero-points">
            <span>Understand</span>
            <i />
            <span>Practice</span>
            <i />
            <span>Improve</span>
          </div>

          <button
            className="btn hero-button"
            onClick={() => onNavigate("upload")}
          >
            <Icon name="upload" />
            Upload Study Material
          </button>
        </div>

        <span className="hero-art">
          <Icon name="cap" size={72} />
        </span>
      </section>

      <div className="actions">
        {actions.map(([id, icon, title, description]) => (
          <button
            key={id}
            className="panel action"
            onClick={() => onNavigate(id)}
          >
            <span className="logo">
              <Icon name={icon} />
            </span>
            <strong>{title}</strong>
            <small>{description}</small>
          </button>
        ))}
      </div>

      <form className="composer-box" onSubmit={submit}>
        <button
          type="button"
          className="attach"
          aria-label="Upload a PDF"
          title="Upload a PDF"
          onClick={() => onNavigate("upload")}
        >
          <Icon name="clip" />
        </button>

        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Ask anything about your study materials..."
          aria-label="Ask the AI tutor"
        />

        <button className="btn send" aria-label="Send" disabled={!text.trim()}>
          <Icon name="send" />
        </button>
      </form>

      <section className="panel analytics-panel">
        <div className="section-heading">
          <div>
            <h3>Learning Analytics</h3>
            <p className="muted">Your cumulative quiz performance.</p>
          </div>
          <Icon name="chart" size={24} />
        </div>

        {analyticsLoading ? (
          <p className="muted">Loading your learning analytics...</p>
        ) : analyticsError ? (
          <p className="muted" role="alert">
            {analyticsError}
          </p>
        ) : !analytics || analytics.total_quizzes === 0 ? (
          <p className="muted">
            Complete your first quiz to see your learning progress here.
          </p>
        ) : (
          <>
            <div className="analytics-grid">
              <div className="analytics-stat">
                <span className="muted">Completed Quizzes</span>
                <strong>{analytics.total_quizzes}</strong>
              </div>

              <div className="analytics-stat">
                <span className="muted">Average Score</span>
                <strong>{analytics.average_score}%</strong>
              </div>

              <div className="analytics-stat">
                <span className="muted">Strongest Topic</span>
                <strong>{analytics.strongest_topic?.topic || "N/A"}</strong>
                <small>{analytics.strongest_topic?.percentage ?? 0}%</small>
              </div>

              <div className="analytics-stat">
                <span className="muted">Needs Improvement</span>
                <strong>{analytics.weakest_topic?.topic || "N/A"}</strong>
                <small>{analytics.weakest_topic?.percentage ?? 0}%</small>
              </div>
            </div>

            <div className="analytics-trend">
              <h4>Recent Performance</h4>

              {analytics.performance_trend?.map((attempt) => (
                <div className="trend-item" key={attempt.quiz_id}>
                  <div className="trend-label">
                    <span>Quiz #{attempt.quiz_id}</span>
                    <strong>{attempt.percentage}%</strong>
                  </div>

                  <div className="trend-track">
                    <div
                      className="trend-fill"
                      style={{
                        width: `${Math.max(0, Math.min(100, attempt.percentage))}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </section>

      <DashboardCards
        documents={documents}
        quizzes={analytics?.total_quizzes ?? 0}
        onNavigate={onNavigate}
      />
    </div>
  );
}

import { useRef, useState } from "react";
import { generateQuiz, getQuiz, submitQuiz } from "../api/quiz";
import { Notice } from "./AuthLayout";
import { playSuccess, playAchievement, playError } from "../sound/sound";

import Celebration from "./Celebration";
const ranks = [
  [90, "Excellent"],
  [80, "Very Good"],
  [70, "Good"],
  [50, "Needs Improvement"],
  [0, "Keep Practicing"],
];

const statusStyles = { Strong: "strong", "Needs improvement": "weak" };

function TopicPerformance({ topics }) {
  return (
    <section className="quiz-card" aria-labelledby="topics-title">
      <h2 id="topics-title">Topic Performance</h2>
      {!Array.isArray(topics) || topics.length === 0 ? (
        <p className="muted">No topic analysis is available for this quiz.</p>
      ) : (
        <ul className="topics">
          {topics.map((t) => (
            <li key={t.topic} className={statusStyles[t.status] || "neutral"}>
              <div className="topic-row">
                <strong>{t.topic}</strong>
                <b>{t.percentage}%</b>
              </div>
              <div
                className="bar"
                role="progressbar"
                aria-label={`${t.topic} accuracy`}
                aria-valuemin="0"
                aria-valuemax="100"
                aria-valuenow={t.percentage}
              >
                <i style={{ width: `${t.percentage}%` }} />
              </div>
              <div className="topic-row">
                <span className="muted">
                  {t.correct_answers} of {t.total_questions} correct
                </span>
                <span className="badge">{t.status}</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default function QuizPanel({ onSubmitted }) {
  const [current, setCurrent] = useState(0);
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  const locked = useRef(false);
  const pendingId = useRef(null);

  async function run(action, task) {
    if (locked.current) return;

    locked.current = true;
    setBusy(action);
    setError("");

    try {
      await task();
    } catch (err) {
      setError(err.message);
      playError();
    } finally {
      locked.current = false;
      setBusy("");
    }
  }

  const generate = () =>
    run("generate", async () => {
      if (!pendingId.current) {
        const data = await generateQuiz();

        if (data?.quiz_id == null)
          throw new Error("The generate response has no quiz_id.");

        pendingId.current = data.quiz_id;
      }

      const loaded = await getQuiz(pendingId.current);

      pendingId.current = null;
      setQuiz(loaded);
      setAnswers({});
      setResult(null);
      setCurrent(0);
    });

  function submit(event) {
    event.preventDefault();

    if (result || answered !== total) return;

    run("submit", async () => {
      const submitted = await submitQuiz(quiz.quiz_id, answers);

      setResult(submitted);

      // A score of 90% or higher earns the achievement sound.
      if (submitted.percentage >= 90) {
        playAchievement();
      } else {
        playSuccess();
      }

      onSubmitted?.();
    });
  }

  const total = quiz?.questions.length || 0;
  const answered = Object.keys(answers).length;

  const generateButton = (
    <button type="button" className="btn" disabled={!!busy} onClick={generate}>
      {busy === "generate" ? "Generating quiz…" : "Generate Quiz"}
    </button>
  );

  if (!quiz) {
    return (
      <div className="column empty">
        <div className="quiz-card">
          <h2>Test your knowledge</h2>
          <p className="muted">
            Get five multiple-choice questions from your study material.
          </p>
          <div className="quiz-actions center">{generateButton}</div>
          <Notice>{error}</Notice>
        </div>
      </div>
    );
  }

  if (result) {
    const rank = ranks.find(([min]) => result.percentage >= min)[1];

    return (
      <div className="column quiz">
        <Celebration
          score={result.score}
          total={result.total_questions}
          percentage={result.percentage}
          rank={rank}
        />

        <div className="quiz-card score" role="status">
          <p className="muted">Quiz complete</p>
          <strong>
            {result.score}/{result.total_questions}
          </strong>
          <h2>{rank}</h2>
          <p className="muted">{result.percentage}% correct</p>
        </div>

        <TopicPerformance topics={result.topic_analysis} />

        {result.results.map((r) => {
          const q = quiz.questions[Number(r.question_id) - 1];

          return (
            <section
              key={r.question_id}
              className={`quiz-card review ${r.is_correct ? "correct" : "wrong"}`}
            >
              <b>
                Question {r.question_id}:{" "}
                {r.is_correct ? "✓ Correct" : "✗ Incorrect"}
              </b>

              <p>{q.question}</p>

              <p>
                Your answer: {r.submitted_answer}.{" "}
                {q.options[r.submitted_answer]}
              </p>

              {!r.is_correct && (
                <p>
                  Correct answer: {r.correct_answer}.{" "}
                  {q.options[r.correct_answer]}
                </p>
              )}

              <p className="explanation">{r.explanation}</p>
            </section>
          );
        })}

        <div className="quiz-actions center">
          <button type="button" className="btn" onClick={() => setQuiz(null)}>
            Back to quiz dashboard
          </button>
        </div>
      </div>
    );
  }

  const id = String(current + 1);
  const q = quiz.questions[current];
  const last = current === total - 1;

  return (
    <form className="column quiz" onSubmit={submit}>
      <div className="quiz-card">
        <p className="muted">
          Question {id} of {total} · {answered} answered
        </p>

        <progress value={current + 1} max={total} aria-label="Quiz progress" />

        <fieldset key={id} disabled={busy === "submit"}>
          <legend>{q.question}</legend>

          {["A", "B", "C", "D"].map((key) => (
            <label
              key={key}
              className={`option ${answers[id] === key ? "chosen" : ""}`}
            >
              <input
                type="radio"
                name={`q${id}`}
                checked={answers[id] === key}
                onChange={() => setAnswers({ ...answers, [id]: key })}
              />

              <span className="option-text">
                <b>{key}.</b> {q.options[key]}
              </span>
            </label>
          ))}
        </fieldset>

        <Notice>{error}</Notice>

        <div className="quiz-actions">
          <button
            type="button"
            className="btn secondary"
            disabled={current === 0 || !!busy}
            onClick={() => setCurrent(current - 1)}
          >
            Previous
          </button>

          {last ? (
            <button
              key="submit"
              className="btn"
              disabled={!!busy || answered !== total}
            >
              {busy === "submit" ? "Submitting…" : "Submit Quiz"}
            </button>
          ) : (
            <button
              key="next"
              type="button"
              className="btn"
              onClick={() => setCurrent(current + 1)}
            >
              Next
            </button>
          )}
        </div>

        {last && answered !== total && (
          <p className="muted">Answer all {total} questions to submit.</p>
        )}
      </div>
    </form>
  );
}

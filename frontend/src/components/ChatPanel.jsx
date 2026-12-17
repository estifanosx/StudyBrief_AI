import { useEffect, useRef, useState } from "react";
import { askAgent } from "../api/study";
import Icon from "./Icons";

const actions = [
  ["Summarize this PDF", "Summarize the main points of my uploaded PDF."],
  ["Create a Quiz"],
  ["Explain this Topic", "Using my documents, explain this topic simply: "],
  ["Find Key Concepts", "List the key concepts in my uploaded documents."],
];

export default function ChatPanel({ request, hasDocuments, onNavigate }) {
  const inputRef = useRef(null);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages, busy]);

  const add = (message) => setMessages((previous) => [...previous, message]);

  // Questions typed on the dashboard go through this same chat.
  const handled = useRef(null);
  useEffect(() => {
    if (!request || handled.current === request.id) return;
    handled.current = request.id;
    if (busy) setQuestion(request.text);
    else send(request.text);
  }, [request]);

  function ask(event) {
    event.preventDefault();
    if (question.trim() && !busy) send(question.trim());
  }

  async function send(text) {
    add({ role: "user", content: text });
    setQuestion("");
    setBusy(true);
    try {
      const data = await askAgent(text);
      add({
        role: "assistant",
        content: data?.answer || "No answer returned.",
      });
    } catch (err) {
      add({ role: "assistant", content: err.message, error: true });
    }
    setBusy(false);
  }

  return (
    <div className={`view chat ${messages.length ? "" : "fresh"}`}>
      <div className="messages" aria-live="polite">
        <div className="column">
          {messages.length === 0 && (
            <div className="empty">
              <span className="logo large">
                <Icon name="cap" size={38} />
              </span>
              <h2>Your AI Tutor</h2>
              <p className="muted">
                Ask a question or start with a suggestion.
              </p>
              {!hasDocuments && (
                <p className="muted">
                  No documents yet.{" "}
                  <button className="link" onClick={() => onNavigate("upload")}>
                    Upload your first PDF
                  </button>
                </p>
              )}
              <div className="suggestions">
                {actions.map(([label, prompt]) => (
                  <button
                    key={label}
                    className="btn secondary"
                    onClick={() => {
                      if (!prompt) return onNavigate("quiz");
                      setQuestion(prompt);
                      inputRef.current.focus();
                    }}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((m, i) => (
            <article
              key={i}
              className={`message ${m.role} ${m.error ? "error" : ""}`}
            >
              <strong>
                <span className="who">
                  <Icon name={m.role === "user" ? "user" : "spark"} size={14} />
                </span>
                {m.role === "user" ? "You" : "StudyBrief AI"}
              </strong>
              <p>{m.content}</p>
            </article>
          ))}
          {busy && (
            <p className="muted thinking" role="status">
              <i />
              <i />
              <i />
              StudyBrief AI is thinking…
            </p>
          )}
          <div ref={endRef} />
        </div>
      </div>
      <form className="composer column" onSubmit={ask}>
        <div className="composer-box">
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
            ref={inputRef}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask anything about your study materials..."
            aria-label="Your question"
            autoComplete="off"
          />
          <button
            className="btn send"
            aria-label="Send"
            disabled={busy || !question.trim()}
          >
            <Icon name="send" />
          </button>
        </div>
      </form>
    </div>
  );
}

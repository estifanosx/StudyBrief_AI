import { useEffect, useRef, useState } from "react";
import { askAgent } from "../api/study";
import Icon from "./Icons";

export default function ChatPanel() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages, busy]);

  const add = (message) => setMessages((previous) => [...previous, message]);

  async function ask(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;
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
    <>
      <div className="messages" aria-live="polite">
        <div className="column">
          {messages.length === 0 && (
            <div className="empty">
              <span className="logo large">
                <Icon name="spark" size={28} />
              </span>
              <h2>What are you studying?</h2>
              <p className="muted">
                StudyBrief AI answers from the PDFs you upload.
              </p>
              <div className="suggestions">
                {[
                  "Summarize the key ideas in my documents",
                  "Explain the hardest concept in my notes",
                  "Quote the main definitions in my PDFs",
                ].map((s) => (
                  <button
                    key={s}
                    className="btn secondary"
                    onClick={() => setQuestion(s)}
                  >
                    {s}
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
                {m.role === "assistant" && <Icon name="spark" size={14} />}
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
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about your documents"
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
    </>
  );
}

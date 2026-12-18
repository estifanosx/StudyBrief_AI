import { useEffect, useRef, useState } from "react";
import { askAgent } from "../api/study";
import Icon from "./Icons";
import useVoiceInput from "./useVoiceInput";
import useReadAloud from "./useReadAloud";
import ReadAloud from "./ReadAloud";
import { playSend, playError } from "../sound/sound";

const actions = [
  ["Summarize this PDF", "Summarize the main points of my uploaded PDF."],
  ["Create a Quiz"],
  ["Explain this Topic", "Using my documents, explain this topic simply: "],
  ["Find Key Concepts", "List the key concepts in my uploaded documents."],
];

export default function ChatPanel({
  active,
  request,
  hasDocuments,
  onNavigate,
}) {
  const inputRef = useRef(null);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  const voice = useVoiceInput(question, setQuestion);
  const reader = useReadAloud();

  useEffect(() => {
    if (!active) voice.cancel();
    if (!active) reader.stop();
  }, [active]);

  useEffect(() => {
    endRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest",
    });
  }, [messages, busy]);

  const add = (message) => setMessages((previous) => [...previous, message]);

 
  const handled = useRef(null);

  useEffect(() => {
    if (!request || handled.current === request.id) return;

    handled.current = request.id;

    if (busy) setQuestion(request.text);
    else send(request.text);
  }, [request]);

  function ask(event) {
    event.preventDefault();

    if (question.trim() && !busy) {
      send(question.trim());
    }
  }

  async function send(text) {
    voice.cancel();

    // Play a subtle sound when a question is submitted.
    playSend();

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
      // Play an error sound only when the request fails.
      playError();

      add({
        role: "assistant",
        content: err.message,
        error: true,
      });
    } finally {
      setBusy(false);
    }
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

              {m.role === "assistant" && !m.error && (
                <ReadAloud
                  id={i}
                  text={m.content}
                  reader={reader}
                  disabled={voice.listening}
                />
              )}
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
            readOnly={voice.listening}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask anything about your study materials..."
            aria-label="Your question"
            autoComplete="off"
          />

          <button
            type="button"
            className={`attach mic ${voice.listening ? "listening" : ""}`}
            disabled={!voice.supported}
            aria-pressed={voice.listening}
            aria-label={
              voice.listening ? "Stop voice input" : "Start voice input"
            }
            title={
              !voice.supported
                ? "Voice input isn’t supported in this browser"
                : voice.listening
                  ? "Stop voice input"
                  : "Ask by voice"
            }
            onClick={
              voice.listening
                ? voice.stop
                : () => {
                    reader.stop();
                    voice.start();
                  }
            }
          >
            <Icon name={voice.listening ? "stop" : "mic"} />
          </button>

          <button
            className="btn send"
            aria-label="Send"
            disabled={busy || !question.trim()}
          >
            <Icon name="send" />
          </button>
        </div>

        <p
          className={`voice-status ${voice.error ? "error" : ""}`}
          role="status"
        >
          {!voice.supported
            ? "Voice input isn’t supported in this browser. You can still type."
            : voice.listening
              ? "Listening… speak now, then press stop."
              : voice.error || reader.error}
        </p>
      </form>
    </div>
  );
}

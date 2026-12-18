import { useEffect, useRef, useState } from "react";
import { askAgent, getConversations, getConversation } from "../api/study";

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

const supportedLanguages = ["English", "Amharic", "Afaan Oromo", "Harari"];

export default function ChatPanel({
  active,
  request,
  hasDocuments,
  onNavigate,
  historyMode,
  language = "English",
  onLanguageChange,
}) {
  const inputRef = useRef(null);
  const endRef = useRef(null);
  const handled = useRef(null);

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);

  // Chat history state
  const [conversations, setConversations] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [showHistory, setShowHistory] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [historyError, setHistoryError] = useState("");

  const voice = useVoiceInput(question, setQuestion);
  const reader = useReadAloud();

  // Synchronize history screen with Dashboard navigation.
  useEffect(() => {
    setShowHistory(historyMode);
  }, [historyMode]);

  // Load saved conversations when the chat becomes active.
  useEffect(() => {
    if (!active) {
      voice.cancel();
      reader.stop();
      return;
    }

    let cancelled = false;

    async function loadHistory() {
      setLoadingHistory(true);
      setHistoryError("");

      try {
        const data = await getConversations();

        if (!cancelled) {
          setConversations(Array.isArray(data) ? data : []);
        }
      } catch (error) {
        if (!cancelled) {
          setHistoryError(error.message);
        }
      } finally {
        if (!cancelled) {
          setLoadingHistory(false);
        }
      }
    }

    loadHistory();

    return () => {
      cancelled = true;
    };
  }, [active]);

  // Keep the latest message visible.
  useEffect(() => {
    endRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest",
    });
  }, [messages, busy]);

  const add = (message) => {
    setMessages((previous) => [...previous, message]);
  };

  // Handle questions sent from other components.
  useEffect(() => {
    if (!request || handled.current === request.id) return;

    handled.current = request.id;

    if (busy) {
      setQuestion(request.text);
    } else {
      send(request.text);
    }
  }, [request]);

  function ask(event) {
    event.preventDefault();

    if (question.trim() && !busy) {
      send(question.trim());
    }
  }

  // Start a completely new conversation.
  function newChat() {
    if (busy) return;

    voice.cancel();
    reader.stop();

    setConversationId(null);
    setMessages([]);
    setQuestion("");
    setShowHistory(false);
    setHistoryError("");

    handled.current = null;

    onNavigate("chat");
  }

  // Open a saved conversation.
  async function openConversation(id) {
    if (busy) return;

    voice.cancel();
    reader.stop();

    setLoadingHistory(true);
    setHistoryError("");

    try {
      const data = await getConversation(id);

      setConversationId(data.id);

      setMessages(
        (data.messages || []).map((message) => ({
          role: message.role,
          content: message.content,
        })),
      );

      setQuestion("");
      setShowHistory(false);

      onNavigate("chat");
    } catch (error) {
      setHistoryError(error.message);
    } finally {
      setLoadingHistory(false);
    }
  }

  // Send a question and save it to the active conversation.
  async function send(text) {
    voice.cancel();
    reader.stop();

    playSend();

    add({
      role: "user",
      content: text,
    });

    setQuestion("");
    setBusy(true);

    try {
      const data = await askAgent(text, conversationId, language);

      // Remember the ID returned by the backend.
      setConversationId(data.conversation_id);

      add({
        role: "assistant",
        content: data?.answer || "No answer returned.",
      });

      // Refresh the history list after saving the response.
      const history = await getConversations();

      setConversations(Array.isArray(history) ? history : []);
    } catch (error) {
      playError();

      add({
        role: "assistant",
        content: error.message,
        error: true,
      });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className={`view chat ${
        messages.length === 0 && !showHistory ? "fresh" : ""
      }`}
    >
      {/* Saved conversations */}
      {showHistory ? (
        <section className="chat-history-list">
          <div className="history-title">
            <div>
              <h2>Previous Conversations</h2>
              <p className="muted">Continue where you left off.</p>
            </div>

            <div className="chat-history-actions">
              <span className="history-count">
                {conversations.length} conversations
              </span>

              <button
                type="button"
                className="btn primary"
                onClick={newChat}
                disabled={busy}
              >
                <Icon name="plus" size={16} />
                New Chat
              </button>
            </div>
          </div>

          {loadingHistory && (
            <p className="muted history-message">Loading conversations...</p>
          )}

          {historyError && (
            <p className="error history-message">{historyError}</p>
          )}

          {!loadingHistory && conversations.length === 0 && !historyError && (
            <div className="history-empty">
              <span className="history-empty-icon">
                <Icon name="message-square" size={28} />
              </span>

              <h3>No conversations yet</h3>

              <p className="muted">
                Your saved conversations will appear here.
              </p>

              <button type="button" className="btn primary" onClick={newChat}>
                <Icon name="plus" size={16} />
                Start a conversation
              </button>
            </div>
          )}

          {!loadingHistory && conversations.length > 0 && (
            <div className="history-grid">
              {conversations.map((conversation) => (
                <button
                  type="button"
                  key={conversation.id}
                  className={`history-card ${
                    conversation.id === conversationId ? "active" : ""
                  }`}
                  disabled={busy || loadingHistory}
                  onClick={() => openConversation(conversation.id)}
                >
                  <span className="history-card-icon">
                    <Icon name="message-square" size={19} />
                  </span>

                  <span className="history-card-content">
                    <strong>{conversation.title || "New conversation"}</strong>

                    <small>
                      {new Date(conversation.updated_at).toLocaleDateString(
                        undefined,
                        {
                          month: "short",
                          day: "numeric",
                          year: "numeric",
                        },
                      )}
                    </small>
                  </span>

                  <span className="history-card-arrow">
                    <Icon name="message-square" size={16} />
                  </span>
                </button>
              ))}
            </div>
          )}
        </section>
      ) : (
        <>
          {/* Chat messages */}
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
                      <button
                        className="link"
                        onClick={() => onNavigate("upload")}
                      >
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
                          inputRef.current?.focus();
                        }}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {messages.map((message, index) => (
                <article
                  key={index}
                  className={`message ${message.role} ${
                    message.error ? "error" : ""
                  }`}
                >
                  <strong>
                    <span className="who">
                      <Icon
                        name={message.role === "user" ? "user" : "spark"}
                        size={14}
                      />
                    </span>

                    {message.role === "user" ? "You" : "StudyBrief AI"}
                  </strong>

                  <p>{message.content}</p>

                  {message.role === "assistant" && !message.error && (
                    <ReadAloud
                      id={index}
                      text={message.content}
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

          {/* Message composer */}
          <form className="composer column" onSubmit={ask}>
            <div className="composer-language">
              <label htmlFor="chat-language">Response language</label>

              <select
                id="chat-language"
                value={language}
                onChange={(event) => onLanguageChange?.(event.target.value)}
                disabled={busy || !onLanguageChange}
              >
                {supportedLanguages.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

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
                onChange={(event) => setQuestion(event.target.value)}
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
        </>
      )}
    </div>
  );
}

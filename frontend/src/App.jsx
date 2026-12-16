import { useEffect, useRef, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:3000";

// Safely read a JSON body (a crashed server may return plain text).
async function readJson(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

// FastAPI's "detail" can be a string or a list of validation errors.
function getErrorMessage(data, fallback) {
  if (!data || !data.detail) return fallback;
  return typeof data.detail === "string"
    ? data.detail
    : JSON.stringify(data.detail);
}

function App() {
  // ---------- Upload state (independent from chat) ----------
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null); // { type, text }
  const [documents, setDocuments] = useState([]);
  const fileInputRef = useRef(null);

  // ---------- Chat state (independent from upload) ----------
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [isAsking, setIsAsking] = useState(false);
  const messagesEndRef = useRef(null);

  // Auto-scroll to the newest message.
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isAsking]);

  // ---------- Upload PDF -> POST /upload ----------
  async function handleUpload(event) {
    event.preventDefault();

    if (!file) {
      setUploadStatus({ type: "error", text: "Please select a PDF first." });
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setIsUploading(true);
    setUploadStatus({ type: "info", text: "Processing your document..." });

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        body: formData,
      });
      const data = await readJson(response);

      if (!response.ok) {
        throw new Error(getErrorMessage(data, "Upload failed."));
      }

      const name = data?.filename || file.name;
      const chunks = data?.result?.chunks ?? data?.chunks;
      const pages = data?.result?.pages ?? data?.pages;

      const details = [
        pages != null ? `${pages} pages` : null,
        chunks != null ? `${chunks} chunks` : null,
      ]
        .filter(Boolean)
        .join(", ");

      setUploadStatus({
        type: "success",
        text: `${name} uploaded successfully${details ? ` (${details})` : ""}.`,
      });
      setDocuments((previous) =>
        previous.includes(name) ? previous : [...previous, name],
      );

      // Clear the file picker.
      setFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
    } catch (error) {
      const text =
        error instanceof TypeError
          ? "Cannot reach the server. Is FastAPI running on port 3000?"
          : error.message;
      setUploadStatus({ type: "error", text: `Upload error: ${text}` });
    } finally {
      setIsUploading(false);
    }
  }

  // ---------- Ask the agent -> POST /agent/ask ----------
  async function handleAsk(event) {
    event.preventDefault();

    const currentQuestion = question.trim();
    if (!currentQuestion || isAsking) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: currentQuestion },
    ]);
    setQuestion("");
    setIsAsking(true);

    try {
      const response = await fetch(`${API_URL}/agent/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: currentQuestion }),
      });
      const data = await readJson(response);

      if (!response.ok) {
        throw new Error(getErrorMessage(data, "Unable to get an answer."));
      }

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: data?.answer || "No answer returned." },
      ]);
    } catch (error) {
      const text =
        error instanceof TypeError
          ? "Cannot reach the server. Is FastAPI running on port 3000?"
          : error.message;
      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: text, isError: true },
      ]);
    } finally {
      setIsAsking(false);
    }
  }

  return (
    <div className="layout">
      {/* ---------- Sidebar ---------- */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">S</div>
          <div>
            <h1 className="brand-name">
              StudyBrief <span>AI</span>
            </h1>
            <p className="brand-tagline">Learn from your own materials</p>
          </div>
        </div>

        <div className="sidebar-docs">
          <h2>Your documents</h2>
          {documents.length === 0 ? (
            <p className="sidebar-empty">No documents uploaded yet.</p>
          ) : (
            <ul>
              {documents.map((name) => (
                <li key={name} title={name}>
                  {name}
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>

      {/* ---------- Main dashboard ---------- */}
      <main className="main">
        <header className="welcome-header">
          <h2>Welcome back 👋</h2>
          <p>Upload a PDF, then ask questions about it in the chat below.</p>
        </header>

        {/* Upload card */}
        <section className="card upload-card">
          <div className="card-title">
            <span className="step">1</span>
            <h3>Upload a document</h3>
          </div>

          <form className="upload-form" onSubmit={handleUpload}>
            <label className="file-picker">
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,application/pdf"
                onChange={(event) => setFile(event.target.files[0] || null)}
              />
              <span className="file-picker-button">Choose PDF</span>
              <span className="file-name">
                {file ? file.name : "No file selected"}
              </span>
            </label>

            <button
              type="submit"
              className="btn btn-primary"
              disabled={isUploading || !file}
            >
              {isUploading ? "Uploading..." : "Upload PDF"}
            </button>
          </form>

          {uploadStatus && (
            <p className={`status status-${uploadStatus.type}`} role="status">
              {uploadStatus.text}
            </p>
          )}
        </section>

        {/* Chat card */}
        <section className="card chat-card">
          <div className="card-title">
            <span className="step">2</span>
            <h3>Ask StudyBrief AI</h3>
          </div>

          <div className="messages" aria-live="polite">
            {messages.length === 0 && !isAsking && (
              <div className="empty-chat">
                <p className="empty-title">Ask your first question</p>
                <p>For example: “What is database normalization?”</p>
              </div>
            )}

            {messages.map((message, index) => (
              <div
                key={index}
                className={`message ${message.role}${
                  message.isError ? " error" : ""
                }`}
              >
                <span className="message-author">
                  {message.role === "user" ? "You" : "StudyBrief AI"}
                </span>
                <p>{message.content}</p>
              </div>
            ))}

            {isAsking && (
              <div className="message assistant">
                <span className="message-author">StudyBrief AI</span>
                <div className="typing" aria-label="StudyBrief AI is thinking">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Chat input: type="text", never disabled by uploading */}
          <form className="question-form" onSubmit={handleAsk}>
            <input
              type="text"
              className="question-input"
              placeholder="Type your question here..."
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              aria-label="Your question"
              autoComplete="off"
            />
            <button
              type="submit"
              className="btn btn-primary"
              disabled={isAsking || !question.trim()}
            >
              {isAsking ? "Thinking..." : "Send"}
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}

export default App;

import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import UploadPanel from "../components/UploadPanel";
import ChatPanel from "../components/ChatPanel";
import QuizPanel from "../components/QuizPanel";
import FlashcardPanel from "../components/FlashcardPanel";
import Home from "../components/Home";
import { Notice } from "../components/AuthLayout";
import Icon from "../components/Icons";
import { applyTheme, savedTheme } from "../theme";

import { isSoundEnabled, setSoundEnabled, playTestSound } from "../sound/sound";

const titles = {
  home: "Dashboard",
  chat: "AI Tutor",
  documents: "My Documents",
  upload: "Upload PDF",
  quiz: "Quizzes",
  flashcards: "AI Flashcards",
  settings: "Settings",
};

// The backend has no list or stats endpoints, so this history lives in the browser.
function useStored(key, fallback) {
  const [value, setValue] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(key)) ?? fallback;
    } catch {
      return fallback;
    }
  });

  useEffect(
    () => localStorage.setItem(key, JSON.stringify(value)),
    [key, value],
  );

  return [value, setValue];
}

export default function Dashboard({ email, welcome, onLogout }) {
  const [view, setView] = useState("home");
  const [menuOpen, setMenuOpen] = useState(false);
  const [theme, setTheme] = useState(savedTheme);

  const [soundOn, setSoundOn] = useState(isSoundEnabled);
  const [soundTestStatus, setSoundTestStatus] = useState("");
  const [testingSound, setTestingSound] = useState(false);

  const [documents, setDocuments] = useStored(`docs:${email}`, []);
  const [quizzes, setQuizzes] = useStored(`quizzes:${email}`, 0);
  const [showWelcome, setShowWelcome] = useState(welcome);

  useEffect(() => {
    const timer = setTimeout(() => setShowWelcome(false), 5000);
    return () => clearTimeout(timer);
  }, []);

  function navigate(next) {
    setView(next);
    setMenuOpen(false);
  }

  const [ask, setAsk] = useState(null);

  function askTutor(text) {
    setAsk({ id: Date.now(), text });
    navigate("chat");
  }

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    applyTheme(next);
    setTheme(next);
  }

  function toggleSound() {
    const next = !soundOn;

    setSoundEnabled(next);
    setSoundOn(next);
    setSoundTestStatus("");
  }

  async function handleTestSound() {
    if (!soundOn || testingSound) return;

    setTestingSound(true);
    setSoundTestStatus("");

    try {
      const success = await playTestSound();

      setSoundTestStatus(
        success
          ? "Sound is working correctly!"
          : "Sound could not play. Check your browser audio settings.",
      );
    } catch (error) {
      console.error("Sound test failed:", error);
      setSoundTestStatus("Sound test failed. Please try again.");
    } finally {
      setTestingSound(false);
    }
  }

  const themeLabel = `Switch to ${theme === "dark" ? "light" : "dark"} theme`;

  return (
    <div className="layout">
      <Sidebar
        open={menuOpen}
        view={view}
        documents={documents}
        onNavigate={navigate}
        email={email}
        onLogout={onLogout}
      />

      {menuOpen && (
        <div className="backdrop" onClick={() => setMenuOpen(false)} />
      )}

      <main className="main">
        <header className="topbar">
          <button
            className="menu"
            aria-label="Open menu"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(true)}
          >
            <Icon name="menu" />
          </button>

          <h1>{titles[view]}</h1>

          <button
            className="btn secondary"
            aria-label={themeLabel}
            title={themeLabel}
            onClick={toggleTheme}
          >
            <Icon name={theme === "dark" ? "sun" : "moon"} />
          </button>
        </header>

        {showWelcome && (
          <div className="welcome column">
            <Notice type="success">
              Welcome back! You have successfully logged in.
            </Notice>
          </div>
        )}

        {/* Views stay mounted so chat, upload and quiz state survive navigation. */}
        <div className="view scroll" hidden={view !== "home"}>
          <Home
            name={email.split("@")[0]}
            documents={documents}
            quizzes={quizzes}
            onNavigate={navigate}
            onAsk={askTutor}
          />
        </div>

        <div className="view" hidden={view !== "chat"}>
          <ChatPanel
            active={view === "chat"}
            request={ask}
            hasDocuments={documents.length > 0}
            onNavigate={navigate}
          />
        </div>

        <div
          className="view scroll"
          hidden={view !== "documents" && view !== "upload"}
        >
          <UploadPanel
            documents={documents}
            showForm={view === "upload"}
            onNavigate={navigate}
            onUploaded={(doc) =>
              setDocuments((all) => [
                doc,
                ...all.filter((d) => d.name !== doc.name),
              ])
            }
          />
        </div>

        <div className="view scroll" hidden={view !== "quiz"}>
          <QuizPanel onSubmitted={() => setQuizzes((n) => n + 1)} />
        </div>

        {/* AI Flashcards */}
        <div className="view scroll" hidden={view !== "flashcards"}>
          <FlashcardPanel documents={documents} />
        </div>

        <div className="view scroll" hidden={view !== "settings"}>
          <div className="column panel">
            <h3>Profile</h3>
            <p className="muted">Signed in as {email}</p>

            <h3>Appearance</h3>
            <button className="btn secondary" onClick={toggleTheme}>
              {themeLabel}
            </button>

            {/* Sound settings */}
            <section
              style={{
                marginTop: "12px",
                padding: "20px",
                border: "1px solid var(--border)",
                borderRadius: "14px",
                display: "flex",
                flexDirection: "column",
                gap: "16px",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "16px",
                  flexWrap: "wrap",
                }}
              >
                <div>
                  <h3 style={{ margin: 0 }}>Sound Effects</h3>
                  <p className="muted" style={{ margin: "6px 0 0" }}>
                    Play subtle sounds during important interactions.
                  </p>
                </div>

                <button
                  type="button"
                  role="switch"
                  aria-checked={soundOn}
                  aria-label="Enable sound effects"
                  onClick={toggleSound}
                  style={{
                    width: "52px",
                    height: "30px",
                    padding: "3px",
                    border: "none",
                    borderRadius: "30px",
                    background: soundOn ? "#6366f1" : "#777",
                    cursor: "pointer",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: soundOn ? "flex-end" : "flex-start",
                    transition: "background 0.2s ease",
                    flexShrink: 0,
                  }}
                >
                  <span
                    style={{
                      display: "block",
                      width: "24px",
                      height: "24px",
                      background: "#fff",
                      borderRadius: "50%",
                      boxShadow: "0 1px 4px rgba(0,0,0,0.25)",
                      transition: "transform 0.2s ease",
                    }}
                  />
                </button>
              </div>

              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  flexWrap: "wrap",
                }}
              >
                <span className="muted">
                  Sound is {soundOn ? "enabled" : "disabled"}
                </span>

                <button
                  className="btn secondary"
                  type="button"
                  onClick={handleTestSound}
                  disabled={!soundOn || testingSound}
                >
                  {testingSound ? "Testing..." : "Test sound"}
                </button>
              </div>

              {soundTestStatus && (
                <p
                  role="status"
                  aria-live="polite"
                  className="muted"
                  style={{ margin: 0, fontSize: "0.9rem" }}
                >
                  {soundTestStatus}
                </p>
              )}
            </section>

            <h3>Session</h3>
            <button className="btn" onClick={onLogout}>
              Log out
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}

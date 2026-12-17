import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import UploadPanel from "../components/UploadPanel";
import ChatPanel from "../components/ChatPanel";
import QuizPanel from "../components/QuizPanel";
import Home from "../components/Home";
import { Notice } from "../components/AuthLayout";
import Icon from "../components/Icons";
import { applyTheme, savedTheme } from "../theme";

const titles = {
  home: "Dashboard",
  chat: "AI Tutor",
  documents: "My Documents",
  upload: "Upload PDF",
  quiz: "Quizzes",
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
        <div className="view scroll" hidden={view !== "settings"}>
          <div className="column panel">
            <h3>Profile</h3>
            <p className="muted">Signed in as {email}</p>
            <h3>Appearance</h3>
            <button className="btn secondary" onClick={toggleTheme}>
              {themeLabel}
            </button>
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

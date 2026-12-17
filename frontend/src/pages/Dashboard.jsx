import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import UploadPanel from "../components/UploadPanel";
import ChatPanel from "../components/ChatPanel";
import QuizPanel from "../components/QuizPanel";
import { Notice } from "../components/AuthLayout";
import { WELCOME } from "../speech/speech";
import Icon from "../components/Icons";

export default function Dashboard({ email, welcome, onLogout }) {
  const [showWelcome, setShowWelcome] = useState(welcome);
  useEffect(() => {
    const timer = setTimeout(() => setShowWelcome(false), 5000);
    return () => clearTimeout(timer);
  }, []);
  const storageKey = `documents:${email}`;
  const [view, setView] = useState("chat");
  const [menuOpen, setMenuOpen] = useState(false);
  const [documents, setDocuments] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem(storageKey)) || [];
    } catch {
      return [];
    }
  });

  function addDocument(name) {
    setDocuments((previous) => {
      const next = previous.includes(name) ? previous : [...previous, name];
      sessionStorage.setItem(storageKey, JSON.stringify(next));
      return next;
    });
  }

  function navigate(next) {
    setView(next);
    setMenuOpen(false);
  }

  return (
    <div className="layout">
      <Sidebar
        open={menuOpen}
        view={view}
        onNavigate={navigate}
        documents={documents}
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
            aria-expanded={menuOpen}
            aria-label="Open menu"
            onClick={() => setMenuOpen(true)}
          >
            <Icon name="menu" />
          </button>
          <h1>
            {{ chat: "Chat", documents: "Documents", quiz: "Quiz" }[view]}
          </h1>
          {view === "chat" && (
            <button
              className="btn secondary"
              onClick={() => navigate("documents")}
            >
              <Icon name="upload" size={16} />
              Upload PDF
            </button>
          )}
        </header>
        {showWelcome && (
          <div className="welcome column">
            <Notice type="success">{WELCOME}</Notice>
          </div>
        )}
        {/* Both stay mounted so switching views keeps chat and upload state. */}
        <div className="view" hidden={view !== "chat"}>
          <ChatPanel />
        </div>
        <div className="view scroll" hidden={view !== "documents"}>
          <UploadPanel documents={documents} onUploaded={addDocument} />
        </div>
        <div className="view scroll" hidden={view !== "quiz"}>
          <QuizPanel />
        </div>
      </main>
    </div>
  );
}

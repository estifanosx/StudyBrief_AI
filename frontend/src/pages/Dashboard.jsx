import { useState } from "react";
import Sidebar from "../components/Sidebar";
import UploadPanel from "../components/UploadPanel";
import ChatPanel from "../components/ChatPanel";
import Icon from "../components/Icons";

export default function Dashboard({ email, onLogout }) {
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
          <h1>{view === "chat" ? "Chat" : "Documents"}</h1>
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
        {/* Both stay mounted so switching views keeps chat and upload state. */}
        <div className="view" hidden={view !== "chat"}>
          <ChatPanel />
        </div>
        <div className="view scroll" hidden={view !== "documents"}>
          <UploadPanel documents={documents} onUploaded={addDocument} />
        </div>
      </main>
    </div>
  );
}

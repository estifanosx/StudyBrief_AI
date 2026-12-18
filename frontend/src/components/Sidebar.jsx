import { Brand } from "./AuthLayout";
import Icon from "./Icons";
const links = [
  ["home", "Dashboard", "home"],
  ["chat", "AI Tutor", "chat"],
  ["history", "Chat History", "chat"],
  ["documents", "My Documents", "file"],
  ["upload", "Upload PDF", "upload"],
  ["quiz", "Quizzes", "quiz"],
  ["flashcards", "Flashcards", "quiz"],
  ["settings", "Settings", "settings"],
];

export default function Sidebar({
  open,
  view,
  documents,
  onNavigate,
  email,
  onLogout,
}) {
  const name = email.split("@")[0];

  function go(event, id) {
    event.currentTarget.closest("details")?.removeAttribute("open");
    onNavigate(id);
  }

  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <Brand />

      <nav>
        <h2>Workspace</h2>

        {links.map(([id, label, icon]) => (
          <button
            key={id}
            className="nav"
            aria-current={view === id ? "page" : undefined}
            onClick={() => onNavigate(id)}
          >
            <Icon name={icon} />
            {label}
          </button>
        ))}

        <h2>Recent files</h2>

        {documents.length === 0 && <p className="muted">No recent documents</p>}

        {documents.slice(0, 4).map((d) => (
          <button
            key={d.name}
            className="nav file"
            title={d.name}
            onClick={() => onNavigate("documents")}
          >
            <Icon name="file" size={15} />
            <span>{d.name}</span>
          </button>
        ))}

        {documents.length > 0 && (
          <button className="link" onClick={() => onNavigate("documents")}>
            View all
          </button>
        )}
      </nav>

      <details className="profile">
        <summary>
          <b className="avatar">{name[0]?.toUpperCase()}</b>
          <span>{name}</span>
        </summary>

        <div className="menu-list">
          <small>{email}</small>

          <button className="nav" onClick={(e) => go(e, "settings")}>
            <Icon name="settings" />
            Profile and settings
          </button>

          <button className="nav" onClick={onLogout}>
            <Icon name="logout" />
            Log out
          </button>
        </div>
      </details>
    </aside>
  );
}

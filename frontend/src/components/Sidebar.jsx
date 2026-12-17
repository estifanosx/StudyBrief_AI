import { Brand } from "./AuthLayout";
import Icon from "./Icons";

const links = [
  ["chat", "Chat", "chat"],
  ["documents", "My Documents", "file"],
  ["upload", "Upload PDF", "upload"],
  ["quiz", "Quizzes", "quiz"],
  ["settings", "Settings", "settings"],
];

export default function Sidebar({ open, view, onNavigate, email, onLogout }) {
  const name = email.split("@")[0];
  function go(event, id) {
    event.currentTarget.closest("details")?.removeAttribute("open");
    onNavigate(id);
  }
  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <Brand />
      <nav>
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

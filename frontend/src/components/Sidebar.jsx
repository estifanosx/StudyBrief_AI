import { Brand } from "./AuthLayout";
import Icon from "./Icons";

export default function Sidebar({
  open,
  view,
  onNavigate,
  documents,
  email,
  onLogout,
}) {
  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <Brand />
      <nav>
        {[
          ["chat", "Chat"],
          ["documents", "Documents"],
          ["quiz", "Quiz"],
        ].map(([id, label]) => (
          <button
            key={id}
            className="nav"
            aria-current={view === id ? "page" : undefined}
            onClick={() => onNavigate(id)}
          >
            <Icon name={id === "documents" ? "file" : id} />
            {label}
          </button>
        ))}
      </nav>
      <section className="sidebar-docs">
        <h2>Uploaded documents</h2>
        {documents.length === 0 && (
          <p className="muted">Nothing uploaded yet.</p>
        )}
        <ul>
          {documents.map((name) => (
            <li key={name} title={name}>
              <Icon name="file" size={15} />
              <span>{name}</span>
            </li>
          ))}
        </ul>
      </section>
      <div className="profile">
        <b className="avatar" aria-hidden="true">
          {email[0].toUpperCase()}
        </b>
        <span title={email}>{email}</span>
        <button
          className="link"
          onClick={onLogout}
          aria-label="Log out"
          title="Log out"
        >
          <Icon name="logout" />
        </button>
      </div>
    </aside>
  );
}

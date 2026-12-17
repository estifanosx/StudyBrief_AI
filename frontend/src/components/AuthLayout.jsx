import Icon from "./Icons";

export default function AuthLayout({ title, subtitle, children }) {
  return (
    <main className="auth">
      <div className="auth-card">
        <Brand />
        <h1>{title}</h1>
        <p className="muted">{subtitle}</p>
        {children}
      </div>
    </main>
  );
}

export function Brand() {
  return (
    <div className="brand">
      <span className="logo">
        <Icon name="cap" />
      </span>
      <span>
        StudyBrief AI<small>Learn Smarter, Study Better</small>
      </span>
    </div>
  );
}

export function Field({ label, ...props }) {
  return (
    <label className="field">
      {label}
      <input required {...props} />
    </label>
  );
}

export function Notice({ type = "error", children }) {
  if (!children) return null;
  return (
    <p
      className={`notice ${type}`}
      role={type === "error" ? "alert" : "status"}
    >
      {children}
    </p>
  );
}

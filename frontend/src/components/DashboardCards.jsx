import Icon from "./Icons";

export const describe = (d) =>
  [
    d.size && `${(d.size / 1048576).toFixed(1)} MB`,
    d.pages != null && `${d.pages} pages`,
    d.date && new Date(d.date).toLocaleDateString(),
    "Processed",
  ]
    .filter(Boolean)
    .join(" · ");

export default function DashboardCards({ documents, quizzes, onNavigate }) {
  return (
    <div className="cards">
      <section className="panel">
        <header>
          <h3>Recent documents</h3>
          <button className="link" onClick={() => onNavigate("documents")}>
            View all
          </button>
        </header>
        {documents.length === 0 ? (
          <div className="blank">
            <h3>Your study workspace is waiting.</h3>
            <p className="muted">
              Upload your first PDF to start learning with AI.
            </p>
            <button className="btn" onClick={() => onNavigate("upload")}>
              Upload PDF
            </button>
          </div>
        ) : (
          documents.slice(0, 4).map((d) => (
            <div className="recent" key={d.name}>
              <Icon name="file" size={22} />
              <div>
                <strong title={d.name}>{d.name}</strong>
                <small>{describe(d)}</small>
              </div>
            </div>
          ))
        )}
      </section>
      <section className="panel">
        <h3>Quick stats</h3>
        <div className="stats">
          <p>
            <b>{documents.length}</b>PDFs uploaded
          </p>
          <p>
            <b>{quizzes}</b>Quizzes taken
          </p>
        </div>
        <small className="muted">Counted on this browser.</small>
      </section>
    </div>
  );
}

import { useRef, useState } from "react";
import { uploadPdf } from "../api/study";
import { Notice } from "./AuthLayout";
import Icon from "./Icons";
import { describe } from "./DashboardCards";
import { playSuccess, playError } from "../sound/sound";

export default function UploadPanel({
  documents,
  showForm,
  onNavigate,
  onUploaded,
}) {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState({});
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function drop(event) {
    event.preventDefault();
    setDragging(false);

    const dropped = event.dataTransfer.files[0];

    if (busy || !dropped) return;

    if (!dropped.name.toLowerCase().endsWith(".pdf")) {
      return setStatus({
        type: "error",
        text: "Only PDF files are allowed.",
      });
    }

    setFile(dropped);
    setStatus({});
  }

  async function upload(event) {
    event.preventDefault();

    if (!file) {
      return setStatus({
        type: "error",
        text: "Please select a PDF first.",
      });
    }

    setBusy(true);
    setStatus({
      type: "info",
      text: "Processing your document…",
    });

    try {
      const data = await uploadPdf(file);

      const name = data?.filename || file.name;
      const pages = data?.result?.pages ?? data?.pages;
      const chunks = data?.result?.chunks ?? data?.chunks;

      const details = [
        pages != null && `${pages} pages`,
        chunks != null && `${chunks} chunks`,
      ]
        .filter(Boolean)
        .join(", ");

      onUploaded({
        name,
        size: file.size,
        pages,
      });

      setStatus({
        type: "success",
        text: `${name} uploaded successfully${details ? ` (${details})` : ""}.`,
      });

      // Play success sound after the API confirms the upload.
      playSuccess();

      setFile(null);

      if (inputRef.current) {
        inputRef.current.value = "";
      }
    } catch (err) {
      setStatus({
        type: "error",
        text: `Upload error: ${err.message}`,
      });

      // Play error sound only when upload fails.
      playError();
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="column">
      <form className="upload" hidden={!showForm} onSubmit={upload}>
        <h2>Your study library</h2>

        <p className="muted">Add a PDF, then ask about it in Chat.</p>

        <label
          className={`dropzone ${dragging ? "dragging" : ""}`}
          onDrop={drop}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
        >
          <Icon name="upload" size={28} />

          <input
            ref={inputRef}
            type="file"
            accept=".pdf,application/pdf"
            disabled={busy}
            onChange={(e) => {
              const selected = e.target.files[0] || null;
              setFile(selected);
              setStatus({});
            }}
          />

          <strong>{file ? file.name : "Drop a PDF here or browse"}</strong>

          <span className="muted">Lecture notes, chapters or papers</span>
        </label>

        <button className="btn" disabled={busy || !file}>
          {busy ? "Uploading…" : "Upload PDF"}
        </button>

        <Notice type={status.type}>{status.text}</Notice>
      </form>

      <section>
        <h3>Documents</h3>

        {documents.length === 0 ? (
          <p className="empty-docs muted">
            No documents yet. Your uploads will appear here.
          </p>
        ) : (
          <ul className="doc-list">
            {documents.map((d) => (
              <li key={d.name}>
                <span className="pdf">
                  <Icon name="file" size={22} />
                </span>

                <div>
                  <strong>{d.name}</strong>
                  <small>{describe(d)}</small>
                </div>
              </li>
            ))}
          </ul>
        )}

        {!showForm && (
          <button
            type="button"
            className="btn"
            onClick={() => onNavigate("upload")}
          >
            Upload PDF
          </button>
        )}
      </section>
    </div>
  );
}

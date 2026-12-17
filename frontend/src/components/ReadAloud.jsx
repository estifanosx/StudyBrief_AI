import Icon from "./Icons";

export default function ReadAloud({ id, text, reader, disabled }) {
  if (!reader.supported || !text?.trim()) return null;
  const current = reader.playing?.id === id;
  const paused = current && reader.playing.paused;
  const button = (icon, label, onClick) => (
    <button
      type="button"
      aria-label={label}
      title={label}
      disabled={disabled}
      onClick={onClick}
    >
      <Icon name={icon} size={15} />
    </button>
  );

  return (
    <div className="read">
      {!current && button("speaker", "Read aloud", () => reader.play(id, text))}
      {current && (
        <>
          {paused
            ? button("play", "Resume", reader.resume)
            : button("pause", "Pause", reader.pause)}
          {button("stop", "Stop reading", reader.stop)}
          <span className={`bars ${paused ? "paused" : ""}`} aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          <small role="status">{paused ? "Paused" : "Speaking"}</small>
        </>
      )}
    </div>
  );
}

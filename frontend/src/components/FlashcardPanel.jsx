import { useState } from "react";
import { generateFlashcards } from "../api/flashcards";
import { Notice } from "./AuthLayout";
import Icon from "./Icons";
import {
  playSuccess,
  playError,
  playCardFlip,
  playCardNavigate,
  playFlashcardComplete,
} from "../sound/sound";

const cardThemes = ["violet", "ocean", "sunset", "emerald", "rose"];

export default function FlashcardPanel({ documents }) {
  const [filename, setFilename] = useState("");
  const [flashcardSet, setFlashcardSet] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [busy, setBusy] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [status, setStatus] = useState({});

  async function handleGenerate() {
    if (!filename) {
      setStatus({
        type: "error",
        text: "Please select a PDF first.",
      });
      return;
    }

    setBusy(true);
    setStatus({
      type: "info",
      text: "Generating your flashcards...",
    });

    try {
      const data = await generateFlashcards(filename);

      setFlashcardSet(data);
      setCurrentIndex(0);
      setFlipped(false);
      setCompleted(false);

      setStatus({
        type: "success",
        text: "10 flashcards generated successfully!",
      });

      playSuccess();
    } catch (error) {
      setStatus({
        type: "error",
        text: error.message,
      });

      playError();
    } finally {
      setBusy(false);
    }
  }

  function toggleCard() {
    setFlipped((value) => !value);
    playCardFlip();
  }

  function nextCard() {
    if (currentIndex < flashcardSet.flashcards.length - 1) {
      setCurrentIndex((index) => index + 1);
      setFlipped(false);
      playCardNavigate();
    }
  }

  function previousCard() {
    if (currentIndex > 0) {
      setCurrentIndex((index) => index - 1);
      setFlipped(false);
      playCardNavigate();
    }
  }

  function finishSession() {
    if (completed) return;

    setCompleted(true);
    playFlashcardComplete();
  }

  const currentCard = flashcardSet?.flashcards[currentIndex];
  const totalCards = flashcardSet?.flashcards.length ?? 0;
  const progress = totalCards ? ((currentIndex + 1) / totalCards) * 100 : 0;

  const theme = cardThemes[currentIndex % cardThemes.length];

  return (
    <div className="flashcards-page">
      <section className="flashcards-intro">
        <div className="flashcards-heading">
          <div className="flashcards-heading-icon">
            <Icon name="layers" size={23} />
          </div>

          <div>
            <h2>AI Flashcards</h2>
            <p className="muted">
              Turn your study materials into interactive flashcards.
            </p>
          </div>
        </div>

        <div className="flashcards-generator">
          <label htmlFor="flashcard-document">Choose your study document</label>

          <select
            id="flashcard-document"
            value={filename}
            onChange={(event) => setFilename(event.target.value)}
            disabled={busy}
          >
            <option value="">Select a PDF document</option>

            {documents.map((document) => (
              <option key={document.name} value={document.name}>
                {document.name}
              </option>
            ))}
          </select>

          <button
            className="btn flashcards-generate"
            type="button"
            onClick={handleGenerate}
            disabled={busy || documents.length === 0}
          >
            <Icon name="sparkles" size={17} />
            {busy ? "Generating..." : "Generate Flashcards"}
          </button>
        </div>

        <Notice type={status.type}>{status.text}</Notice>

        {documents.length === 0 && (
          <p className="flashcards-empty">
            No PDFs found. Upload a study document first.
          </p>
        )}
      </section>

      {flashcardSet && currentCard && (
        <section className="flashcards-study">
          <div className="flashcards-study-header">
            <div>
              <span className="flashcards-eyebrow">YOUR STUDY SESSION</span>
              <h3>{flashcardSet.filename}</h3>
            </div>

            <span className="flashcards-counter">
              {String(currentIndex + 1).padStart(2, "0")}
              <span>/</span>
              {String(totalCards).padStart(2, "0")}
            </span>
          </div>

          <div className="flashcards-progress">
            <div style={{ width: `${progress}%` }} />
          </div>

          <div className="flashcard-area">
            <button
              key={currentIndex}
              type="button"
              className="flashcard-scene"
              onClick={toggleCard}
              aria-label={flipped ? "Show question" : "Reveal answer"}
            >
              <span
                className={`flashcard-inner ${flipped ? "is-flipped" : ""}`}
              >
                <span className={`flashcard-face flashcard-${theme}`}>
                  <span className="flashcard-topline">
                    <span className="flashcard-category">
                      {currentCard.topic}
                    </span>

                    <span className="flashcard-number">
                      CARD {String(currentIndex + 1).padStart(2, "0")}
                    </span>
                  </span>

                  <span className="flashcard-content">
                    <span className="flashcard-label">QUESTION</span>
                    <strong>{currentCard.question}</strong>
                  </span>

                  <span className="flashcard-bottom">
                    <span>
                      <Icon name="mouse-pointer-click" size={16} />
                      Click to reveal answer
                    </span>

                    <Icon name="refresh-cw" size={19} />
                  </span>
                </span>

                <span
                  className={`flashcard-face flashcard-back flashcard-${theme}`}
                >
                  <span className="flashcard-topline">
                    <span className="flashcard-category">
                      {currentCard.topic}
                    </span>

                    <span className="flashcard-number">ANSWER</span>
                  </span>

                  <span className="flashcard-content">
                    <span className="flashcard-label">THE ANSWER</span>
                    <strong>{currentCard.answer}</strong>
                  </span>

                  <span className="flashcard-bottom">
                    <span>
                      <Icon name="refresh-cw" size={16} />
                      Click to see question
                    </span>
                  </span>
                </span>
              </span>
            </button>
          </div>

          <div className="flashcards-controls">
            <button
              type="button"
              className="btn secondary"
              onClick={previousCard}
              disabled={currentIndex === 0}
            >
              <Icon name="chevron-left" size={18} />
              Previous
            </button>

            {currentIndex === totalCards - 1 ? (
              <button
                type="button"
                className="btn flashcards-next"
                onClick={finishSession}
                disabled={completed}
              >
                {completed ? "Completed" : "Finish session"}
                <Icon name="check-circle" size={18} />
              </button>
            ) : (
              <button
                type="button"
                className="btn flashcards-next"
                onClick={nextCard}
              >
                Next card
                <Icon name="chevron-right" size={18} />
              </button>
            )}
          </div>

          {completed && (
            <div className="flashcards-celebration">
              <span className="flashcards-celebration-icon">
                <Icon name="trophy" size={30} />
              </span>

              <h3>Session completed!</h3>
              <p>You've finished all {totalCards} flashcards. Great work!</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

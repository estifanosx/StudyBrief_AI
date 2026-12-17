import { useEffect, useRef, useState } from "react";

const Recognition =
  typeof window !== "undefined" &&
  (window.SpeechRecognition || window.webkitSpeechRecognition);

const messages = {
  "not-allowed":
    "Microphone access is blocked. Allow it in your browser’s site settings and try again.",
  "service-not-allowed":
    "Speech recognition isn’t allowed in this browser. You can still type.",
  "audio-capture": "No microphone was found.",
  "no-speech": "No speech was detected. Try again.",
  network:
    "The browser’s speech service can’t be reached. Check your connection.",
};

export default function useVoiceInput(text, setText) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState("");
  const session = useRef(null); // one recognition session at a time

  // Drops the session and ignores any late results.
  function cancel() {
    const current = session.current;
    if (!current) return;
    session.current = null;
    current.onresult = current.onerror = current.onend = null;
    current.abort();
    setListening(false);
  }

  function start() {
    if (!Recognition || session.current) return;
    const recognition = new Recognition();
    const before = text.trim() ? `${text.trim()} ` : "";
    recognition.lang = "en-US";
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      const spoken = Array.from(event.results, (r) => r[0].transcript).join("");
      setText(before + spoken.trimStart());
    };
    recognition.onerror = (event) => {
      if (event.error !== "aborted")
        setError(
          messages[event.error] || "Voice input failed. Please try again.",
        );
    };
    recognition.onend = () => {
      session.current = null;
      setListening(false);
    };
    try {
      setError("");
      recognition.start();
      session.current = recognition;
      setListening(true);
    } catch {
      setError("Voice input couldn’t start. Please try again.");
    }
  }

  const stop = () => session.current?.stop(); // keeps the words already spoken

  useEffect(() => cancel, []); // release the microphone on logout

  return { supported: !!Recognition, listening, error, start, stop, cancel };
}

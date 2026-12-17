import { useEffect, useRef, useState } from "react";

const supported =
  typeof window !== "undefined" &&
  !!window.speechSynthesis &&
  !!window.SpeechSynthesisUtterance;


function toChunks(text) {
  const plain = text.replace(/[*_#`>]/g, "").trim();
  return (
    plain.match(
      /[^\s][\s\S]{0,180}?(?:[.!?](?=\s|$)|$)|[^\s][\s\S]{0,180}(?=\s|$)/g,
    ) || []
  );
}

export default function useReadAloud() {
  const [playing, setPlaying] = useState(null); 
  const [error, setError] = useState("");
  const queue = useRef(null);
  function stop() {
    if (!queue.current) return; 
    queue.current = null;
    window.speechSynthesis.cancel();
    setPlaying(null);
  }

  function play(id, text) {
    const chunks = toChunks(text);
    if (!supported || !chunks.length) return;
    const synth = window.speechSynthesis;
    synth.cancel();
    synth.resume();
    const voice = synth.getVoices().find((v) => v.lang.startsWith("en"));
    const utterances = chunks.map(
      (chunk) => new SpeechSynthesisUtterance(chunk),
    );
    queue.current = utterances;
    setError("");
    setPlaying({ id, paused: false });
    utterances.forEach((utterance, index) => {
      utterance.lang = voice?.lang || "en-US";
      if (voice) utterance.voice = voice;
      const finish = (failed) => {
        if (queue.current !== utterances) return; 
        if (!failed && index < utterances.length - 1) return;
        queue.current = null;
        if (failed) {
          synth.cancel();
          setError("Couldn’t play the audio. Please try again.");
        }
        setPlaying(null);
      };
      utterance.onend = () => finish(false);
      utterance.onerror = () => finish(true);
      synth.speak(utterance);
    });
  }

  function pause() {
    window.speechSynthesis.pause();
    setPlaying((p) => p && { ...p, paused: true });
  }

  function resume() {
    window.speechSynthesis.resume();
    setPlaying((p) => p && { ...p, paused: false });
  }

  useEffect(() => stop, []); 

  return { supported, playing, error, play, pause, resume, stop };
}

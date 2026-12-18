const synth =
  typeof window === "undefined" ? undefined : window.speechSynthesis;

synth?.getVoices(); // Some browsers only start loading voices on the first request.

export function speak(text) {
  if (!synth || typeof SpeechSynthesisUtterance === "undefined") return;

  try {
    const english = synth
      .getVoices()
      .filter((v) => v.lang.toLowerCase().startsWith("en"));

    // Prefer voices that usually sound more natural; otherwise take any English voice.
    const voice =
      english.find((v) => /natural|google|samantha/i.test(v.name)) ||
      english[0];

    const utterance = new SpeechSynthesisUtterance(text);

    if (voice) utterance.voice = voice;

    utterance.lang = voice?.lang || "en-US";

    synth.cancel();
    synth.speak(utterance);
  } catch (error) {
    console.warn("Speech playback failed:", error);
  }
}

export const WELCOME = "Welcome back! You have successfully logged in.";

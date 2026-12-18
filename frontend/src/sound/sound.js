let audioContext = null;

const SOUND_STORAGE_KEY = "studybrief_sound";

function getAudioContext() {
  if (typeof window === "undefined") return null;

  if (!audioContext) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;

    if (!AudioContextClass) return null;

    audioContext = new AudioContextClass();
  }

  return audioContext;
}

export function isSoundEnabled() {
  if (typeof window === "undefined") return false;

  try {
    return localStorage.getItem(SOUND_STORAGE_KEY) !== "off";
  } catch {
    return true;
  }
}

export function setSoundEnabled(enabled) {
  if (typeof window === "undefined") return;

  try {
    localStorage.setItem(SOUND_STORAGE_KEY, enabled ? "on" : "off");
  } catch {
    // Sound preference cannot be saved in this browser.
  }
}

// Wait for the browser audio system before playing a tone.
async function createTone(frequency, duration, volume = 0.05) {
  if (!isSoundEnabled()) return false;

  const context = getAudioContext();

  if (!context) return false;

  try {
    if (context.state === "suspended") {
      await context.resume();
    }

    if (context.state !== "running") return false;

    const oscillator = context.createOscillator();
    const gain = context.createGain();

    oscillator.type = "sine";
    oscillator.frequency.value = frequency;

    const now = context.currentTime;

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(volume, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

    oscillator.connect(gain);
    gain.connect(context.destination);

    oscillator.start(now);
    oscillator.stop(now + duration + 0.02);

    oscillator.onended = () => {
      oscillator.disconnect();
      gain.disconnect();
    };

    return true;
  } catch (error) {
    console.error("Could not play sound:", error);
    return false;
  }
}

export function playClick() {
  return createTone(660, 0.08, 0.025);
}

// Dedicated sound test for the Settings page.
export async function playTestSound() {
  if (!isSoundEnabled()) return false;

  const firstTone = await createTone(660, 0.12, 0.05);

  if (!firstTone) return false;

  await new Promise((resolve) => setTimeout(resolve, 150));

  return createTone(880, 0.18, 0.05);
}

export function playSend() {
  createTone(520, 0.12, 0.04);

  setTimeout(() => {
    createTone(780, 0.12, 0.04);
  }, 70);
}

export function playSuccess() {
  createTone(523, 0.15, 0.04);

  setTimeout(() => {
    createTone(784, 0.18, 0.04);
  }, 120);
}

export function playWelcome() {
  createTone(523, 0.15, 0.04);

  setTimeout(() => createTone(659, 0.15, 0.04), 100);
  setTimeout(() => createTone(784, 0.2, 0.04), 200);
}

export function playAchievement() {
  createTone(523, 0.15, 0.04);

  setTimeout(() => createTone(659, 0.15, 0.04), 100);
  setTimeout(() => createTone(784, 0.15, 0.04), 200);
  setTimeout(() => createTone(1047, 0.25, 0.04), 300);
}

export function playError() {
  createTone(330, 0.15, 0.035);

  setTimeout(() => createTone(262, 0.2, 0.035), 120);
}

export function playCardFlip() {
  return createTone(520, 0.09, 0.025);
}

export function playCardNavigate() {
  return createTone(740, 0.07, 0.02);
}

export function playFlashcardComplete() {
  createTone(523, 0.16, 0.055);

  setTimeout(() => {
    createTone(659, 0.16, 0.055);
  }, 180);

  setTimeout(() => {
    createTone(784, 0.16, 0.055);
  }, 360);

  setTimeout(() => {
    createTone(1047, 0.35, 0.065);
  }, 560);
}

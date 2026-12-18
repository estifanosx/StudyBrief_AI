import { request } from "./client";


export function generateFlashcards(filename) {
  return request("/flashcards/generate", {
    json: { filename },
  });
}

export function getFlashcards(flashcardSetId) {
  return request(`/flashcards/${flashcardSetId}`, {
    method: "GET",
  });
}

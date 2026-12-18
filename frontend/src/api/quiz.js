import { request } from "./client";

export const generateQuiz = () => request("/quiz/generate");

export const getQuiz = (id) => request(`/quiz/${id}`, { method: "GET" });

export const submitQuiz = (id, answers) =>
  request(`/quiz/${id}/submit`, { json: { answers } });

export const getQuizAnalytics = () =>
  request("/quiz/analytics", { method: "GET" });

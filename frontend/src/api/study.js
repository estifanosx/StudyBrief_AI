import { request } from "./client";

export function uploadPdf(file) {
  const body = new FormData();
  body.append("file", file);
  return request("/upload", { body });
}

export const askAgent = (question) =>
  request("/agent/ask", { json: { question } });

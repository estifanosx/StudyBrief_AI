import { request } from "./client";

export function uploadPdf(file) {
  const body = new FormData();
  body.append("file", file);
  return request("/upload", { body });
}

export const getDocuments = () =>
  request("/documents", {
    method: "GET",
  });

export const askAgent = (
  question,
  conversationId = null,
  language = "English",
) =>
  request("/agent/ask", {
    json: {
      question,
      language,
      conversation_id: conversationId,
    },
  });

export const getConversations = () =>
  request("/conversations", {
    method: "GET",
  });

export const getConversation = (conversationId) =>
  request(`/conversations/${conversationId}`, {
    method: "GET",
  });

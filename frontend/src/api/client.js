export const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:3000";

// sessionStorage survives refresh and clears when the tab closes.
export const session = {
  get token() {
    return sessionStorage.getItem("token");
  },
  get email() {
    return sessionStorage.getItem("email");
  },
  save(token, email) {
    sessionStorage.setItem("token", token);
    sessionStorage.setItem("email", email);
  },
  clear() {
    sessionStorage.removeItem("token");
    sessionStorage.removeItem("email");
  },
};

export async function request(
  path,
  { json, body, auth = true, method = "POST" } = {},
) {
  const headers = {};
  if (json) headers["Content-Type"] = "application/json";
  if (auth && session.token) headers.Authorization = `Bearer ${session.token}`;

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: json ? JSON.stringify(json) : body,
    });
  } catch {
    throw new Error(
      "Cannot reach the server. Check that FastAPI is running on port 3000 and allows this origin (CORS).",
    );
  }

  const data = await response.json().catch(() => null);

  if (auth && response.status === 401) {
    window.dispatchEvent(new Event("auth:expired"));
    throw new Error("Your session has expired. Please log in again.");
  }
  if (!response.ok) {
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(". ")
      : typeof detail === "string"
        ? detail
        : "";
    throw new Error(message || `Request failed (${response.status}).`);
  }
  return data;
}

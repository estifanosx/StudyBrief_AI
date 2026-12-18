export const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:3000";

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

// Reads only the "exp" claim. The server stays the authority on validity.
// Fails closed: anything unreadable counts as expired.
export function isTokenExpired(token) {
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return true;

    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
    const payload = JSON.parse(atob(padded));

    if (typeof payload.exp !== "number") return true;
    return payload.exp * 1000 <= Date.now();
  } catch {
    return true;
  }
}

// Returns the stored email if the session is complete and unexpired.
// Otherwise clears the storage and returns "".
export function restoreSession() {
  const token = session.token;
  const email = session.email;

  if (!token || !email || isTokenExpired(token)) {
    session.clear();
    return "";
  }
  return email;
}

function apiError(message, status) {
  const error = new Error(message);
  if (status !== undefined) error.status = status;
  return error;
}

export async function request(
  path,
  { json, body, auth = true, method = "POST" } = {},
) {
  const headers = {};
  if (json) headers["Content-Type"] = "application/json";

  // Remember which token this request was sent with.
  const sentToken = auth ? session.token : null;
  if (sentToken) headers.Authorization = `Bearer ${sentToken}`;

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: json ? JSON.stringify(json) : body,
    });
  } catch {
    throw apiError(
      import.meta.env.DEV
        ? "Cannot reach the server. Check that FastAPI is running on port 3000 and allows this origin (CORS)."
        : "Can't reach the server. Check your internet connection and try again in a moment.",
    );
  }

  const data = await response.json().catch(() => null);

  if (auth && response.status === 401) {
    // Only log out if the session that sent this request is still the current one.
    if (sentToken && session.token === sentToken) {
      window.dispatchEvent(new Event("auth:expired"));
    }
    throw apiError("Your session has expired. Please log in again.", 401);
  }
  if (!response.ok) {
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(". ")
      : typeof detail === "string"
        ? detail
        : "";
    throw apiError(
      message || `Request failed (${response.status}).`,
      response.status,
    );
  }
  return data;
}

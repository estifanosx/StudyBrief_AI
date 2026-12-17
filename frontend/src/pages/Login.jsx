import { useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { login } from "../api/auth";
import { session } from "../api/client";
import { speak, WELCOME } from "../speech/speech";

export default function Login({ go, onLogin, notice, email: initial = "" }) {
  const [email, setEmail] = useState(initial);
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = await login(email.trim(), password);
      if (!data?.access_token) throw new Error("No access token was returned.");
      session.save(data.access_token, email.trim());
      speak(WELCOME); // only reached once the token is stored
      onLogin(email.trim());
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <AuthLayout
      title="Log in"
      subtitle="Continue studying from your own materials."
    >
      <Notice type="success">{notice}</Notice>
      <form onSubmit={submit}>
        <Field
          label="Email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <Field
          label="Password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <Notice>{error}</Notice>
        <button className="btn" disabled={busy}>
          {busy ? "Logging in…" : "Log in"}
        </button>
      </form>
      <p className="auth-links">
        New here?{" "}
        <button className="link" onClick={() => go("register")}>
          Create an account
        </button>
      </p>
      <p className="auth-links">
        <button className="link" onClick={() => go("verify", { email })}>
          Verify your email
        </button>
      </p>
    </AuthLayout>
  );
}

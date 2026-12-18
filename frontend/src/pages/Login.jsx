import { useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { login, resendOtp } from "../api/auth";
import { session } from "../api/client";
import { speak, WELCOME } from "../speech/speech";

export default function Login({ go, onLogin, notice, email: initial = "" }) {
  const [email, setEmail] = useState(initial);
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [unverified, setUnverified] = useState(false);
  const [resendBusy, setResendBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();

    const cleanEmail = email.trim();

    if (!cleanEmail) {
      setError("Please enter your email address.");
      return;
    }

    // Only check whether the password is empty.
    // Never modify the actual password sent to the backend.
    if (!password.trim()) {
      setError("Please enter your password.");
      return;
    }

    setBusy(true);
    setError("");
    setUnverified(false);

    try {
      const data = await login(cleanEmail, password);

      if (!data?.access_token) {
        throw new Error("No access token was returned.");
      }

      session.save(data.access_token, cleanEmail);
      onLogin(cleanEmail);

      // Speech is optional and must never affect login success.
      try {
        speak(WELCOME);
      } catch (speechError) {
        console.warn("Welcome speech failed:", speechError);
      }
    } catch (err) {
      setError(err.message);

      if (
        err.status === 403 ||
        err.message.toLowerCase().includes("verify your email")
      ) {
        setUnverified(true);
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleResend() {
    const cleanEmail = email.trim();

    setResendBusy(true);
    setError("");

    try {
      await resendOtp(cleanEmail);
      go("verify", { email: cleanEmail });
    } catch (err) {
      if (err.status === 429) {
        go("verify", {
          email: cleanEmail,
          notice:
            "We couldn't send another code just now. Check whether you already received a verification code, or try again later.",
        });
        return;
      }

      setError(err.message);
    } finally {
      setResendBusy(false);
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

        <div className="auth-links">
          <button
            type="button"
            className="link"
            onClick={() => go("forgot-password", { email: email.trim() })}
          >
            Forgot password?
          </button>
        </div>

        <Notice>{error}</Notice>

        <button className="btn" disabled={busy || resendBusy}>
          {busy ? "Logging in…" : "Log in"}
        </button>
      </form>

      {unverified && (
        <div className="verification-actions">
          <p>Your email address has not been verified yet.</p>

          <button
            type="button"
            className="btn"
            disabled={resendBusy || !email.trim()}
            onClick={handleResend}
          >
            {resendBusy ? "Sending code…" : "Resend verification code"}
          </button>

          <button
            type="button"
            className="link"
            onClick={() => go("verify", { email: email.trim() })}
          >
            I already have a verification code
          </button>
        </div>
      )}

      <p className="auth-links">
        New here?{" "}
        <button type="button" className="link" onClick={() => go("register")}>
          Create an account
        </button>
      </p>
    </AuthLayout>
  );
}

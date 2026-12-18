import { useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { forgotPassword, resetPassword } from "../api/auth";

export default function ForgotPassword({ go, email: initial = "" }) {
  const [email, setEmail] = useState(initial);
  const [otp, setOtp] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [step, setStep] = useState("email");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleRequestCode(event) {
    event.preventDefault();

    setBusy(true);
    setError("");
    setMessage("");

    try {
      await forgotPassword(email.trim());

      setStep("reset");
      setMessage(
        "If an account exists for this email, a password reset code has been sent.",
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleResetPassword(event) {
    event.preventDefault();

    setError("");
    setMessage("");

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    setBusy(true);

    try {
      await resetPassword(email.trim(), otp, password);

      go("login", {
        email: email.trim(),
        notice: "Password reset successfully. You can now log in.",
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthLayout
      title="Reset your password"
      subtitle={
        step === "email"
          ? "Enter your email to receive a password reset code."
          : "Enter your reset code and choose a new password."
      }
    >
      {step === "email" ? (
        <form onSubmit={handleRequestCode}>
          <Field
            label="Email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
          />

          <Notice>{error}</Notice>

          <button className="btn" disabled={busy}>
            {busy ? "Sending code…" : "Send reset code"}
          </button>
        </form>
      ) : (
        <form onSubmit={handleResetPassword}>
          <Notice type="success">{message}</Notice>

          <Field label="Email" type="email" value={email} disabled />

          <Field
            label="Six-digit reset code"
            type="text"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            value={otp}
            onChange={(e) =>
              setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))
            }
            placeholder="123456"
          />

          <Field
            label="New password"
            type="password"
            autoComplete="new-password"
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <Field
            label="Confirm new password"
            type="password"
            autoComplete="new-password"
            minLength={8}
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
          />

          <Notice>{error}</Notice>

          <button className="btn" disabled={busy || otp.length !== 6}>
            {busy ? "Resetting password…" : "Reset password"}
          </button>
        </form>
      )}

      <p className="auth-links">
        <button
          type="button"
          className="link"
          onClick={() => go("login", { email: email.trim() })}
        >
          Back to login
        </button>
      </p>
    </AuthLayout>
  );
}

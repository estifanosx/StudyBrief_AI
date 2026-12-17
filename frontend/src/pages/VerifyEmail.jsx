import { useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { resendOtp, verifyOtp } from "../api/auth";

export default function VerifyEmail({ go, email: initial = "" }) {
  const [email, setEmail] = useState(initial);
  const [otp, setOtp] = useState("");
  const [status, setStatus] = useState({});
  const [busy, setBusy] = useState("");

  async function run(action, task) {
    setBusy(action);
    setStatus({});
    try {
      await task();
    } catch (err) {
      setStatus({ type: "error", text: err.message });
    }
    setBusy("");
  }

  function verify(event) {
    event.preventDefault();
    run("verify", async () => {
      await verifyOtp(email.trim(), otp);
      go("login", { email, notice: "Email verified. You can now log in." });
    });
  }

  function resend() {
    if (!email.trim())
      return setStatus({ type: "error", text: "Enter your email first." });
    run("resend", async () => {
      await resendOtp(email.trim());
      setStatus({
        type: "success",
        text: "A new code has been sent. Check your inbox.",
      });
    });
  }

  return (
    <AuthLayout
      title="Verify your email"
      subtitle="Enter the six-digit code we sent you."
    >
      <form onSubmit={verify}>
        <Field
          label="Email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <Field
          label="Verification code"
          className="otp"
          inputMode="numeric"
          autoComplete="one-time-code"
          pattern="\d{6}"
          maxLength={6}
          value={otp}
          onChange={(e) => setOtp(e.target.value.replace(/\D/g, ""))}
        />
        <Notice type={status.type}>{status.text}</Notice>
        <button className="btn" disabled={!!busy || otp.length !== 6}>
          {busy === "verify" ? "Verifying…" : "Verify"}
        </button>
        <button
          type="button"
          className="btn secondary"
          disabled={!!busy}
          onClick={resend}
        >
          {busy === "resend" ? "Sending…" : "Resend code"}
        </button>
      </form>
      <p className="auth-links">
        <button className="link" onClick={() => go("login")}>
          Back to login
        </button>
      </p>
    </AuthLayout>
  );
}

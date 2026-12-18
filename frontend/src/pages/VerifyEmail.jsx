import { useEffect, useRef, useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { resendOtp, verifyOtp } from "../api/auth";

export default function VerifyEmail({ go, email: initial = "", notice }) {
  const [email, setEmail] = useState(initial);
  const [otp, setOtp] = useState("");
  const [status, setStatus] = useState({});
  const [busy, setBusy] = useState("");
  const [verified, setVerified] = useState(false);

  const inputRefs = useRef([]);

  useEffect(() => {
    if (!verified) return;

    const timer = setTimeout(() => {
      go("login", {
        email,
        notice: "Email verified. You can now log in.",
      });
    }, 1400);

    return () => clearTimeout(timer);
  }, [verified, go, email]);

  function updateOtp(value, index) {
    const digits = value.replace(/\D/g, "");
    const nextOtp = otp.split("");

    if (digits.length > 1) {
      const pastedDigits = digits.slice(0, 6).split("");
      setOtp(pastedDigits.join(""));
      inputRefs.current[Math.min(pastedDigits.length - 1, 5)]?.focus();
      return;
    }

    nextOtp[index] = digits;
    const updatedOtp = nextOtp.join("").slice(0, 6);

    setOtp(updatedOtp);

    if (digits && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  }

  function handleKeyDown(event, index) {
    if (event.key === "Backspace" && !otp[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }

    if (event.key === "ArrowLeft" && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }

    if (event.key === "ArrowRight" && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  }

  function handlePaste(event) {
    event.preventDefault();

    const pastedDigits = event.clipboardData
      .getData("text")
      .replace(/\D/g, "")
      .slice(0, 6);

    setOtp(pastedDigits);
    inputRefs.current[Math.min(pastedDigits.length - 1, 5)]?.focus();
  }

  async function run(action, task) {
    setBusy(action);
    setStatus({});

    try {
      await task();
    } catch (err) {
      setStatus({ type: "error", text: err.message });
    } finally {
      setBusy("");
    }
  }

  function verify(event) {
    event.preventDefault();

    run("verify", async () => {
      await verifyOtp(email.trim(), otp);
      setVerified(true);
    });
  }

  function resend() {
    if (!email.trim()) {
      return setStatus({
        type: "error",
        text: "Enter your email first.",
      });
    }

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
      title={verified ? "Email verified!" : "Verify your email"}
      subtitle={
        verified
          ? "Your email address has been successfully verified."
          : "Enter the six-digit code we sent you."
      }
    >
      {verified ? (
        <div className="otp-success">
          <div className="otp-success-animation">
            <div className="otp-success-boxes">
              {Array.from({ length: 6 }, (_, index) => (
                <span key={index} className="otp-success-box">
                  {otp[index]}
                </span>
              ))}
            </div>

            <div className="otp-success-circle">
              <span>✓</span>
            </div>
          </div>

          <p>Email verified successfully!</p>
          <span className="otp-success-subtitle">Taking you to login...</span>
        </div>
      ) : (
        <>
          <Notice>{notice}</Notice>

          <form onSubmit={verify}>
            <Field
              label="Email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />

            <div className="otp-field">
              <label>Verification code</label>

              <div className="otp-boxes" onPaste={handlePaste}>
                {Array.from({ length: 6 }, (_, index) => (
                  <input
                    key={index}
                    ref={(element) => {
                      inputRefs.current[index] = element;
                    }}
                    className="otp-box"
                    type="text"
                    inputMode="numeric"
                    autoComplete={index === 0 ? "one-time-code" : "off"}
                    maxLength={1}
                    value={otp[index] || ""}
                    onChange={(event) => updateOtp(event.target.value, index)}
                    onKeyDown={(event) => handleKeyDown(event, index)}
                    aria-label={`Verification digit ${index + 1}`}
                    required
                  />
                ))}
              </div>
            </div>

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
        </>
      )}
    </AuthLayout>
  );
}

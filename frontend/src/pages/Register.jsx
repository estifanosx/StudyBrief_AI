import { useState } from "react";
import AuthLayout, { Field, Notice } from "../components/AuthLayout";
import { register } from "../api/auth";

export default function Register({ go }) {
  const [form, setForm] = useState({ email: "", password: "", confirm: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const bind = (key) => ({
    value: form[key],
    onChange: (e) => setForm({ ...form, [key]: e.target.value }),
  });

  async function submit(event) {
    event.preventDefault();

    if (form.password !== form.confirm) {
      return setError("Passwords do not match.");
    }

    setBusy(true);
    setError("");

    try {
      const result = await register(form.email.trim(), form.password);

      if (result.is_verified) {
        go("login", {
          email: form.email.trim(),
          notice: "Account created successfully. You can now log in.",
        });
      } else {
        go("verify", { email: form.email.trim() });
      }
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="Create an account to access your study dashboard."
    >
      <form onSubmit={submit}>
        <Field
          label="Email"
          type="email"
          autoComplete="email"
          {...bind("email")}
        />

        <Field
          label="Password"
          type="password"
          autoComplete="new-password"
          {...bind("password")}
        />

        <Field
          label="Confirm password"
          type="password"
          autoComplete="new-password"
          {...bind("confirm")}
        />

        <Notice>{error}</Notice>

        <button className="btn" disabled={busy}>
          {busy ? "Creating account…" : "Register"}
        </button>
      </form>

      <p className="auth-links">
        Already registered?{" "}
        <button className="link" onClick={() => go("login")}>
          Log in
        </button>
      </p>
    </AuthLayout>
  );
}

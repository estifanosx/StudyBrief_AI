import { useCallback, useEffect, useState } from "react";
import { session, restoreSession } from "./api/client";
import Login from "./pages/Login";
import Register from "./pages/Register";
import VerifyEmail from "./pages/VerifyEmail";
import ForgotPassword from "./pages/ForgotPassword";
import Dashboard from "./pages/Dashboard";
import "./theme";
import "./App.css";

export default function App() {
  const [email, setEmail] = useState(restoreSession);
  const [screen, setScreen] = useState({ name: "login" });
  const [welcome, setWelcome] = useState(false);

  const go = (name, props = {}) => setScreen({ name, ...props });

  const logout = useCallback((notice) => {
    session.clear();
    setWelcome(false);
    setEmail("");
    setScreen({ name: "login", notice });
  }, []);

  useEffect(() => {
    const expired = () =>
      logout("Your session has expired. Please log in again.");

    window.addEventListener("auth:expired", expired);

    return () => window.removeEventListener("auth:expired", expired);
  }, [logout]);

  if (email) {
    return (
      <Dashboard email={email} welcome={welcome} onLogout={() => logout()} />
    );
  }

  if (screen.name === "register") {
    return <Register go={go} />;
  }

  if (screen.name === "verify") {
    return <VerifyEmail go={go} email={screen.email} notice={screen.notice} />;
  }

  if (screen.name === "forgot-password") {
    return <ForgotPassword go={go} email={screen.email} />;
  }

  return (
    <Login
      go={go}
      notice={screen.notice}
      email={screen.email}
      onLogin={(value) => {
        setWelcome(true);
        setEmail(value);
      }}
    />
  );
}

import React, { useState } from "react";
import { login, register } from "../services/api";
import "../auth.css";

export default function AuthScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setMessage("");
    setBusy(true);
    try {
      if (mode === "register") {
        await register({ name, email, password });
        setMode("login");
        setMessage("Account created. Sign in to enter AIOS.");
      } else {
        const response = await login({ email, password });
        const data = response.data;
        sessionStorage.setItem("aios_token", data.token);
        sessionStorage.setItem("aios_csrf", data.csrf);
        sessionStorage.setItem("aios_user", JSON.stringify(data.user));
        onAuthenticated(data.user);
      }
    } catch (error) {
      setMessage(
        error?.response?.data?.error ||
        "Please check your details and try again."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-shell">
      <div className="auth-orb orb-one" />
      <div className="auth-orb orb-two" />
      <div className="auth-grid" />

      <div className="auth-content">
        <div className="auth-brand">
          <div className="auth-logo">AIOS</div>
          <div>
            <span>ENTERPRISE AI OPERATING SYSTEM</span>
            <h1>Autonomous Enterprise AIOS</h1>
          </div>
        </div>

        <div className="auth-layout">
          <div className="auth-hero">
            <div className="hero-badge">● SYSTEM INTELLIGENCE ONLINE</div>
            <h2>
              Detect.<br />
              Decide.<br />
              <em>Act Autonomously.</em>
            </h2>
            <p>
              AI-powered fraud detection, enterprise intelligence,
              governed autonomous actions and real-time risk operations.
            </p>

            <div className="auth-pipeline">
              <span>OBSERVE</span>
              <i>→</i>
              <span>REASON</span>
              <i>→</i>
              <span>ACT</span>
              <i>→</i>
              <span>VERIFY</span>
            </div>
          </div>

          <div className="auth-card">
            <div className="auth-card-top">
              <span>{mode === "login" ? "WELCOME BACK" : "CREATE ACCESS"}</span>
              <strong>AIOS</strong>
            </div>

            <h3>{mode === "login" ? "Enter your command center" : "Create your AIOS account"}</h3>
            <p>
              {mode === "login"
                ? "Sign in to access enterprise intelligence."
                : "Use any name, email and password you choose."}
            </p>

            <form onSubmit={submit}>
              {mode === "register" && (
                <label>
                  <span>NAME</span>
                  <input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Your name"
                    required
                  />
                </label>
              )}

              <label>
                <span>EMAIL</span>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                />
              </label>

              <label>
                <span>PASSWORD</span>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="At least 6 characters"
                  minLength={6}
                  required
                />
              </label>

              {message && <div className="auth-message">{message}</div>}

              <button className="auth-submit" type="submit" disabled={busy}>
                {busy
                  ? "SECURING ACCESS..."
                  : mode === "login"
                    ? "ENTER AIOS"
                    : "CREATE ACCOUNT"}
              </button>
            </form>

            <button
              type="button"
              className="auth-switch"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setMessage("");
              }}
            >
              {mode === "login"
                ? "New here? Create an account"
                : "Already registered? Sign in"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

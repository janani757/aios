import React, { useState } from "react";
import {
    loginUser,
    registerUser,
} from "../services/api";

export default function AuthScreen({ onLoginSuccess }) {
    const [mode, setMode] = useState("login");

    const [name, setName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit(event) {
        event.preventDefault();

        setError("");

        if (!email.trim() || !password.trim()) {
            setError("Please enter your email and password.");
            return;
        }

        if (
            mode === "register" &&
            !name.trim()
        ) {
            setError("Please enter your name.");
            return;
        }

        setLoading(true);

        try {
            let response;

            if (mode === "login") {
                response = await loginUser(
                    email.trim(),
                    password
                );
            } else {
                response = await registerUser(
                    name.trim(),
                    email.trim(),
                    password
                );
            }

            const data = response?.data || {};

            const user =
                data.user ||
                data.data?.user;

            if (
                data.success &&
                user
            ) {
                onLoginSuccess(user);
                return;
            }

            setError(
                data.error ||
                "Please check your details and try again."
            );
        } catch (err) {
            console.error(
                "Authentication error:",
                err
            );

            if (mode === "login") {
                setError(
                    "Please check your email and password."
                );
            } else {
                setError(
                    err?.response?.data?.error ||
                    "Unable to create the account."
                );
            }
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="aios-auth-page">

            <div className="aios-background">
                <div className="aios-glow glow-one" />
                <div className="aios-glow glow-two" />
                <div className="aios-glow glow-three" />

                <div className="aios-grid" />

                <div className="aios-orbit orbit-one" />
                <div className="aios-orbit orbit-two" />
            </div>

            {/* LEFT BRAND SECTION */}

            <section className="aios-brand-panel">

                <div className="aios-brand-logo">
                    AIOS
                </div>

                <div className="aios-brand-kicker">
                    ENTERPRISE AI OPERATING SYSTEM
                </div>

                <h1>
                    Autonomous intelligence
                    <br />
                    for the enterprise.
                </h1>

                <p>
                    Detect fraud, understand risk,
                    investigate anomalies and safely
                    execute enterprise decisions with AI.
                </p>

                <div className="aios-flow">

                    <div className="flow-item">
                        <span>01</span>
                        Observe
                    </div>

                    <div className="flow-line" />

                    <div className="flow-item">
                        <span>02</span>
                        Reason
                    </div>

                    <div className="flow-line" />

                    <div className="flow-item">
                        <span>03</span>
                        Govern
                    </div>

                    <div className="flow-line" />

                    <div className="flow-item">
                        <span>04</span>
                        Act
                    </div>

                    <div className="flow-line" />

                    <div className="flow-item">
                        <span>05</span>
                        Verify
                    </div>
                </div>

                <div className="aios-brand-stats">

                    <div>
                        <strong>20K</strong>
                        <span>Transactions</span>
                    </div>

                    <div>
                        <strong>3.5K+</strong>
                        <span>Fraud signals</span>
                    </div>

                    <div>
                        <strong>100%</strong>
                        <span>Verified actions</span>
                    </div>

                </div>

            </section>

            {/* LOGIN */}

            <section className="aios-auth-side">

                <div className="aios-auth-card">

                    <div className="aios-auth-mini-logo">
                        AI
                    </div>

                    <div className="aios-auth-heading">

                        <span>
                            SECURE AIOS ACCESS
                        </span>

                        <h2>
                            {mode === "login"
                                ? "Welcome back"
                                : "Create your account"}
                        </h2>

                        <p>
                            {mode === "login"
                                ? "Sign in to access your enterprise command center."
                                : "Create your AIOS account to continue."}
                        </p>

                    </div>

                    <div className="aios-auth-toggle">

                        <button
                            type="button"
                            className={
                                mode === "login"
                                    ? "active"
                                    : ""
                            }
                            onClick={() => {
                                setMode("login");
                                setError("");
                            }}
                        >
                            Login
                        </button>

                        <button
                            type="button"
                            className={
                                mode === "register"
                                    ? "active"
                                    : ""
                            }
                            onClick={() => {
                                setMode("register");
                                setError("");
                            }}
                        >
                            Create Account
                        </button>

                    </div>

                    <form
                        className="aios-auth-form"
                        onSubmit={handleSubmit}
                    >

                        {mode === "register" && (
                            <label>
                                <span>Name</span>

                                <input
                                    type="text"
                                    value={name}
                                    onChange={(e) =>
                                        setName(
                                            e.target.value
                                        )
                                    }
                                    placeholder="Enter your name"
                                    autoComplete="name"
                                />
                            </label>
                        )}

                        <label>
                            <span>Email Address</span>

                            <input
                                type="email"
                                value={email}
                                onChange={(e) =>
                                    setEmail(
                                        e.target.value
                                    )
                                }
                                placeholder="you@example.com"
                                autoComplete="email"
                            />
                        </label>

                        <label>
                            <span>Password</span>

                            <input
                                type="password"
                                value={password}
                                onChange={(e) =>
                                    setPassword(
                                        e.target.value
                                    )
                                }
                                placeholder="Enter password"
                                autoComplete={
                                    mode === "login"
                                        ? "current-password"
                                        : "new-password"
                                }
                            />
                        </label>

                        {error && (
                            <div className="aios-auth-error">
                                {error}
                            </div>
                        )}

                        <button
                            type="submit"
                            className="aios-auth-submit"
                            disabled={loading}
                        >
                            <span>
                                {loading
                                    ? "Authenticating..."
                                    : mode === "login"
                                        ? "Enter AIOS"
                                        : "Create AIOS Account"}
                            </span>

                            <b>→</b>
                        </button>

                    </form>

                    <div className="aios-security-note">

                        <span>🔐</span>

                        <div>
                            <strong>
                                Protected enterprise access
                            </strong>

                            <small>
                                JWT authentication · Role-based access
                            </small>
                        </div>

                    </div>

                </div>

            </section>

        </div>
    );
}
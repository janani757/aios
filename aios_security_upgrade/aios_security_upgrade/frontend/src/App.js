import React, { useEffect, useState } from "react";
import "./App.css";
import "./global.css";
import "./theme.css";
import "./animation.css";

import AuthScreen from "./components/AuthScreen";
import { getMe, logout } from "./services/api";

import KPICards from "./components/kpicards";
import AnalyticsChart from "./components/analyticschart";
import NotificationPanel from "./components/Notificationpanel";
import RealtimeCard from "./components/realtimecard";
import ChatBot from "./components/chatbot";
import PredictionForm from "./components/predictionform";
import ExecutiveIntelligence from "./components/Executiveintelligence";
import AutonomyPanel from "./components/Autonomypanel";
import BusinessImpact from "./components/Businessimpact";
import FraudIntelligence from "./components/Fraudintelligence";
import CustomerRisk from "./components/customerrisk";
import IncidentPanel from "./components/Incidentpanel";
import GovernancePanel from "./components/Governancepanel";
import AIMap from "./components/AIMap";
import TransactionInvestigation from "./components/Transactioninvestigation";
import EnterpriseCopilot from "./components/Enterprisecopilot";
import AnomalyDetection from "./components/Anomalydetection";

function Dashboard({ user, onLogout }) {
  return (
    <div className="dashboard">
      <header className="header">
        <div>
          <div className="eyebrow">ENTERPRISE AI OPERATING SYSTEM</div>
          <h1>Autonomous Enterprise AIOS</h1>
          <p>AI Powered Fraud Detection & Enterprise Intelligence</p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div className="status-pill success">
            <span className="status-dot" /> SYSTEM ONLINE
          </div>
          <button
            type="button"
            onClick={onLogout}
            style={{ border: 0, borderRadius: 10, padding: "9px 13px", cursor: "pointer" }}
          >
            Logout
          </button>
        </div>
      </header>

      <section className="dashboard-section"><KPICards /></section>
      <section className="dashboard-section"><ExecutiveIntelligence /></section>
      <section className="dashboard-section"><AutonomyPanel /></section>

      <section className="grid-two dashboard-section">
        <EnterpriseCopilot />
        <FraudIntelligence />
      </section>

      <section className="grid-two dashboard-section">
        <TransactionInvestigation />
        <AnomalyDetection />
      </section>

      <section className="dashboard-section"><AIMap /></section>

      <section className="grid-two dashboard-section">
        <BusinessImpact />
        <CustomerRisk />
      </section>

      <section className="grid-two dashboard-section">
        <IncidentPanel />
        <GovernancePanel />
      </section>

      <section className="grid-two dashboard-section">
        <AnalyticsChart />
        <RealtimeCard />
      </section>

      <section className="grid-two dashboard-section">
        <NotificationPanel />
        <PredictionForm />
      </section>

      <section className="dashboard-section"><ChatBot /></section>
    </div>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const cached = sessionStorage.getItem("aios_user");
    if (cached) {
      try { setUser(JSON.parse(cached)); } catch (_) {}
    }

    getMe()
      .then((response) => {
        if (response.data?.success) {
          setUser(response.data.user);
          sessionStorage.setItem("aios_user", JSON.stringify(response.data.user));
        }
      })
      .catch(() => {
        sessionStorage.removeItem("aios_token");
        sessionStorage.removeItem("aios_csrf");
        sessionStorage.removeItem("aios_user");
        setUser(null);
      })
      .finally(() => setChecking(false));

    const expired = () => setUser(null);
    window.addEventListener("aios-auth-expired", expired);
    return () => window.removeEventListener("aios-auth-expired", expired);
  }, []);

  const handleLogout = async () => {
    try { await logout(); } catch (_) {}
    sessionStorage.removeItem("aios_token");
    sessionStorage.removeItem("aios_csrf");
    sessionStorage.removeItem("aios_user");
    setUser(null);
  };

  if (checking) {
    return (
      <div className="auth-shell">
        <div className="glow-ai-icon">AI</div>
      </div>
    );
  }

  if (!user) {
    return <AuthScreen onAuthenticated={setUser} />;
  }

  return <Dashboard user={user} onLogout={handleLogout} />;
}

import React, { useState } from "react";
import PredictionForm from "./PredictionForm";
import AIMap from "./AIMap";
import AnalyticsChart from "./analyticschart";
import GovernancePanel from "./GovernancePanel";
import IncidentPanel from "./IncidentPanel";
import RealtimeCard from "./RealtimeCard";
import CustomerRisk from "./CustomerRisk";
import "./AIOSIntegratedDashboard.css";

const MODULES = [
  { id: "prediction", label: "Prediction Engine", icon: "⌁" },
  { id: "map", label: "District Map", icon: "⌖" },
  { id: "analytics", label: "District Analytics", icon: "▥" },
  { id: "governance", label: "Governance", icon: "✓" },
  { id: "incidents", label: "Incident Workflow", icon: "⚑" },
  { id: "realtime", label: "Realtime & Customer Risk", icon: "◉" }
];

export default function AIOSIntegratedDashboard() {
  const [active, setActive] = useState("prediction");

  const renderModule = () => {
    switch (active) {
      case "prediction":
        return <PredictionForm />;
      case "map":
        return <AIMap />;
      case "analytics":
        return <AnalyticsChart />;
      case "governance":
        return <GovernancePanel />;
      case "incidents":
        return <IncidentPanel />;
      case "realtime":
        return (
          <div className="aios-realtime-grid">
            <RealtimeCard />
            <CustomerRisk />
          </div>
        );
      default:
        return <PredictionForm />;
    }
  };

  return (
    <main className="aios-shell">
      <header className="aios-header">
        <div>
          <div className="aios-eyebrow">AUTONOMOUS ENTERPRISE</div>
          <h1>AIOS Control Center</h1>
          <p>Unified fraud intelligence, district monitoring and response workflow</p>
        </div>
        <div className="aios-live">
          <span className="aios-live-dot" />
          Integrated workspace
        </div>
      </header>

      <nav className="aios-nav" aria-label="AIOS modules">
        {MODULES.map((item) => (
          <button
            key={item.id}
            type="button"
            className={`aios-nav-item ${active === item.id ? "active" : ""}`}
            onClick={() => setActive(item.id)}
          >
            <span className="aios-nav-icon">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <section className="aios-content" key={active}>
        {renderModule()}
      </section>

      <footer className="aios-footer">
        AIOS · Six connected modules
      </footer>
    </main>
  );
}

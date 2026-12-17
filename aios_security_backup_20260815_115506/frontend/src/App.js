import "./App.css";
import "./global.css";
import "./theme.css";
import "./animation.css";

// ============================================================
// EXISTING COMPONENTS
// ============================================================

import KPICards from "./components/kpicards";
import AnalyticsChart from "./components/analyticschart";
import NotificationPanel from "./components/Notificationpanel";
import RealtimeCard from "./components/realtimecard";
import ChatBot from "./components/chatbot";
import PredictionForm from "./components/predictionform";

// ============================================================
// ENTERPRISE AIOS COMPONENTS
// ============================================================

import ExecutiveIntelligence
    from "./components/Executiveintelligence";

import AutonomyPanel
    from "./components/Autonomypanel";

import BusinessImpact
    from "./components/Businessimpact";

import FraudIntelligence
    from "./components/Fraudintelligence";

import CustomerRisk
    from "./components/customerrisk";

import IncidentPanel
    from "./components/Incidentpanel";

import GovernancePanel
    from "./components/Governancepanel";

import AIMap
    from "./components/AIMap";

import TransactionInvestigation
    from "./components/Transactioninvestigation";

import EnterpriseCopilot
    from "./components/Enterprisecopilot";

import AnomalyDetection
    from "./components/Anomalydetection";


// ============================================================
// APP
// ============================================================

function App() {

    return (
        <div className="dashboard">

            {/* ================================================= */}
            {/* HEADER */}
            {/* ================================================= */}

            <header className="header">

                <div>

                    <div className="eyebrow">
                        ENTERPRISE AI OPERATING SYSTEM
                    </div>

                    <h1>
                        Autonomous Enterprise AIOS
                    </h1>

                    <p>
                        AI Powered Fraud Detection &
                        Enterprise Intelligence
                    </p>

                </div>

                <div className="status-pill success">

                    <span className="status-dot" />

                    SYSTEM ONLINE

                </div>

            </header>


            {/* ================================================= */}
            {/* KPI */}
            {/* ================================================= */}

            <section className="dashboard-section">
                <KPICards />
            </section>


            {/* ================================================= */}
            {/* EXECUTIVE INTELLIGENCE */}
            {/* ================================================= */}

            <section className="dashboard-section">
                <ExecutiveIntelligence />
            </section>


            {/* ================================================= */}
            {/* AUTONOMOUS CONTROL CENTER */}
            {/* ================================================= */}

            <section className="dashboard-section">
                <AutonomyPanel />
            </section>


            {/* ================================================= */}
            {/* AI COPILOT + FRAUD PREDICTION */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <EnterpriseCopilot />

                <FraudIntelligence />

            </section>


            {/* ================================================= */}
            {/* TRANSACTION INVESTIGATION + ANOMALY */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <TransactionInvestigation />

                <AnomalyDetection />

            </section>


            {/* ================================================= */}
            {/* AI FRAUD INTELLIGENCE MAP */}
            {/* ================================================= */}

            <section className="dashboard-section">

                <AIMap />

            </section>


            {/* ================================================= */}
            {/* BUSINESS IMPACT + CUSTOMER RISK */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <BusinessImpact />

                <CustomerRisk />

            </section>


            {/* ================================================= */}
            {/* INCIDENT WORKFLOW + GOVERNANCE */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <IncidentPanel />

                <GovernancePanel />

            </section>


            {/* ================================================= */}
            {/* ANALYTICS + REALTIME */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <AnalyticsChart />

                <RealtimeCard />

            </section>


            {/* ================================================= */}
            {/* ALERTS + EXISTING PREDICTION */}
            {/* ================================================= */}

            <section className="grid-two dashboard-section">

                <NotificationPanel />

                <PredictionForm />

            </section>


            {/* ================================================= */}
            {/* ORIGINAL CHAT ASSISTANT */}
            {/* ================================================= */}

            <section className="dashboard-section">

                <ChatBot />

            </section>

        </div>
    );
}


export default App;
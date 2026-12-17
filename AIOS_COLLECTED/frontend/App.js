import React, { useEffect, useState } from "react";

import "./App.css";
import "./global.css";
import "./theme.css";
import "./animation.css";
import "./aios-shell.css";

// ============================================================
// AUTH
// ============================================================

import AuthScreen from "./components/Authscreen";

import {
    getCurrentUser,
    getStoredToken,
    clearAuthTokens,
    logoutUser,
} from "./services/api";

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
// AIOS COMPONENTS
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

    const [authenticated, setAuthenticated] =
        useState(false);

    const [user, setUser] =
        useState(null);

    const [checkingAuth, setCheckingAuth] =
        useState(true);

    const [activeSection, setActiveSection] =
        useState("overview");


    // ========================================================
    // CHECK EXISTING LOGIN
    // ========================================================

    useEffect(() => {

        async function checkAuthentication() {

            const token =
                getStoredToken();

            if (!token) {
                setAuthenticated(false);
                setCheckingAuth(false);
                return;
            }

            try {

                const response =
                    await getCurrentUser();

                const currentUser =
                    response?.data?.user ||
                    response?.data?.data ||
                    response?.data;

                if (currentUser) {

                    setUser(currentUser);
                    setAuthenticated(true);

                } else {

                    clearAuthTokens();
                    setAuthenticated(false);
                }

            } catch (error) {

                console.error(
                    "AIOS authentication check:",
                    error
                );

                clearAuthTokens();
                setAuthenticated(false);

            } finally {

                setCheckingAuth(false);
            }
        }

        checkAuthentication();

    }, []);


    // ========================================================
    // LOGIN SUCCESS
    // ========================================================

    function handleLoginSuccess(loggedInUser) {

        setUser(loggedInUser);

        setAuthenticated(true);

        setActiveSection("overview");
    }


    // ========================================================
    // LOGOUT
    // ========================================================

    async function handleLogout() {

        try {

            await logoutUser();

        } catch (error) {

            console.error(
                "Logout error:",
                error
            );

            clearAuthTokens();
        }

        setUser(null);

        setAuthenticated(false);
    }


    // ========================================================
    // SPLASH SCREEN
    // ========================================================

    if (checkingAuth) {

        return (
            <div className="aios-splash">

                <div className="aios-splash-orbit">

                    <div className="aios-splash-core">
                        AIOS
                    </div>

                </div>

                <div className="aios-splash-title">
                    AUTONOMOUS ENTERPRISE AIOS
                </div>

                <div className="aios-splash-subtitle">
                    Initializing Enterprise Intelligence...
                </div>

            </div>
        );
    }


    // ========================================================
    // HOMEPAGE + LOGIN
    // ========================================================

    if (!authenticated) {

        return (
            <AuthScreen
                onLoginSuccess={
                    handleLoginSuccess
                }
            />
        );
    }


    // ========================================================
    // SIDEBAR NAVIGATION
    // ========================================================

    const navigation = [

        {
            id: "overview",
            icon: "⌂",
            label: "Overview",
            target: "overview",
        },

        {
            id: "copilot",
            icon: "✦",
            label: "AI Copilot",
            target: "copilot",
        },

        {
            id: "fraud",
            icon: "◈",
            label: "Fraud Intelligence",
            target: "fraud",
        },

        {
            id: "investigation",
            icon: "⌕",
            label: "Investigation",
            target: "investigation",
        },

        {
            id: "anomaly",
            icon: "◎",
            label: "Anomaly Detection",
            target: "anomaly",
        },

        {
            id: "map",
            icon: "⌖",
            label: "AI Fraud Map",
            target: "map",
        },

        {
            id: "business",
            icon: "◆",
            label: "Business Impact",
            target: "business",
        },

        {
            id: "risk",
            icon: "◉",
            label: "Customer Risk",
            target: "risk",
        },

        {
            id: "security",
            icon: "!",
            label: "Security",
            target: "security",
        },

        {
            id: "governance",
            icon: "◇",
            label: "Governance",
            target: "governance",
        },

        {
            id: "realtime",
            icon: "⚡",
            label: "Realtime",
            target: "realtime",
        },

        {
            id: "prediction",
            icon: "✧",
            label: "Fraud Prediction",
            target: "prediction",
        },
    ];


    function scrollToSection(
        section
    ) {

        setActiveSection(section);

        const element =
            document.getElementById(
                `aios-${section}`
            );

        if (element) {

            element.scrollIntoView({
                behavior: "smooth",
                block: "start",
            });
        }
    }


    // ========================================================
    // DASHBOARD
    // ========================================================

    return (

        <div className="aios-app-shell">

            {/* =================================================
               SIDEBAR
            ================================================== */}

            <aside className="aios-sidebar">

                <div className="aios-sidebar-brand">

                    <div className="aios-sidebar-logo">
                        AIOS
                    </div>

                    <div>
                        <strong>
                            Autonomous AIOS
                        </strong>

                        <span>
                            Enterprise Intelligence
                        </span>
                    </div>

                </div>


                <div className="aios-sidebar-status">

                    <span className="aios-sidebar-status-dot" />

                    SYSTEM ONLINE

                </div>


                <nav className="aios-sidebar-nav">

                    <div className="aios-sidebar-group-title">
                        COMMAND CENTER
                    </div>


                    {navigation.map(
                        (item) => (

                            <button
                                key={item.id}
                                type="button"
                                className={
                                    activeSection === item.id
                                        ? "aios-nav-item active"
                                        : "aios-nav-item"
                                }
                                onClick={() =>
                                    scrollToSection(
                                        item.target
                                    )
                                }
                            >

                                <span className="aios-nav-icon">
                                    {item.icon}
                                </span>

                                <span className="aios-nav-label">
                                    {item.label}
                                </span>

                            </button>

                        )
                    )}

                </nav>


                <div className="aios-sidebar-footer">

                    <div className="aios-user-card">

                        <div className="aios-user-avatar">

                            {(
                                user?.name ||
                                "A"
                            )
                                .charAt(0)
                                .toUpperCase()}

                        </div>


                        <div className="aios-user-details">

                            <strong>
                                {
                                    user?.name ||
                                    "AIOS User"
                                }
                            </strong>

                            <span>
                                {
                                    user?.role ||
                                    "analyst"
                                }
                            </span>

                        </div>

                    </div>


                    <button
                        type="button"
                        className="aios-logout-button"
                        onClick={
                            handleLogout
                        }
                    >
                        ↪ Logout
                    </button>

                </div>

            </aside>


            {/* =================================================
               MAIN
            ================================================== */}

            <main className="aios-main">

                {/* =================================================
                   TOP BAR
                ================================================== */}

                <header className="aios-topbar">

                    <div>

                        <div className="aios-topbar-kicker">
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


                    <div className="aios-topbar-right">

                        <div className="aios-live-pill">

                            <span />

                            LIVE

                        </div>


                        <div className="aios-topbar-user">

                            <div className="aios-user-avatar small">

                                {(
                                    user?.name ||
                                    "A"
                                )
                                    .charAt(0)
                                    .toUpperCase()}

                            </div>

                            <div>

                                <strong>
                                    {
                                        user?.name ||
                                        "AIOS User"
                                    }
                                </strong>

                                <span>
                                    {
                                        user?.role ||
                                        "analyst"
                                    }
                                </span>

                            </div>

                        </div>

                    </div>

                </header>


                {/* =================================================
                   OVERVIEW
                ================================================== */}

                <section
                    id="aios-overview"
                    className="aios-dashboard-section"
                >
                    <KPICards />
                </section>


                {/* =================================================
                   EXECUTIVE INTELLIGENCE
                ================================================== */}

                <section
                    className="aios-dashboard-section"
                >
                    <ExecutiveIntelligence />
                </section>


                {/* =================================================
                   AUTONOMOUS CONTROL
                ================================================== */}

                <section
                    className="aios-dashboard-section"
                >
                    <AutonomyPanel />
                </section>


                {/* =================================================
                   COPILOT + FRAUD
                ================================================== */}

                <section
                    id="aios-copilot"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <EnterpriseCopilot />

                    <div id="aios-fraud">
                        <FraudIntelligence />
                    </div>

                </section>


                {/* =================================================
                   INVESTIGATION + ANOMALY
                ================================================== */}

                <section
                    id="aios-investigation"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <TransactionInvestigation />

                    <div id="aios-anomaly">
                        <AnomalyDetection />
                    </div>

                </section>


                {/* =================================================
                   MAP
                ================================================== */}

                <section
                    id="aios-map"
                    className="aios-dashboard-section"
                >

                    <AIMap />

                </section>


                {/* =================================================
                   BUSINESS + RISK
                ================================================== */}

                <section
                    id="aios-business"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <BusinessImpact />

                    <div id="aios-risk">
                        <CustomerRisk />
                    </div>

                </section>


                {/* =================================================
                   SECURITY + GOVERNANCE
                ================================================== */}

                <section
                    id="aios-security"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <IncidentPanel />

                    <div id="aios-governance">
                        <GovernancePanel />
                    </div>

                </section>


                {/* =================================================
                   ANALYTICS + REALTIME
                ================================================== */}

                <section
                    id="aios-realtime"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <AnalyticsChart />

                    <RealtimeCard />

                </section>


                {/* =================================================
                   NOTIFICATIONS + PREDICTION
                ================================================== */}

                <section
                    id="aios-prediction"
                    className="aios-grid-two aios-dashboard-section"
                >

                    <NotificationPanel />

                    <PredictionForm />

                </section>


                {/* =================================================
                   ORIGINAL CHAT
                ================================================== */}

                <section
                    className="aios-dashboard-section"
                >

                    <ChatBot />

                </section>


                {/* =================================================
                   FOOTER
                ================================================== */}

                <footer className="aios-footer">

                    <span>
                        AIOS Enterprise Intelligence Platform
                    </span>

                    <span>
                        Secure · Governed · Verified
                    </span>

                </footer>

            </main>

        </div>
    );
}


export default App;
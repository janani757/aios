
import React, { useEffect, useState } from "react";

import "./App.css";
import "./global.css";
import "./theme.css";
import "./animation.css";
import "./aios-shell.css";

// AUTH
import AuthScreen from "./components/Authscreen";

import {
    getCurrentUser,
    getStoredToken,
    clearAuthTokens,
    logoutUser,
} from "./services/api";

// EXISTING COMPONENTS
import KPICards from "./components/kpicards";
import AnalyticsChart from "./components/analyticschart";
import NotificationPanel from "./components/Notificationpanel";
import RealtimeCard from "./components/realtimecard";
import ChatBot from "./components/chatbot";
import PredictionForm from "./components/predictionform";
import LivePredictionWorkspace from "./components/LivePredictionWorkspace";

// AIOS COMPONENTS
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

// LIVE PREDICTION MONITOR
import LivePredictionInsights from "./components/LivePredictionInsights";
import PredictionReportingPanel from "./components/PredictionReportingPanel";
import UnifiedTransactionTable from "./components/UnifiedTransactionTable";


function App() {

    const [authenticated, setAuthenticated] = useState(false);
    const [user, setUser] = useState(null);
    const [checkingAuth, setCheckingAuth] = useState(true);
    const [activeSection, setActiveSection] = useState("overview");


    // ========================================================
    // CHECK EXISTING LOGIN
    // ========================================================

    useEffect(() => {

        let isMounted = true;

        async function checkAuthentication() {

            const token = getStoredToken();

            if (!token) {

                if (isMounted) {
                    setAuthenticated(false);
                    setCheckingAuth(false);
                }

                return;
            }

            try {

                const response = await getCurrentUser();

                const currentUser =
                    response?.data?.user ||
                    response?.data?.data ||
                    response?.data;

                if (!isMounted) return;

                if (
                    currentUser &&
                    typeof currentUser === "object"
                ) {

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

                if (isMounted) {

                    clearAuthTokens();
                    setUser(null);
                    setAuthenticated(false);

                }

            } finally {

                if (isMounted) {
                    setCheckingAuth(false);
                }

            }

        }

        checkAuthentication();

        return () => {
            isMounted = false;
        };

    }, []);


    // ========================================================
    // LOGIN SUCCESS
    // ========================================================

    function handleLoginSuccess(loggedInUser) {

        setUser(loggedInUser || null);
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

            console.error("Logout error:", error);
            clearAuthTokens();

        } finally {

            setUser(null);
            setAuthenticated(false);
            setActiveSection("overview");

        }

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
    // LOGIN SCREEN
    // ========================================================

    if (!authenticated) {

        return (
            <AuthScreen
                onLoginSuccess={handleLoginSuccess}
            />
        );

    }


    // ========================================================
    // SIDEBAR NAVIGATION
    // ========================================================

    const navigation = [

        {
            id: "prediction",
            icon: "âœ§",
            label: "1. Prediction Engine",
            target: "prediction"
        },

        {
            id: "map",
            icon: "âŒ–",
            label: "2. District Map",
            target: "map"
        },

        {
            id: "analytics",
            icon: "â–¥",
            label: "3. District Analytics",
            target: "analytics"
        },

        {
            id: "governance",
            icon: "â—‡",
            label: "4. Governance",
            target: "governance"
        },

        {
            id: "incidents",
            icon: "âš‘",
            label: "5. Incident Workflow",
            target: "incidents"
        },

        {
            id: "realtime",
            icon: "âš¡",
            label: "6. Realtime & Customer Risk",
            target: "realtime"
        },

        {
            id: "overview",
            icon: "âŒ‚",
            label: "Overview",
            target: "overview"
        },

        {
            id: "copilot",
            icon: "âœ¦",
            label: "AI Copilot",
            target: "copilot"
        },

        {
            id: "fraud",
            icon: "â—ˆ",
            label: "Fraud Intelligence",
            target: "fraud"
        },

        {
            id: "investigation",
            icon: "âŒ•",
            label: "Investigation",
            target: "investigation"
        },

        {
            id: "anomaly",
            icon: "â—Ž",
            label: "Anomaly Detection",
            target: "anomaly"
        },

        {
            id: "business",
            icon: "â—†",
            label: "Business Impact",
            target: "business"
        },

    ];


    // ========================================================
    // NAVIGATION FUNCTION
    // ========================================================

    function scrollToSection(section) {

        setActiveSection(section);

        const element = document.getElementById(
            `aios-${section}`
        );

        if (element) {

            element.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        } else {

            console.warn(
                `AIOS section not found: ${section}`
            );

        }

    }


    // ========================================================
    // MAIN DASHBOARD
    // ========================================================

    return (

        <div className="aios-app-shell">


            {/* =================================================
                SIDEBAR
            ================================================= */}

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


                    {/* SIX CORE MODULES */}

                    <div className="aios-sidebar-group-title">
                        SIX CORE MODULES
                    </div>


                    {navigation.slice(0, 6).map((item) => (

                        <button
                            key={item.id}
                            type="button"
                            className={
                                activeSection === item.target
                                    ? "aios-nav-item active"
                                    : "aios-nav-item"
                            }
                            onClick={() =>
                                scrollToSection(item.target)
                            }
                        >

                            <span className="aios-nav-icon">
                                {item.icon}
                            </span>

                            <span className="aios-nav-label">
                                {item.label}
                            </span>

                        </button>

                    ))}


                    {/* COMMAND CENTER */}

                    <div className="aios-sidebar-group-title">
                        COMMAND CENTER
                    </div>


                    {navigation.slice(6).map((item) => (

                        <button
                            key={item.id}
                            type="button"
                            className={
                                activeSection === item.target
                                    ? "aios-nav-item active"
                                    : "aios-nav-item"
                            }
                            onClick={() =>
                                scrollToSection(item.target)
                            }
                        >

                            <span className="aios-nav-icon">
                                {item.icon}
                            </span>

                            <span className="aios-nav-label">
                                {item.label}
                            </span>

                        </button>

                    ))}

                </nav>


                {/* SIDEBAR FOOTER */}

                <div className="aios-sidebar-footer">

                    <div className="aios-user-card">

                        <div className="aios-user-avatar">

                            {(user?.name || "A")
                                .charAt(0)
                                .toUpperCase()}

                        </div>

                        <div className="aios-user-details">

                            <strong>
                                {user?.name || "AIOS User"}
                            </strong>

                            <span>
                                {user?.role || "analyst"}
                            </span>

                        </div>

                    </div>


                    <button
                        type="button"
                        className="aios-logout-button"
                        onClick={handleLogout}
                    >

                        â†ª Logout

                    </button>

                </div>

            </aside>



            {/* =================================================
                MAIN CONTENT
            ================================================= */}

            <main className="aios-main">


                {/* TOP BAR */}

                <header className="aios-topbar">

                    <div>

                        <div className="aios-topbar-kicker">
                            ENTERPRISE AI OPERATING SYSTEM
                        </div>

                        <h1>
                            Autonomous Enterprise AIOS
                        </h1>

                        <p>
                            AI Powered Fraud Detection
                            &amp; Enterprise Intelligence
                        </p>

                    </div>


                    <div className="aios-topbar-right">


                        <div className="aios-live-pill">

                            <span />

                            LIVE

                        </div>


                        <div className="aios-topbar-user">

                            <div className="aios-user-avatar small">

                                {(user?.name || "A")
                                    .charAt(0)
                                    .toUpperCase()}

                            </div>

                            <div>

                                <strong>
                                    {user?.name || "AIOS User"}
                                </strong>

                                <span>
                                    {user?.role || "analyst"}
                                </span>

                            </div>

                        </div>

                    </div>

                </header>



                
                <section id="aios-prediction" className="aios-dashboard-section">
                    <PredictionForm />
                </section>

                <section className="aios-dashboard-section">
                    <LivePredictionWorkspace />
                </section>

                {/* =================================================
                    FOOTER
                ================================================= */}

                <footer className="aios-footer">

                    <span>
                        AIOS Enterprise Intelligence Platform
                    </span>

                    <span>
                        Secure Â· Governed Â· Verified
                    </span>

                </footer>


            </main>

        </div>

    );

}


export default App;


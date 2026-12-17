import React, {
    useEffect,
    useMemo,
    useState,
} from "react";

import {
    getIncidents,
    getIncident,
    investigateIncident,
    analyzeIncidentFinance,
    checkIncidentOperations,
    mitigateIncident,
    verifyIncident,
} from "../services/api";


export default function IncidentPanel() {

    const [incidents, setIncidents] =
        useState([]);

    const [securityCases, setSecurityCases] =
        useState([]);

    const [selectedIncident, setSelectedIncident] =
        useState(null);

    const [loading, setLoading] =
        useState(true);

    const [working, setWorking] =
        useState(false);

    const [error, setError] =
        useState("");

    const [message, setMessage] =
        useState("");


    // ========================================================
    // SAFE ARRAY EXTRACTION
    // ========================================================

    function extractArray(payload) {

        if (Array.isArray(payload)) {
            return payload;
        }

        if (Array.isArray(payload?.data)) {
            return payload.data;
        }

        if (Array.isArray(payload?.incidents)) {
            return payload.incidents;
        }

        if (Array.isArray(payload?.security_cases)) {
            return payload.security_cases;
        }

        if (Array.isArray(payload?.cases)) {
            return payload.cases;
        }

        return [];
    }


    // ========================================================
    // NORMALIZE INCIDENT
    // ========================================================

    function normalizeIncident(item) {

        const status =
            String(
                item?.status ||
                item?.state ||
                "OPEN"
            ).toUpperCase();


        return {
            ...item,

            incident_id:
                item?.incident_id ||
                item?.incidentId ||
                item?.id ||
                "UNKNOWN",

            transaction_id:
                item?.transaction_id ||
                item?.transactionId ||
                item?.TransactionID ||
                null,

            risk_score:
                Number(
                    item?.risk_score ??
                    item?.riskScore ??
                    0
                ),

            risk_level:
                String(
                    item?.risk_level ||
                    item?.riskLevel ||
                    "MEDIUM"
                ).toUpperCase(),

            status,

            created_at:
                item?.created_at ||
                item?.createdAt ||
                item?.timestamp ||
                "",

            title:
                item?.title ||
                item?.description ||
                "Enterprise security incident",

            department:
                item?.department ||
                item?.assigned_department ||
                "Security",

            action:
                item?.action ||
                item?.recommended_action ||
                "Review required",
        };
    }


    // ========================================================
    // LOAD DATA
    // ========================================================

    async function load() {

        try {

            setError("");

            const response =
                await getIncidents();


            const payload =
                response?.data?.data ||
                response?.data ||
                {};


            const incidentRows =
                extractArray(
                    payload
                );


            const normalized =
                incidentRows.map(
                    normalizeIncident
                );


            setIncidents(
                normalized
            );


            /*
             * Some backend versions return security cases
             * together with incidents.
             */

            let cases =
                extractArray(
                    payload?.security_cases
                );


            if (!cases.length) {

                cases =
                    extractArray(
                        response?.data?.security_cases
                    );
            }


            setSecurityCases(
                cases
            );


        } catch (err) {

            console.error(
                "Incident loading error:",
                err
            );

            setError(
                err?.response?.data?.error ||
                "Unable to load enterprise incidents."
            );

        } finally {

            setLoading(false);
        }
    }


    useEffect(() => {

        load();

        const timer =
            setInterval(
                load,
                7000
            );

        return () =>
            clearInterval(timer);

    }, []);


    // ========================================================
    // ACTIVE INCIDENTS
    // ========================================================

    const activeIncidents =
        useMemo(
            () =>
                incidents.filter(
                    item =>
                        ![
                            "CLOSED",
                            "RESOLVED",
                            "VERIFIED",
                        ].includes(
                            item.status
                        )
                ),
            [incidents]
        );


    // ========================================================
    // ACTIVE SECURITY CASES
    // ========================================================

    const activeSecurityCases =
        useMemo(
            () =>
                securityCases.filter(
                    item =>
                        ![
                            "CLOSED",
                            "RESOLVED",
                            "VERIFIED",
                        ].includes(
                            String(
                                item?.status ||
                                "OPEN"
                            ).toUpperCase()
                        )
                ),
            [securityCases]
        );


    // ========================================================
    // SELECT INCIDENT
    // ========================================================

    async function selectIncident(
        incident
    ) {

        try {

            setSelectedIncident(
                incident
            );

            setMessage("");
            setError("");


            /*
             * Try full incident details.
             */

            if (
                incident.incident_id &&
                incident.incident_id !==
                    "UNKNOWN"
            ) {

                try {

                    const response =
                        await getIncident(
                            incident.incident_id
                        );


                    const details =
                        response?.data?.data ||
                        response?.data;


                    if (details) {

                        setSelectedIncident({
                            ...incident,
                            ...details,
                        });
                    }

                } catch (
                    detailError
                ) {

                    console.warn(
                        "Detailed incident lookup failed:",
                        detailError
                    );
                }
            }

        } catch (err) {

            console.error(
                "Incident selection error:",
                err
            );
        }
    }


    // ========================================================
    // WORKFLOW ACTION
    // ========================================================

    async function performAction(
        action
    ) {

        if (!selectedIncident) {
            return;
        }


        setWorking(true);
        setMessage("");
        setError("");


        const incidentId =
            selectedIncident.incident_id;


        try {

            let response;


            switch (action) {

                case "investigate":

                    response =
                        await investigateIncident(
                            incidentId,
                            {
                                analyst:
                                    "AIOS Security Agent",

                                reason:
                                    "AIOS automated incident investigation.",
                            }
                        );

                    break;


                case "finance":

                    response =
                        await analyzeIncidentFinance(
                            incidentId,
                            {
                                analyst:
                                    "AIOS Finance Agent",
                            }
                        );

                    break;


                case "operations":

                    response =
                        await checkIncidentOperations(
                            incidentId,
                            {
                                analyst:
                                    "AIOS Operations Agent",
                            }
                        );

                    break;


                case "mitigate":

                    response =
                        await mitigateIncident(
                            incidentId,
                            {
                                actor:
                                    "AIOS Executor",

                                reason:
                                    "AIOS risk mitigation workflow.",
                            }
                        );

                    break;


                case "verify":

                    response =
                        await verifyIncident(
                            incidentId,
                            {
                                actor:
                                    "AIOS Verification Agent",

                                reason:
                                    "Post-action verification.",
                            }
                        );

                    break;


                default:
                    return;
            }


            const result =
                response?.data?.data ||
                response?.data ||
                {};


            setSelectedIncident(
                previous => ({
                    ...previous,
                    ...result,
                })
            );


            setMessage(
                `${
                    action.charAt(0).toUpperCase() +
                    action.slice(1)
                } completed successfully.`
            );


            await load();

        } catch (err) {

            console.error(
                `Incident ${action} error:`,
                err
            );


            setError(
                err?.response?.data?.error ||
                `Unable to perform ${action}.`
            );

        } finally {

            setWorking(false);
        }
    }


    // ========================================================
    // RISK CLASS
    // ========================================================

    function riskClass(
        risk
    ) {

        const value =
            String(
                risk || "MEDIUM"
            ).toUpperCase();


        if (
            value === "CRITICAL"
        ) {
            return "danger";
        }

        if (
            value === "HIGH"
        ) {
            return "high";
        }

        if (
            value === "LOW"
        ) {
            return "success";
        }

        return "warning";
    }


    // ========================================================
    // STATUS CLASS
    // ========================================================

    function statusClass(
        status
    ) {

        const value =
            String(
                status || "OPEN"
            ).toUpperCase();


        if (
            [
                "VERIFIED",
                "RESOLVED",
                "CLOSED",
            ].includes(value)
        ) {

            return "success";
        }


        if (
            [
                "MITIGATION",
                "INVESTIGATING",
            ].includes(value)
        ) {

            return "warning";
        }


        return "danger";
    }


    // ========================================================
    // LOADING
    // ========================================================

    if (loading) {

        return (
            <div className="enterprise-card incident-card">

                <div className="card-heading">

                    <div>

                        <div className="eyebrow">
                            SECURITY OPERATIONS
                        </div>

                        <h2>
                            Enterprise Incident Workflow
                        </h2>

                    </div>

                    <div className="status-pill info">
                        LOADING
                    </div>

                </div>

                <div className="prediction-empty">

                    <div className="prediction-ai-icon">
                        AI
                    </div>

                    <strong>
                        Loading security operations...
                    </strong>

                </div>

            </div>
        );
    }


    return (
        <div className="enterprise-card incident-card">

            {/* ================================================= */}
            {/* HEADER */}
            {/* ================================================= */}

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        SECURITY OPERATIONS
                    </div>

                    <h2>
                        Enterprise Incident Workflow
                    </h2>

                    <p>
                        AIOS automatically creates,
                        investigates, mitigates and
                        verifies elevated-risk cases.
                    </p>

                </div>


                <div className="status-pill danger">

                    <span className="status-dot" />

                    MONITORING

                </div>

            </div>


            {/* ================================================= */}
            {/* ERROR / SUCCESS */}
            {/* ================================================= */}

            {error && (

                <div className="investigation-error">
                    {error}
                </div>

            )}


            {message && (

                <div className="incident-success-message">
                    ✓ {message}
                </div>

            )}


            {/* ================================================= */}
            {/* SUMMARY */}
            {/* ================================================= */}

            <div className="incident-summary-grid">

                <div className="incident-summary-card">

                    <span>
                        Workflow Incidents
                    </span>

                    <strong>
                        {incidents.length}
                    </strong>

                </div>


                <div className="incident-summary-card">

                    <span>
                        Security Cases
                    </span>

                    <strong>
                        {securityCases.length}
                    </strong>

                </div>


                <div className="incident-summary-card">

                    <span>
                        Active Cases
                    </span>

                    <strong>
                        {
                            activeIncidents.length +
                            activeSecurityCases.length
                        }
                    </strong>

                </div>

            </div>


            {/* ================================================= */}
            {/* WORKFLOW */}
            {/* ================================================= */}

            <div className="incident-workflow">

                <div className="incident-workflow-step active">

                    <span>
                        01
                    </span>

                    <strong>
                        Fraud detected
                    </strong>

                </div>


                <div className="incident-arrow">
                    →
                </div>


                <div className="incident-workflow-step">

                    <span>
                        02
                    </span>

                    <strong>
                        Risk scored
                    </strong>

                </div>


                <div className="incident-arrow">
                    →
                </div>


                <div className="incident-workflow-step">

                    <span>
                        03
                    </span>

                    <strong>
                        Security case
                    </strong>

                </div>


                <div className="incident-arrow">
                    →
                </div>


                <div className="incident-workflow-step">

                    <span>
                        04
                    </span>

                    <strong>
                        Action
                    </strong>

                </div>


                <div className="incident-arrow">
                    →
                </div>


                <div className="incident-workflow-step">

                    <span>
                        05
                    </span>

                    <strong>
                        Verify
                    </strong>

                </div>

            </div>


            {/* ================================================= */}
            {/* MAIN GRID */}
            {/* ================================================= */}

            <div className="incident-main-grid">

                {/* ============================================= */}
                {/* ACTIVE SECURITY CASES */}
                {/* ============================================= */}

                <div>

                    <div className="subsection-heading">

                        <h3>
                            Active Security Cases
                        </h3>

                        <span>
                            {
                                activeSecurityCases.length
                            }
                        </span>

                    </div>


                    {!activeSecurityCases.length && (

                        <div className="empty-state success-empty">

                            <div className="empty-icon">
                                ✓
                            </div>

                            <div>

                                <strong>
                                    No active security cases
                                </strong>

                                <p>
                                    AIOS currently has no
                                    open security cases.
                                </p>

                            </div>

                        </div>

                    )}


                    <div className="security-case-list">

                        {activeSecurityCases
                            .slice(0, 10)
                            .map(
                                (
                                    item,
                                    index
                                ) => (

                                    <div
                                        key={
                                            item.case_id ||
                                            item.security_case_id ||
                                            index
                                        }
                                        className="security-case-card"
                                        onClick={() =>
                                            selectIncident(
                                                normalizeIncident(
                                                    item
                                                )
                                            )
                                        }
                                    >

                                        <div className="case-icon">
                                            !
                                        </div>


                                        <div className="case-main">

                                            <div className="case-top">

                                                <strong>
                                                    {
                                                        item.case_id ||
                                                        item.security_case_id ||
                                                        "SECURITY CASE"
                                                    }
                                                </strong>

                                                <span
                                                    className={
                                                        `mini-risk ${riskClass(
                                                            item.risk_level
                                                        )}`
                                                    }
                                                >
                                                    {
                                                        String(
                                                            item.status ||
                                                            "OPEN"
                                                        ).toUpperCase()
                                                    }
                                                </span>

                                            </div>


                                            <div className="case-details">

                                                <span>
                                                    Transaction #
                                                    {
                                                        item.transaction_id ||
                                                        item.TransactionID ||
                                                        "N/A"
                                                    }
                                                </span>

                                                <span>
                                                    Risk:
                                                    {" "}
                                                    <b>
                                                        {
                                                            item.risk_score ??
                                                            "N/A"
                                                        }
                                                    </b>
                                                </span>

                                                <span>
                                                    {
                                                        item.created_at ||
                                                        item.timestamp ||
                                                        ""
                                                    }
                                                </span>

                                            </div>

                                        </div>

                                    </div>

                                )
                            )}

                    </div>

                </div>


                {/* ============================================= */}
                {/* INCIDENT DETAIL */}
                {/* ============================================= */}

                <div className="incident-detail-panel">

                    {!selectedIncident && (

                        <div className="incident-empty-detail">

                            <div className="incident-big-icon">
                                AI
                            </div>

                            <span className="panel-label">
                                AI INCIDENT CONTROL
                            </span>

                            <h3>
                                Select a case
                            </h3>

                            <p>
                                Select a security case or
                                incident to investigate,
                                calculate exposure, check
                                operations and verify mitigation.
                            </p>

                        </div>

                    )}


                    {selectedIncident && (

                        <div>

                            <div className="selected-incident-header">

                                <div>

                                    <span className="panel-label">
                                        INCIDENT
                                    </span>

                                    <h3>
                                        {
                                            selectedIncident.incident_id
                                        }
                                    </h3>

                                </div>


                                <div className="incident-badges">

                                    <span
                                        className={
                                            `mini-risk ${riskClass(
                                                selectedIncident.risk_level
                                            )}`
                                        }
                                    >
                                        {
                                            selectedIncident.risk_level
                                        }
                                    </span>


                                    <span
                                        className={
                                            `mini-status ${statusClass(
                                                selectedIncident.status
                                            )}`
                                        }
                                    >
                                        {
                                            selectedIncident.status
                                        }
                                    </span>

                                </div>

                            </div>


                            {/* --------------------------------- */}
                            {/* DETAILS */}
                            {/* --------------------------------- */}

                            <div className="incident-detail-grid">

                                <div>

                                    <span>
                                        Transaction
                                    </span>

                                    <strong>
                                        #
                                        {
                                            selectedIncident
                                                .transaction_id ||
                                            "N/A"
                                        }
                                    </strong>

                                </div>


                                <div>

                                    <span>
                                        Risk Score
                                    </span>

                                    <strong>
                                        {
                                            selectedIncident
                                                .risk_score ??
                                            "N/A"
                                        }
                                    </strong>

                                </div>


                                <div>

                                    <span>
                                        Department
                                    </span>

                                    <strong>
                                        {
                                            selectedIncident
                                                .department
                                        }
                                    </strong>

                                </div>


                                <div>

                                    <span>
                                        Status
                                    </span>

                                    <strong>
                                        {
                                            selectedIncident
                                                .status
                                        }
                                    </strong>

                                </div>

                            </div>


                            {/* --------------------------------- */}
                            {/* ACTION PIPELINE */}
                            {/* --------------------------------- */}

                            <div className="incident-actions">

                                <button
                                    type="button"
                                    disabled={working}
                                    onClick={() =>
                                        performAction(
                                            "investigate"
                                        )
                                    }
                                >
                                    🔍 Investigate
                                </button>


                                <button
                                    type="button"
                                    disabled={working}
                                    onClick={() =>
                                        performAction(
                                            "finance"
                                        )
                                    }
                                >
                                    💰 Finance
                                </button>


                                <button
                                    type="button"
                                    disabled={working}
                                    onClick={() =>
                                        performAction(
                                            "operations"
                                        )
                                    }
                                >
                                    ⚙ Operations
                                </button>


                                <button
                                    type="button"
                                    disabled={working}
                                    onClick={() =>
                                        performAction(
                                            "mitigate"
                                        )
                                    }
                                >
                                    🛡 Mitigate
                                </button>


                                <button
                                    type="button"
                                    disabled={working}
                                    onClick={() =>
                                        performAction(
                                            "verify"
                                        )
                                    }
                                >
                                    ✓ Verify
                                </button>

                            </div>


                            {working && (

                                <div className="incident-working">

                                    <span className="pulse-dot" />

                                    AIOS is executing the
                                    selected workflow step...

                                </div>

                            )}


                            {/* --------------------------------- */}
                            {/* CURRENT ACTION */}
                            {/* --------------------------------- */}

                            <div className="incident-recommendation">

                                <div className="panel-label">
                                    AIOS CURRENT ACTION
                                </div>

                                <strong>
                                    {
                                        selectedIncident.action ||
                                        "Investigation and verification workflow active."
                                    }
                                </strong>

                            </div>

                        </div>

                    )}

                </div>

            </div>

        </div>
    );
}
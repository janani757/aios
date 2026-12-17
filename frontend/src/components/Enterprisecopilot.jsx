import React, {
    useState,
} from "react";

import {
    getRealtime,
    getFraudStats,
    getFraudIntelligence,
    getCustomerRiskSummary,
    getBusinessImpact,
    getDistrictAnalytics,
    getFraudAnomalies,
    getCurrentRisk,
    runAIOS,
    sendMessage,
} from "../services/api";


const QUICK_ACTIONS = [
    "Show today's fraud",
    "Which district has highest risk?",
    "Which district has lowest anomaly?",
    "Investigate transaction #9380",
    "What is the current fraud trend?",
    "What should AIOS do next?",
];


function extractArray(payload) {

    if (Array.isArray(payload)) {
        return payload;
    }

    if (Array.isArray(payload?.data)) {
        return payload.data;
    }

    if (Array.isArray(payload?.results)) {
        return payload.results;
    }

    if (Array.isArray(payload?.districts)) {
        return payload.districts;
    }

    return [];
}


function districtName(item) {

    return (
        item?.District ||
        item?.district ||
        item?.DistrictName ||
        item?.district_name ||
        item?.name ||
        item?.NAME ||
        "Unknown"
    );
}


function anomalyValue(item) {

    return Number(
        item?.anomaly_score ??
        item?.anomalyScore ??
        item?.score ??
        item?.AnomalyScore ??
        0
    );
}


// ============================================================
// LIVE QUESTION HANDLER
// ============================================================

async function buildLiveAnswer(question) {

    const q =
        String(question || "")
            .toLowerCase()
            .trim();


    // ========================================================
    // TODAY'S FRAUD
    // ========================================================

    if (
        q.includes("today") &&
        q.includes("fraud")
    ) {

        const [
            realtimeRes,
            fraudRes,
            businessRes,
        ] = await Promise.all([
            getRealtime(),
            getFraudStats(),
            getBusinessImpact(),
        ]);


        const realtime =
            realtimeRes.data?.data || {};

        const fraud =
            fraudRes.data?.data || {};

        const business =
            businessRes.data?.data || {};


        const transactions =
            Number(
                realtime.transactions ??
                fraud.transactions ??
                fraud.total_transactions ??
                0
            );


        const frauds =
            Number(
                realtime.frauds ??
                fraud.frauds ??
                fraud.fraud_transactions ??
                0
            );


        const rate =
            Number(
                realtime.fraud_rate ??
                fraud.fraud_rate ??
                0
            );


        const exposure =
            Number(
                business?.financial_impact
                    ?.fraud_amount ??
                business?.fraud_exposure ??
                0
            );


        const topRisk =
            business?.risk
                ?.top_risk_area ||
            business?.top_risk_area ||
            "Not available";


        return `
Today's Enterprise Fraud Summary

Transactions: ${transactions.toLocaleString()}
Fraud Cases: ${frauds.toLocaleString()}
Fraud Rate: ${rate}%
Fraud Exposure: ₹${exposure.toLocaleString("en-IN")}

Top Risk Area: ${topRisk}

AIOS Recommendation:
Increase monitoring and verification for high-value and anomalous transactions.
        `.trim();
    }


    // ========================================================
    // HIGHEST-RISK DISTRICT
    // ========================================================

    if (
        q.includes("highest") &&
        q.includes("district")
    ) {

        const response =
            await getDistrictAnalytics();


        const rows =
            extractArray(
                response.data?.data
            );


        if (!rows.length) {
            throw new Error(
                "District analytics data is empty."
            );
        }


        const normalized =
            rows.map(
                item => {

                    const fraud =
                        Number(
                            item?.Fraud ??
                            item?.fraud ??
                            item?.FraudCount ??
                            item?.fraud_count ??
                            0
                        );


                    const total =
                        Number(
                            item?.Transactions ??
                            item?.transactions ??
                            item?.total_transactions ??
                            item?.Total ??
                            0
                        );


                    let rate =
                        Number(
                            item?.fraud_rate ??
                            item?.FraudRate ??
                            item?.fraudRate ??
                            0
                        );


                    if (
                        !rate &&
                        total > 0
                    ) {

                        rate =
                            (
                                fraud /
                                total
                            ) * 100;
                    }


                    return {
                        district:
                            districtName(item),

                        fraud,

                        total,

                        rate,
                    };
                }
            );


        normalized.sort(
            (
                a,
                b
            ) =>
                b.rate -
                a.rate
        );


        const top =
            normalized[0];


        const risk =
            top.rate >= 20
                ? "CRITICAL"
                : top.rate >= 15
                    ? "HIGH"
                    : top.rate >= 8
                        ? "MEDIUM"
                        : "LOW";


        return `
Highest-Risk District

District: ${top.district}
Fraud Cases: ${top.fraud}
Transactions: ${top.total}
Fraud Rate: ${top.rate.toFixed(2)}%
Risk Level: ${risk}

AIOS Recommendation:
Increase verification and investigate anomalous transactions in ${top.district}.
        `.trim();
    }


    // ========================================================
    // LOWEST ANOMALY
    // ========================================================

    if (
        q.includes("lowest") &&
        q.includes("anomaly")
    ) {

        const [
            anomalyRes,
            districtRes,
        ] = await Promise.all([
            getFraudAnomalies(),
            getDistrictAnalytics(),
        ]);


        const anomalyPayload =
            anomalyRes.data?.data || {};


        let anomalies =
            extractArray(
                anomalyPayload
            );


        if (
            !anomalies.length &&
            Array.isArray(
                anomalyPayload.anomalies
            )
        ) {

            anomalies =
                anomalyPayload.anomalies;
        }


        if (anomalies.length) {

            const districtScores =
                new Map();


            anomalies.forEach(
                item => {

                    const district =
                        districtName(item);


                    const score =
                        anomalyValue(item);


                    if (
                        !districtScores.has(
                            district
                        )
                    ) {

                        districtScores.set(
                            district,
                            []
                        );
                    }


                    districtScores
                        .get(district)
                        .push(score);
                }
            );


            const averages =
                Array.from(
                    districtScores.entries()
                )
                .map(
                    ([
                        district,
                        values,
                    ]) => ({

                        district,

                        average:
                            values.reduce(
                                (
                                    sum,
                                    value,
                                ) =>
                                    sum +
                                    value,
                                0
                            ) /
                            values.length,
                    })
                );


            averages.sort(
                (
                    a,
                    b,
                ) =>
                    a.average -
                    b.average
            );


            if (averages.length) {

                const lowest =
                    averages[0];


                return `
Lowest Observed Anomaly District

District: ${lowest.district}
Average Anomaly Score: ${lowest.average.toFixed(4)}

AIOS Interpretation:
This is the lowest average anomaly score among districts represented in the current anomaly dataset. Lower anomaly activity does not mean zero fraud risk.
                `.trim();
            }
        }


        // Proxy fallback
        const rows =
            extractArray(
                districtRes.data?.data
            );


        if (rows.length) {

            const normalized =
                rows.map(
                    item => {

                        const fraud =
                            Number(
                                item?.Fraud ??
                                item?.fraud ??
                                0
                            );


                        const total =
                            Number(
                                item?.Transactions ??
                                item?.transactions ??
                                item?.Total ??
                                0
                            );


                        const rate =
                            total > 0
                                ? (
                                    fraud /
                                    total
                                ) * 100
                                : 0;


                        return {
                            district:
                                districtName(
                                    item
                                ),

                            rate,
                        };
                    }
                );


            normalized.sort(
                (
                    a,
                    b
                ) =>
                    a.rate -
                    b.rate
            );


            const lowest =
                normalized[0];


            return `
No district-level anomaly aggregation is currently available.

Lowest current fraud-rate district:
${lowest.district} — ${lowest.rate.toFixed(2)}%

AIOS Note:
This is a fraud-rate proxy, not a direct anomaly score.
            `.trim();
        }


        throw new Error(
            "No anomaly data is currently available."
        );
    }


    // ========================================================
    // FRAUD TREND
    // ========================================================

    if (
        q.includes("trend") &&
        q.includes("fraud")
    ) {

        const response =
            await getFraudIntelligence();


        const data =
            response.data?.data || {};

        const trend =
            data?.trend || {};


        return `
Fraud Trend Intelligence

Current Trend:
${trend.trend || data.trend || "STABLE"}

Recent Fraud Rate:
${trend.recent_rate ??
    trend.recent_fraud_rate ??
    "N/A"}%

Previous Fraud Rate:
${trend.previous_rate ??
    trend.previous_fraud_rate ??
    "N/A"}%

Change:
${trend.change ?? "N/A"}

AIOS Interpretation:
Use fraud trend together with current anomalies and enterprise risk before taking action.
        `.trim();
    }


    // ========================================================
    // CUSTOMER RISK
    // ========================================================

    if (
        q.includes("customer") &&
        q.includes("risk")
    ) {

        const response =
            await getCustomerRiskSummary();


        const data =
            response.data?.data || {};


        return `
Customer / Entity Risk

Total Entities:
${Number(
    data.total_entities || 0
).toLocaleString()}

Average Risk:
${data.average_risk ?? "N/A"}

Low:
${data.distribution?.LOW ?? 0}

Medium:
${data.distribution?.MEDIUM ?? 0}

High:
${data.distribution?.HIGH ?? 0}

Critical:
${data.distribution?.CRITICAL ?? 0}
        `.trim();
    }


    // ========================================================
    // AIOS NEXT ACTION
    // ========================================================

    if (
        q.includes("what") &&
        q.includes("aios") &&
        q.includes("next")
    ) {

        const [
            riskRes,
            businessRes,
            intelligenceRes,
        ] = await Promise.all([
            getCurrentRisk(),
            getBusinessImpact(),
            getFraudIntelligence(),
        ]);


        const risk =
            riskRes.data?.data || {};

        const business =
            businessRes.data?.data || {};

        const intelligence =
            intelligenceRes.data?.data || {};


        return `
AIOS Safest Next Action

Current Risk:
${risk.overall_risk ||
    business?.risk?.overall_risk ||
    "HIGH"}

Fraud Trend:
${intelligence?.trend?.trend ||
    "STABLE"}

Top Risk Area:
${business?.risk?.top_risk_area ||
    "Not available"}

Recommended Action:
Increase monitoring and verification for high-value and anomalous transactions.

Governance:
Apply approval policy before any high-impact action.
        `.trim();
    }


    return null;
}


// ============================================================
// COMPONENT
// ============================================================

export default function EnterpriseCopilot() {

    const [
        message,
        setMessage,
    ] = useState("");


    const [
        messages,
        setMessages,
    ] = useState([]);


    const [
        loading,
        setLoading,
    ] = useState(false);


    async function ask(
        preset = null
    ) {

        const question =
            String(
                preset ||
                message
            ).trim();


        if (!question) {
            return;
        }


        setMessages(
            previous => [
                ...previous,
                {
                    role: "user",
                    text: question,
                },
            ]
        );


        setMessage("");
        setLoading(true);


        try {

            let answer =
                await buildLiveAnswer(
                    question
                );


            // ------------------------------------------------
            // GENERAL QUESTIONS → GEMINI CHAT
            // ------------------------------------------------

            if (!answer) {

                try {

                    const response =
                        await sendMessage(
                            question
                        );


                    answer =
                        response.data?.reply ||
                        response.data?.response ||
                        response.data?.message ||
                        null;

                } catch (chatError) {

                    console.error(
                        "Chat API error:",
                        chatError
                    );
                }
            }


            // ------------------------------------------------
            // LAST FALLBACK → AIOS ORCHESTRATOR
            // ------------------------------------------------

            if (!answer) {

                try {

                    const response =
                        await runAIOS(
                            question
                        );


                    answer =
                        response.data?.response ||
                        response.data?.summary ||
                        response.data?.reflection?.status ||
                        "AIOS completed the request.";

                } catch (orchestratorError) {

                    console.error(
                        "AIOS error:",
                        orchestratorError
                    );


                    answer =
                        "AIOS could not complete the request right now.";
                }
            }


            setMessages(
                previous => [
                    ...previous,
                    {
                        role: "assistant",
                        text:
                            answer,
                    },
                ]
            );


        } catch (error) {

            console.error(
                "Enterprise Copilot Error:",
                error
            );


            setMessages(
                previous => [
                    ...previous,
                    {
                        role: "assistant",
                        text:
                            `AIOS could not retrieve the requested intelligence: ${error.message}`,
                    },
                ]
            );


        } finally {

            setLoading(false);
        }
    }


    return (

        <div className="enterprise-card copilot-card">

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        ENTERPRISE AI
                    </div>

                    <h2>
                        AIOS Enterprise Copilot
                    </h2>

                    <p>
                        Ask about fraud, risk,
                        anomalies, districts and
                        autonomous decisions.
                    </p>

                </div>


                <div className="copilot-badge">

                    <span className="pulse-dot" />

                    LIVE AI

                </div>

            </div>


            {/* ================================================= */}
            {/* QUICK ACTIONS */}
            {/* ================================================= */}

            <div className="quick-actions">

                {QUICK_ACTIONS.map(
                    action => (

                        <button
                            key={action}
                            type="button"
                            onClick={() =>
                                ask(action)
                            }
                        >
                            {action}
                        </button>

                    )
                )}

            </div>


            {/* ================================================= */}
            {/* CHAT */}
            {/* ================================================= */}

            <div className="copilot-window">

                {!messages.length && (

                    <div className="copilot-welcome">

                        <div className="copilot-big-icon">
                            AI
                        </div>

                        <h3>
                            Ask AIOS anything
                        </h3>

                        <p>
                            AIOS combines live enterprise
                            data with Gemini reasoning to
                            answer your questions.
                        </p>

                    </div>

                )}


                {messages.map(
                    (
                        item,
                        index
                    ) => (

                        <div
                            key={index}
                            className={
                                `copilot-message ${
                                    item.role
                                }`
                            }
                        >

                            <div className="message-label">

                                {
                                    item.role === "user"
                                        ? "YOU"
                                        : "AIOS"
                                }

                            </div>


                            <div className="message-text">
                                {item.text}
                            </div>

                        </div>

                    )
                )}


                {loading && (

                    <div className="copilot-message assistant">

                        <div className="message-label">
                            AIOS
                        </div>

                        <div className="thinking-dots">

                            <span />
                            <span />
                            <span />

                        </div>

                    </div>

                )}

            </div>


            {/* ================================================= */}
            {/* INPUT */}
            {/* ================================================= */}

            <div className="copilot-input">

                <input
                    value={message}
                    onChange={
                        e =>
                            setMessage(
                                e.target.value
                            )
                    }
                    onKeyDown={
                        e => {

                            if (
                                e.key === "Enter"
                            ) {
                                ask();
                            }

                        }
                    }
                    placeholder="Ask AIOS: Which district has the lowest anomaly?"
                />


                <button
                    type="button"
                    onClick={() =>
                        ask()
                    }
                    disabled={
                        loading ||
                        !message.trim()
                    }
                >
                    Ask AIOS
                </button>

            </div>

        </div>
    );
}
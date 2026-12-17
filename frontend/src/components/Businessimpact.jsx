import React, { useEffect, useState } from "react";

import {
    getBusinessImpact,
} from "../services/api";


export default function BusinessImpact() {

    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");


    async function load() {

        try {

            const response =
                await getBusinessImpact();

            const result =
                response.data?.data || {};

            setData(result);
            setError("");

        } catch (err) {

            console.error(
                "Business Impact Error:",
                err
            );

            setError(
                "Unable to load business impact."
            );

        } finally {

            setLoading(false);
        }
    }


    useEffect(() => {

        load();
        window.addEventListener("aios:prediction-updated", load);

        const timer = setInterval(
            load,
            15000
        );

        return () => {
        window.removeEventListener("aios:prediction-updated", load);
        clearInterval(timer);
        };

    }, []);


    if (loading) {

        return (
            <div className="enterprise-card business-impact-card">

                <div className="card-heading">

                    <div>
                        <div className="eyebrow">
                            BUSINESS INTELLIGENCE
                        </div>

                        <h2>
                            Business Impact Engine
                        </h2>
                    </div>

                    <div className="status-pill info">
                        LOADING
                    </div>

                </div>

                <div className="skeleton-grid">

                    <div />
                    <div />
                    <div />
                    <div />

                </div>

            </div>
        );
    }


    if (error) {

        return (
            <div className="enterprise-card business-impact-card">

                <div className="card-heading">

                    <div>

                        <div className="eyebrow">
                            BUSINESS INTELLIGENCE
                        </div>

                        <h2>
                            Business Impact Engine
                        </h2>

                    </div>

                    <div className="status-pill danger">
                        ERROR
                    </div>

                </div>

                <div className="empty-state">

                    <div className="empty-icon">
                        !
                    </div>

                    <div>

                        <strong>
                            Business impact unavailable
                        </strong>

                        <p>
                            {error}
                        </p>

                    </div>

                </div>

            </div>
        );
    }


    const transactions =
        data?.transactions || {};

    const financial =
        data?.financial_impact || {};

    const risk =
        data?.risk || {};

    const customers =
        data?.customers || {};

    const highValue =
        data?.high_value_fraud || {};


    const fraudExposure =
        Number(
            financial.fraud_amount || 0
        );

    const protectedRevenue =
        Number(
            financial.estimated_prevented_amount || 0
        );

    const potentialExposure =
        Number(
            financial.potential_exposure || 0
        );

    const totalTransactions =
        Number(
            transactions.total || 0
        );

    const fraudTransactions =
        Number(
            transactions.fraud || 0
        );

    const fraudRate =
        Number(
            transactions.fraud_rate || 0
        );

    const highValueCases =
        Number(
            highValue.cases || 0
        );

    const affectedEntities =
        Number(
            customers.affected_customers || 0
        );


    function money(value) {

        return `â‚¹${value.toLocaleString(
            "en-IN",
            {
                maximumFractionDigits: 2,
            }
        )}`;
    }


    const riskLevel =
        String(
            risk.overall_risk || "UNKNOWN"
        ).toUpperCase();


    const riskClass =
        riskLevel === "CRITICAL"
            ? "danger"
            : riskLevel === "HIGH"
                ? "danger"
                : riskLevel === "MEDIUM"
                    ? "warning"
                    : "success";


    return (
        <div className="enterprise-card business-impact-card">

            {/* ================================================= */}
            {/* HEADER */}
            {/* ================================================= */}

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        BUSINESS INTELLIGENCE
                    </div>

                    <h2>
                        Business Impact Engine
                    </h2>

                    <p>
                        Converts fraud and risk activity
                        into measurable business impact.
                    </p>

                </div>

                <div className="status-pill success">

                    <span className="status-dot" />

                    LIVE DATA

                </div>

            </div>


            {/* ================================================= */}
            {/* PRIMARY IMPACT */}
            {/* ================================================= */}

            <div className="impact-hero-grid">

                <div className="impact-hero-card exposure">

                    <span>
                        Fraud Exposure
                    </span>

                    <strong>
                        {money(
                            fraudExposure
                        )}
                    </strong>

                    <small>
                        Total value associated
                        with detected fraud
                    </small>

                </div>


                <div className="impact-hero-card protected">

                    <span>
                        Estimated Protected
                    </span>

                    <strong>
                        {money(
                            protectedRevenue
                        )}
                    </strong>

                    <small>
                        Scenario-based prevention
                        estimate
                    </small>

                </div>


                <div className="impact-hero-card potential">

                    <span>
                        Potential Exposure
                    </span>

                    <strong>
                        {money(
                            potentialExposure
                        )}
                    </strong>

                    <small>
                        Remaining modeled exposure
                    </small>

                </div>

            </div>


            {/* ================================================= */}
            {/* OPERATING METRICS */}
            {/* ================================================= */}

            <div className="governance-metrics business-metrics">

                <div className="mini-stat">

                    <span>
                        Transactions
                    </span>

                    <strong>
                        {totalTransactions.toLocaleString()}
                    </strong>

                </div>


                <div className="mini-stat">

                    <span>
                        Fraud Transactions
                    </span>

                    <strong>
                        {fraudTransactions.toLocaleString()}
                    </strong>

                </div>


                <div className="mini-stat">

                    <span>
                        Fraud Rate
                    </span>

                    <strong>
                        {fraudRate}%
                    </strong>

                </div>


                <div className="mini-stat danger-stat">

                    <span>
                        High-Value Fraud Cases
                    </span>

                    <strong>
                        {highValueCases.toLocaleString()}
                    </strong>

                </div>

            </div>


            {/* ================================================= */}
            {/* EXECUTIVE INSIGHT */}
            {/* ================================================= */}

            <div className="impact-insight-grid">

                <div className="impact-insight-card">

                    <div className="insight-label">
                        OVERALL RISK
                    </div>

                    <div
                        className={`risk-display ${riskClass}`}
                    >

                        {riskLevel}

                    </div>

                    <p>
                        Current enterprise risk level
                        calculated from fraud activity.
                    </p>

                </div>


                <div className="impact-insight-card">

                    <div className="insight-label">
                        TOP RISK AREA
                    </div>

                    <strong className="insight-value">
                        {
                            risk.top_risk_area ||
                            "Not available"
                        }
                    </strong>

                    <p>
                        {
                            risk.top_risk_area_fraud_cases ??
                            0
                        }{" "}
                        fraud cases in the leading
                        risk area.
                    </p>

                </div>


                <div className="impact-insight-card">

                    <div className="insight-label">
                        TOP PAYMENT METHOD
                    </div>

                    <strong className="insight-value">
                        {
                            risk.top_payment_method ||
                            "Not available"
                        }
                    </strong>

                    <p>
                        Most represented payment method
                        among detected fraud cases.
                    </p>

                </div>

            </div>


            {/* ================================================= */}
            {/* ENTITY CLARITY */}
            {/* ================================================= */}

            <div className="entity-note">

                <div className="note-icon">
                    i
                </div>

                <div>

                    <strong>
                        Affected Entity Measurement
                    </strong>

                    <p>

                        {affectedEntities.toLocaleString()}{" "}

                        {
                            customers.metric_type ===
                            "fraud_transactions_proxy"
                                ? "fraud transactions are currently used as the affected-entity proxy because the dataset does not contain a verified CustomerID."
                                : "unique customer entities are represented."
                        }

                    </p>

                </div>

            </div>


            {/* ================================================= */}
            {/* RECOMMENDATION */}
            {/* ================================================= */}

            <div className="impact-recommendation">

                <div className="recommendation-icon">
                    AI
                </div>

                <div>

                    <div className="insight-label">
                        AIOS EXECUTIVE RECOMMENDATION
                    </div>

                    <strong>
                        {
                            data?.executive_recommendation ||
                            "Continue monitoring current risk indicators."
                        }
                    </strong>

                </div>

            </div>

        </div>
    );
}

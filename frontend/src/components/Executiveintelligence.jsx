import React, {
    useEffect,
    useState
} from "react";

import {
    getExecutiveIntelligence
} from "../services/api";


export default function ExecutiveIntelligence() {

    const [data, setData] =
        useState(null);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState("");


    async function load() {

        try {

            const response =
                await getExecutiveIntelligence();

            setData(
                response.data?.data || {}
            );

            setError("");

        } catch (err) {

            console.error(
                "Executive Intelligence Error:",
                err
            );

            setError(
                "Unable to load executive intelligence."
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
                15000
            );

        return () =>
            clearInterval(timer);

    }, []);


    if (loading) {

        return (
            <div className="enterprise-card">

                <div className="card-heading">

                    <div>

                        <div className="eyebrow">
                            EXECUTIVE INTELLIGENCE
                        </div>

                        <h2>
                            Executive Intelligence
                        </h2>

                    </div>

                    <div className="status-pill info">
                        LOADING
                    </div>

                </div>

            </div>
        );
    }


    if (error) {

        return (
            <div className="enterprise-card">

                <div className="card-heading">

                    <div>

                        <div className="eyebrow">
                            EXECUTIVE INTELLIGENCE
                        </div>

                        <h2>
                            Executive Intelligence
                        </h2>

                    </div>

                    <div className="status-pill danger">
                        ERROR
                    </div>

                </div>

                <p>
                    {error}
                </p>

            </div>
        );
    }


    const overallRisk =
        String(
            data.overall_risk ||
            "UNKNOWN"
        ).toUpperCase();


    const riskClass =
        overallRisk === "CRITICAL" ||
        overallRisk === "HIGH"
            ? "danger"
            : overallRisk === "MEDIUM"
                ? "warning"
                : "success";


    function money(
        value
    ) {

        return Number(
            value || 0
        ).toLocaleString(
            "en-IN",
            {
                maximumFractionDigits: 2
            }
        );
    }


    return (
        <div className="enterprise-card executive-card">

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        EXECUTIVE INTELLIGENCE
                    </div>

                    <h2>
                        Executive Intelligence
                    </h2>

                    <p>
                        AIOS converts enterprise fraud
                        signals into executive-level decisions.
                    </p>

                </div>

                <div className="status-pill info">
                    AIOS
                </div>

            </div>


            <div className="executive-grid">

                <div className="executive-item">

                    <span>
                        Overall Risk
                    </span>

                    <strong
                        className={
                            `executive-risk ${riskClass}`
                        }
                    >
                        {overallRisk}
                    </strong>

                </div>


                <div className="executive-item">

                    <span>
                        Fraud Exposure
                    </span>

                    <strong>
                        ₹
                        {
                            money(
                                data.fraud_exposure
                            )
                        }
                    </strong>

                </div>


                <div className="executive-item">

                    <span>
                        Estimated Prevented Exposure (60% scenario)
                    </span>

                    <strong>
                        ₹
                        {
                            money(
                                data.estimated_protected_revenue
                            )
                        }
                    </strong>

                </div>


                <div className="executive-item">

                    <span>
                        Potential Loss
                    </span>

                    <strong>
                        ₹
                        {
                            money(
                                data.potential_loss
                            )
                        }
                    </strong>

                </div>


                <div className="executive-item">

                    <span>
                        Affected Entities
                    </span>

                    <strong>
                        {
                            Number(
                                data.affected_customers ||
                                0
                            ).toLocaleString()
                        }
                    </strong>

                    <small>
                        Transaction proxy when
                        CustomerID is unavailable
                    </small>

                </div>


                <div className="executive-item">

                    <span>
                        High-Value Fraud Cases
                    </span>

                    <strong>
                        {
                            Number(
                                data.critical_incidents ||
                                0
                            ).toLocaleString()
                        }
                    </strong>

                </div>

            </div>


            <div className="executive-highlight">

                <div className="executive-highlight-row">

                    <span>
                        Top Risk Area
                    </span>

                    <strong>
                        {
                            data.top_risk_area ||
                            "Not available"
                        }
                    </strong>

                </div>


                <div className="executive-highlight-row">

                    <span>
                        Major Pattern
                    </span>

                    <strong>
                        {
                            data.major_pattern ||
                            "No major pattern available"
                        }
                    </strong>

                </div>


                <div className="executive-highlight-row">

                    <span>
                        Recommended Action
                    </span>

                    <strong>
                        {
                            data.recommended_action ||
                            "Continue monitoring current risk indicators."
                        }
                    </strong>

                </div>

            </div>

        </div>
    );
}
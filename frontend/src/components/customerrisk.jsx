import React, { useEffect, useState } from "react";

import {
    getCustomerRiskSummary,
    getTopCustomerRisks
} from "../services/api";

export default function CustomerRisk() {

    const [
        summary,
        setSummary
    ] = useState(null);

    const [
        risks,
        setRisks
    ] = useState([]);

    async function load() {

        try {

            const [
                summaryRes,
                risksRes
            ] = await Promise.all([
                getCustomerRiskSummary(),
                getTopCustomerRisks(8)
            ]);

            setSummary(
                summaryRes.data?.data || {}
            );

            setRisks(
                risksRes.data?.data?.profiles || []
            );

        } catch (err) {

            console.error(
                "Customer Risk Error:",
                err
            );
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

    if (!summary) {

        return (
            <div className="ai-card">
                <h2>Customer Risk Profiling</h2>
                <p>Loading...</p>
            </div>
        );
    }

    const distribution =
        summary.distribution || {};

    return (
        <div className="ai-card">

            <div className="section-title">

                <h2>
                    Customer Risk Profiling
                </h2>

                <span className="live-badge">
                    AI RISK
                </span>

            </div>

            <div className="executive-grid">

                <div className="executive-item">
                    <span>
                        Total Entities
                    </span>
                    <strong>
                        {Number(
                            summary.total_entities || 0
                        ).toLocaleString()}
                    </strong>
                </div>

                <div className="executive-item">
                    <span>
                        Average Risk
                    </span>
                    <strong>
                        {summary.average_risk || 0}
                    </strong>
                </div>

                <div className="executive-item">
                    <span>
                        Low
                    </span>
                    <strong>
                        {distribution.LOW || 0}
                    </strong>
                </div>

                <div className="executive-item">
                    <span>
                        Medium
                    </span>
                    <strong>
                        {distribution.MEDIUM || 0}
                    </strong>
                </div>

                <div className="executive-item">
                    <span>
                        High
                    </span>
                    <strong>
                        {distribution.HIGH || 0}
                    </strong>
                </div>

                <div className="executive-item">
                    <span>
                        Critical
                    </span>
                    <strong>
                        {distribution.CRITICAL || 0}
                    </strong>
                </div>

            </div>

            <div className="risk-table">

                <h3>
                    Highest-Risk Entities
                </h3>

                {risks.map(
                    (item, index) => (

                        <div
                            className="risk-row"
                            key={
                                item.transaction_id
                                || index
                            }
                        >

                            <div>

                                <b>
                                    #{item.transaction_id}
                                </b>

                                <span>
                                    {item.district}
                                </span>

                            </div>

                            <div>
                                â‚¹
                                {Number(
                                    item.amount || 0
                                ).toLocaleString()}
                            </div>

                            <div>
                                {item.risk_score}
                            </div>

                            <div>
                                {item.risk_level}
                            </div>

                        </div>

                    )
                )}

            </div>

        </div>
    );
}

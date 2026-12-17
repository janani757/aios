import React, { useEffect, useState } from "react";

import {
    getFraudIntelligence
} from "../services/api";

export default function FraudIntelligence() {

    const [data, setData] = useState(null);

    async function load() {

        try {

            const res = await getFraudIntelligence();

            setData(
                res.data?.data || {}
            );

        } catch (err) {

            console.error(
                "Fraud Intelligence Error:",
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

    if (!data) {

        return (
            <div className="ai-card">
                <h2>Fraud Intelligence</h2>
                <p>Loading...</p>
            </div>
        );
    }

    const trend =
        data.trend || {};

    const anomaly =
        data.anomaly_detection || {};

    const anomalies =
        anomaly.anomalies || [];

    return (
        <div className="ai-card">

            <div className="section-title">

                <h2>
                    Fraud Intelligence
                </h2>

                <span className="live-badge">
                    AI
                </span>

            </div>

            <div className="executive-grid">

                <div className="executive-item">

                    <span>
                        Fraud Trend
                    </span>

                    <strong>
                        {trend.trend || "N/A"}
                    </strong>

                </div>

                <div className="executive-item">

                    <span>
                        Recent Fraud Rate
                    </span>

                    <strong>
                        {trend.recent_fraud_rate || 0}%
                    </strong>

                </div>

                <div className="executive-item">

                    <span>
                        Previous Fraud Rate
                    </span>

                    <strong>
                        {trend.previous_fraud_rate || 0}%
                    </strong>

                </div>

                <div className="executive-item">

                    <span>
                        Change
                    </span>

                    <strong>
                        {trend.change_percentage_points || 0}
                    </strong>

                </div>

                <div className="executive-item">

                    <span>
                        Anomalies
                    </span>

                    <strong>
                        {anomaly.count || 0}
                    </strong>

                </div>

            </div>

            <div className="anomaly-list">

                <h3>
                    Highest-Risk Anomalies
                </h3>

                {anomalies.slice(
                    0,
                    5
                ).map(
                    (item, index) => (

                        <div
                            className="anomaly-row"
                            key={
                                item.transaction_id
                                || index
                            }
                        >

                            <div>

                                <b>
                                    #
                                    {item.transaction_id}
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

                                Score:
                                {" "}
                                {item.anomaly_score}

                            </div>

                        </div>

                    )
                )}

                {!anomalies.length && (
                    <p>
                        No anomalies detected.
                    </p>
                )}

            </div>

        </div>
    );
}

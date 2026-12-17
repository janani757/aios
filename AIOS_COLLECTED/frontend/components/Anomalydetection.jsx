import React, {
    useEffect,
    useState
} from "react";

import {
    getFraudAnomalies,
} from "../services/api";


export default function AnomalyDetection() {

    const [
        anomalies,
        setAnomalies
    ] = useState([]);


    const [
        loading,
        setLoading
    ] = useState(true);


    async function load() {

        try {

            const response =
                await getFraudAnomalies();


            const payload =
                response.data?.data || {};


            let rows = [];


            if (
                Array.isArray(payload)
            ) {

                rows = payload;

            } else if (
                Array.isArray(
                    payload.anomalies
                )
            ) {

                rows =
                    payload.anomalies;

            } else if (
                Array.isArray(
                    payload.data
                )
            ) {

                rows =
                    payload.data;
            }


            setAnomalies(
                rows
            );

        } catch (error) {

            console.error(
                "Anomaly detection error:",
                error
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


    function district(
        item
    ) {

        return (
            item.District ||
            item.district ||
            item.name ||
            "Unknown"
        );
    }


    function score(
        item
    ) {

        return Number(
            item.anomaly_score ??
            item.anomalyScore ??
            item.score ??
            0
        );
    }


    function amount(
        item
    ) {

        return Number(
            item.Amount ||
            item.amount ||
            0
        );
    }


    return (
        <div className="enterprise-card anomaly-card">

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        AI DETECTION
                    </div>

                    <h2>
                        Anomaly Detection
                    </h2>

                    <p>
                        Detect unusual transactions that
                        may not match known fraud patterns.
                    </p>

                </div>

                <div className="status-pill info">
                    ML ENGINE
                </div>

            </div>


            <div className="anomaly-summary">

                <div>

                    <span>
                        Anomalies
                    </span>

                    <strong>
                        {anomalies.length}
                    </strong>

                </div>

                <div>

                    <span>
                        Engine
                    </span>

                    <strong>
                        Isolation
                    </strong>

                </div>

                <div>

                    <span>
                        Status
                    </span>

                    <strong>
                        ACTIVE
                    </strong>

                </div>

            </div>


            {loading && (

                <div className="empty-state">
                    Loading anomaly intelligence...
                </div>

            )}


            {!loading &&
                !anomalies.length && (

                    <div className="empty-state success-empty">

                        <div className="empty-icon">
                            ✓
                        </div>

                        <div>

                            <strong>
                                No anomalies returned
                            </strong>

                            <p>
                                The anomaly endpoint currently
                                has no records.
                            </p>

                        </div>

                    </div>
                )}


            <div className="anomaly-list">

                {anomalies
                    .slice()
                    .sort(
                        (
                            a,
                            b
                        ) =>
                            score(b) -
                            score(a)
                    )
                    .slice(0, 8)
                    .map(
                        (
                            item,
                            index
                        ) => (

                            <div
                                key={
                                    item.TransactionID ||
                                    item.transaction_id ||
                                    index
                                }
                                className="anomaly-row"
                            >

                                <div>

                                    <strong>
                                        #
                                        {
                                            item.TransactionID ||
                                            item.transaction_id ||
                                            "N/A"
                                        }
                                    </strong>

                                    <span>
                                        {district(item)}
                                    </span>

                                </div>


                                <div>

                                    <span>
                                        Amount
                                    </span>

                                    <strong>
                                        ₹
                                        {
                                            amount(
                                                item
                                            ).toLocaleString(
                                                "en-IN"
                                            )
                                        }
                                    </strong>

                                </div>


                                <div>

                                    <span>
                                        Anomaly Score
                                    </span>

                                    <strong>
                                        {
                                            score(
                                                item
                                            ).toFixed(4)
                                        }
                                    </strong>

                                </div>

                            </div>
                        )
                    )}

            </div>

        </div>
    );
}
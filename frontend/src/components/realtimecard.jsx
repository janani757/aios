import { useEffect, useState } from "react";

import {
    getAIOSRealtime
} from "../services/api";

export default function RealtimeCard() {

    const [data, setData] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {

        load();
        window.addEventListener("aios:prediction-updated", load);

        const timer = setInterval(
            load,
            5000
        );

        return () => {
        window.removeEventListener("aios:prediction-updated", load);
        clearInterval(timer);
        };

    }, []);

    async function load() {

        try {

            const res = await getAIOSRealtime();

            setData(
                res.data?.data || null
            );

            setError("");

        } catch (err) {

            console.error(
                "Realtime error:",
                err
            );

            setError(
                "Unable to load realtime data."
            );
        }
    }

    if (error) {

        return (
            <div className="realtime-card">
                <h2>Realtime Status</h2>
                <p>{error}</p>
            </div>
        );
    }

    if (!data) {

        return (
            <div className="realtime-card">
                <h2>Realtime Status</h2>
                <p>Loading...</p>
            </div>
        );
    }

    const stats =
        data.stats || {};

    const transactions =
        data.latest_transactions || [];

    return (

        <div className="realtime-card">

            <h2>Realtime Enterprise Status</h2>

            <p>
                Status :
                {" "}
                <strong>
                    {stats.system_status || "UNKNOWN"}
                </strong>
            </p>

            <p>
                Transactions :
                {" "}
                {stats.transactions ?? 0}
            </p>

            <p>
                Fraud Cases :
                {" "}
                {stats.frauds ?? 0}
            </p>

            <p>
                Fraud Rate :
                {" "}
                {stats.fraud_rate ?? 0}%
            </p>

            <p>
                Active Alerts :
                {" "}
                {stats.active_alerts ?? 0}
            </p>

            <hr />

            <h3>Latest Transactions</h3>

            {transactions.length === 0 ? (

                <p>No transactions available.</p>

            ) : (

                <div className="realtime-transactions">

                    {transactions
                        .slice(0, 5)
                        .map((transaction, index) => (

                            <div
                                key={
                                    transaction.TransactionID ??
                                    index
                                }
                            >

                                <strong>
                                    #
                                    {
                                        transaction.TransactionID
                                    }
                                </strong>

                                {" â€” "}

                                {
                                    transaction.District
                                }

                                {" â€” â‚¹"}

                                {
                                    transaction.Amount
                                }

                                {" â€” "}

                                {
                                    transaction.Fraud === 1
                                        ? "FRAUD"
                                        : "NORMAL"
                                }

                            </div>

                        ))}

                </div>

            )}

        </div>
    );
}

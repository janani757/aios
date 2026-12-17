
import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function LivePredictionInsights() {
    const [summary, setSummary] = useState(null);
    const [districts, setDistricts] = useState([]);
    const [alerts, setAlerts] = useState([]);
    const [error, setError] = useState("");
    const [lastRefresh, setLastRefresh] = useState(null);

    async function loadLiveData() {
        try {
            const [summaryRes, districtRes, alertRes] =
                await Promise.all([
                    API.get("/api/aios/live/summary"),
                    API.get("/api/aios/live/districts"),
                    API.get("/api/aios/live/alerts")
                ]);

            setSummary(summaryRes.data);
            setDistricts(districtRes.data.districts || []);
            setAlerts(alertRes.data.alerts || []);
            setLastRefresh(new Date());
            setError("");
        } catch (err) {
            console.error("Live prediction refresh failed:", err);
            setError(
                err.response?.data?.error ||
                "Unable to load live prediction data. Check login and backend."
            );
        }
    }

    useEffect(() => {
        loadLiveData();

        const timer = setInterval(loadLiveData, 5000);

        return () => clearInterval(timer);
    }, []);

    const cardStyle = {
        background: "#171d2b",
        border: "1px solid #30394d",
        borderRadius: "12px",
        padding: "18px",
        color: "#ffffff"
    };

    const numberStyle = {
        fontSize: "28px",
        fontWeight: 700,
        marginTop: "8px"
    };

    return (
        <section style={{ color: "#fff", margin: "20px 0" }}>
            <div style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
                gap: "12px"
            }}>
                <div>
                    <h2>Live Prediction Intelligence</h2>
                    <p style={{ color: "#9ba8bd" }}>
                        Saved AI predictions across the platform
                    </p>
                </div>

                <button
                    onClick={loadLiveData}
                    style={{
                        padding: "9px 16px",
                        borderRadius: "8px",
                        border: "1px solid #53627c",
                        background: "#26334a",
                        color: "white",
                        cursor: "pointer"
                    }}
                >
                    Refresh now
                </button>
            </div>

            {error && (
                <p style={{ color: "#ff8585" }}>{error}</p>
            )}

            <div style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))",
                gap: "14px",
                marginTop: "16px"
            }}>
                <div style={cardStyle}>
                    <div>Total predictions</div>
                    <div style={numberStyle}>
                        {summary?.total_predictions ?? "—"}
                    </div>
                </div>

                <div style={cardStyle}>
                    <div>Predicted fraud</div>
                    <div style={{ ...numberStyle, color: "#ff7777" }}>
                        {summary?.predicted_fraud ?? "—"}
                    </div>
                </div>

                <div style={cardStyle}>
                    <div>Predicted safe</div>
                    <div style={{ ...numberStyle, color: "#65d6a2" }}>
                        {summary?.predicted_safe ?? "—"}
                    </div>
                </div>

                <div style={cardStyle}>
                    <div>Pending reviews</div>
                    <div style={{ ...numberStyle, color: "#ffc66d" }}>
                        {summary?.pending_reviews ?? "—"}
                    </div>
                </div>
            </div>

            <div style={{
                ...cardStyle,
                marginTop: "18px",
                overflowX: "auto"
            }}>
                <h3>Prediction activity by district</h3>

                {districts.length === 0 ? (
                    <p style={{ color: "#9ba8bd" }}>
                        No saved predictions yet.
                    </p>
                ) : (
                    <table style={{
                        width: "100%",
                        borderCollapse: "collapse",
                        minWidth: "540px"
                    }}>
                        <thead>
                            <tr>
                                {[
                                    "District",
                                    "Predictions",
                                    "Fraud",
                                    "Safe",
                                    "Pending review"
                                ].map(label => (
                                    <th key={label} style={{
                                        textAlign: "left",
                                        padding: "12px",
                                        borderBottom: "1px solid #39445a"
                                    }}>
                                        {label}
                                    </th>
                                ))}
                            </tr>
                        </thead>

                        <tbody>
                            {districts.map(item => (
                                <tr key={item.district}>
                                    <td style={{ padding: "12px" }}>
                                        {item.district}
                                    </td>
                                    <td style={{ padding: "12px" }}>
                                        {item.prediction_count}
                                    </td>
                                    <td style={{
                                        padding: "12px",
                                        color: "#ff7777"
                                    }}>
                                        {item.predicted_fraud}
                                    </td>
                                    <td style={{
                                        padding: "12px",
                                        color: "#65d6a2"
                                    }}>
                                        {item.predicted_safe}
                                    </td>
                                    <td style={{ padding: "12px" }}>
                                        {item.pending_reviews}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            <div style={{
                ...cardStyle,
                marginTop: "18px",
                overflowX: "auto"
            }}>
                <h3>Recent predicted fraud alerts</h3>

                {alerts.length === 0 ? (
                    <p style={{ color: "#9ba8bd" }}>
                        No predicted fraud alerts in saved prediction history.
                    </p>
                ) : (
                    <table style={{
                        width: "100%",
                        borderCollapse: "collapse",
                        minWidth: "540px"
                    }}>
                        <thead>
                            <tr>
                                <th style={{ textAlign: "left", padding: "10px" }}>
                                    Transaction
                                </th>
                                <th style={{ textAlign: "left", padding: "10px" }}>
                                    District
                                </th>
                                <th style={{ textAlign: "left", padding: "10px" }}>
                                    Amount
                                </th>
                                <th style={{ textAlign: "left", padding: "10px" }}>
                                    Review status
                                </th>
                            </tr>
                        </thead>

                        <tbody>
                            {alerts.map((item, index) => (
                                <tr key={item.id || index}>
                                    <td style={{ padding: "10px" }}>
                                        {item.transaction_id ?? "Manual"}
                                    </td>
                                    <td style={{ padding: "10px" }}>
                                        {item.district || "Unknown"}
                                    </td>
                                    <td style={{ padding: "10px" }}>
                                        {item.amount == null
                                            ? "—"
                                            : `₹${Number(item.amount).toLocaleString("en-IN")}`}
                                    </td>
                                    <td style={{ padding: "10px" }}>
                                        {item.review_status || "Needs review"}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            <p style={{
                color: "#8e9bb0",
                fontSize: "12px",
                marginTop: "12px"
            }}>
                Auto-refresh: every 5 seconds
                {lastRefresh
                    ? ` · Last refreshed ${lastRefresh.toLocaleTimeString()}`
                    : ""}
            </p>
        </section>
    );
}

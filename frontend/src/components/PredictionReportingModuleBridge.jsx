import React, { useEffect, useState } from "react";
import API from "../services/api";

// One shared reporting request for all module strips.
let cachedOverlay = null;
let pendingRequest = null;
const listeners = new Set();
let refreshTimer = null;

function notifyListeners() {
    listeners.forEach((listener) => listener(cachedOverlay));
}

async function refreshOverlay() {
    if (pendingRequest) return pendingRequest;

    pendingRequest = API.get("/api/prediction-reporting/overlay")
        .then((response) => {
            const payload = response?.data?.data ?? response?.data;
            if (payload?.status !== "completed") {
                throw new Error("Reporting overlay did not return completed status.");
            }
            cachedOverlay = payload;
            notifyListeners();
            return payload;
        })
        .catch((error) => {
            console.error("AIOS reporting overlay:", error);
            return null;
        })
        .finally(() => {
            pendingRequest = null;
        });

    return pendingRequest;
}

function subscribe(listener) {
    listeners.add(listener);

    if (!refreshTimer) {
        refreshOverlay();
        refreshTimer = window.setInterval(refreshOverlay, 15000);
    } else if (cachedOverlay) {
        listener(cachedOverlay);
    }

    return () => {
        listeners.delete(listener);

        if (listeners.size === 0 && refreshTimer) {
            window.clearInterval(refreshTimer);
            refreshTimer = null;
        }
    };
}

const money = (value) =>
    Number(value || 0).toLocaleString("en-IN", {
        maximumFractionDigits: 2
    });

function getModuleMetrics(module, data) {
    const activity = data?.prediction_activity || {};
    const districts = data?.district_activity || [];
    const latest = activity.latest_prediction || {};
    const customers = data?.verified_customers || {};

    const views = {
        dashboard: {
            title: "Prediction activity",
            values: [
                ["Total predictions", activity.total_predictions],
                ["SAFE predictions", activity.safe_predictions],
                ["Model-predicted fraud", activity.predicted_fraud]
            ]
        },
        live: {
            title: "Latest prediction",
            values: [
                ["Result", latest.prediction || "No prediction"],
                ["District", latest.district || "Unknown"],
                ["Amount", latest.amount_valid ? "₹" + money(latest.amount) : "Excluded"]
            ]
        },
        map: {
            title: "Prediction activity by district",
            values: districts.slice(0, 3).map((item) => [
                item.district || "Unknown",
                item.total_predictions
            ])
        },
        analytics: {
            title: "District prediction analytics",
            values: [
                ["Districts with activity", districts.length],
                ["Total predictions", activity.total_predictions],
                ["Valid amount", "₹" + money(activity.valid_amount_total)]
            ]
        },
        governance: {
            title: "Prediction review governance",
            values: [
                ["Pending review", activity.pending_review],
                ["Predicted fraud", activity.predicted_fraud],
                ["SAFE — review not required", activity.safe_predictions]
            ]
        },
        incidents: {
            title: "Incident workflow candidates",
            values: [
                ["Fraud predictions for review", activity.predicted_fraud],
                ["SAFE predictions — no incident", activity.safe_predictions]
            ],
            note: "A model-predicted fraud is not a confirmed incident."
        },
        realtime: {
            title: "Realtime prediction activity",
            values: [
                ["Latest result", latest.prediction || "No prediction"],
                ["Latest district", latest.district || "Unknown"],
                ["Total predictions", activity.total_predictions]
            ]
        },
        customers: {
            title: "Verified customer coverage",
            values: [
                ["Verified customers", customers.unique_count ?? 0],
                ["Customer IDs available", customers.customer_ids_available ? "Yes" : "No"]
            ],
            note: "No customer identities are inferred or fabricated."
        },
        fraud: {
            title: "Fraud intelligence — model output",
            values: [
                ["Predicted fraud", activity.predicted_fraud],
                ["SAFE predictions", activity.safe_predictions]
            ],
            note: "Predicted fraud is separate from historically confirmed fraud."
        },
        business: {
            title: "Prediction financial data",
            values: [
                ["Valid amount total", "₹" + money(activity.valid_amount_total)],
                ["SAFE amount", "₹" + money(activity.safe_amount_total)],
                ["Invalid amounts excluded", activity.invalid_amount_records]
            ]
        },
        notifications: {
            title: "Prediction notification status",
            values: [
                ["Pending review", activity.pending_review],
                ["Predicted fraud candidates", activity.predicted_fraud],
                ["Invalid amounts excluded", activity.invalid_amount_records]
            ]
        }
    };

    return views[module] || views.dashboard;
}

export default function PredictionReportingModuleBridge({ module }) {
    const [data, setData] = useState(cachedOverlay);

    useEffect(() => {
        const unsubscribe = subscribe(setData);

        const onPredictionUpdated = () => refreshOverlay();
        window.addEventListener("aios:prediction-updated", onPredictionUpdated);

        return () => {
            unsubscribe();
            window.removeEventListener("aios:prediction-updated", onPredictionUpdated);
        };
    }, []);

    const view = data ? getModuleMetrics(module, data) : null;

    return (
        <section style={{
            margin: "12px 0",
            padding: "14px 16px",
            border: "1px solid rgba(120,150,190,0.25)",
            borderRadius: "12px",
            background: "rgba(20,35,55,0.45)",
            color: "inherit"
        }}>
            <div style={{
                fontSize: "11px",
                letterSpacing: "1px",
                opacity: 0.7,
                marginBottom: "9px"
            }}>
                LIVE PREDICTION REPORTING OVERLAY
            </div>

            {!view ? (
                <div style={{ fontSize: "13px", opacity: 0.75 }}>
                    Reporting data is loading. Existing module data is unchanged.
                </div>
            ) : (
                <>
                    <strong style={{ fontSize: "14px" }}>{view.title}</strong>
                    <div style={{
                        display: "grid",
                        gridTemplateColumns: "repeat(auto-fit, minmax(135px, 1fr))",
                        gap: "10px",
                        marginTop: "10px"
                    }}>
                        {view.values.map(([label, value]) => (
                            <div key={label} style={{
                                padding: "9px",
                                borderRadius: "8px",
                                background: "rgba(120,150,190,0.09)"
                            }}>
                                <div style={{ fontSize: "11px", opacity: 0.7 }}>{label}</div>
                                <div style={{
                                    fontSize: "17px",
                                    fontWeight: 700,
                                    overflowWrap: "anywhere"
                                }}>
                                    {value ?? 0}
                                </div>
                            </div>
                        ))}
                    </div>
                    {view.note && (
                        <p style={{ fontSize: "11px", opacity: 0.7, marginBottom: 0 }}>
                            {view.note}
                        </p>
                    )}
                </>
            )}
        </section>
    );
}

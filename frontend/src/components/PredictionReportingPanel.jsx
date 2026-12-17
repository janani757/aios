import React, { useCallback, useEffect, useState } from "react";
import { getPredictionReportingOverlay } from "../services/api";

const numberFormat = new Intl.NumberFormat("en-IN");
const moneyFormat = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0
});

export default function PredictionReportingPanel() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadReport = useCallback(async () => {
    try {
      const response = await getPredictionReportingOverlay();
      const payload = response?.data?.data ?? response?.data;

      if (!payload || payload.status !== "completed") {
        throw new Error(payload?.error || "Reporting data unavailable.");
      }

      setReport(payload);
      setError("");
    } catch (err) {
      setError(
        err.response?.data?.error ||
        err.message ||
        "Unable to load prediction reporting."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadReport();

    const refresh = () => loadReport();
    window.addEventListener("aios:prediction-updated", refresh);

    const timer = window.setInterval(loadReport, 15000);

    return () => {
      window.removeEventListener("aios:prediction-updated", refresh);
      window.clearInterval(timer);
    };
  }, [loadReport]);

  const activity = report?.prediction_activity || {};
  const districts = report?.district_activity || [];

  const metrics = [
    ["Total Predictions", activity.total_predictions ?? 0],
    ["SAFE Predictions", activity.safe_predictions ?? 0],
    ["Predicted Fraud", activity.predicted_fraud ?? 0],
    ["Pending Review", activity.pending_review ?? 0],
    ["Invalid Amounts", activity.invalid_amount_records ?? 0],
    [
      "Valid Amount Total",
      moneyFormat.format(activity.valid_amount_total ?? 0)
    ]
  ];

  return (
    <section style={{
      margin: "20px 0",
      padding: "20px",
      borderRadius: "14px",
      border: "1px solid rgba(148,163,184,0.25)",
      background: "#111827",
      color: "#F8FAFC"
    }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        gap: "12px",
        flexWrap: "wrap"
      }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "19px" }}>
            Live Prediction Reporting
          </h2>
          <p style={{ margin: "6px 0 0", color: "#94A3B8", fontSize: "12px" }}>
            New model predictions · Separate from historical fraud metrics
          </p>
        </div>
        <button
          type="button"
          onClick={loadReport}
          style={{
            padding: "8px 14px",
            borderRadius: "8px",
            border: "1px solid #475569",
            background: "#1E293B",
            color: "#F8FAFC",
            cursor: "pointer"
          }}
        >
          Refresh
        </button>
      </div>

      {loading && !report && (
        <p style={{ color: "#CBD5E1" }}>Loading prediction activity...</p>
      )}

      {error && (
        <p role="alert" style={{ color: "#FCA5A5" }}>
          Reporting error: {error}
        </p>
      )}

      {report && (
        <>
          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(145px, 1fr))",
            gap: "12px",
            marginTop: "20px"
          }}>
            {metrics.map(([label, value]) => (
              <div key={label} style={{
                padding: "14px",
                borderRadius: "10px",
                background: "#1E293B",
                minWidth: 0
              }}>
                <div style={{
                  color: "#94A3B8",
                  fontSize: "12px",
                  marginBottom: "8px"
                }}>{label}</div>
                <div style={{
                  fontSize: "20px",
                  fontWeight: 700,
                  overflowWrap: "anywhere"
                }}>
                  {typeof value === "number"
                    ? numberFormat.format(value)
                    : value}
                </div>
              </div>
            ))}
          </div>

          <h3 style={{ fontSize: "15px", marginTop: "22px" }}>
            District Prediction Activity
          </h3>

          {districts.length === 0 ? (
            <p style={{ color: "#94A3B8" }}>No district activity available.</p>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table style={{
                width: "100%",
                borderCollapse: "collapse",
                fontSize: "13px",
                textAlign: "left"
              }}>
                <thead>
                  <tr style={{ color: "#94A3B8" }}>
                    <th style={{ padding: "10px" }}>District</th>
                    <th style={{ padding: "10px" }}>Predictions</th>
                    <th style={{ padding: "10px" }}>SAFE</th>
                    <th style={{ padding: "10px" }}>FRAUD</th>
                    <th style={{ padding: "10px" }}>Valid Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {districts.map((item, index) => (
                    <tr key={`${item.district}-${index}`}
                      style={{ borderTop: "1px solid #334155" }}>
                      <td style={{ padding: "10px" }}>{item.district}</td>
                      <td style={{ padding: "10px" }}>
                        {numberFormat.format(item.total_predictions || 0)}
                      </td>
                      <td style={{ padding: "10px" }}>
                        {numberFormat.format(item.safe_predictions || 0)}
                      </td>
                      <td style={{ padding: "10px" }}>
                        {numberFormat.format(item.predicted_fraud || 0)}
                      </td>
                      <td style={{ padding: "10px" }}>
                        {moneyFormat.format(item.valid_amount_total || 0)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p style={{
            color: "#94A3B8",
            fontSize: "11px",
            marginTop: "16px"
          }}>
            {report.classification_note}
          </p>
          <p style={{
            color: "#64748B",
            fontSize: "10px"
          }}>
            Source: {report.data_source}
          </p>
        </>
      )}
    </section>
  );
}
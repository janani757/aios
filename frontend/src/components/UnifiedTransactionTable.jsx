import React, { useCallback, useEffect, useState } from "react";
import { getUnifiedPredictionRecords } from "../services/api";

const number = new Intl.NumberFormat("en-IN");
const money = value => value == null ? "—" : `₹${Number(value).toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;

export default function UnifiedTransactionTable() {
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const response = await getUnifiedPredictionRecords(page, 100);
      const payload = response?.data || {};
      if (!payload.records || !Array.isArray(payload.records)) throw new Error(payload.error || "Unified records unavailable.");
      setData(payload);
      setError(payload.dataset_error || "");
    } catch (err) {
      setError(err.response?.data?.error || err.message || "Unable to load transaction records.");
    } finally {
      setLoading(false);
    }
  }, [page]);

  useEffect(() => {
    load();
    const refresh = () => load();
    window.addEventListener("aios:prediction-updated", refresh);
    return () => window.removeEventListener("aios:prediction-updated", refresh);
  }, [load]);

  const totalPages = Math.max(1, Math.ceil((data?.total || 0) / (data?.limit || 100)));

  return (
    <section className="aios-unified-records" style={{ margin: "20px 0", padding: 20, borderRadius: 14, background: "#111827", color: "#F8FAFC", border: "1px solid rgba(148,163,184,.25)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div>
          <h2 style={{ margin: 0 }}>Unified Transaction History</h2>
          <p style={{ margin: "6px 0 0", color: "#94A3B8", fontSize: 12 }}>Historical dataset first · New live predictions appended after historical records</p>
        </div>
        <button type="button" onClick={load} disabled={loading}>Refresh</button>
      </div>
      <div style={{ display: "flex", gap: 18, flexWrap: "wrap", margin: "14px 0", color: "#CBD5E1", fontSize: 13 }}>
        <span>Historical: <strong>{number.format(data?.historical_total || 0)}</strong></span>
        <span>Live predictions: <strong>{number.format(data?.live_total || 0)}</strong></span>
        <span>Total records: <strong>{number.format(data?.total || 0)}</strong></span>
      </div>
      {loading && !data && <p>Loading records…</p>}
      {error && <p role="alert" style={{ color: "#FCA5A5" }}>{error}</p>}
      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12, textAlign: "left", minWidth: 920 }}>
          <thead><tr style={{ color: "#94A3B8", borderBottom: "1px solid #334155" }}>
            { ["Source", "Transaction ID", "District", "Amount", "Payment", "Hour", "Device score", "Result", "Risk probability", "Review status", "Created at"].map(h => <th key={h} style={{ padding: 9 }}>{h}</th>) }
          </tr></thead>
          <tbody>
            {(data?.records || []).map((row, index) => (
              <tr key={row.record_id || `${row.record_source}-${row.transaction_id}-${index}`} style={{ borderBottom: "1px solid #263449" }}>
                <td style={{ padding: 9 }}>{row.record_source === "HISTORICAL_DATASET" ? "Historical" : "Live prediction"}</td>
                <td style={{ padding: 9 }}>{row.transaction_id ?? "—"}</td>
                <td style={{ padding: 9 }}>{row.district || "—"}</td>
                <td style={{ padding: 9 }}>{row.amount_valid === false ? "Excluded" : money(row.amount)}</td>
                <td style={{ padding: 9 }}>{row.payment_method || "—"}</td>
                <td style={{ padding: 9 }}>{row.hour ?? "—"}</td>
                <td style={{ padding: 9 }}>{row.device_score ?? "—"}</td>
                <td style={{ padding: 9 }}>{row.prediction || "—"}</td>
                <td style={{ padding: 9 }}>{row.fraud_probability == null ? "—" : `${(Number(row.fraud_probability) * 100).toFixed(1)}%`}</td>
                <td style={{ padding: 9 }}>{row.review_status || (row.record_source === "HISTORICAL_DATASET" ? "Historical label" : "—")}</td>
                <td style={{ padding: 9 }}>{row.created_at || "Historical dataset"}</td>
              </tr>
            ))}
            {!loading && !(data?.records || []).length && <tr><td colSpan="11" style={{ padding: 16, color: "#94A3B8" }}>No transaction records available.</td></tr>}
          </tbody>
        </table>
      </div>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginTop: 14 }}>
        <span style={{ color: "#94A3B8", fontSize: 12 }}>Page {page} of {totalPages}</span>
        <div style={{ display: "flex", gap: 8 }}>
          <button type="button" disabled={page <= 1 || loading} onClick={() => setPage(p => Math.max(1, p - 1))}>Previous</button>
          <button type="button" disabled={page >= totalPages || loading} onClick={() => setPage(p => Math.min(totalPages, p + 1))}>Next</button>
        </div>
      </div>
      <p style={{ color: "#64748B", fontSize: 11, marginBottom: 0 }}>Historical Fraud labels come from the original CSV. Live model predictions are shown separately and are not treated as confirmed fraud.</p>
    </section>
  );
}

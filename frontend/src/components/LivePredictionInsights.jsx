import React from "react";
import { useIntegratedAIOSFeeds } from "../services/predictionIntegration";

const unwrap = (value) => {
  let result = value;
  for (let i = 0; i < 3; i++) {
    if (result && typeof result === "object" && !Array.isArray(result)) {
      if (result.data !== undefined) result = result.data;
      else break;
    } else break;
  }
  return result;
};

const getRows = (value) => {
  const result = unwrap(value);
  if (Array.isArray(result)) return result;

  if (result && typeof result === "object") {
    for (const key of ["items", "rows", "records", "data", "results",
                       "districts", "customers", "alerts", "history",
                       "notifications", "incidents"]) {
      if (Array.isArray(result[key])) return result[key];
    }
  }
  return [];
};

const displayValue = (value) => {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
};

function DataSection({ title, value, error }) {
  const rows = getRows(value);
  const object = unwrap(value);

  return (
    <div style={{
      background: "#111827",
      border: "1px solid #263449",
      borderRadius: 12,
      padding: 16,
      minWidth: 0,
      color: "#e5e7eb"
    }}>
      <h3 style={{ margin: "0 0 12px", fontSize: 15 }}>{title}</h3>

      {error ? (
        <p style={{ color: "#fca5a5", fontSize: 13 }}>
          API unavailable: {error}
        </p>
      ) : rows.length > 0 ? (
        <div style={{ overflowX: "auto" }}>
          <table style={{
            width: "100%",
            borderCollapse: "collapse",
            fontSize: 12,
            textAlign: "left"
          }}>
            <thead>
              <tr>
                {Object.keys(rows[0]).slice(0, 5).map((key) => (
                  <th key={key} style={{
                    padding: 8,
                    borderBottom: "1px solid #374151",
                    color: "#93c5fd"
                  }}>{key}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.slice(0, 6).map((row, index) => (
                <tr key={row.id || row.transaction_id || row.incident_id || index}>
                  {Object.keys(rows[0]).slice(0, 5).map((key) => (
                    <td key={key} style={{
                      padding: 8,
                      borderBottom: "1px solid #263449",
                      maxWidth: 180,
                      overflowWrap: "anywhere"
                    }}>{displayValue(row[key])}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length > 6 && (
            <p style={{ color: "#9ca3af", fontSize: 11 }}>
              Showing 6 of {rows.length} records
            </p>
          )}
        </div>
      ) : object && typeof object === "object" ? (
        <pre style={{
          whiteSpace: "pre-wrap",
          overflowWrap: "anywhere",
          fontSize: 12,
          color: "#cbd5e1",
          maxHeight: 220,
          overflowY: "auto"
        }}>{JSON.stringify(object, null, 2)}</pre>
      ) : (
        <p style={{ color: "#9ca3af", fontSize: 13 }}>
          No records returned yet.
        </p>
      )}
    </div>
  );
}

export default function LivePredictionInsights() {
  const {
    integratedData,
    integratedLoading,
    integratedErrors,
    refreshIntegratedFeeds
  } = useIntegratedAIOSFeeds();

  const sections = [
    ["District analytics", "districts"],
    ["Customer risk profiles", "customers"],
    ["Fraud alerts", "alerts"],
    ["Prediction history", "history"],
    ["Notifications", "notifications"],
    ["Incidents", "incidents"]
  ];

  const summary = unwrap(integratedData.summary);
  const summaryObject =
    summary && typeof summary === "object" && !Array.isArray(summary)
      ? summary
      : null;

  return (
    <section style={{
      background: "#0b1220",
      color: "#f9fafb",
      borderRadius: 16,
      padding: 20,
      margin: "16px 0"
    }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        gap: 12,
        flexWrap: "wrap"
      }}>
        <div>
          <h2 style={{ margin: 0, fontSize: 20 }}>
            Live Prediction Insights
          </h2>
          <p style={{ color: "#9ca3af", fontSize: 12 }}>
            Integrated AIOS prediction data
          </p>
        </div>

        <button
          type="button"
          onClick={refreshIntegratedFeeds}
          disabled={integratedLoading}
          style={{
            background: "#2563eb",
            color: "white",
            border: 0,
            borderRadius: 8,
            padding: "9px 14px",
            cursor: "pointer"
          }}
        >
          {integratedLoading ? "Refreshing..." : "Refresh data"}
        </button>
      </div>

      <div style={{
        marginTop: 16,
        background: "#111827",
        border: "1px solid #263449",
        borderRadius: 12,
        padding: 16
      }}>
        <h3 style={{ marginTop: 0, fontSize: 15 }}>Dashboard summary</h3>
        {integratedErrors.summary ? (
          <p style={{ color: "#fca5a5", fontSize: 13 }}>
            {integratedErrors.summary}
          </p>
        ) : summaryObject ? (
          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))",
            gap: 12
          }}>
            {Object.entries(summaryObject).slice(0, 8).map(([key, value]) => (
              <div key={key} style={{
                background: "#1f2937",
                padding: 12,
                borderRadius: 8
              }}>
                <div style={{
                  color: "#93c5fd",
                  fontSize: 11,
                  textTransform: "capitalize"
                }}>{key.replace(/_/g, " ")}</div>
                <div style={{
                  fontSize: 20,
                  fontWeight: 700,
                  marginTop: 5,
                  overflowWrap: "anywhere"
                }}>{displayValue(value)}</div>
              </div>
            ))}
          </div>
        ) : (
          <p style={{ color: "#9ca3af", fontSize: 13 }}>
            Waiting for summary data...
          </p>
        )}
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
        gap: 14,
        marginTop: 14
      }}>
        {sections.map(([title, key]) => (
          <DataSection
            key={key}
            title={title}
            value={integratedData[key]}
            error={integratedErrors[key]}
          />
        ))}
      </div>

      <p style={{
        color: "#9ca3af",
        fontSize: 11,
        marginTop: 14
      }}>
        Data refreshes automatically every 10 seconds. API access depends on
        your existing login session.
      </p>
    </section>
  );
}

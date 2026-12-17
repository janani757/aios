import React, { useCallback, useEffect, useMemo, useState } from "react";
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend, ResponsiveContainer } from "recharts";
import API from "../services/api";
import AIMap from "./AIMap";

const money = value => value == null ? "—" : `₹${Number(value || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
const num = value => Number(value || 0).toLocaleString("en-IN");
const pct = value => value == null ? "—" : `${Number(value).toFixed(2)}%`;
const unwrap = response => response?.data?.data ?? response?.data ?? {};
const rowsFrom = value => Array.isArray(value) ? value : value?.records || value?.data || value?.items || value?.approvals || value?.events || value?.incidents || value?.notifications || [];
const panel = { background: "#101a2a", border: "1px solid #25364d", borderRadius: 16, padding: 18, color: "#e5edf7", minWidth: 0 };
const title = { margin: "0 0 12px", fontSize: 18, color: "#f8fafc" };
const muted = { color: "#9aabc0", fontSize: 12 };
const cell = { padding: "9px 10px", borderBottom: "1px solid #25364d", textAlign: "left", fontSize: 12, verticalAlign: "top" };

function Metric({ label, value, note }) { return <div style={{ ...panel, padding: 16 }}><div style={{ ...muted, textTransform: "uppercase", letterSpacing: 1 }}>{label}</div><div style={{ fontSize: 25, fontWeight: 800, marginTop: 8, overflowWrap: "anywhere" }}>{value}</div>{note && <div style={{ ...muted, marginTop: 6 }}>{note}</div>}</div>; }
function DataTable({ columns, rows, empty = "No live records yet." }) { return !rows?.length ? <p style={muted}>{empty}</p> : <div style={{ overflowX: "auto" }}><table style={{ width: "100%", borderCollapse: "collapse", color: "#dce7f4" }}><thead><tr>{columns.map(([key,label])=><th key={key} style={{...cell,color:"#8fb7e8",fontWeight:700}}>{label}</th>)}</tr></thead><tbody>{rows.map((row,i)=><tr key={row.id || row.prediction_id || row.approval_id || row.action_id || row.incident_id || i}>{columns.map(([key])=><td key={key} style={cell}>{key === "amount" || key === "valid_amount" ? (row.amount_valid === false ? "Excluded (invalid)" : money(row[key] ?? row.valid_amount)) : key === "fraud_probability" ? (row[key] == null ? "—" : pct(Number(row[key]) * 100)) : key === "created_at" || key === "executed_at" ? (row[key] ? new Date(row[key]).toLocaleString() : "—") : String(row[key] ?? "—")}</td>)}</tr>)}</tbody></table></div>; }

export default function LivePredictionWorkspace() {
  const [overlay, setOverlay] = useState(null), [records, setRecords] = useState([]), [loading, setLoading] = useState(true), [error, setError] = useState("");
  const [operations, setOperations] = useState([]), [approvals, setApprovals] = useState([]), [audits, setAudits] = useState([]), [notifications, setNotifications] = useState([]), [incidents, setIncidents] = useState([]);
  const [anomaly, setAnomaly] = useState(null);
  const [search, setSearch] = useState(""), [investigation, setInvestigation] = useState(null), [investigationMessage, setInvestigationMessage] = useState(""), [assistantQuestion, setAssistantQuestion] = useState(""), [assistantAnswer, setAssistantAnswer] = useState("");

  const load = useCallback(async () => {
    try {
      const requests = await Promise.allSettled([
        API.get("/api/prediction-reporting/overlay"),
        API.get("/api/prediction-reporting/records", { params: { limit: 1000 } }),
        API.get("/api/prediction-reporting/operations", { params: { limit: 100 } }),
        API.get("/api/governance/approvals"),
        API.get("/api/governance/audit", { params: { limit: 50 } }),
        API.get("/api/prediction-reporting/notifications"),
        API.get("/api/incidents"),
        API.get("/api/fraud-intelligence/anomalies")
      ]);
      const take = (index) => requests[index].status === "fulfilled" ? unwrap(requests[index].value) : null;
      const nextOverlay = take(0);
      if (!nextOverlay || nextOverlay.status !== "completed") throw new Error(requests[0].reason?.response?.data?.error || nextOverlay?.error || "Live prediction database unavailable.");
      setOverlay(nextOverlay);
      const recPayload = take(1); setRecords(recPayload?.records || nextOverlay.records || []);
      const opPayload = take(2); setOperations(opPayload?.operations || []);
      const approvalPayload = take(3); setApprovals(rowsFrom(approvalPayload));
      const auditPayload = take(4); setAudits(rowsFrom(auditPayload));
      const notificationPayload = take(5); setNotifications(notificationPayload?.notifications || []);
      const incidentPayload = take(6); setIncidents(rowsFrom(incidentPayload));
      const anomalyPayload = take(7); setAnomaly(anomalyPayload);
      setError("");
    } catch (err) { setError(err.response?.data?.error || err.message || "Unable to load live AIOS data."); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); const refresh = () => load(); window.addEventListener("aios:prediction-updated", refresh); const timer = window.setInterval(load, 10000); return () => { window.removeEventListener("aios:prediction-updated", refresh); window.clearInterval(timer); }; }, [load]);

  const activity = overlay?.prediction_activity || {};
  const districts = overlay?.district_activity || [];
  const classified = Number(activity.classified_predictions || 0);
  const fraudRate = classified ? Number(activity.predicted_fraud || 0) / classified * 100 : null;
  const avgRisk = activity.average_fraud_probability == null ? null : Number(activity.average_fraud_probability) * 100;
  const overallRisk = classified === 0 ? "NO LIVE DATA" : avgRisk >= 85 ? "CRITICAL" : avgRisk >= 65 ? "HIGH" : avgRisk >= 40 ? "MEDIUM" : "LOW";
  const topDistrict = overlay?.top_risk_district;
  const fraudRecords = records.filter(row => row.is_predicted_fraud);
  const liveIds = useMemo(() => new Set(records.map(row => String(row.id || row.prediction_id || ""))), [records]);
  const linkedNotifications = notifications.filter(row => liveIds.has(String(row.prediction_id || row.id || "")));
  const linkedIncidents = incidents.filter(row => { const payload = row.payload || {}; const id = row.prediction_id || row.request_id || payload.prediction_id || payload.request_id; return id && liveIds.has(String(id)); });
  const pendingApprovals = approvals.filter(row => String(row.status || row.approval_status || "").toLowerCase().includes("pending"));
  const chartData = districts.map(row => ({ district: row.district, fraud: row.predicted_fraud || 0, safe: row.safe_predictions || 0, fraudRate: row.fraud_rate, avgRisk: row.risk }));

  async function investigate(event) {
    event?.preventDefault(); setInvestigation(null); setInvestigationMessage("");
    if (!search.trim()) { setInvestigationMessage("Enter a prediction ID or transaction ID."); return; }
    try { const response = await API.get("/api/prediction-reporting/investigate", { params: { q: search.trim() } }); const result = unwrap(response); if (result.found) setInvestigation(result.record); else setInvestigationMessage(result.message || "No live prediction record found."); }
    catch (err) { setInvestigationMessage(err.response?.data?.error || err.message || "Investigation lookup failed."); }
  }

  function askAssistant(event) {
    event.preventDefault(); const q = assistantQuestion.trim().toLowerCase(); if (!q) return;
    if (q.includes("district") || q.includes("area") || q.includes("highest risk")) {
      setAssistantAnswer(topDistrict ? `${topDistrict.district}: ${topDistrict.predicted_fraud} model-predicted FRAUD, ${topDistrict.safe_predictions} SAFE, predicted fraud rate ${pct(topDistrict.fraud_rate)}, average model risk ${pct(topDistrict.risk)}. This is based only on saved live predictions.` : "No live district prediction data is available yet.");
    } else if (q.includes("pending") || q.includes("approval") || q.includes("review")) {
      setAssistantAnswer(`${num(activity.pending_review)} live predictions are pending review. ${pendingApprovals.length} governance approvals currently have a pending status.`);
    } else if (q.includes("safe")) {
      setAssistantAnswer(`${num(activity.safe_predictions)} SAFE predictions are saved. SAFE predictions are not counted as fraud.`);
    } else if (q.includes("amount") || q.includes("exposure") || q.includes("financial")) {
      setAssistantAnswer(`Valid amount across live predictions: ${money(activity.valid_amount_total)}. Model-predicted fraud exposure: ${money(activity.predicted_fraud_amount)}. Invalid amounts are excluded. This is not confirmed loss or recovered revenue.`);
    } else if (q.includes("anomal")) {
      setAssistantAnswer(anomaly ? `${num(anomaly.count)} live records flagged for anomaly review across ${num(anomaly.records_evaluated)} evaluated predictions. Screening method: explainable amount/device rules. These are review indicators, not confirmed fraud. Historical dataset: not used.` : "Live anomaly evaluation is currently unavailable.");
    } else if (q.includes("fraud") || q.includes("total") || q.includes("prediction")) {
      setAssistantAnswer(`${num(activity.total_predictions)} total live predictions: ${num(activity.predicted_fraud)} model-predicted FRAUD, ${num(activity.safe_predictions)} SAFE, ${num(activity.other_predictions)} unclassified. Pending review: ${num(activity.pending_review)}. Overall model risk: ${overallRisk}.`);
    } else {
      setAssistantAnswer(`Live AIOS snapshot: ${num(activity.total_predictions)} predictions, ${num(activity.predicted_fraud)} model-predicted FRAUD, ${num(activity.safe_predictions)} SAFE, ${districts.length} districts with activity. Ask about fraud, SAFE, district risk, pending approvals, anomaly status, or financial exposure.`);
    }
  }

  if (loading && !overlay) return <div style={panel}>Loading live application intelligence…</div>;
  if (error && !overlay) return <div style={{...panel,borderColor:"#9f4444"}}><h2 style={title}>Live data unavailable</h2><p>{error}</p><button onClick={load}>Retry</button></div>;

  return <div style={{ display: "grid", gap: 18, color: "#e5edf7" }}>
    {error && <div style={{...panel,borderColor:"#9f4444",color:"#fecaca"}}>Live refresh warning: {error}</div>}
    <section id="aios-overview" style={{display:"grid",gap:14}}>
      <div style={{...panel,display:"flex",justifyContent:"space-between",alignItems:"center",gap:12,flexWrap:"wrap"}}><div><div style={muted}>LIVE APPLICATION INTELLIGENCE</div><h2 style={{...title,marginTop:5}}>Executive Intelligence</h2><div style={muted}>One deduplicated source: saved predictions from this application. Historical CSV metrics are excluded.</div></div><button onClick={load} style={{background:"#2563eb",color:"white",border:0,borderRadius:8,padding:"9px 14px",cursor:"pointer"}}>Refresh live data</button></div>
      <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(150px,1fr))",gap:12}}>
        <Metric label="Live predictions" value={num(activity.total_predictions)} /><Metric label="Model-predicted FRAUD" value={num(activity.predicted_fraud)} note="Not confirmed fraud" /><Metric label="SAFE predictions" value={num(activity.safe_predictions)} /><Metric label="Pending review" value={num(activity.pending_review)} /><Metric label="Overall model risk" value={overallRisk} /><Metric label="Valid amount total" value={money(activity.valid_amount_total)} note={`${num(activity.invalid_amount_records)} invalid amounts excluded`} />
      </div>
      <div style={{...panel,display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(180px,1fr))",gap:14}}><div><div style={muted}>PREDICTED FRAUD EXPOSURE</div><strong style={{fontSize:22}}>{money(activity.predicted_fraud_amount)}</strong><p style={muted}>Valid amount of model-predicted FRAUD records only.</p></div><div><div style={muted}>PREDICTED FRAUD RATE</div><strong style={{fontSize:22}}>{pct(fraudRate)}</strong><p style={muted}>FRAUD ÷ (FRAUD + SAFE) live predictions.</p></div><div><div style={muted}>TOP LIVE RISK DISTRICT</div><strong style={{fontSize:22}}>{topDistrict?.district || "—"}</strong><p style={muted}>{topDistrict ? `${topDistrict.predicted_fraud} predicted FRAUD · ${pct(topDistrict.fraud_rate)} rate` : "No live district data"}</p></div></div>
    </section>

    <section id="aios-map" style={panel}><h2 style={title}>GEO AI Map — Live Prediction Districts</h2><p style={muted}>Only districts with saved application predictions receive live metrics. Unobserved districts are left neutral.</p><AIMap /></section>

    <section id="aios-analytics" style={{display:"grid",gap:14}}><div style={panel}><h2 style={title}>District Fraud Analytics</h2><p style={muted}>Bar: live FRAUD vs SAFE predictions. Line: model-predicted FRAUD percentage. Districts without prediction records are not plotted.</p><div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(300px,1fr))",gap:18}}><div style={{height:300}}><h3 style={{fontSize:14}}>District-wise FRAUD vs SAFE</h3><ResponsiveContainer width="100%" height="90%"><BarChart data={chartData}><CartesianGrid strokeDasharray="3 3" stroke="#334155"/><XAxis dataKey="district" tick={{fontSize:10,fill:"#cbd5e1"}} angle={-25} textAnchor="end" height={70}/><YAxis tick={{fill:"#cbd5e1",fontSize:10}}/><Tooltip/><Legend/><Bar dataKey="fraud" name="Predicted FRAUD" fill="#ef4444"/><Bar dataKey="safe" name="SAFE" fill="#22c55e"/></BarChart></ResponsiveContainer></div><div style={{height:300}}><h3 style={{fontSize:14}}>District-wise predicted FRAUD %</h3><ResponsiveContainer width="100%" height="90%"><LineChart data={chartData}><CartesianGrid strokeDasharray="3 3" stroke="#334155"/><XAxis dataKey="district" tick={{fontSize:10,fill:"#cbd5e1"}} angle={-25} textAnchor="end" height={70}/><YAxis domain={[0,100]} tick={{fill:"#cbd5e1",fontSize:10}}/><Tooltip formatter={v=>pct(v)}/><Line type="monotone" dataKey="fraudRate" name="Predicted FRAUD %" stroke="#f59e0b" strokeWidth={3} connectNulls={false}/></LineChart></ResponsiveContainer></div></div><DataTable columns={[["district","District"],["total_predictions","Predictions"],["predicted_fraud","FRAUD"],["safe_predictions","SAFE"],["fraud_rate","Predicted FRAUD %"],["risk","Average model risk %"],["predicted_fraud_amount","Predicted FRAUD amount"]]} rows={districts}/></div></section>

    <section id="aios-fraud" style={panel}><h2 style={title}>Fraud Intelligence</h2><p style={muted}>Live prediction trend; not a confirmed fraud trend.</p><div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(150px,1fr))",gap:12}}><Metric label="Trend" value={overlay?.trend?.trend || "INSUFFICIENT DATA"}/><Metric label="Recent predicted rate" value={pct(overlay?.trend?.recent_rate)}/><Metric label="Previous predicted rate" value={pct(overlay?.trend?.previous_rate)}/><Metric label="Change" value={overlay?.trend?.change_percentage_points == null ? "—" : `${overlay.trend.change_percentage_points.toFixed(2)} pp`}/></div><p style={muted}>{overlay?.trend?.method || "Trend requires enough saved prediction records."}</p><h3 style={{fontSize:14}}>Latest model-predicted FRAUD records</h3><DataTable columns={[["id","Prediction ID"],["district","District"],["amount","Valid amount"],["fraud_probability","Probability"],["review_status","Review status"],["created_at","Created"]]} rows={fraudRecords.slice(0,10)}/></section>

    <section id="aios-anomaly" style={panel}>
      <h2 style={title}>Anomaly Detection</h2>
      {!anomaly ? (
        <p style={muted}>Live anomaly evaluation is unavailable. Check the anomaly API and refresh.</p>
      ) : (
        <>
          <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(150px,1fr))",gap:12,marginBottom:14}}>
            <Metric label="Evaluation status" value={anomaly.status === "evaluated" ? "EVALUATED" : "INSUFFICIENT DATA"} note="Live application predictions only" />
            <Metric label="Records evaluated" value={num(anomaly.records_evaluated)} />
            <Metric label="Flagged for review" value={num(anomaly.count)} note="Not confirmed fraud" />
            <Metric label="Valid amount samples" value={num(anomaly.amount_samples)} />
          </div>
          <div style={{...muted,marginBottom:12}}>
            Amount screening: {anomaly.amount_rule?.method || "Unavailable"}.
            {" "}Upper fence: {anomaly.amount_rule?.upper_fence == null ? "Insufficient sample" : money(anomaly.amount_rule.upper_fence)}.
            {" "}Device screening: {anomaly.device_rule?.method || "Unavailable"}.
          </div>
          <p style={{...muted,lineHeight:1.6}}>{anomaly.message}</p>
          <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(180px,1fr))",gap:10,margin:"14px 0"}}>
            <Metric label="Missing / unknown transaction IDs" value={num(anomaly.data_quality?.missing_or_unknown_transaction_ids)} />
            <Metric label="Unknown payment methods" value={num(anomaly.data_quality?.unknown_payment_methods)} />
            <Metric label="Invalid amount records" value={num(anomaly.data_quality?.invalid_amount_records)} />
          </div>
          <h3 style={{fontSize:14}}>Live records flagged for review</h3>
          {anomaly.anomalies?.length ? anomaly.anomalies.map((item,index) => (
            <div key={item.prediction_id || index} style={{background:"#0b1422",border:"1px solid #35465d",borderRadius:10,padding:14,marginTop:10}}>
              <div style={{display:"flex",justifyContent:"space-between",gap:10,flexWrap:"wrap"}}>
                <strong>{item.prediction_id || "Unknown prediction"}</strong>
                <span style={{color:"#fbbf24",fontWeight:700}}>REVIEW REQUIRED</span>
              </div>
              <div style={{...muted,marginTop:7}}>
                District: {item.district || "Unknown"} ? Transaction: {item.transaction_id || "Unknown"} ? Amount: {money(item.amount)}
              </div>
              <div style={{...muted,marginTop:5}}>
                Model prediction: {item.prediction || "Unknown"} ? Device score: {item.device_score ?? "Unavailable"} ? Hour: {item.hour ?? "Unavailable"}
              </div>
              <ul style={{margin:"10px 0 0",paddingLeft:20,color:"#fbbf24"}}>
                {item.indicators?.map((indicator,i) => (
                  <li key={indicator.code || i} style={{marginTop:5}}>
                    <strong>{indicator.code}</strong>: <span style={muted}>{indicator.description}</span>
                  </li>
                ))}
              </ul>
            </div>
          )) : <p style={muted}>No records matched the current screening rules.</p>}
          <p style={{...muted,marginTop:14}}>
            Source: {anomaly.data_source || "Unknown"} ? Historical dataset used: {anomaly.historical_dataset_used ? "Yes" : "No"} ? ML model used: {anomaly.ml_model_used ? "Yes" : "No"}.
            Anomaly indicators are separate from fraud probability and do not establish confirmed fraud.
          </p>
        </>
      )}
    </section>

    <section id="aios-business" style={panel}><h2 style={title}>Business Impact Engine</h2><p style={muted}>Financial view derived from valid live model-predicted records only.</p><div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(180px,1fr))",gap:12}}><Metric label="Predicted fraud exposure" value={money(activity.predicted_fraud_amount)}/><Metric label="Total valid transaction amount" value={money(activity.valid_amount_total)}/><Metric label="High-value predicted FRAUD" value={num(fraudRecords.filter(row=>row.amount_valid && Number(row.valid_amount)>=100000).length)}/><Metric label="Verified customer IDs" value={overlay?.verified_customers?.customer_ids_available ? num(overlay.verified_customers.unique_count) : "Not available"}/></div><p style={muted}>No prevented revenue, recovered amount, confirmed loss, or customer count is invented.</p></section>

    <section id="aios-investigation" style={panel}><h2 style={title}>Transaction Investigation / Forensics</h2><form onSubmit={investigate} style={{display:"flex",gap:8,flexWrap:"wrap"}}><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Prediction ID or transaction ID" style={{flex:"1 1 260px",padding:11,borderRadius:8,border:"1px solid #40536b",background:"#0b1422",color:"white"}}/><button type="submit" style={{background:"#2563eb",color:"white",border:0,borderRadius:8,padding:"10px 16px"}}>Investigate live record</button></form>{investigationMessage && <p style={muted}>{investigationMessage}</p>}{investigation && <pre style={{whiteSpace:"pre-wrap",overflowWrap:"anywhere",background:"#0b1422",padding:14,borderRadius:10,marginTop:14}}>{JSON.stringify(investigation,null,2)}</pre>}</section>

    <section id="aios-realtime" style={panel}><h2 style={title}>Unified Live Prediction History</h2><p style={muted}>Deduplicated by prediction ID across application prediction tables.</p><DataTable columns={[["id","Prediction ID"],["transaction_id","Transaction ID"],["district","District"],["prediction","Model result"],["fraud_probability","Fraud probability"],["amount","Amount"],["review_status","Review status"],["created_at","Created"]]} rows={records.slice(0,100)}/></section>

    <section id="aios-governance" style={panel}><h2 style={title}>Governance Center</h2><div style={{...muted,marginBottom:10}}>Actual persisted approvals and audit events. Only approval rows linked to live prediction IDs are shown.</div><DataTable columns={[["approval_id","Approval ID"],["request_id","Prediction ID"],["status","Status"],["requested_action","Requested action"],["created_at","Created"]]} rows={approvals.filter(row=>liveIds.has(String(row.request_id || row.prediction_id || "")))}/><h3 style={{fontSize:14,marginTop:18}}>Audit events</h3><DataTable columns={[["event_type","Event"],["request_id","Request ID"],["action","Action"],["reason","Reason"],["created_at","Time"]]} rows={audits.filter(row=>!row.request_id || liveIds.has(String(row.request_id)))}/></section>

    <section id="aios-incidents" style={panel}><h2 style={title}>Incident Workflow</h2><p style={muted}>Only incidents linked to a live prediction ID are included. A model prediction is not automatically a confirmed incident.</p><DataTable columns={[["incident_id","Incident ID"],["prediction_id","Prediction ID"],["incident_type","Type"],["status","Status"],["created_at","Created"]]} rows={linkedIncidents}/></section>

    <section id="aios-autonomy" style={panel}><h2 style={title}>Autonomous Control Center — Actual Execution Trace</h2><p style={muted}>This timeline displays recorded ActionEngine operations only. It does not mark unrecorded Observe/Reason/Govern/Act/Verify/Learn stages as completed.</p>{operations.length ? operations.slice().reverse().slice(0,30).map((item,i)=>{ const requestId = item.request_id || item.payload?.request_id || item.payload?.prediction_id || ""; const approval = approvals.find(row => String(row.request_id || row.prediction_id || "") === String(requestId)); const stages = [["Observe", item.observation || { action_id: item.action_id, request_id: requestId || null, executed_at: item.executed_at, payload: item.payload }], ["Reason", item.reason || item.payload?.reason || null], ["Govern", approval || item.governance || null], ["Act", { action: item.action, result: item.result, attempts: item.attempts, error: item.error }], ["Verify", item.verification || { status: item.status }], ["Learn", item.learning || item.reflection || null]]; return <details key={item.action_id || i} style={{borderTop:"1px solid #293a50",padding:"10px 0"}}><summary style={{cursor:"pointer"}}><strong>{item.action || "Action"}</strong> · {item.status || "Unknown"} · {item.action_id || "No action ID"}</summary><div style={{display:"grid",gap:8,marginTop:10}}>{stages.map(([stage,value])=><details key={stage} style={{background:"#0b1422",padding:10,borderRadius:8}}><summary style={{cursor:"pointer",fontWeight:700}}>{stage}</summary><pre style={{whiteSpace:"pre-wrap",overflowWrap:"anywhere",fontSize:12,color:"#b9c9dc"}}>{value ? JSON.stringify(value,null,2) : "Not recorded in the saved operation trace."}</pre></details>)}</div></details>}) : <p style={muted}>No autonomous action history recorded yet.</p>}</section>

    <section id="aios-notifications" style={panel}><h2 style={title}>Notifications</h2><p style={muted}>Deduplicated prediction notifications linked to saved live prediction IDs.</p><DataTable columns={[["prediction_id","Prediction ID"],["notification_type","Type"],["district","District"],["message","Message"],["risk_probability","Risk probability"],["created_at","Created"]]} rows={linkedNotifications}/></section>

    <section id="aios-copilot" style={panel}><h2 style={title}>Enterprise AI Assistant — Live Data</h2><p style={muted}>Answers are calculated from the live prediction API response. No historical CSV context or unsupported external-AI claim is used.</p><form onSubmit={askAssistant} style={{display:"flex",gap:8,flexWrap:"wrap"}}><input value={assistantQuestion} onChange={e=>setAssistantQuestion(e.target.value)} placeholder="Ask: highest risk district, pending approvals, fraud exposure…" style={{flex:"1 1 260px",padding:11,borderRadius:8,border:"1px solid #40536b",background:"#0b1422",color:"white"}}/><button type="submit" style={{background:"#2563eb",color:"white",border:0,borderRadius:8,padding:"10px 16px"}}>Ask live AIOS</button></form>{assistantAnswer && <div style={{marginTop:12,padding:14,borderRadius:10,background:"#0b1422",lineHeight:1.6}}>{assistantAnswer}</div>}</section>

    <div style={{...muted,textAlign:"center",padding:8}}>Source: saved application predictions · Historical dataset dashboard metrics excluded · SAFE and FRAUD remain model predictions until verified.</div>
  </div>;
}

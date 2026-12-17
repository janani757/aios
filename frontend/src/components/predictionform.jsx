import React, { useState } from "react";
import { predictFraud } from "../services/api";

const DISTRICTS = ["Ariyalur","Chengalpattu","Chennai","Coimbatore","Cuddalore","Dharmapuri","Dindigul","Erode","Kallakurichi","Kancheepuram","Kanniyakumari","Karur","Krishnagiri","Madurai","Mayiladuthurai","Nagapattinam","Namakkal","Nilgiris","Perambalur","Pudukkottai","Ramanathapuram","Ranipet","Salem","Sivaganga","Tenkasi","Thanjavur","Theni","Thoothukudi","Tiruchirappalli","Tirunelveli","Tirupathur","Tiruppur","Tiruvallur","Tiruvannamalai","Tiruvarur","Vellore","Viluppuram","Virudhunagar"];

export default function PredictionForm() {
  const [transactionId, setTransactionId] = useState("");
  const [district, setDistrict] = useState("");
  const [amount, setAmount] = useState("");
  const [hour, setHour] = useState("12");
  const [deviceScore, setDeviceScore] = useState("50");
  const [paymentMethod, setPaymentMethod] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(event) {
    event.preventDefault(); setError(""); setSuccess(""); setPrediction(null);
    if (!district || amount === "" || hour === "" || deviceScore === "") { setError("District, amount, hour and device score are required."); return; }
    const numericAmount = Number(amount), numericHour = Number(hour), numericDevice = Number(deviceScore);
    if (!Number.isFinite(numericAmount) || numericAmount < 0 || numericAmount > 100000000) { setError("Amount must be between ₹0 and ₹10 crore."); return; }
    if (!Number.isInteger(numericHour) || numericHour < 0 || numericHour > 23) { setError("Hour must be between 0 and 23."); return; }
    if (!Number.isFinite(numericDevice) || numericDevice < 0 || numericDevice > 100) { setError("Device score must be between 0 and 100."); return; }
    setLoading(true);
    try {
      const payload = { district, amount: numericAmount, hour: numericHour, device_score: numericDevice, payment_method: paymentMethod };
      if (transactionId.trim()) payload.transaction_id = transactionId.trim();
      const response = await predictFraud(payload);
      const result = response?.data;
      if (!result?.success) throw new Error(result?.error || "Prediction failed.");
      setPrediction(result); setSuccess("Prediction saved to the live application database.");
      window.dispatchEvent(new CustomEvent("aios:prediction-updated", { detail: result }));
    } catch (err) { setError(err.response?.data?.error || err.message || "Unable to complete prediction."); }
    finally { setLoading(false); }
  }
  const probability = Math.max(0, Math.min(100, Number(prediction?.fraud_probability || 0) * 100));
  const fraud = String(prediction?.prediction || "").toUpperCase().includes("FRAUD") && !String(prediction?.prediction || "").toUpperCase().includes("NOT_FRAUD");
  return <div className="enterprise-card prediction-card">
    <div className="card-heading"><div><div className="eyebrow">LIVE AI PREDICTION ENGINE</div><h2>New Transaction Prediction</h2><p>Enter a new transaction. This form does not look up or import historical CSV transactions.</p></div><div className="status-pill info">MODEL ONLINE</div></div>
    <form onSubmit={handleSubmit} className="live-prediction-form">
      <div className="prediction-field"><label>Optional Transaction ID</label><input value={transactionId} onChange={e=>setTransactionId(e.target.value)} placeholder="Enter your transaction reference (optional)" /></div>
      <div className="prediction-field"><label>District *</label><select value={district} onChange={e=>setDistrict(e.target.value)} required><option value="">Select district</option>{DISTRICTS.map(x=><option key={x} value={x}>{x}</option>)}</select></div>
      <div className="prediction-field"><label>Transaction Amount (₹) *</label><input type="number" min="0" max="100000000" step="0.01" value={amount} onChange={e=>setAmount(e.target.value)} required placeholder="Enter amount" /></div>
      <div className="prediction-field"><label>Transaction Hour (0–23) *</label><input type="number" min="0" max="23" step="1" value={hour} onChange={e=>setHour(e.target.value)} required /></div>
      <div className="prediction-field"><label>Device Score (0–100) *</label><input type="number" min="0" max="100" step="0.1" value={deviceScore} onChange={e=>setDeviceScore(e.target.value)} required /></div>
      <div className="prediction-field"><label>Payment Method</label><select value={paymentMethod} onChange={e=>setPaymentMethod(e.target.value)}><option value="">Select payment method</option>{["UPI","Credit Card","Debit Card","Net Banking","Wallet","Other"].map(x=><option key={x}>{x}</option>)}</select></div>
      {error && <div className="investigation-error" role="alert">{error}</div>}{success && <div className="prediction-success">{success}</div>}
      <button type="submit" disabled={loading} className="investigate-btn">{loading ? "Analyzing live transaction…" : "Run Live Fraud Prediction"}</button>
    </form>
    {prediction && <div className={`prediction-result ${fraud ? "prediction-danger" : "prediction-safe"}`}><div className="prediction-result-header"><div><span>MODEL DECISION</span><strong>{prediction.prediction}</strong></div><div className="prediction-confidence"><span>Fraud probability</span><strong>{probability.toFixed(2)}%</strong></div></div><div className="prediction-bar"><div style={{width:`${probability}%`}} /></div><div className="prediction-transaction"><div><span>Prediction ID</span><strong>{prediction.prediction_id}</strong></div><div><span>District</span><strong>{prediction.district}</strong></div><div><span>Review Status</span><strong>{prediction.review_status}</strong></div></div><small>Model prediction only; not a confirmed fraud finding.</small></div>}
  </div>;
}

import { useEffect, useState } from "react";

export default function SOCDashboard() {
  const [data, setData] = useState(null);

  useEffect(() => {
    const ws = new WebSocket("ws://127.0.0.1:8000/ws/soc");

    ws.onmessage = (event) => {
      setData(JSON.parse(event.data));
    };

    return () => ws.close();
  }, []);

  return (
    <div style={{ padding: 20 }}>
      <h2>🧠 SOC CONTROL CENTER</h2>

      {data && (
        <>
          <p>📊 TN Sales: {data.tn_sales}</p>
          <p>🔐 Fraud Cases: {data.fraud_cases}</p>

          <h3>🚨 Alerts</h3>
          <ul>
            {data.alerts.map((a, i) => (
              <li key={i}>{a}</li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
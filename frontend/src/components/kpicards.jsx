import { useEffect, useState } from "react";
import AnimatedNumber from "./AnimatedNumber";
import { getDashboard } from "../services/api";

export default function KPICards() {
    const [data, setData] = useState(null);

    useEffect(() => {
        loadDashboard();
        window.addEventListener("aios:prediction-updated", loadDashboard);

        const interval = setInterval(loadDashboard, 5000);

        return () => {
        window.removeEventListener("aios:prediction-updated", loadDashboard);
        clearInterval(interval);
        };
    }, []);

    const loadDashboard = async () => {
        try {
            const res = await getDashboard();

            // Backend response is:
            // { success: true, data: {...} }
            setData(res.data.data);

        } catch (err) {
            console.error("Dashboard API Error:", err);
        }
    };

    if (!data) {
        return <div>Loading Dashboard...</div>;
    }

    const fraudPercentage =
        data.transactions > 0
            ? (data.frauds / data.transactions) * 100
            : 0;

    return (
        <div className="kpi-grid">

            <div className="kpi-card">
                <h4>Transactions</h4>
                <h2>
                    <AnimatedNumber value={data.transactions} />
                </h2>
            </div>

            <div className="kpi-card">
                <h4>Frauds</h4>
                <h2>
                    <AnimatedNumber value={data.frauds} />
                </h2>
            </div>

            <div className="kpi-card">
                <h4>Risk Score</h4>
                <h2>
                    <AnimatedNumber
                        value={data.risk_score}
                        decimals={2}
                        suffix="%"
                    />
                </h2>
            </div>

            <div className="kpi-card">
                <h4>Revenue Saved</h4>
                <h2>
                    $
                    <AnimatedNumber
                        value={data.revenue_saved / 1000000}
                        decimals={2}
                    />
                    M
                </h2>
            </div>

            <div className="kpi-card">
                <h4>Customers</h4>
                <h2>
                    <AnimatedNumber value={data.active_users} />
                </h2>
            </div>

            <div className="kpi-card">
                <h4>Fraud %</h4>
                <h2>
                    <AnimatedNumber
                        value={fraudPercentage}
                        decimals={2}
                        suffix="%"
                    />
                </h2>
            </div>

        </div>
    );
}

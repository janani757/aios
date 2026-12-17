import React, { useEffect, useState } from "react";

import api from "../services/api";

import Sidebar from "../components/Sidebar";
import Header from "../components/Header";
import KPI from "../components/KPI";
// import SalesChart from "../components/SalesChart";
// import FraudChart from "../components/FraudChart";
import TNMap from "../components/TNMap";
import AIInsights from "../components/AIInsights";
import AlertPanel from "../components/AlertPanel";
import Footer from "../components/Footer";

function Dashboard() {
  const [kpi, setKpi] = useState({
    total_sales: 0,
    total_profit: 0,
    orders: 0,
    customers: 0,
    fraud_cases: 0,
  });

  const [sales, setSales] = useState([]);
  const [fraud, setFraud] = useState([]);
  const [districts, setDistricts] = useState([]);
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);

  const loadDashboard = async () => {
    try {
      const [
        dashboardRes,
        salesRes,
        fraudRes,
        districtRes,
        summaryRes,
      ] = await Promise.all([
        api.get("/dashboard"),
        api.get("/sales-chart"),
        api.get("/fraud-chart"),
        api.get("/district-sales"),
        api.get("/ai-summary"),
      ]);

      setKpi(dashboardRes.data);
      setSales(salesRes.data);
      setFraud(fraudRes.data);
      setDistricts(districtRes.data);
      setSummary(summaryRes.data);
    } catch (error) {
      console.error("Dashboard Error:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();

    const interval = setInterval(loadDashboard, 10000);

    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="loading-screen">
        <h2>Loading Autonomous Enterprise AIOS...</h2>
      </div>
    );
  }

  return (
    <div className="layout">
      <Sidebar />

      <div className="main-content">
        <Header />

        <KPI data={kpi} />

        {/* Charts Disabled Temporarily */}

        <TNMap districts={districts} />

        <AlertPanel fraud={fraud} />

        <AIInsights data={summary} />

        <Footer />
      </div>
    </div>
  );
}

export default Dashboard;
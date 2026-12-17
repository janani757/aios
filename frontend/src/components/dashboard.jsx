import { useEffect, useState } from "react";

import {
    getDashboard,
    getSalesChart,
    getFraudChart,
    getDistrictSales,
    getAISummary,
    getSOC
} from "../services/api";

import socket from "../services/socket";

import Sidebar from "../components/Sidebar";
import Header from "../components/Header";
import Footer from "../components/Footer";

import KPI from "../components/KPI";
import SalesChart from "../components/SalesChart";
import FraudChart from "../components/FraudChart";
import TNMap from "../components/TNMap";
import AIInsights from "../components/AIInsights";
import AlertPanel from "../components/AlertPanel";
import SOCPanel from "../components/SOCPanel";
import Notification from "../components/Notification";
import TypingIndicator from "../components/TypingIndicator";

function Dashboard() {

    const [loading, setLoading] = useState(true);

    const [kpi, setKpi] = useState({});

    const [sales, setSales] = useState([]);

    const [fraud, setFraud] = useState([]);

    const [districts, setDistricts] = useState([]);

    const [summary, setSummary] = useState({});

    const [soc, setSoc] = useState({});

    const [notification, setNotification] = useState("");

    async function loadDashboard() {

        try {

            const [
                dashboard,
                salesData,
                fraudData,
                districtData,
                summaryData,
                socData
            ] = await Promise.all([

                getDashboard(),

                getSalesChart(),

                getFraudChart(),

                getDistrictSales(),

                getAISummary(),

                getSOC()

            ]);

            // Dashboard API:
            // {
            //     success: true,
            //     data: {
            //         transactions: 20000,
            //         frauds: 3568,
            //         risk_score: 17.84,
            //         revenue_saved: 8920000,
            //         active_users: 37
            //     }
            // }

            setKpi(dashboard.data.data);

            setSales(salesData.data);

            setFraud(fraudData.data);

            setDistricts(districtData.data);

            setSummary(summaryData.data);

            setSoc(socData.data);

        } catch (err) {

            console.error("Dashboard loading error:", err);

        } finally {

            setLoading(false);

        }

    }

    useEffect(() => {

        loadDashboard();

    }, []);

    useEffect(() => {

        socket.onopen = () => {

            console.log("Socket Connected");

        };

        socket.onmessage = (event) => {

            try {

                const live = JSON.parse(event.data);

                if (live.kpi) {

                    setKpi(live.kpi);

                }

                if (live.notification) {

                    setNotification(live.notification);

                }

                if (live.soc) {

                    setSoc(live.soc);

                }

            } catch (err) {

                console.error(
                    "Socket message error:",
                    err
                );

            }

        };

        socket.onerror = (err) => {

            console.log(
                "Socket Error:",
                err
            );

        };

        socket.onclose = () => {

            console.log(
                "Socket Closed"
            );

        };

        return () => {

            socket.close();

        };

    }, []);

    if (loading) {

        return (

            <div className="loading-screen">

                <div className="loader"></div>

                <h2>
                    Loading Enterprise Dashboard...
                </h2>

                <p>
                    Please wait while AIOS initializes.
                </p>

            </div>

        );

    }

    return (

        <div className="layout">

            <Sidebar />

            <div className="main">

                <Header />

                <Notification
                    message={notification}
                />

                <KPI
                    data={kpi}
                />

                <div className="chart-grid">

                    <div className="chart-box">

                        <SalesChart
                            data={sales}
                        />

                    </div>

                    <div className="chart-box">

                        <FraudChart
                            data={fraud}
                        />

                    </div>

                </div>

                <div className="map-soc-grid">

                    <div className="map-box">

                        <TNMap
                            districts={districts}
                        />

                    </div>

                    <div className="soc-box">

                        <SOCPanel
                            soc={soc}
                        />

                    </div>

                </div>

                <div className="insight-grid">

                    <div className="typing-box">

                        <TypingIndicator
                            text={summary.summary || ""}
                        />

                    </div>

                    <div className="alert-box">

                        <AlertPanel
                            fraud={fraud}
                        />

                    </div>

                </div>

                <div className="ai-box">

                    <AIInsights
                        data={summary}
                    />

                </div>

                <Footer />

            </div>

        </div>

    );

}

export default Dashboard;
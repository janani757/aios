import { useEffect, useMemo, useState } from "react";

import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    CartesianGrid,
    Legend,
} from "recharts";

import {
    getDistrictAnalytics,
} from "../services/api";


export default function AnalyticsChart() {

    const [
        data,
        setData,
    ] = useState([]);

    const [
        loading,
        setLoading,
    ] = useState(true);

    const [
        error,
        setError,
    ] = useState("");


    useEffect(() => {

        load();
        window.addEventListener("aios:prediction-updated", load);

        const timer =
            setInterval(
                load,
                10000
            );

        return () => {
        window.removeEventListener("aios:prediction-updated", load);
        clearInterval(
                timer
            );
        };

    }, []);


    async function load() {

        try {

            const response =
                await getDistrictAnalytics();


            const payload =
                response?.data?.data ??
                response?.data?.value ??
                response?.data ??
                [];


            let rows = [];


            if (
                Array.isArray(
                    payload
                )
            ) {

                rows =
                    payload;

            } else if (
                Array.isArray(
                    payload?.districts
                )
            ) {

                rows =
                    payload.districts;

            }


            const formatted =
                rows
                    .map(
                        (
                            item
                        ) => ({

                            district:
                                item.District ||
                                item.district ||
                                item.name ||
                                "Unknown",

                            transactions:
                                Number(
                                    item.transactions ||
                                    0
                                ),

                            frauds:
                                Number(
                                    item.frauds ||
                                    0
                                ),

                            risk:
                                Number(
                                    item.risk ||
                                    item.fraud_rate ||
                                    0
                                ),

                        })
                    )
                    .filter(
                        item =>
                            item.district !==
                            "Unknown"
                    );


            setData(
                formatted
            );

            setError("");

        } catch (err) {

            console.error(
                "District analytics error:",
                err
            );

            setData([]);

            setError(
                "Unable to load district analytics."
            );

        } finally {

            setLoading(false);
        }
    }


    const topRiskDistricts =
        useMemo(() => {

            return [
                ...data,
            ]
                .sort(
                    (
                        a,
                        b
                    ) =>
                        b.risk -
                        a.risk
                )
                .slice(
                    0,
                    8
                );

        }, [data]);


    if (loading) {

        return (
            <div className="chart-card">

                <h2>
                    District Fraud Analytics
                </h2>

                <p>
                    Loading district intelligence...
                </p>

            </div>
        );
    }


    if (error) {

        return (
            <div className="chart-card">

                <h2>
                    District Fraud Analytics
                </h2>

                <p>
                    {error}
                </p>

                <button
                    type="button"
                    onClick={load}
                >
                    Retry
                </button>

            </div>
        );
    }


    return (

        <div className="chart-card">

            <div
                style={{
                    display:
                        "flex",
                    justifyContent:
                        "space-between",
                    alignItems:
                        "center",
                    gap:
                        "16px",
                    marginBottom:
                        "18px",
                }}
            >

                <div>

                    <div
                        style={{
                            fontSize:
                                "11px",
                            fontWeight:
                                800,
                            letterSpacing:
                                "0.12em",
                            color:
                                "#64748b",
                            marginBottom:
                                "5px",
                        }}
                    >
                        ENTERPRISE RISK
                    </div>

                    <h2>
                        District Fraud Analytics
                    </h2>

                </div>


                <div
                    style={{
                        padding:
                            "8px 12px",
                        borderRadius:
                            "999px",
                        background:
                            "#eff6ff",
                        color:
                            "#2563eb",
                        fontSize:
                            "12px",
                        fontWeight:
                            700,
                    }}
                >
                    {data.length} districts
                </div>

            </div>


            {/* ==================================================
                TOP RISK QUICK ACCESS
            ================================================== */}

            <div
                style={{
                    display:
                        "grid",
                    gridTemplateColumns:
                        "repeat(auto-fit, minmax(140px, 1fr))",
                    gap:
                        "10px",
                    marginBottom:
                        "22px",
                }}
            >

                {topRiskDistricts.map(
                    (
                        item
                    ) => {

                        const risk =
                            item.risk;

                        const border =
                            risk >= 25
                                ? "#b91c1c"
                                : risk >= 20
                                    ? "#ea580c"
                                    : risk >= 15
                                        ? "#ca8a04"
                                        : "#16a34a";

                        return (

                            <div
                                key={
                                    item.district
                                }
                                style={{
                                    border:
                                        `1px solid ${border}33`,
                                    borderLeft:
                                        `4px solid ${border}`,
                                    borderRadius:
                                        "12px",
                                    padding:
                                        "12px",
                                    background:
                                        "#ffffff",
                                }}
                            >

                                <div
                                    style={{
                                        fontSize:
                                            "12px",
                                        fontWeight:
                                            700,
                                        marginBottom:
                                            "5px",
                                    }}
                                >
                                    {
                                        item.district
                                    }
                                </div>

                                <strong
                                    style={{
                                        color:
                                            border,
                                        fontSize:
                                            "18px",
                                    }}
                                >
                                    {
                                        risk.toFixed(
                                            2
                                        )
                                    }%
                                </strong>

                                <div
                                    style={{
                                        fontSize:
                                            "11px",
                                        color:
                                            "#64748b",
                                        marginTop:
                                            "3px",
                                    }}
                                >
                                    {
                                        item.frauds
                                    } frauds
                                </div>

                            </div>
                        );
                    }
                )}

            </div>


            {/* ==================================================
                CHART
            ================================================== */}

            <div
                style={{
                    width:
                        "100%",
                    height:
                        "500px",
                    overflowX:
                        "auto",
                }}
            >

                <div
                    style={{
                        minWidth:
                            `${Math.max(
                                1100,
                                data.length * 42
                            )}px`,
                        height:
                            "100%",
                    }}
                >

                    <ResponsiveContainer
                        width="100%"
                        height="100%"
                    >

                        <BarChart
                            data={data}
                            margin={{
                                top:
                                    20,
                                right:
                                    25,
                                left:
                                    10,
                                bottom:
                                    95,
                            }}
                            barGap={
                                3
                            }
                        >

                            <CartesianGrid
                                strokeDasharray="3 3"
                                stroke="#e2e8f0"
                            />

                            <XAxis
                                dataKey="district"
                                interval={0}
                                angle={-45}
                                textAnchor="end"
                                height={110}
                                tick={{
                                    fontSize:
                                        10,
                                    fill:
                                        "#64748b",
                                }}
                            />

                            <YAxis
                                tick={{
                                    fontSize:
                                        11,
                                    fill:
                                        "#64748b",
                                }}
                            />

                            <Tooltip
                                contentStyle={{
                                    borderRadius:
                                        "12px",
                                    border:
                                        "1px solid #e2e8f0",
                                    boxShadow:
                                        "0 10px 30px rgba(15,23,42,0.10)",
                                }}
                            />

                            <Legend />

                            <Bar
                                dataKey="transactions"
                                fill="#2563eb"
                                name="Transactions"
                                radius={[
                                    5,
                                    5,
                                    0,
                                    0,
                                ]}
                            />

                            <Bar
                                dataKey="frauds"
                                fill="#ef4444"
                                name="Frauds"
                                radius={[
                                    5,
                                    5,
                                    0,
                                    0,
                                ]}
                            />

                        </BarChart>

                    </ResponsiveContainer>

                </div>

            </div>

        </div>
    );
}

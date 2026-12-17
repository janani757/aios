import {
    ResponsiveContainer,
    BarChart,
    Bar,
    CartesianGrid,
    XAxis,
    YAxis,
    Tooltip
} from "recharts";

import { motion } from "framer-motion";

export default function FraudChart({ data = [] }) {

    return (

        <motion.div
            className="glass-card"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            style={{
                height: 360,
                padding: 20,
                borderRadius: 20,
                background: "rgba(255,255,255,.05)",
                backdropFilter: "blur(18px)",
                border: "1px solid rgba(255,255,255,.08)"
            }}
        >

            <h2
                style={{
                    color: "white",
                    marginBottom: 20
                }}
            >
                District Fraud Analysis
            </h2>

            <ResponsiveContainer
                width="100%"
                height="90%"
            >

                <BarChart
                    data={data}
                >

                    <CartesianGrid
                        strokeDasharray="3 3"
                    />

                    <XAxis
                        dataKey="District"
                    />

                    <YAxis />

                    <Tooltip />

                    <Bar
                        dataKey="frauds"
                        fill="#ef4444"
                        radius={[8,8,0,0]}
                    />

                </BarChart>

            </ResponsiveContainer>

        </motion.div>

    );

}
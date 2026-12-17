import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    CartesianGrid
} from "recharts";

export default function SalesChart({ data = [] }) {

    return (

        <div
            style={{
                width: "100%",
                height: 320
            }}
        >

            <ResponsiveContainer>

                <BarChart data={data}>

                    <CartesianGrid
                        strokeDasharray="3 3"
                    />

                    <XAxis
                        dataKey="PaymentMethod"
                    />

                    <YAxis />

                    <Tooltip
                        formatter={(value) =>
                            value.toLocaleString()
                        }
                    />

                    <Bar
                        dataKey="total_amount"
                        fill="#3b82f6"
                        radius={[8,8,0,0]}
                    />

                </BarChart>

            </ResponsiveContainer>

        </div>

    );

}
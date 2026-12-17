import React from "react";
import AnimatedNumber from "./AnimatedNumber";

function KPI({ data = {} }) {

    const cards = [
        {
            title: "Transactions",
            value: data.transactions || 0,
            color: "#2563eb",
        },
        {
            title: "Frauds",
            value: data.frauds || 0,
            color: "#dc2626",
        },
        {
            title: "Risk Score",
            value: data.risk_score || 0,
            color: "#ea580c",
            suffix: "%",
        },
        {
            title: "Revenue Saved",
            value: data.revenue_saved || 0,
            color: "#16a34a",
            prefix: "$",
        },
        {
            title: "Customers",
            value: data.active_users || 0,
            color: "#7c3aed",
        },
    ];

    return (
        <div className="kpi-grid">

            {cards.map((card, index) => (

                <div
                    key={index}
                    className="kpi-card"
                    style={{
                        borderTop: `5px solid ${card.color}`,
                    }}
                >

                    <h4>
                        {card.title}
                    </h4>

                    <h2
                        style={{
                            color: card.color,
                        }}
                    >

                        {card.prefix || ""}

                        <AnimatedNumber
                            value={card.value}
                        />

                        {card.suffix || ""}

                    </h2>

                </div>

            ))}

        </div>
    );
}

export default KPI;
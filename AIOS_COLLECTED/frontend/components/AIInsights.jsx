import React from "react";

function AIInsights({ data = {} }) {

    return (

        <div className="ai-card">

            <h2>AI Business Insights</h2>

            <div className="ai-item">

                <strong>Sales Trend</strong>

                <p>

                    {data.sales_trend || "No sales insight available."}

                </p>

            </div>

            <div className="ai-item">

                <strong>Best District</strong>

                <p>

                    {data.best_district || "No district identified."}

                </p>

            </div>

            <div className="ai-item">

                <strong>Fraud Analysis</strong>

                <p>

                    {data.fraud_analysis || "Fraud analysis unavailable."}

                </p>

            </div>

            <div className="ai-item">

                <strong>Recommendation</strong>

                <p>

                    {data.recommendation || "No recommendation generated."}

                </p>

            </div>

        </div>

    );

}

export default AIInsights;
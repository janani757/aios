import React from "react";

function SOCPanel({ soc = {} }) {

    return (

        <div className="ai-card">

            <h2>Security Operations Center</h2>

            <div className="ai-item">

                <strong>Threat Level</strong>

                <p>{soc.threat_level || "Low"}</p>

            </div>

            <div className="ai-item">

                <strong>Today's Attacks</strong>

                <p>{soc.attacks || 0}</p>

            </div>

            <div className="ai-item">

                <strong>Blocked Threats</strong>

                <p>{soc.blocked || 0}</p>

            </div>

            <div className="ai-item">

                <strong>Risk Score</strong>

                <p>{soc.risk_score || "5%"}</p>

            </div>

        </div>

    );

}

export default SOCPanel;
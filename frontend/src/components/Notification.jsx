import React from "react";

function Notification({ message = "" }) {

    if (!message) {

        return null;

    }

    return (

        <div
            className="alert-item"
            style={{
                background: "#fef3c7",
                color: "#92400e",
                padding: "12px 18px",
                borderRadius: "10px",
                marginBottom: "20px",
                fontWeight: "600"
            }}
        >

            🔔 {message}

        </div>

    );

}

export default Notification;
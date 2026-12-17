import React from "react";

function AlertPanel({ fraud }) {

    return (

        <div className="alert-card">

            <h2>Live Alerts</h2>

            {

                fraud.map((item,index)=>(

                    <div
                        key={index}
                        className="alert-item"
                    >

                        {item.name} : {item.value}

                    </div>

                ))

            }

        </div>

    );

}

export default AlertPanel;
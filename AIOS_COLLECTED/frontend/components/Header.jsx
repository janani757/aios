import React from "react";
import Clock from "./Clock";

function Header() {
  const today = new Date().toLocaleDateString("en-IN", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <div className="header">

      <div>
        <h1>Autonomous Enterprise AIOS</h1>
        <p>{today}</p>
      </div>

      <Clock />

    </div>
  );
}

export default Header;
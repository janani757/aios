import { useEffect, useState } from "react";

const AnimatedNumber = ({
  value,
  duration = 1000,
  decimals = 0,
  prefix = "",
  suffix = "",
}) => {

  const [displayValue, setDisplayValue] = useState(0);

  useEffect(() => {

    let start = 0;

    const end = Number(value) || 0;

    const increment = end / (duration / 16);

    const timer = setInterval(() => {

      start += increment;

      if (start >= end) {

        setDisplayValue(end);

        clearInterval(timer);

      } else {

        setDisplayValue(start);

      }

    }, 16);

    return () => clearInterval(timer);

  }, [value, duration]);

  return (
    <>
      {prefix}
      {displayValue.toFixed(decimals)}
      {suffix}
    </>
  );

};

export default AnimatedNumber;
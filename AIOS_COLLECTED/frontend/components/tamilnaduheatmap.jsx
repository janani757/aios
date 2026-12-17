export default function TamilNaduHeatmap({ districts }) {

  if (!districts || districts.length === 0) {
    return <p>No district data available</p>;
  }

  const maxSales = Math.max(
    ...districts.map((d) => d.sales)
  );

  return (
    <div
      style={{
        marginTop: "20px",
        border: "1px solid #ccc",
        padding: "15px",
        borderRadius: "10px"
      }}
    >
      <h2>🗺 Tamil Nadu Sales Heatmap</h2>

      {districts.map((d, index) => {

        const intensity =
          Math.round((d.sales / maxSales) * 100);

        return (
          <div
            key={index}
            style={{
              marginBottom: "10px"
            }}
          >
            <strong>{d.district}</strong>

            <div
              style={{
                background: "#eee",
                height: "25px",
                borderRadius: "5px",
                overflow: "hidden"
              }}
            >
              <div
                style={{
                  width: `${intensity}%`,
                  height: "100%",
                  background:
                    intensity > 80
                      ? "#16a34a"
                      : intensity > 50
                      ? "#eab308"
                      : "#ef4444"
                }}
              />
            </div>

            ₹{d.sales.toLocaleString()}
          </div>
        );
      })}
    </div>
  );
}
import {
  ComposableMap,
  Geographies,
  Geography
} from "react-simple-maps";

export default function TamilNaduGeoMap() {

  return (
    <div className="card">
      <h3>🗺 Tamil Nadu District Map</h3>

      <ComposableMap>
        <Geographies geography="/tamilnadu.geojson">
          {({ geographies }) =>
            geographies.map((geo) => (
              <Geography
                key={geo.rsmKey}
                geography={geo}
              />
            ))
          }
        </Geographies>
      </ComposableMap>
    </div>
  );
}
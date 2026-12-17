import {
    MapContainer,
    GeoJSON,
    TileLayer
} from "react-leaflet";

import { useEffect, useState } from "react";

import "leaflet/dist/leaflet.css";

import tamilnaduUrl from "../maps/tamilnadu.geojson";

export default function TNMap({ districts = [] }) {

    const [tamilnadu, setTamilnadu] = useState(null);

    // Load GeoJSON file and convert it into an object
    useEffect(() => {
        fetch(tamilnaduUrl)
            .then((response) => {
                if (!response.ok) {
                    throw new Error(
                        `Failed to load GeoJSON: ${response.status}`
                    );
                }

                return response.json();
            })
            .then((data) => {
                console.log("GEOJSON LOADED:", data);
                console.log("GEOJSON TYPE:", data?.type);
                console.log(
                    "GEOJSON FEATURES:",
                    data?.features?.length
                );

                setTamilnadu(data);
            })
            .catch((error) => {
                console.error(
                    "GEOJSON LOAD ERROR:",
                    error
                );
            });
    }, []);

    // Find risk information for a district
    function getRisk(name) {
        return districts.find(
            (d) =>
                d?.district?.toLowerCase() ===
                name?.toLowerCase()
        );
    }

    // Style each district
    function style(feature) {

        const district = getRisk(
            feature?.properties?.DISTRICT
        );

        return {
            weight: 1,
            color: "#ffffff",
            fillOpacity: 0.8,
            fillColor: district
                ? district.color
                : "#94a3b8"
        };
    }

    // District popup
    function onEachFeature(feature, layer) {

        const district = getRisk(
            feature?.properties?.DISTRICT
        );

        if (!district) {
            return;
        }

        layer.bindPopup(`
            <div>
                <strong>${district.district}</strong>
                <br />
                Risk : ${district.risk}%
                <br />
                Transactions : ${district.transactions}
                <br />
                Frauds : ${district.frauds}
            </div>
        `);
    }

    return (
        <MapContainer
            center={[11.1271, 78.6569]}
            zoom={7}
            style={{
                height: "650px",
                width: "100%",
                borderRadius: "20px"
            }}
        >

            <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {tamilnadu && (
                <GeoJSON
                    data={tamilnadu}
                    style={style}
                    onEachFeature={onEachFeature}
                />
            )}

        </MapContainer>
    );
}
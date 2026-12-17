import React, {
    useEffect,
    useMemo,
    useState,
} from "react";

import {
    MapContainer,
    TileLayer,
    GeoJSON,
    useMap,
} from "react-leaflet";

import L from "leaflet";
import "leaflet/dist/leaflet.css";

import { getPredictionReportingOverlay } from "../services/api";


/* ============================================================
   HELPERS
============================================================ */

function normalize(value) {
    return String(value || "")
        .toLowerCase()
        .replace(/district/g, "")
        .replace(/[^a-z0-9]/g, "");
}


function getDistrictName(properties = {}) {
    return (
        properties.District ||
        properties.district ||
        properties.DISTRICT ||
        properties.NAME_2 ||
        properties.name_2 ||
        properties.NAME ||
        properties.name ||
        properties.dtname ||
        ""
    );
}


function getRisk(value) {
    const risk = Number(value || 0);

    if (risk >= 20) return "CRITICAL";
    if (risk >= 15) return "HIGH";
    if (risk >= 8) return "MEDIUM";

    return "LOW";
}


function getRiskColor(level) {
    if (level === "CRITICAL") return "#dc2626";
    if (level === "HIGH") return "#ea580c";
    if (level === "MEDIUM") return "#ca8a04";

    return "#16a34a";
}


function getRiskFill(level) {
    if (level === "CRITICAL") return "#fee2e2";
    if (level === "HIGH") return "#ffedd5";
    if (level === "MEDIUM") return "#fef9c3";

    return "#dcfce7";
}


/* ============================================================
   MAP FIT
============================================================ */

function MapFit({ geoJson }) {
    const map = useMap();

    useEffect(() => {
        if (!geoJson) return;

        try {
            const layer = L.geoJSON(geoJson);
            const bounds = layer.getBounds();

            if (bounds.isValid()) {
                map.fitBounds(bounds, {
                    padding: [20, 20],
                });
            }
        } catch (error) {
            console.error("Map fit error:", error);
        }
    }, [geoJson, map]);

    return null;
}


/* ============================================================
   DISTRICT CENTERS
============================================================ */

const DISTRICT_CENTERS = {
    ariyalur: [11.1401, 79.0786],
    chengalpattu: [12.6819, 79.9888],
    chennai: [13.0827, 80.2707],
    coimbatore: [11.0168, 76.9558],
    cuddalore: [11.7480, 79.7714],
    dharmapuri: [12.1211, 78.1582],
    dindigul: [10.3624, 77.9695],
    erode: [11.3410, 77.7172],
    kallakurichi: [11.7404, 78.9597],
    kanchipuram: [12.8342, 79.7036],
    kanniyakumari: [8.0883, 77.5385],
    karur: [10.9601, 78.0766],
    krishnagiri: [12.5186, 78.2137],
    madurai: [9.9252, 78.1198],
    mayiladuthurai: [11.1035, 79.6550],
    nagapattinam: [10.7672, 79.8449],
    namakkal: [11.2189, 78.1674],
    nilgiris: [11.4064, 76.6932],
    perambalur: [11.2320, 78.8800],
    pudukkottai: [10.3797, 78.8208],
    ramanathapuram: [9.3716, 78.8308],
    ranipet: [12.9249, 79.3333],
    salem: [11.6643, 78.1460],
    sivaganga: [9.8433, 78.4809],
    tenkasi: [8.9594, 77.3152],
    thanjavur: [10.7870, 79.1378],
    theni: [10.0104, 77.4768],
    thiruvarur: [10.7728, 79.6368],
    thoothukudi: [8.7642, 78.1348],
    tiruchirappalli: [10.7905, 78.7047],
    tirunelveli: [8.7139, 77.7567],
    tiruppur: [11.1085, 77.3411],
    tiruvallur: [13.1439, 79.9078],
    tiruvannamalai: [12.2253, 79.0747],
    vellore: [12.9165, 79.1325],
    villupuram: [11.9401, 79.4861],
    virudhunagar: [9.5680, 77.9624],
};


/* ============================================================
   FLY TO DISTRICT
============================================================ */

function FlyToDistrict({ district }) {
    const map = useMap();

    useEffect(() => {
        if (!district) return;

        const center =
            DISTRICT_CENTERS[normalize(district)];

        if (!center) return;

        map.flyTo(center, 9, {
            duration: 0.8,
        });
    }, [district, map]);

    return null;
}


/* ============================================================
   MAIN COMPONENT
============================================================ */

export default function AIMap() {

    const [districtData, setDistrictData] =
        useState([]);

    const [selectedDistrict, setSelectedDistrict] =
        useState("");

    const [search, setSearch] =
        useState("");

    const [geoJson, setGeoJson] =
        useState(null);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState("");


    /* ========================================================
       LOAD DATA
    ======================================================== */

    async function loadMap() {

        setLoading(true);
        setError("");

        try {

            /* -----------------------------------------------
               LOAD EXISTING GEOJSON
            ------------------------------------------------ */

            const geoResponse =
                await fetch(
                    "/maps/tamilnadu.geojson"
                );

            if (!geoResponse.ok) {
                throw new Error(
                    `GeoJSON loading failed: ${geoResponse.status}`
                );
            }

            const geoData =
                await geoResponse.json();


            /* -----------------------------------------------
               VALIDATE GEOJSON
            ------------------------------------------------ */

            if (
                !geoData ||
                typeof geoData !== "object" ||
                typeof geoData.type !== "string"
            ) {
                throw new Error(
                    "Invalid Tamil Nadu GeoJSON object."
                );
            }

            if (
                geoData.type ===
                    "FeatureCollection" &&
                !Array.isArray(
                    geoData.features
                )
            ) {
                throw new Error(
                    "GeoJSON FeatureCollection has no features."
                );
            }

            setGeoJson(geoData);


            /* -----------------------------------------------
               LOAD AIOS DISTRICT DATA
            ------------------------------------------------ */

            const mapResponse = await getPredictionReportingOverlay();
            const payload = mapResponse?.data?.data ?? mapResponse?.data ?? {};
            const rows = Array.isArray(payload?.district_activity)
                ? payload.district_activity.map(item => ({
                    ...item,
                    District: item.district,
                    transactions: item.total_predictions,
                    frauds: item.predicted_fraud,
                    safe: item.safe_predictions,
                    avg_amount: item.avg_amount
                }))
                : [];
            setDistrictData(rows);

        } catch (err) {

            console.error(
                "AI map loading error:",
                err
            );

            setGeoJson(null);
            setDistrictData([]);

            if (
                err?.response?.status === 401
            ) {

                setError(
                    "AIOS authentication expired. Please login again."
                );

            } else {

                setError(
                    err?.response?.data?.error ||
                    err?.message ||
                    "Unable to load AI map data."
                );
            }

        } finally {

            setLoading(false);
        }
    }


    useEffect(() => {
        loadMap();
        window.addEventListener("aios:prediction-updated", loadMap);
    
        return () => {
        window.removeEventListener("aios:prediction-updated", loadMap);
        };
}, []);


    /* ========================================================
       DISTRICT LOOKUP
    ======================================================== */

    const districtMap = useMemo(() => {

        const result = new Map();

        districtData.forEach((item) => {

            const name =
                item.District ||
                item.district ||
                item.name ||
                "";

            const normalizedName = normalize(name);

            if (
                !normalizedName ||
                ["unknown", "notavailable", "na", "none", "null", "unassigned"].includes(normalizedName)
            ) return;

            result.set(
                normalize(name),
                item
            );
        });

        return result;

    }, [districtData]);


    /* ========================================================
       SEARCH RESULTS
    ======================================================== */

    const filteredDistricts = useMemo(() => {

        const query =
            normalize(search);

        if (!query) {
            return [];
        }

        return districtData
            .filter((item) => {

                const name =
                    item.District ||
                    item.district ||
                    item.name ||
                    "";

                return normalize(name)
                    .includes(query);
            })
            .slice(0, 8);

    }, [
        districtData,
        search,
    ]);


    const selected =
        districtMap.get(
            normalize(selectedDistrict)
        );


    /* ========================================================
       SELECTION
    ======================================================== */

    function selectDistrict(name) {
        setSelectedDistrict(name);
        setSearch(name);
    }


    function clearSelection() {
        setSelectedDistrict("");
        setSearch("");
    }


    /* ========================================================
       GEOJSON STYLE
    ======================================================== */

    function styleFeature(feature) {

        const name =
            getDistrictName(
                feature?.properties
            );

        const row =
            districtMap.get(
                normalize(name)
            );

        const risk = Number(row?.risk ?? row?.fraud_rate ?? 0);
        const hasRisk = Boolean(row && (row.risk != null || row.fraud_rate != null));
        const level = hasRisk ? getRisk(risk) : "NO_DATA";

        const active =
            normalize(name) ===
            normalize(selectedDistrict);

        return {
            color: hasRisk ? getRiskColor(level) : "#64748b",
            fillColor: hasRisk ? getRiskFill(level) : "#cbd5e1",

            weight:
                active ? 4 : 1.5,

            fillOpacity:
                active ? 0.95 : 0.72,
        };
    }


    /* ========================================================
       GEOJSON EVENTS
    ======================================================== */

    function onEachFeature(
        feature,
        layer
    ) {

        const name =
            getDistrictName(
                feature?.properties
            );

        const row =
            districtMap.get(
                normalize(name)
            );

        const risk = Number(row?.risk ?? row?.fraud_rate ?? 0);
        const hasRisk = Boolean(row && (row.risk != null || row.fraud_rate != null));
        const level = hasRisk ? getRisk(risk) : (row ? "RISK NOT AVAILABLE" : "NO LIVE DATA");

        layer.bindTooltip(
            row ? `
            <strong>${name}</strong><br/>
            Predicted FRAUD: ${row?.frauds ?? 0}<br/>
            SAFE: ${row?.safe ?? 0}<br/>
            Predictions: ${row?.transactions ?? 0}<br/>
            Average model risk: ${hasRisk ? `${risk.toFixed(2)}%` : "—"}<br/>
            Level: ${level}
            ` : `<strong>${name}</strong><br/>No live prediction data`,
            {
                sticky: true,
            }
        );

        layer.on({

            click: () => {
                selectDistrict(name);
            },

            mouseover: (event) => {

                event.target.setStyle({
                    weight: 3,
                    fillOpacity: 0.95,
                });

                event.target.bringToFront();
            },

            mouseout: (event) => {

                event.target.setStyle(
                    styleFeature(feature)
                );
            },
        });
    }


    /* ========================================================
       RENDER
    ======================================================== */

    return (
        <div className="aios-map-card">

            <div className="aios-map-header">

                <div>

                    <div className="aios-section-tag">
                        GEO AI INTELLIGENCE
                    </div>

                    <h2>
                        AI Fraud Intelligence Map
                    </h2>

                    <p>
                        Search or click a Tamil Nadu
                        district to inspect fraud risk.
                    </p>
                    <p className="aios-map-data-note" role="note">
                        District-level data only. Origin/destination route tracking is unavailable because the source dataset has no source-city or destination-city fields.
                    </p>

                </div>

                <div className="aios-live-badge">
                    â— LIVE AI
                </div>

            </div>


            {/* SEARCH */}

            <div className="aios-map-search">

                <span>ðŸ”Ž</span>

                <input
                    value={search}
                    onChange={(event) =>
                        setSearch(
                            event.target.value
                        )
                    }
                    placeholder="Search district..."
                />

                {search && (
                    <button
                        type="button"
                        onClick={
                            clearSelection
                        }
                    >
                        Ã—
                    </button>
                )}

            </div>


            {/* QUICK DISTRICTS */}

            {!loading &&
                !error &&
                districtData.length > 0 && (

                    <div className="aios-district-quick">

                        {districtData
                            .slice(0, 12)
                            .map((item) => {

                                const name =
                                    item.District ||
                                    item.district ||
                                    item.name ||
                                    "";

                                const risk =
                                    Number(
                                        item.risk ??
                                        item.fraud_rate ??
                                        0
                                    );

                                const level =
                                    getRisk(risk);

                                const active =
                                    normalize(
                                        selectedDistrict
                                    ) ===
                                    normalize(name);

                                return (
                                    <button
                                        key={name}
                                        type="button"
                                        className={
                                            active
                                                ? "active"
                                                : ""
                                        }
                                        onClick={() =>
                                            selectDistrict(
                                                name
                                            )
                                        }
                                        style={{
                                            borderLeft:
                                                `4px solid ${getRiskColor(level)}`,
                                        }}
                                    >

                                        <span>
                                            {name}
                                        </span>

                                        <strong
                                            style={{
                                                color:
                                                    getRiskColor(
                                                        level
                                                    ),
                                            }}
                                        >
                                            {
                                                risk.toFixed(
                                                    2
                                                )
                                            }%
                                        </strong>

                                    </button>
                                );
                            })}

                    </div>
                )}


            {/* SEARCH RESULTS */}

            {filteredDistricts.length > 0 && (

                <div className="aios-map-results">

                    {filteredDistricts.map(
                        (item) => {

                            const name =
                                item.District ||
                                item.district ||
                                item.name ||
                                "";

                            const risk =
                                Number(
                                    item.risk ??
                                    item.fraud_rate ??
                                    0
                                );

                            return (
                                <button
                                    key={name}
                                    type="button"
                                    onClick={() =>
                                        selectDistrict(
                                            name
                                        )
                                    }
                                >

                                    <span>
                                        {name}
                                    </span>

                                    <strong>
                                        {
                                            risk.toFixed(
                                                2
                                            )
                                        }%
                                    </strong>

                                </button>
                            );
                        }
                    )}

                </div>
            )}


            {/* LOADING */}

            {loading && (

                <div className="aios-map-loading">
                    Loading AI district intelligence...
                </div>
            )}


            {/* ERROR */}

            {error && !loading && (

                <div className="aios-map-error">

                    <strong>
                        AI Map unavailable
                    </strong>

                    <span>
                        {error}
                    </span>

                    <button
                        type="button"
                        onClick={loadMap}
                    >
                        Retry
                    </button>

                </div>
            )}


            {/* MAP */}

            {!loading &&
                !error &&
                geoJson && (

                    <div className="aios-map-layout">

                        <div className="aios-map-canvas">

                            <MapContainer
                                center={[
                                    10.8505,
                                    78.7047,
                                ]}
                                zoom={7}
                                scrollWheelZoom={true}
                                style={{
                                    width: "100%",
                                    height: "570px",
                                }}
                            >

                                <TileLayer
                                    attribution="&copy; OpenStreetMap contributors"
                                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                />

                                <MapFit
                                    geoJson={geoJson}
                                />

                                <FlyToDistrict
                                    district={
                                        selectedDistrict
                                    }
                                />

                                <GeoJSON
                                    key={
                                        selectedDistrict ||
                                        "all-districts"
                                    }
                                    data={geoJson}
                                    style={
                                        styleFeature
                                    }
                                    onEachFeature={
                                        onEachFeature
                                    }
                                />

                            </MapContainer>


                            <div className="aios-map-floating">

                                <strong>
                                    Tamil Nadu Risk Network
                                </strong>

                                <span>
                                    Protected AI fraud intelligence
                                </span>

                            </div>

                        </div>


                        {/* ANALYSIS PANEL */}

                        <div className="aios-map-analysis">

                            {!selected && (

                                <>

                                    <div className="aios-ai-icon">
                                        AI
                                    </div>

                                    <div className="aios-section-tag">
                                        AI DISTRICT ANALYSIS
                                    </div>

                                    <h3>
                                        Select a district
                                    </h3>

                                    <p>
                                        Search above or click
                                        directly on the map.
                                    </p>

                                    <div className="aios-map-stats">

                                        <div>

                                            <strong>
                                                {
                                                    districtData.length
                                                }
                                            </strong>

                                            <span>
                                                Districts
                                            </span>

                                        </div>

                                        <div>

                                            <strong>
                                                LIVE
                                            </strong>

                                            <span>
                                                Intelligence
                                            </span>

                                        </div>

                                    </div>

                                </>
                            )}


                            {selected && (

                                <>

                                    <div className="aios-section-tag">
                                        SELECTED DISTRICT
                                    </div>


                                    <div className="aios-map-selected-title">

                                        <h3>
                                            {
                                                selected.District ||
                                                selected.district ||
                                                selected.name
                                            }
                                        </h3>

                                        <span
                                            className={
                                                `aios-risk-${getRisk(
                                                    selected.risk ??
                                                    selected.fraud_rate
                                                ).toLowerCase()}`
                                            }
                                        >
                                            {
                                                getRisk(
                                                    selected.risk ??
                                                    selected.fraud_rate
                                                )
                                            }
                                        </span>

                                    </div>


                                    <div className="aios-map-score">

                                        <span>
                                            FRAUD RISK
                                        </span>

                                        <strong
                                            style={{
                                                color:
                                                    getRiskColor(
                                                        getRisk(
                                                            selected.risk ??
                                                            selected.fraud_rate
                                                        )
                                                    ),
                                            }}
                                        >
                                            {
                                                Number(
                                                    selected.risk ??
                                                    selected.fraud_rate ??
                                                    0
                                                ).toFixed(
                                                    2
                                                )
                                            }%
                                        </strong>

                                    </div>


                                    <div className="aios-map-metrics">

                                        <div>

                                            <span>
                                                Fraud Cases
                                            </span>

                                            <strong>
                                                {
                                                    selected.frauds ??
                                                    0
                                                }
                                            </strong>

                                        </div>


                                        <div>

                                            <span>
                                                Transactions
                                            </span>

                                            <strong>
                                                {
                                                    selected.transactions ??
                                                    0
                                                }
                                            </strong>

                                        </div>


                                        <div>

                                            <span>
                                                Avg Amount
                                            </span>

                                            <strong>
                                                â‚¹
                                                {Number(
                                                    selected.avg_amount ??
                                                    0
                                                ).toLocaleString(
                                                    "en-IN",
                                                    {
                                                        maximumFractionDigits: 0,
                                                    }
                                                )}
                                            </strong>

                                        </div>

                                    </div>


                                    <div className="aios-map-recommendation">

                                        <span>
                                            AIOS RECOMMENDATION
                                        </span>

                                        <strong>
                                            {
                                                Number(
                                                    selected.risk ??
                                                    selected.fraud_rate ??
                                                    0
                                                ) >= 20
                                                    ? "Escalate and increase verification."
                                                    : Number(
                                                        selected.risk ??
                                                        selected.fraud_rate ??
                                                        0
                                                    ) >= 15
                                                        ? "Increase monitoring and investigate anomalies."
                                                        : "Continue standard monitoring."
                                            }
                                        </strong>

                                    </div>


                                    <button
                                        type="button"
                                        className="aios-map-reset"
                                        onClick={
                                            clearSelection
                                        }
                                    >
                                        â† Map overview
                                    </button>

                                </>
                            )}

                        </div>

                    </div>
                )}

        </div>
    );
}

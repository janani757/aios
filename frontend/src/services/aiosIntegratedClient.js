import axios from "axios";

const BASE_URL =
  process.env.REACT_APP_API_URL || "http://127.0.0.1:5000";

const client = axios.create({
  baseURL: BASE_URL,
  timeout: 20000,
  headers: { "Content-Type": "application/json" }
});

// Reuse an existing login token when available.
client.interceptors.request.use((config) => {
  const possibleKeys = [
    "token",
    "access_token",
    "accessToken",
    "jwt",
    "authToken"
  ];

  for (const key of possibleKeys) {
    const value = localStorage.getItem(key);
    if (value) {
      config.headers.Authorization =
        value.startsWith("Bearer ") ? value : `Bearer ${value}`;
      break;
    }
  }

  return config;
});

const get = (path) => client.get(path);

export const integratedAIOS = {
  summary: () => get("/integrated/summary"),
  districts: () => get("/integrated/districts"),
  customers: () => get("/integrated/customers"),
  alerts: () => get("/integrated/alerts"),
  history: () => get("/integrated/history"),
  notifications: () => get("/integrated/notifications"),
  incidents: () => get("/integrated/incidents")
};

export default integratedAIOS;


import axios from "axios";

const API = axios.create({
  baseURL: process.env.REACT_APP_API_URL || "http://127.0.0.1:5000",
  headers: { "Content-Type": "application/json" },
  timeout: 30000,
});

API.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("aios_token");
  const csrf = sessionStorage.getItem("aios_csrf");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  if (csrf && ["post", "put", "patch", "delete"].includes((config.method || "").toLowerCase())) {
    config.headers["X-CSRF-Token"] = csrf;
  }
  return config;
});

API.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401 && !String(error?.config?.url || "").includes("/api/auth/login")) {
      sessionStorage.removeItem("aios_token");
      sessionStorage.removeItem("aios_csrf");
      sessionStorage.removeItem("aios_user");
      window.dispatchEvent(new Event("aios-auth-expired"));
    }
    return Promise.reject(error);
  }
);

export const register = (payload) => API.post("/api/auth/register", payload);
export const login = (payload) => API.post("/api/auth/login", payload);
export const getMe = () => API.get("/api/auth/me");
export const logout = () => API.post("/api/auth/logout");

export const getDashboard = () => API.get("/api/dashboard");
export const getFraud = () => API.get("/api/fraud");
export const getFraudStats = () => API.get("/api/fraud/stats");
export const getTopDistricts = () => API.get("/api/fraud/top");
export const getRecentAlerts = () => API.get("/api/fraud/recent");
export const getMap = () => API.get("/api/map");
export const getSecureMap = () => API.get("/api/map/secure");
export const getDistrictAnalytics = () => API.get("/api/analytics/district");
export const getPaymentAnalytics = () => API.get("/api/analytics/payment");
export const getHourlyAnalytics = () => API.get("/api/analytics/hourly");
export const getSalesChart = () => API.get("/api/sales-chart");
export const getFraudChart = () => API.get("/api/fraud-chart");
export const getDistrictSales = () => API.get("/api/district-sales");
export const getAISummary = () => API.get("/api/ai-summary");
export const getRealtime = () => API.get("/api/realtime");
export const getRealtimeTransactions = () => API.get("/api/realtime/transactions");
export const getAIOSRealtime = () => API.get("/api/realtime/aios");
export const getNotifications = () => API.get("/api/notifications");
export const getSOC = () => API.get("/api/soc");
export const sendMessage = (message) => API.post("/api/chat", { message });
export const runAIOS = (request) => API.post("/api/aios/task", { request });
export const predictFraud = (payload) => API.post("/api/predict", payload);
export const getCurrentRisk = () => API.get("/api/risk/current");
export const getFraudIntelligence = () => API.get("/api/fraud-intelligence");
export const getFraudAnomalies = () => API.get("/api/fraud-intelligence/anomalies");
export const getFraudTrend = () => API.get("/api/fraud-intelligence/trend");
export const getCustomerRisk = () => API.get("/api/customer-risk");
export const getCustomerRiskSummary = () => API.get("/api/customer-risk/summary");
export const getTopCustomerRisks = () => API.get("/api/customer-risk/top");
export const getBusinessImpact = () => API.get("/api/business-impact");
export const getExecutiveIntelligence = () => API.get("/api/executive-intelligence");
export const getGovernanceAudit = () => API.get("/api/governance/audit");
export const getGovernanceSummary = () => API.get("/api/governance/summary");
export const getGovernanceApprovals = () => API.get("/api/governance/approvals");
export const approveGovernanceAction = (id, payload = {}) => API.post(`/api/governance/approvals/${id}/approve`, payload);
export const rejectGovernanceAction = (id, payload = {}) => API.post(`/api/governance/approvals/${id}/reject`, payload);
export const getIncidents = () => API.get("/api/incidents");
export const getIncident = (id) => API.get(`/api/incidents/${id}`);
export const investigateIncident = (id, payload = {}) => API.post(`/api/incidents/${id}/investigate`, payload);
export const analyzeIncidentFinance = (id, payload = {}) => API.post(`/api/incidents/${id}/finance`, payload);
export const checkIncidentOperations = (id, payload = {}) => API.post(`/api/incidents/${id}/operations`, payload);
export const mitigateIncident = (id, payload = {}) => API.post(`/api/incidents/${id}/mitigate`, payload);
export const verifyIncident = (id, payload = {}) => API.post(`/api/incidents/${id}/verify`, payload);
export const executeAutonomousAction = (action, payload = {}, requestId = `UI-${Date.now()}`) => API.post("/api/actions/execute", { action, payload, request_id: requestId });
export const getActionHistory = () => API.get("/api/actions/history");
export const getActionState = (id) => API.get(`/api/actions/${id}`);
export const flagTransaction = (transactionId, riskScore, reason = "AIOS risk detection") => executeAutonomousAction("flag_transaction", { transaction_id: transactionId, risk_score: riskScore, reason });
export const markTransactionForReview = (transactionId, reason = "AIOS review") => executeAutonomousAction("mark_transaction_review", { transaction_id: transactionId, reason });
export const notifySecurity = (payload = {}) => executeAutonomousAction("notify_security", payload);
export const createSecurityCase = (payload = {}) => executeAutonomousAction("create_security_case", payload);

export default API;

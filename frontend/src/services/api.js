import axios from "axios";

const BASE_URL = (
    process.env.REACT_APP_API_URL ||
    "https://aios-1-vnb7.onrender.com"
).replace(/\/+$/, "");

const API = axios.create({
    baseURL: BASE_URL,
    timeout: 60000,
    headers: {
        "Content-Type": "application/json",
        Accept: "application/json"
    }
});

export default API;
export { API };

/* AUTH */

const TOKEN_KEY = "access_token";
const CSRF_KEY = "csrf_token";

export const getStoredToken = () => localStorage.getItem(TOKEN_KEY);
export const getStoredCSRF = () => localStorage.getItem(CSRF_KEY);

export const setAuthTokens = (token, csrf) => {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    if (csrf) localStorage.setItem(CSRF_KEY, csrf);
};

export const clearAuthTokens = () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(CSRF_KEY);
};

API.interceptors.request.use(config => {
    const token = getStoredToken();
    const csrf = getStoredCSRF();

    config.headers = config.headers || {};

    if (token) config.headers.Authorization = `Bearer ${token}`;

    if (
        csrf &&
        ["post", "put", "patch", "delete"].includes(
            (config.method || "get").toLowerCase()
        )
    ) {
        config.headers["X-CSRF-Token"] = csrf;
    }

    return config;
});

API.interceptors.response.use(
    response => {
        const token = response.data?.access_token || response.data?.token;
        const csrf = response.data?.csrf_token;
        if (token || csrf) setAuthTokens(token, csrf);
        return response;
    },
    error => {
        if (error.response?.status === 401) clearAuthTokens();
        return Promise.reject(error);
    }
);

/* AUTH ENDPOINTS */

export const login = payload => API.post("/api/auth/login", payload);
export const register = payload => API.post("/api/auth/register", payload);
export const logout = () => API.post("/api/auth/logout").finally(clearAuthTokens);
export const getCurrentUser = () => API.get("/api/auth/me");
export const getProfile = () => API.get("/api/auth/profile");

/* DASHBOARD */

export const getDashboard = () => API.get("/api/dashboard");
export const getDashboardStats = () => API.get("/api/fraud/stats");
export const getFraud = () => API.get("/api/fraud");
export const getFraudData = () => API.get("/api/fraud");
export const getFraudStats = () => API.get("/api/fraud/stats");
export const getTopDistricts = () => API.get("/api/fraud/top");
export const getRecentAlerts = () => API.get("/api/fraud/recent");
export const getFraudChart = () => API.get("/api/fraud-chart");
export const getAISummary = () => API.get("/api/ai-summary");

/* MAP */

export const getMap = () => API.get("/api/map");
export const getMapData = () => API.get("/api/map");
export const getHeatMap = () => API.get("/api/map/heatmap");
export const getSecureMapData = () => API.get("/api/map/secure");

export const getMapAccessStatus = () => API.get("/api/map-access/status");
export const loginMapAccess = password =>
    API.post("/api/map-access/login", { password });
export const logoutMapAccess = () => API.post("/api/map-access/logout");

/* DATASET ANALYTICS */

export const getAnalytics = () => API.get("/api/analytics");
export const getDistrictAnalytics = () => API.get("/api/analytics/district");
export const getPaymentAnalytics = () => API.get("/api/analytics/payment");
export const getHourlyAnalytics = () => API.get("/api/analytics/hourly");

/* TRANSACTIONS */

export const getTransactions = (params = {}) =>
    API.get("/api/transactions", { params });

export const searchTransactions = (params = {}) =>
    API.get("/api/transactions", { params });

export const getRealtimeTransactions = () =>
    API.get("/api/realtime/transactions");

export const getTransaction = async transactionId => {
    const response = await getRealtimeTransactions();
    const payload = response.data?.data ?? response.data ?? [];

    const rows = Array.isArray(payload)
        ? payload
        : payload.transactions || payload.results || [];

    const wanted = String(transactionId);

    const found = rows.find(item =>
        String(
            item.TransactionID ??
            item.transaction_id ??
            item.transactionId ??
            item.id
        ) === wanted
    );

    if (!found) {
        const error = new Error(`Transaction #${wanted} not found.`);
        error.response = {
            data: { success: false, error: error.message }
        };
        throw error;
    }

    return {
        data: {
            success: true,
            data: found
        }
    };
};

export const investigateTransaction = transactionId =>
    getTransaction(transactionId);

/* PREDICTION ENGINE - LIVE RECORDS */

export const predictFraud = payload => {
    if (!payload?.district?.trim()) {
        return Promise.reject(new Error("District is required."));
    }

    return API.post("/api/predict", {
        ...payload,
        district: payload.district.trim()
    });
};

export const getPredictionHistory = (params = {}) =>
    API.get("/api/predictions", { params });

export const getPredictionDistrictAnalytics = () =>
    API.get("/api/predictions/analytics/district");

export const getPredictionAnalytics = () =>
    API.get("/api/predictions/analytics/summary");

export const getPredictionAnalyticsSummary = () =>
    getPredictionAnalytics();

export const getPredictionDistrictOverview = () =>
    API.get("/api/predictions/districts/overview");

export const getPredictionDistrictAlerts = () =>
    API.get("/api/predictions/districts/alerts");

export const reviewPrediction = (predictionId, payload = {}) =>
    API.post(
        `/api/predictions/${encodeURIComponent(predictionId)}/review`,
        payload
    );

export const getPredictionWorkflowHistory = predictionId =>
    API.get(
        `/api/predictions/${encodeURIComponent(predictionId)}/workflow-history`
    );

/* PREDICTION REPORTING */
export const getPredictionReportingOverlay = () =>
    API.get("/api/prediction-reporting/overlay");

/* REALTIME */

export const getRealtime = () => API.get("/api/realtime");
export const getAIOSRealtime = () => API.get("/api/realtime/aios");
export const getRealtimeStatus = () =>
    API.get("/api/realtime/prediction-status");

export const getRealtimePredictionStatus = () =>
    getRealtimeStatus();

/* GOVERNANCE */

export const getGovernanceSummary = () => API.get("/api/governance/summary");
export const getGovernanceAudit = (params = {}) =>
    API.get("/api/governance/audit", { params });
export const getGovernanceApprovals = () =>
    API.get("/api/governance/approvals");
export const getGovernanceActionHistory = () =>
    API.get("/api/actions/history");
export const getActionHistory = () =>
    API.get("/api/actions/history");

export const approveGovernanceAction = (approvalId, payload = {}) =>
    API.post(
        `/api/governance/approvals/${encodeURIComponent(approvalId)}/approve`,
        payload
    );

export const rejectGovernanceAction = (approvalId, payload = {}) =>
    API.post(
        `/api/governance/approvals/${encodeURIComponent(approvalId)}/reject`,
        payload
    );

/* INCIDENTS */

export const getIncidents = (params = {}) =>
    API.get("/api/incidents", { params });
export const getIncident = incidentId =>
    API.get(`/api/incidents/${encodeURIComponent(incidentId)}`);
export const createIncident = payload => API.post("/api/incidents", payload);
export const updateIncident = (incidentId, payload = {}) =>
    API.patch(`/api/incidents/${encodeURIComponent(incidentId)}`, payload);
export const investigateIncident = (incidentId, payload = {}) =>
    API.post(
        `/api/incidents/${encodeURIComponent(incidentId)}/investigate`,
        payload
    );
export const investigateIncidentAction = (incidentId, payload = {}) =>
    investigateIncident(incidentId, payload);
export const analyzeIncidentFinance = (incidentId, payload = {}) =>
    API.post(
        `/api/incidents/${encodeURIComponent(incidentId)}/financial-analysis`,
        payload
    );
export const getSecurityCases = () => API.get("/api/security/cases");

/* CUSTOMER RISK */

export const getCustomerRiskSummary = () =>
    API.get("/api/customer-risk/summary");
export const getTopCustomerRisks = (params = {}) =>
    API.get("/api/customer-risk/top", { params });
export const getCustomerRiskProfiles = () =>
    API.get("/api/customer-risk/prediction-profiles");

export const getPredictionCustomerProfiles = () =>
    getCustomerRiskProfiles();

/* AIOS */

export const runAIOS = request =>
    API.post("/api/aios/task", { request });
export const askCopilot = message =>
    API.post("/api/chat", { message });
export const sendMessage = message =>
    API.post("/api/chat", { message });
export const getPredictionInsights = payload =>
    API.post("/api/chat/prediction-insights", payload);
export const getChatHistory = () => API.get("/api/chat/history");

/* NOTIFICATIONS */

export const getNotifications = () => API.get("/api/notifications");
export const markNotificationRead = id =>
    API.patch(`/api/notifications/${encodeURIComponent(id)}/read`);
export const markAllNotificationsRead = () =>
    API.patch("/api/notifications/read-all");

/* ANOMALY / BUSINESS IMPACT */

export const getAnomalies = (params = {}) =>
    API.get("/api/anomalies", { params });
export const getAnomalySummary = () => API.get("/api/anomalies/summary");
export const getBusinessImpact = () => API.get("/api/business-impact");

/* AUTONOMOUS ACTIONS */

export const executeAutonomousAction = (action, payload = {}) =>
    API.post("/api/actions/execute", { action, ...payload });

export const flagTransaction = (
    transactionId,
    riskScore,
    reason = "AIOS risk detection"
) =>
    executeAutonomousAction("flag_transaction", {
        transaction_id: transactionId,
        risk_score: riskScore,
        reason
    });

export const markTransactionForReview = (transactionId, reason = "AIOS review") =>
    executeAutonomousAction("review_transaction", {
        transaction_id: transactionId,
        reason
    });

export const getAutonomousActions = () => API.get("/api/actions");

/* EXPORTS */

export const exportTransactions = params =>
    API.get("/api/transactions/export", {
        params,
        responseType: "blob"
    });

export const exportPredictionHistory = params =>
    API.get("/api/predictions/export", {
        params,
        responseType: "blob"
    });

/* HEALTH */

export const getHealth = () => API.get("/api/health");
export const getSystemHealth = () => API.get("/api/health");
export const getSystemInfo = () => API.get("/api/system/info");

// ============================================================
// BACKWARD-COMPATIBILITY EXPORTS FOR EXISTING AIOS COMPONENTS
// ============================================================

// Authentication aliases
export const loginUser = (...args) => login(...args);
export const registerUser = (...args) => register(...args);
export const logoutUser = (...args) => logout(...args);

// Fraud intelligence
export const getFraudAnomalies = () =>
    API.get("/api/fraud-intelligence/anomalies");

export const getFraudIntelligence = () =>
    API.get("/api/fraud-intelligence");

// Current risk
export const getCurrentRisk = () =>
    API.get("/api/risk/current");

// Executive intelligence
export const getExecutiveIntelligence = () =>
    API.get("/api/executive-intelligence");

// Autonomous action state
export const getActionState = (actionId) =>
    API.get(`/api/actions/state`);

// Incident operations
export const checkIncidentOperations = (incidentId, payload = {}) =>
    API.post(`/api/incidents/${incidentId}/operations`, payload);

export const mitigateIncident = (incidentId, payload = {}) =>
    API.post(`/api/incidents/${incidentId}/mitigate`, payload);

export const verifyIncident = (incidentId, payload = {}) =>
    API.post(`/api/incidents/${incidentId}/verify`, payload);


// ===== AIOS INTEGRATED PREDICTION APIs =====
// Uses the existing authenticated API axios instance.

export const getIntegratedSummary = () =>
  API.get("/integrated/summary");

export const getIntegratedDistricts = () =>
  API.get("/integrated/districts");

export const getIntegratedCustomers = () =>
  API.get("/integrated/customers");

export const getIntegratedAlerts = () =>
  API.get("/integrated/alerts");

export const getIntegratedHistory = () =>
  API.get("/integrated/history");

export const getIntegratedNotifications = () =>
  API.get("/integrated/notifications");

export const getIntegratedIncidents = () =>
  API.get("/integrated/incidents");

// ==========================================






/* Unified historical dataset + live model prediction records */
export const getUnifiedPredictionRecords = (page = 1, limit = 100) =>
    API.get("/api/prediction-reporting/records", { params: { page, limit } });

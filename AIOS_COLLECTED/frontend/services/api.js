import axios from "axios";


/* ============================================================
   AXIOS INSTANCE
============================================================ */

const API = axios.create({

    baseURL:
        process.env.REACT_APP_API_URL ||
        "http://127.0.0.1:5000",

    headers: {
        "Content-Type":
            "application/json",
    },

    timeout: 30000,

    withCredentials: true,
});


/* ============================================================
   AUTH TOKEN HELPERS
============================================================ */

const TOKEN_KEY =
    "aios_access_token";

const CSRF_KEY =
    "aios_csrf_token";


export const getStoredToken = () =>
    localStorage.getItem(
        TOKEN_KEY
    );


export const getStoredCSRF = () =>
    localStorage.getItem(
        CSRF_KEY
    );


export const setAuthTokens = (
    token,
    csrf
) => {

    if (token) {
        localStorage.setItem(
            TOKEN_KEY,
            token
        );
    }

    if (csrf) {
        localStorage.setItem(
            CSRF_KEY,
            csrf
        );
    }
};


export const clearAuthTokens = () => {

    localStorage.removeItem(
        TOKEN_KEY
    );

    localStorage.removeItem(
        CSRF_KEY
    );
};


/* ============================================================
   REQUEST INTERCEPTOR
============================================================ */

API.interceptors.request.use(

    (config) => {

        const token =
            getStoredToken();

        const csrf =
            getStoredCSRF();


        if (token) {

            config.headers =
                config.headers || {};

            config.headers.Authorization =
                `Bearer ${token}`;
        }


        if (
            csrf &&
            config.method &&
            ![
                "get",
                "head",
                "options",
            ].includes(
                config.method.toLowerCase()
            )
        ) {

            config.headers =
                config.headers || {};

            config.headers[
                "X-CSRF-Token"
            ] = csrf;
        }


        return config;
    },

    (error) =>
        Promise.reject(
            error
        )
);


/* ============================================================
   RESPONSE INTERCEPTOR
============================================================ */

API.interceptors.response.use(

    (response) =>
        response,

    (error) => {

        if (
            error?.response?.status === 401
        ) {

            const code =
                error?.response?.data?.code;

            if (
                code === "AUTH_REQUIRED" ||
                code === "INVALID_TOKEN" ||
                code === "USER_NOT_FOUND" ||
                code === "ACCOUNT_DISABLED"
            ) {

                clearAuthTokens();

                /*
                 * Do not forcibly redirect here.
                 * App.js/Auth screen can decide what
                 * to render.
                 */
            }
        }

        return Promise.reject(
            error
        );
    }
);


/* ============================================================
   AUTHENTICATION
============================================================ */

export const registerUser = async (
    name,
    email,
    password
) => {

    const response =
        await API.post(
            "/api/auth/register",
            {
                name,
                email,
                password,
            }
        );


    if (
        response?.data?.token
    ) {

        setAuthTokens(
            response.data.token,
            response.data.csrf
        );
    }


    return response;
};


export const loginUser = async (
    email,
    password
) => {

    const response =
        await API.post(
            "/api/auth/login",
            {
                email,
                password,
            }
        );


    if (
        response?.data?.token
    ) {

        setAuthTokens(
            response.data.token,
            response.data.csrf
        );
    }


    return response;
};


export const logoutUser = async () => {

    try {

        const response =
            await API.post(
                "/api/auth/logout"
            );

        return response;

    } finally {

        clearAuthTokens();
    }
};


export const getCurrentUser = () =>
    API.get(
        "/api/auth/me"
    );


/* ============================================================
   SYSTEM
============================================================ */

export const getSystemInfo = () =>
    API.get(
        "/api/system/info"
    );


export const getSystemRoutes = () =>
    API.get(
        "/api/system/routes"
    );


export const getHealth = () =>
    API.get(
        "/health"
    );


/* ============================================================
   DASHBOARD
============================================================ */

export const getDashboard = () =>
    API.get(
        "/api/dashboard"
    );


/* ============================================================
   FRAUD
============================================================ */

export const getFraud = () =>
    API.get(
        "/api/fraud"
    );


export const getFraudStats = () =>
    API.get(
        "/api/fraud/stats"
    );


export const getTopDistricts = () =>
    API.get(
        "/api/fraud/top"
    );


export const getRecentAlerts = () =>
    API.get(
        "/api/fraud/recent"
    );


/* ============================================================
   MAP
============================================================ */

export const getMap = () =>
    API.get(
        "/api/map"
    );


export const getMapData = () =>
    API.get(
        "/api/map"
    );


export const getHeatMap = () =>
    API.get(
        "/api/map/heatmap"
    );


export const getSecureMapData = () =>
    API.get(
        "/api/map/secure"
    );


/* ============================================================
   MAP ACCESS
============================================================ */

export const getMapAccessStatus =
    () =>
        API.get(
            "/api/map-access/status"
        );


export const loginMapAccess =
    (password) =>
        API.post(
            "/api/map-access/login",
            {
                password,
            }
        );


export const logoutMapAccess =
    () =>
        API.post(
            "/api/map-access/logout"
        );


/* ============================================================
   ANALYTICS
============================================================ */

export const getAnalytics = () =>
    API.get(
        "/api/analytics"
    );


export const getDistrictAnalytics =
    () =>
        API.get(
            "/api/analytics/district"
        );


export const getDistrictAnalyticsLegacy =
    () =>
        API.get(
            "/api/analytics/districts"
        );


export const getPaymentAnalytics =
    () =>
        API.get(
            "/api/analytics/payment"
        );


export const getHourlyAnalytics =
    () =>
        API.get(
            "/api/analytics/hourly"
        );


export const getSalesChart = () =>
    API.get(
        "/api/sales-chart"
    );


export const getFraudChart = () =>
    API.get(
        "/api/fraud-chart"
    );


export const getDistrictSales =
    () =>
        API.get(
            "/api/district-sales"
        );


export const getAISummary = () =>
    API.get(
        "/api/ai-summary"
    );


/* ============================================================
   REALTIME
============================================================ */

export const getRealtime = () =>
    API.get(
        "/api/realtime"
    );


export const getRealtimeTransactions =
    () =>
        API.get(
            "/api/realtime/transactions"
        );


export const getAIOSRealtime =
    () =>
        API.get(
            "/api/realtime/aios"
        );


/* ============================================================
   NOTIFICATIONS
============================================================ */

export const getNotifications =
    () =>
        API.get(
            "/api/notifications"
        );


/* ============================================================
   AI CHAT / COPILOT
============================================================ */

export const sendMessage =
    (message) =>
        API.post(
            "/api/chat",
            {
                message,
            }
        );


/* ============================================================
   AIOS AUTONOMOUS TASK
============================================================ */

export const runAIOS =
    (request) =>
        API.post(
            "/api/aios/task",
            {
                request,
            }
        );


/* ============================================================
   FRAUD INTELLIGENCE
============================================================ */

export const getFraudIntelligence =
    () =>
        API.get(
            "/api/fraud-intelligence"
        );


export const getFraudTrend =
    () =>
        API.get(
            "/api/fraud-intelligence/trend"
        );


export const getFraudAnomalies =
    () =>
        API.get(
            "/api/fraud-intelligence/anomalies"
        );


/* ============================================================
   CURRENT RISK
============================================================ */

export const getCurrentRisk =
    () =>
        API.get(
            "/api/risk/current"
        );


/* ============================================================
   TRANSACTION
============================================================ */

/*
 * IMPORTANT:
 *
 * Transaction Investigation must NOT use
 * /api/realtime/transactions.
 *
 * That endpoint is for realtime/latest transaction data.
 *
 * The investigation feature needs the complete
 * fraud dataset through:
 *
 * /api/fraud/transaction/<transactionId>
 */

export const getTransaction = async (
    transactionId
) => {

    const wantedId =
        Number(
            String(transactionId)
                .replace(
                    "#",
                    ""
                )
                .trim()
        );


    if (
        !Number.isInteger(
            wantedId
        )
    ) {

        const error =
            new Error(
                "Invalid transaction ID."
            );

        error.response = {
            data: {
                success: false,
                error:
                    error.message,
                code:
                    "INVALID_TRANSACTION_ID",
            },
        };

        throw error;
    }


    return API.get(
        `/api/fraud/transaction/${wantedId}`
    );
};


/* ============================================================
   TRANSACTION INVESTIGATION
============================================================ */

export const investigateTransaction =
    (transactionId) =>
        getTransaction(
            transactionId
        );


/* ============================================================
   FRAUD PREDICTION
============================================================ */

export const predictFraud =
    (payload) =>
        API.post(
            "/api/predict",
            payload
        );


/* ============================================================
   CUSTOMER RISK
============================================================ */

export const getCustomerRisk =
    () =>
        API.get(
            "/api/customer-risk"
        );


export const getCustomerRiskSummary =
    () =>
        API.get(
            "/api/customer-risk/summary"
        );


export const getTopCustomerRisks =
    () =>
        API.get(
            "/api/customer-risk/top"
        );


/* ============================================================
   BUSINESS IMPACT
============================================================ */

export const getBusinessImpact =
    () =>
        API.get(
            "/api/business-impact"
        );


export const getExecutiveIntelligence =
    () =>
        API.get(
            "/api/executive-intelligence"
        );


/* ============================================================
   GOVERNANCE
============================================================ */

export const getGovernanceAudit =
    () =>
        API.get(
            "/api/governance/audit"
        );


export const getGovernanceSummary =
    () =>
        API.get(
            "/api/governance/summary"
        );


export const getGovernanceApprovals =
    () =>
        API.get(
            "/api/governance/approvals"
        );


export const approveGovernanceAction =
    (
        approvalId,
        payload = {}
    ) =>
        API.post(
            `/api/governance/approvals/${approvalId}/approve`,
            payload
        );


export const rejectGovernanceAction =
    (
        approvalId,
        payload = {}
    ) =>
        API.post(
            `/api/governance/approvals/${approvalId}/reject`,
            payload
        );


/* ============================================================
   INCIDENTS
============================================================ */

export const getIncidents =
    () =>
        API.get(
            "/api/incidents"
        );


export const getIncident =
    (incidentId) =>
        API.get(
            `/api/incidents/${incidentId}`
        );


export const investigateIncident =
    (
        incidentId,
        payload = {}
    ) =>
        API.post(
            `/api/incidents/${incidentId}/investigate`,
            payload
        );


export const investigateIncidentAction =
    (
        incidentId,
        payload = {}
    ) =>
        investigateIncident(
            incidentId,
            payload
        );


export const analyzeIncidentFinance =
    (
        incidentId,
        payload = {}
    ) =>
        API.post(
            `/api/incidents/${incidentId}/finance`,
            payload
        );


export const checkIncidentOperations =
    (
        incidentId,
        payload = {}
    ) =>
        API.post(
            `/api/incidents/${incidentId}/operations`,
            payload
        );


export const mitigateIncident =
    (
        incidentId,
        payload = {}
    ) =>
        API.post(
            `/api/incidents/${incidentId}/mitigate`,
            payload
        );


export const verifyIncident =
    (
        incidentId,
        payload = {}
    ) =>
        API.post(
            `/api/incidents/${incidentId}/verify`,
            payload
        );


export const verifyIncidentAction =
    (
        incidentId,
        payload = {}
    ) =>
        verifyIncident(
            incidentId,
            payload
        );


/* ============================================================
   AUTONOMOUS ACTION ENGINE
============================================================ */

export const executeAutonomousAction =
    (
        action,
        payload = {},
        requestId
    ) =>
        API.post(
            "/api/actions/execute",
            {
                action,
                payload,
                request_id:
                    requestId ||
                    `UI-${Date.now()}`,
            }
        );


export const getActionHistory =
    () =>
        API.get(
            "/api/actions/history"
        );


export const getActionState =
    (actionId) =>
        API.get(
            `/api/actions/${actionId}`
        );


/* ============================================================
   FRAUD ACTIONS
============================================================ */

export const flagTransaction =
    (
        transactionId,
        riskScore,
        reason = "AIOS risk detection"
    ) =>
        executeAutonomousAction(
            "flag_transaction",
            {
                transaction_id:
                    transactionId,

                risk_score:
                    riskScore,

                reason,
            }
        );


export const markTransactionForReview =
    (
        transactionId,
        reason = "AIOS review"
    ) =>
        executeAutonomousAction(
            "mark_transaction_review",
            {
                transaction_id:
                    transactionId,

                reason,
            }
        );


export const notifySecurity =
    (
        payload = {}
    ) =>
        executeAutonomousAction(
            "notify_security",
            payload
        );


export const createSecurityCase =
    (
        payload = {}
    ) =>
        executeAutonomousAction(
            "create_security_case",
            payload
        );


export const createSecurityCaseAction =
    (
        payload = {}
    ) =>
        createSecurityCase(
            payload
        );


/* ============================================================
   DEFAULT EXPORT
============================================================ */

export default API;
/* AIOS PREDICTION WORKSPACE */
export const getPredictionHistory = () =>
    API.get("/api/predictions");

export const getTransactions = (params = {}) =>
    API.get("/api/transactions", { params });

export const getPredictionDistrictAnalytics = () =>
    API.get("/api/predictions/analytics/district");

export const reviewPrediction = (id, status) =>
    API.post(`/api/predictions/${id}/review`, { status });

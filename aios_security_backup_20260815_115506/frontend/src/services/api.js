import axios from "axios";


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
   DASHBOARD
============================================================ */

export const getDashboard = () =>
    API.get("/api/dashboard");


/* ============================================================
   FRAUD
============================================================ */

export const getFraud = () =>
    API.get("/api/fraud");

export const getFraudStats = () =>
    API.get("/api/fraud/stats");

export const getTopDistricts = () =>
    API.get("/api/fraud/top");

export const getRecentAlerts = () =>
    API.get("/api/fraud/recent");


/* ============================================================
   MAP
============================================================ */

export const getMap = () =>
    API.get("/api/map");

export const getHeatMap = () =>
    API.get("/api/map/heatmap");

export const getMapData = () =>
    API.get("/api/map");


/* ============================================================
   MAP ACCESS
============================================================ */

export const getMapAccessStatus = () =>
    API.get(
        "/api/map-access/status"
    );

export const loginMapAccess = (
    password
) =>
    API.post(
        "/api/map-access/login",
        { password }
    );

export const logoutMapAccess = () =>
    API.post(
        "/api/map-access/logout",
        {}
    );


/* ============================================================
   ANALYTICS
============================================================ */

export const getAnalytics = () =>
    API.get("/api/analytics");

export const getDistrictAnalytics = () =>
    API.get("/api/analytics/district");

export const getDistrictAnalyticsLegacy = () =>
    API.get("/api/analytics/districts");

export const getPaymentAnalytics = () =>
    API.get("/api/analytics/payment");

export const getHourlyAnalytics = () =>
    API.get("/api/analytics/hourly");

export const getSalesChart = () =>
    API.get("/api/sales-chart");

export const getFraudChart = () =>
    API.get("/api/fraud-chart");

export const getDistrictSales = () =>
    API.get("/api/district-sales");

export const getAISummary = () =>
    API.get("/api/ai-summary");


/* ============================================================
   REALTIME
============================================================ */

export const getRealtime = () =>
    API.get("/api/realtime");

export const getRealtimeTransactions = () =>
    API.get("/api/realtime/transactions");

export const getAIOSRealtime = () =>
    API.get("/api/realtime/aios");


/* ============================================================
   TRANSACTION
============================================================ */

/*
 * Your backend currently exposes:
 *
 * /api/realtime/transactions
 *
 * rather than a guaranteed:
 *
 * /api/transactions/<id>
 *
 * So getTransaction() searches the existing transaction
 * endpoint instead of inventing a new backend route.
 */

export const getTransaction = async (
    transactionId
) => {

    const response =
        await API.get(
            "/api/realtime/transactions"
        );


    const payload =
        response?.data?.data ??
        response?.data ??
        [];


    let rows = [];


    if (
        Array.isArray(payload)
    ) {

        rows = payload;

    } else if (
        Array.isArray(payload.transactions)
    ) {

        rows =
            payload.transactions;

    } else if (
        Array.isArray(payload.results)
    ) {

        rows =
            payload.results;
    }


    const wantedId =
        Number(
            transactionId
        );


    const found =
        rows.find(
            (item) => {

                const id =
                    Number(
                        item?.TransactionID ??
                        item?.transaction_id ??
                        item?.transactionId ??
                        item?.id
                    );

                return id === wantedId;
            }
        );


    if (!found) {

        const error =
            new Error(
                `Transaction #${transactionId} not found in the realtime transaction response.`
            );

        error.response = {
            data: {
                success: false,
                error:
                    error.message,
            },
        };

        throw error;
    }


    return {
        ...response,

        data: {
            success: true,
            data: found,
        },
    };
};


/* ============================================================
   FRAUD INTELLIGENCE
============================================================ */

export const getFraudIntelligence = () =>
    API.get(
        "/api/fraud-intelligence"
    );

export const getFraudTrend = () =>
    API.get(
        "/api/fraud-intelligence/trend"
    );

export const getFraudAnomalies = () =>
    API.get(
        "/api/fraud-intelligence/anomalies"
    );


/* ============================================================
   CURRENT RISK
============================================================ */

export const getCurrentRisk = () =>
    API.get(
        "/api/risk/current"
    );


/* ============================================================
   AI CHAT
============================================================ */

export const sendMessage = (
    message
) =>
    API.post(
        "/api/chat",
        {
            message,
        }
    );


/* ============================================================
   AIOS TASK
============================================================ */

export const runAIOS = (
    request
) =>
    API.post(
        "/api/aios/task",
        {
            request,
        }
    );


/* ============================================================
   FRAUD PREDICTION
============================================================ */

export const predictFraud = (
    transaction
) =>
    API.post(
        "/api/predict",
        transaction
    );


/* ============================================================
   CUSTOMER RISK
============================================================ */

export const getCustomerRisk = () =>
    API.get(
        "/api/customer-risk"
    );

export const getCustomerRiskSummary = () =>
    API.get(
        "/api/customer-risk/summary"
    );

export const getTopCustomerRisks = () =>
    API.get(
        "/api/customer-risk/top"
    );


/* ============================================================
   BUSINESS IMPACT
============================================================ */

export const getBusinessImpact = () =>
    API.get(
        "/api/business-impact"
    );

export const getExecutiveIntelligence = () =>
    API.get(
        "/api/executive-intelligence"
    );


/* ============================================================
   GOVERNANCE
============================================================ */

export const getGovernanceAudit = () =>
    API.get(
        "/api/governance/audit"
    );

export const getGovernanceSummary = () =>
    API.get(
        "/api/governance/summary"
    );

export const getGovernanceApprovals = () =>
    API.get(
        "/api/governance/approvals"
    );

export const approveGovernanceAction = (
    approvalId,
    payload = {}
) =>
    API.post(
        `/api/governance/approvals/${approvalId}/approve`,
        payload
    );

export const rejectGovernanceAction = (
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

export const getIncidents = () =>
    API.get(
        "/api/incidents"
    );

export const getIncident = (
    incidentId
) =>
    API.get(
        `/api/incidents/${incidentId}`
    );

export const investigateIncident = (
    incidentId,
    payload = {}
) =>
    API.post(
        `/api/incidents/${incidentId}/investigate`,
        payload
    );

export const analyzeIncidentFinance = (
    incidentId,
    payload = {}
) =>
    API.post(
        `/api/incidents/${incidentId}/finance`,
        payload
    );

export const checkIncidentOperations = (
    incidentId,
    payload = {}
) =>
    API.post(
        `/api/incidents/${incidentId}/operations`,
        payload
    );

export const mitigateIncident = (
    incidentId,
    payload = {}
) =>
    API.post(
        `/api/incidents/${incidentId}/mitigate`,
        payload
    );

export const verifyIncident = (
    incidentId,
    payload = {}
) =>
    API.post(
        `/api/incidents/${incidentId}/verify`,
        payload
    );


/* ============================================================
   AUTONOMOUS ACTIONS
============================================================ */

export const executeAutonomousAction = (
    action,
    payload = {},
    requestId = `UI-${Date.now()}`
) =>
    API.post(
        "/api/actions/execute",
        {
            action,
            payload,
            request_id: requestId,
        }
    );

export const getActionHistory = () =>
    API.get(
        "/api/actions/history"
    );

export const getActionState = (
    actionId
) =>
    API.get(
        `/api/actions/${actionId}`
    );


/* ============================================================
   FRAUD ACTIONS
============================================================ */

export const flagTransaction = (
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

export const markTransactionForReview = (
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

export const notifySecurity = (
    payload = {}
) =>
    executeAutonomousAction(
        "notify_security",
        payload
    );

export const createSecurityCase = (
    payload = {}
) =>
    executeAutonomousAction(
        "create_security_case",
        payload
    );

export const createSecurityCaseAction = (
    payload = {}
) =>
    createSecurityCase(
        payload
    );


/* ============================================================
   INCIDENT COMPATIBILITY
============================================================ */

export const investigateIncidentAction = (
    incidentId,
    payload = {}
) =>
    investigateIncident(
        incidentId,
        payload
    );

export const verifyIncidentAction = (
    incidentId,
    payload = {}
) =>
    verifyIncident(
        incidentId,
        payload
    );


/* ============================================================
   DEFAULT
============================================================ */

export default API;
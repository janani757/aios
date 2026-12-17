import { useCallback, useEffect, useState, useCallback as useIntegratedCallback, useEffect as useIntegratedEffect, useState as useIntegratedState } from "react";

import {
    getPredictionHistory,
    getPredictionAnalyticsSummary,
    getPredictionDistrictOverview,
    getPredictionDistrictAlerts,
    getPredictionDistrictAnalytics,
    getRealtimePredictionStatus,
    getPredictionCustomerProfiles,
    getPredictionWorkflowHistory,
    getCustomerRiskSummary,
    getTopCustomerRisks,
    getGovernanceSummary,
    getGovernanceAudit,
    getGovernanceApprovals,
    getActionHistory,
    getIncidents,
    getIntegratedSummary,
    getIntegratedDistricts,
    getIntegratedCustomers,
    getIntegratedAlerts,
    getIntegratedHistory,
    getIntegratedNotifications,
    getIntegratedIncidents
} from "./api";

const initialData = {
    predictions: [],
    analyticsSummary: null,
    districtOverview: [],
    districtAlerts: [],
    districtAnalytics: [],
    realtimePrediction: null,
    customerSummary: null,
    customerProfiles: [],
    governanceSummary: null,
    governanceAudit: [],
    governanceApprovals: [],
    governanceActions: [],
    incidents: [],
};

function unwrap(response) {
    return response?.data?.data ?? response?.data ?? null;
}

function arrayFrom(value, keys = []) {
    if (Array.isArray(value)) return value;

    for (const key of keys) {
        if (Array.isArray(value?.[key])) return value[key];
    }

    if (Array.isArray(value?.data)) return value.data;
    if (Array.isArray(value?.results)) return value.results;
    if (Array.isArray(value?.items)) return value.items;

    return [];
}

export default function usePredictionIntegration() {
    const [data, setData] = useState(initialData);
    const [loading, setLoading] = useState(true);
    const [errors, setErrors] = useState({});

    const refresh = useCallback(async () => {
        const requests = {
            predictions: getPredictionHistory,
            analyticsSummary: getPredictionAnalyticsSummary,
            districtOverview: getPredictionDistrictOverview,
            districtAlerts: getPredictionDistrictAlerts,
            districtAnalytics: getPredictionDistrictAnalytics,
            realtimePrediction: getRealtimePredictionStatus,
            customerSummary: getCustomerRiskSummary,
            customerProfiles: getPredictionCustomerProfiles,
            customerTopRisks: getTopCustomerRisks,
            governanceSummary: getGovernanceSummary,
            governanceAudit: getGovernanceAudit,
            governanceApprovals: getGovernanceApprovals,
            governanceActions: getActionHistory,
            incidents: getIncidents,
        };

        const names = Object.keys(requests);
        const results = await Promise.allSettled(
            names.map((name) => requests[name]())
        );

        const values = {};
        const failed = {};

        results.forEach((result, index) => {
            const key = names[index];

            if (result.status === "fulfilled") {
                values[key] = unwrap(result.value);
            } else {
                failed[key] =
                    result.reason?.response?.data?.error ||
                    result.reason?.message ||
                    "Request failed";
            }
        });

        setData((previous) => ({
            ...previous,

            predictions:
                values.predictions !== undefined
                    ? arrayFrom(values.predictions, ["predictions"])
                    : previous.predictions,

            analyticsSummary:
                values.analyticsSummary ?? previous.analyticsSummary,

            districtOverview:
                values.districtOverview !== undefined
                    ? arrayFrom(values.districtOverview, ["districts"])
                    : previous.districtOverview,

            districtAlerts:
                values.districtAlerts !== undefined
                    ? arrayFrom(values.districtAlerts, ["alerts"])
                    : previous.districtAlerts,

            districtAnalytics:
                values.districtAnalytics !== undefined
                    ? arrayFrom(values.districtAnalytics, ["districts"])
                    : previous.districtAnalytics,

            realtimePrediction:
                values.realtimePrediction ?? previous.realtimePrediction,

            customerSummary:
                values.customerSummary ?? previous.customerSummary,

            customerProfiles:
                values.customerProfiles !== undefined
                    ? arrayFrom(values.customerProfiles, ["profiles"])
                    : previous.customerProfiles,

            governanceSummary:
                values.governanceSummary ?? previous.governanceSummary,

            governanceAudit:
                values.governanceAudit !== undefined
                    ? arrayFrom(values.governanceAudit, ["audit", "events"])
                    : previous.governanceAudit,

            governanceApprovals:
                values.governanceApprovals !== undefined
                    ? arrayFrom(values.governanceApprovals, ["approvals"])
                    : previous.governanceApprovals,

            governanceActions:
                values.governanceActions !== undefined
                    ? arrayFrom(values.governanceActions, ["actions", "events"])
                    : previous.governanceActions,

            incidents:
                values.incidents !== undefined
                    ? arrayFrom(values.incidents, ["incidents"])
                    : previous.incidents,
        }));

        setErrors(failed);
        setLoading(false);
    }, []);

    const loadPredictionWorkflow = useCallback(
        async (predictionId) => {
            if (!predictionId) {
                throw new Error("Prediction ID is required.");
            }

            const response =
                await getPredictionWorkflowHistory(predictionId);

            return unwrap(response);
        },
        []
    );

    useEffect(() => {
        refresh();

        const timer = setInterval(refresh, 10000);

        return () => clearInterval(timer);
    }, [refresh]);

    return {
        ...data,
        loading,
        errors,
        refresh,
        loadPredictionWorkflow,
    };
}


// Integrated AIOS data feeds.
// Separate from the existing prediction hook to preserve its behavior.
export function useIntegratedAIOSFeeds() {
  const [data, setData] = useIntegratedState({
    summary: null,
    districts: null,
    customers: null,
    alerts: null,
    history: null,
    notifications: null,
    incidents: null
  });

  const [loading, setLoading] = useIntegratedState(false);
  const [errors, setErrors] = useIntegratedState({});

  const refreshIntegratedFeeds = useIntegratedCallback(async () => {
    setLoading(true);

    const requests = [
      ["summary", getIntegratedSummary],
      ["districts", getIntegratedDistricts],
      ["customers", getIntegratedCustomers],
      ["alerts", getIntegratedAlerts],
      ["history", getIntegratedHistory],
      ["notifications", getIntegratedNotifications],
      ["incidents", getIntegratedIncidents]
    ];

    const results = await Promise.allSettled(
      requests.map(([, request]) => request())
    );

    const updates = {};
    const failures = {};

    results.forEach((result, index) => {
      const key = requests[index][0];

      if (result.status === "fulfilled") {
        updates[key] = result.value?.data ?? result.value;
      } else {
        failures[key] =
          result.reason?.response?.status
            ? `HTTP ${result.reason.response.status}`
            : result.reason?.message || "Request failed";
      }
    });

    setData(previous => ({ ...previous, ...updates }));
    setErrors(failures);
    setLoading(false);

    return { updates, failures };
  }, []);

  useIntegratedEffect(() => {
    refreshIntegratedFeeds();
    const timer = setInterval(refreshIntegratedFeeds, 10000);

    return () => clearInterval(timer);
  }, [refreshIntegratedFeeds]);

  return {
    integratedData: data,
    integratedLoading: loading,
    integratedErrors: errors,
    refreshIntegratedFeeds
  };
}


import React, {
    useEffect,
    useMemo,
    useState
} from "react";

import {
    getGovernanceAudit,
    getGovernanceSummary,
    getGovernanceApprovals,
    getActionHistory,
    approveGovernanceAction,
    rejectGovernanceAction,
} from "../services/api";


export default function GovernancePanel() {

    const [summary, setSummary] =
        useState({});

    const [audit, setAudit] =
        useState([]);

    const [actions, setActions] =
        useState([]);

    const [approvals, setApprovals] =
        useState([]);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState("");


    async function load() {

        try {

            const [
                summaryRes,
                auditRes,
                actionRes,
                approvalRes
            ] = await Promise.all([
                getGovernanceSummary(),
                getGovernanceAudit(50),
                getActionHistory(50),
                getGovernanceApprovals()
            ]);

            setSummary(
                summaryRes.data?.data || {}
            );

            setAudit(
                Array.isArray(
                    auditRes.data?.data
                )
                    ? auditRes.data.data
                    : []
            );

            setActions(
                Array.isArray(
                    actionRes.data?.data
                )
                    ? actionRes.data.data
                    : []
            );

            setApprovals(
                Array.isArray(
                    approvalRes.data?.data
                )
                    ? approvalRes.data.data
                    : []
            );

            setError("");

        } catch (err) {

            console.error(
                "Governance Error:",
                err
            );

            setError(
                "Unable to load governance data."
            );

        } finally {

            setLoading(false);
        }
    }


    useEffect(() => {

        load();
        window.addEventListener("aios:prediction-updated", load);

        const timer =
            setInterval(
                load,
                7000
            );

        return () => {
        window.removeEventListener("aios:prediction-updated", load);
        clearInterval(timer);
        };

    }, []);


    async function approve(
        approvalId
    ) {

        try {

            await approveGovernanceAction(
                approvalId,
                "Admin",
                "Approved through AIOS Governance Center."
            );

            await load();

        } catch (err) {

            console.error(
                "Approval Error:",
                err
            );

        }
    }


    async function reject(
        approvalId
    ) {

        try {

            await rejectGovernanceAction(
                approvalId,
                "Admin",
                "Rejected through AIOS Governance Center."
            );

            await load();

        } catch (err) {

            console.error(
                "Reject Error:",
                err
            );

        }
    }


    const pendingApprovals =
        approvals.filter(
            item =>
                String(
                    item?.status || ""
                ).toLowerCase() === "pending"
        );


    const combinedEvents =
        useMemo(
            () => {

                const governanceEvents =
                    audit.map(
                        (event) => ({
                            ...event,

                            source:
                                "governance"
                        })
                    );

                const actionEvents =
                    actions.map(
                        (event) => ({
                            ...event,

                            source:
                                "action-engine",

                            event_type:
                                event.event_type ||
                                (
                                    event.status ===
                                    "verified"
                                        ? "ACTION_VERIFIED"
                                        : "ACTION_EVENT"
                                ),

                            agent:
                                "action-engine",

                            reason:
                                event.reason ||
                                (
                                    event.action
                                        ? `Autonomous action: ${event.action}`
                                        : "Autonomous action event"
                                ),

                            timestamp:
                                event.executed_at ||
                                event.created_at
                        })
                    );

                return [
                    ...governanceEvents,
                    ...actionEvents
                ]
                    .slice()
                    .sort(
                        (
                            a,
                            b
                        ) => {

                            const da =
                                new Date(
                                    a.timestamp ||
                                    a.created_at ||
                                    0
                                ).getTime();

                            const db =
                                new Date(
                                    b.timestamp ||
                                    b.created_at ||
                                    0
                                ).getTime();

                            return da - db;
                        }
                    );

            },
            [
                audit,
                actions
            ]
        );


    const auditCount =
        combinedEvents.length ||
        Number(
            summary.audit_events || 0
        );


    if (loading) {

        return (
            <div className="enterprise-card">

                <div className="card-heading">

                    <div>

                        <div className="eyebrow">
                            AI GOVERNANCE
                        </div>

                        <h2>
                            Governance Center
                        </h2>

                    </div>

                    <div className="status-pill info">
                        LOADING
                    </div>

                </div>

            </div>
        );
    }


    return (
        <div className="enterprise-card governance-panel">

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        AI GOVERNANCE
                    </div>

                    <h2>
                        Governance Center
                    </h2>

                    <p>
                        Track AI decisions, policies,
                        human approvals, autonomous actions
                        and verification.
                    </p>

                </div>

                <div className="status-pill info">

                    <span className="status-dot" />

                    AUDIT ACTIVE

                </div>

            </div>


            {error && (

                <div className="investigation-error">
                    {error}
                </div>

            )}


            {/* ================================================= */}
            {/* METRICS */}
            {/* ================================================= */}

            <div className="governance-metrics">

                <div className="mini-stat">

                    <span>
                        Audit Events
                    </span>

                    <strong>
                        {auditCount}
                    </strong>

                </div>


                <div className="mini-stat">

                    <span>
                        Pending Approvals
                    </span>

                    <strong>
                        {
                            pendingApprovals.length ||
                            Number(
                                summary.pending_approvals ||
                                0
                            )
                        }
                    </strong>

                </div>


                <div className="mini-stat success-stat">

                    <span>
                        Approved
                    </span>

                    <strong>
                        {
                            Number(
                                summary.approved_actions ||
                                0
                            )
                        }
                    </strong>

                </div>


                <div className="mini-stat danger-stat">

                    <span>
                        Rejected
                    </span>

                    <strong>
                        {
                            Number(
                                summary.rejected_actions ||
                                0
                            )
                        }
                    </strong>

                </div>

            </div>


            {/* ================================================= */}
            {/* HUMAN APPROVAL */}
            {/* ================================================= */}

            <div className="subsection">

                <div className="subsection-heading">

                    <h3>
                        Human-in-the-Loop
                    </h3>

                    <span>
                        {
                            pendingApprovals.length
                        }{" "}
                        pending
                    </span>

                </div>


                {!pendingApprovals.length && (

                    <div className="empty-state success-empty">

                        <div className="empty-icon">
                            âœ“
                        </div>

                        <div>

                            <strong>
                                No blocked actions
                            </strong>

                            <p>
                                AIOS currently has no
                                action waiting for approval.
                            </p>

                        </div>

                    </div>

                )}


                {pendingApprovals
                    .slice(0, 8)
                    .map(
                        item => (

                            <div
                                className="approval-card"
                                key={
                                    item.approval_id
                                }
                            >

                                <div>

                                    <span className="approval-id">
                                        {
                                            item.approval_id
                                        }
                                    </span>

                                    <strong>
                                        {
                                            item.requested_action ||
                                            item.action ||
                                            "Protected action"
                                        }
                                    </strong>

                                    <p>
                                        Risk score:{" "}
                                        <b>
                                            {
                                                item.risk_score ??
                                                "N/A"
                                            }
                                        </b>
                                    </p>

                                </div>


                                <div className="approval-actions">

                                    <button
                                        type="button"
                                        className="btn-success"
                                        onClick={() =>
                                            approve(
                                                item.approval_id
                                            )
                                        }
                                    >
                                        Approve
                                    </button>

                                    <button
                                        type="button"
                                        className="btn-danger"
                                        onClick={() =>
                                            reject(
                                                item.approval_id
                                            )
                                        }
                                    >
                                        Reject
                                    </button>

                                </div>

                            </div>

                        )
                    )}

            </div>


            {/* ================================================= */}
            {/* AUDIT TIMELINE */}
            {/* ================================================= */}

            <div className="subsection">

                <div className="subsection-heading">

                    <h3>
                        Live AIOS Audit Timeline
                    </h3>

                    <span>
                        {auditCount} events
                    </span>

                </div>


                {!combinedEvents.length && (

                    <div className="empty-state">

                        <div className="empty-icon">
                            i
                        </div>

                        <div>

                            <strong>
                                No audit events returned
                            </strong>

                            <p>
                                Run an AIOS task or autonomous
                                action to populate this timeline.
                            </p>

                        </div>

                    </div>

                )}


                <div className="audit-timeline">

                    {combinedEvents
                        .slice()
                        .reverse()
                        .slice(0, 20)
                        .map(
                            (
                                event,
                                index
                            ) => (

                                <div
                                    className="audit-event"
                                    key={
                                        event.event_id ||
                                        event.action_id ||
                                        index
                                    }
                                >

                                    <div className="timeline-dot" />

                                    <div className="audit-content">

                                        <div className="audit-top">

                                            <strong>
                                                {
                                                    event.event_type ||
                                                    event.action ||
                                                    "AIOS EVENT"
                                                }
                                            </strong>

                                            <span>
                                                {
                                                    event.agent ||
                                                    "system"
                                                }
                                            </span>

                                        </div>


                                        <p>
                                            {
                                                event.reason ||
                                                event.description ||
                                                (
                                                    event.action
                                                        ? `Action: ${event.action}`
                                                        : "AIOS governance event"
                                                )
                                            }
                                        </p>


                                        <small className="audit-meta">

                                            {
                                                event.timestamp ||
                                                event.executed_at ||
                                                event.created_at ||
                                                ""
                                            }

                                        </small>

                                    </div>

                                </div>

                            )
                        )}

                </div>

            </div>

        </div>
    );
}

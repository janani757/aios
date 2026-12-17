import React, { useEffect, useState } from "react";

import {
    getActionState,
    getActionHistory,
    getGovernanceAudit,
    getGovernanceApprovals,
} from "../services/api";


export default function AutonomyPanel() {

    const [state, setState] = useState({});
    const [history, setHistory] = useState([]);
    const [audit, setAudit] = useState([]);
    const [approvals, setApprovals] = useState([]);

    const [loading, setLoading] = useState(true);


    async function load() {

        try {

            const [
                stateRes,
                historyRes,
                auditRes,
                approvalRes,
            ] = await Promise.all([
                getActionState(),
                getActionHistory(30),
                getGovernanceAudit(30),
                getGovernanceApprovals(),
            ]);

            setState(
                stateRes.data?.data || {}
            );

            setHistory(
                historyRes.data?.data || []
            );

            setAudit(
                auditRes.data?.data || []
            );

            setApprovals(
                approvalRes.data?.data || []
            );

        } catch (error) {

            console.error(
                "Autonomy panel error:",
                error
            );

        } finally {

            setLoading(false);
        }
    }


    useEffect(() => {

        load();

        const timer = setInterval(
            load,
            5000
        );

        return () =>
            clearInterval(timer);

    }, []);


    if (loading) {

        return (
            <div className="enterprise-card">
                Loading autonomous control center...
            </div>
        );
    }


    const flagged =
        Object.keys(
            state.flagged_transactions || {}
        ).length;

    const securityCases =
        Object.keys(
            state.security_cases || {}
        ).length;

    const reviewQueue =
        Object.keys(
            state.review_queue || {}
        ).length;

    const verified =
        history.filter(
            item =>
                item.status === "verified"
        ).length;

    const failed =
        history.filter(
            item =>
                item.status !== "verified"
        ).length;

    const pending =
        approvals.filter(
            item =>
                String(
                    item?.status
                ).toLowerCase() === "pending"
        ).length;


    return (
        <div className="enterprise-card autonomy-panel">

            {/* ================================================= */}
            {/* HEADER */}
            {/* ================================================= */}

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        AGENTIC OPERATIONS
                    </div>

                    <h2>
                        Autonomous Control Center
                    </h2>

                    <p>
                        Observe → Reason → Govern → Act →
                        Verify → Learn
                    </p>

                </div>

                <div className="autonomy-live">

                    <span className="pulse-dot" />

                    AUTONOMOUS

                </div>

            </div>


            {/* ================================================= */}
            {/* FLOW */}
            {/* ================================================= */}

            <div className="agent-flow">

                <div className="agent-node observe">
                    <span>01</span>
                    <b>Observe</b>
                    <small>
                        Enterprise data
                    </small>
                </div>

                <div className="agent-connector">
                    →
                </div>

                <div className="agent-node reason">
                    <span>02</span>
                    <b>Reason</b>
                    <small>
                        AI + models
                    </small>
                </div>

                <div className="agent-connector">
                    →
                </div>

                <div className="agent-node govern">
                    <span>03</span>
                    <b>Govern</b>
                    <small>
                        Policy
                    </small>
                </div>

                <div className="agent-connector">
                    →
                </div>

                <div className="agent-node act">
                    <span>04</span>
                    <b>Act</b>
                    <small>
                        Action Engine
                    </small>
                </div>

                <div className="agent-connector">
                    →
                </div>

                <div className="agent-node verify">
                    <span>05</span>
                    <b>Verify</b>
                    <small>
                        Post-state
                    </small>
                </div>

                <div className="agent-connector">
                    →
                </div>

                <div className="agent-node learn">
                    <span>06</span>
                    <b>Learn</b>
                    <small>
                        Memory
                    </small>
                </div>

            </div>


            {/* ================================================= */}
            {/* METRICS */}
            {/* ================================================= */}

            <div className="autonomy-metrics">

                <div className="autonomy-metric hero">

                    <span>
                        Verified Actions
                    </span>

                    <strong>
                        {verified}
                    </strong>

                    <small>
                        Successfully executed
                    </small>

                </div>


                <div className="autonomy-metric">

                    <span>
                        Flagged
                    </span>

                    <strong>
                        {flagged}
                    </strong>

                </div>


                <div className="autonomy-metric">

                    <span>
                        Security Cases
                    </span>

                    <strong>
                        {securityCases}
                    </strong>

                </div>


                <div className="autonomy-metric">

                    <span>
                        Review Queue
                    </span>

                    <strong>
                        {reviewQueue}
                    </strong>

                </div>


                <div className="autonomy-metric">

                    <span>
                        Audit Events
                    </span>

                    <strong>
                        {audit.length}
                    </strong>

                </div>


                <div className="autonomy-metric warning">

                    <span>
                        Approvals
                    </span>

                    <strong>
                        {pending}
                    </strong>

                </div>


                <div className="autonomy-metric danger">

                    <span>
                        Failed
                    </span>

                    <strong>
                        {failed}
                    </strong>

                </div>

            </div>


            {/* ================================================= */}
            {/* ACTION TIMELINE */}
            {/* ================================================= */}

            <div className="autonomy-lower">

                <div>

                    <div className="subsection-heading">
                        <h3>
                            Autonomous Action Timeline
                        </h3>
                    </div>

                    <div className="action-timeline">

                        {history
                            .slice()
                            .reverse()
                            .slice(0, 7)
                            .map(
                                (
                                    item,
                                    index
                                ) => (

                                    <div
                                        className="action-event"
                                        key={
                                            item.action_id ||
                                            index
                                        }
                                    >

                                        <div className="action-check">
                                            ✓
                                        </div>

                                        <div>

                                            <strong>
                                                {
                                                    item.action
                                                }
                                            </strong>

                                            <p>
                                                {
                                                    item.action_id
                                                }
                                                {" • "}
                                                {item.attempts || 1}
                                                {" "}
                                                attempt
                                            </p>

                                        </div>

                                        <span>
                                            {
                                                item.verification
                                                    ?.verified
                                                    ? "VERIFIED"
                                                    : "CHECK"
                                            }
                                        </span>

                                    </div>

                                )
                            )}

                        {!history.length && (

                            <div className="empty-state">
                                No autonomous action history yet.
                            </div>

                        )}

                    </div>

                </div>


                {/* ================================================= */}
                {/* AUTONOMY HEALTH */}
                {/* ================================================= */}

                <div className="autonomy-health">

                    <div className="subsection-heading">
                        <h3>
                            Autonomy Health
                        </h3>
                    </div>

                    <div className="health-ring">

                        <div className="health-ring-inner">

                            <strong>
                                {
                                    history.length
                                        ? Math.round(
                                            (
                                                verified /
                                                history.length
                                            ) * 100
                                        )
                                        : 0
                                }%
                            </strong>

                            <span>
                                verified
                            </span>

                        </div>

                    </div>

                    <p>
                        Actions are verified against
                        post-execution state before being
                        marked successful.
                    </p>

                </div>

            </div>

        </div>
    );
}
import React, { useState } from "react";

import {
    getTransaction,
    runAIOS,
} from "../services/api";


export default function TransactionInvestigation() {

    const [transactionId, setTransactionId] =
        useState("");

    const [transaction, setTransaction] =
        useState(null);

    const [explanation, setExplanation] =
        useState("");

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState("");


    function calculateRisk(item) {

        if (!item) {
            return 0;
        }

        const amount =
            Number(item.Amount || 0);

        const device =
            Number(item.DeviceScore || 50);

        const hour =
            Number(item.Hour ?? 12);

        const fraud =
            Number(item.Fraud || 0);

        let score = 0;

        if (amount >= 200000) {
            score += 25;
        } else if (amount >= 150000) {
            score += 20;
        } else if (amount >= 100000) {
            score += 15;
        } else if (amount >= 50000) {
            score += 8;
        } else {
            score += 3;
        }

        if (device <= 10) {
            score += 25;
        } else if (device <= 25) {
            score += 20;
        } else if (device <= 40) {
            score += 14;
        } else if (device <= 60) {
            score += 8;
        } else {
            score += 3;
        }

        if (
            hour <= 4 ||
            hour >= 23
        ) {
            score += 15;
        } else if (
            hour <= 6 ||
            hour >= 21
        ) {
            score += 10;
        } else {
            score += 3;
        }

        if (fraud === 1) {
            score += 25;
        }

        return Number(
            Math.min(
                100,
                score
            ).toFixed(2)
        );
    }


    function getRiskLevel(score) {

        if (score >= 85) {
            return "CRITICAL";
        }

        if (score >= 65) {
            return "HIGH";
        }

        if (score >= 40) {
            return "MEDIUM";
        }

        return "LOW";
    }


    async function investigate() {

        if (!transactionId.trim()) {
            return;
        }

        try {

            setLoading(true);
            setError("");
            setTransaction(null);
            setExplanation("");

            const id =
                Number(
                    transactionId
                );

            if (!Number.isInteger(id)) {

                setError(
                    "Enter a valid numeric transaction ID."
                );

                return;
            }

            const response =
                await getTransaction(id);

            const found =
                response.data?.data;

            if (!found) {

                setError(
                    `Transaction #${id} was not found.`
                );

                return;
            }

            setTransaction(
                found
            );

            const score =
                calculateRisk(
                    found
                );

            const level =
                getRiskLevel(
                    score
                );

            try {

                const aiResponse =
                    await runAIOS(
                        `Investigate transaction #${id}. ` +
                        `Give a concise evidence-based explanation. ` +
                        `Calculate why the transaction is ${level} risk. ` +
                        `Use this exact transaction data: ` +
                        `${JSON.stringify(found)}. ` +
                        `Explain the strongest risk indicators and safest next action.`
                    );

                const execution =
                    aiResponse.data?.execution || [];

                const reports =
                    execution
                        .map(
                            item =>
                                item?.result ||
                                item?.summary ||
                                ""
                        )
                        .filter(Boolean);

                setExplanation(
                    reports.length
                        ? reports[0]
                        : `AIOS classified transaction #${id} as ${level} risk with score ${score}.`
                );

            } catch (aiError) {

                console.error(
                    "AI explanation error:",
                    aiError
                );

                setExplanation(
                    `AIOS classified transaction #${id} as ${level} risk with score ${score}. External AI explanation is temporarily unavailable.`
                );
            }

        } catch (err) {

            console.error(
                "Transaction investigation error:",
                err
            );

            setError(
                err.response?.data?.error ||
                "Unable to investigate transaction."
            );

        } finally {

            setLoading(false);
        }
    }


    const score =
        transaction
            ? calculateRisk(transaction)
            : 0;

    const level =
        transaction
            ? getRiskLevel(score)
            : "";


    return (
        <div className="enterprise-card investigation-card">

            <div className="card-heading">

                <div>

                    <div className="eyebrow">
                        FRAUD FORENSICS
                    </div>

                    <h2>
                        Transaction Investigation
                    </h2>

                    <p>
                        Search the complete transaction
                        dataset and let AIOS explain the risk.
                    </p>

                </div>

                <div className="status-pill info">
                    AI ANALYSIS
                </div>

            </div>


            <div className="investigation-search">

                <input
                    value={transactionId}
                    onChange={
                        e =>
                            setTransactionId(
                                e.target.value
                            )
                    }
                    onKeyDown={
                        e => {

                            if (
                                e.key === "Enter"
                            ) {
                                investigate();
                            }

                        }
                    }
                    placeholder="Enter Transaction ID e.g. 9380"
                />

                <button
                    className="investigate-btn"
                    onClick={investigate}
                    disabled={
                        loading ||
                        !transactionId.trim()
                    }
                >
                    {
                        loading
                            ? "Investigating..."
                            : "Investigate"
                    }
                </button>

            </div>


            {error && (

                <div className="investigation-error">
                    {error}
                </div>

            )}


            {transaction && (

                <div className="investigation-result">

                    <div className="investigation-header">

                        <div>

                            <span>
                                TRANSACTION
                            </span>

                            <h3>
                                #
                                {
                                    transaction.TransactionID
                                }
                            </h3>

                        </div>

                        <div
                            className={
                                `risk-display ${
                                    level === "CRITICAL" ||
                                    level === "HIGH"
                                        ? "danger"
                                        : level === "MEDIUM"
                                            ? "warning"
                                            : "success"
                                }`
                            }
                        >
                            {level}
                        </div>

                    </div>


                    <div className="investigation-metrics">

                        <div>
                            <span>
                                Risk Score
                            </span>

                            <strong>
                                {score}
                            </strong>
                        </div>

                        <div>
                            <span>
                                Amount
                            </span>

                            <strong>
                                ₹
                                {Number(
                                    transaction.Amount || 0
                                ).toLocaleString(
                                    "en-IN"
                                )}
                            </strong>
                        </div>

                        <div>
                            <span>
                                District
                            </span>

                            <strong>
                                {
                                    transaction.District ||
                                    "N/A"
                                }
                            </strong>
                        </div>

                        <div>
                            <span>
                                Payment
                            </span>

                            <strong>
                                {
                                    transaction.PaymentMethod ||
                                    "N/A"
                                }
                            </strong>
                        </div>

                        <div>
                            <span>
                                Device Score
                            </span>

                            <strong>
                                {
                                    transaction.DeviceScore ??
                                    "N/A"
                                }
                            </strong>
                        </div>

                        <div>
                            <span>
                                Hour
                            </span>

                            <strong>
                                {
                                    transaction.Hour ??
                                    "N/A"
                                }:00
                            </strong>
                        </div>

                    </div>


                    <div className="investigation-columns">

                        <div className="evidence-box">

                            <div className="insight-label">
                                WHY FLAGGED
                            </div>

                            {Number(
                                transaction.Amount || 0
                            ) >= 150000 && (
                                <div className="evidence-item">
                                    ✓ High transaction value
                                </div>
                            )}

                            {Number(
                                transaction.DeviceScore || 0
                            ) <= 25 && (
                                <div className="evidence-item">
                                    ✓ Suspicious device score
                                </div>
                            )}

                            {(
                                Number(
                                    transaction.Hour
                                ) <= 4 ||
                                Number(
                                    transaction.Hour
                                ) >= 23
                            ) && (
                                <div className="evidence-item">
                                    ✓ Unusual transaction hour
                                </div>
                            )}

                            {Number(
                                transaction.Fraud || 0
                            ) === 1 && (
                                <div className="evidence-item">
                                    ✓ Fraud indicator
                                </div>
                            )}

                        </div>


                        <div className="decision-box">

                            <div className="insight-label">
                                AIOS DECISION
                            </div>

                            <strong>

                                {
                                    Number(
                                        transaction.Fraud || 0
                                    ) === 1
                                        ? "FLAG TRANSACTION"
                                        : level === "CRITICAL" ||
                                          level === "HIGH"
                                            ? "ENHANCED REVIEW"
                                            : "STANDARD MONITORING"
                                }

                            </strong>

                            <p>
                                Governance policy determines
                                whether AIOS can act automatically
                                or requires human approval.
                            </p>

                        </div>

                    </div>


                    <div className="ai-explanation">

                        <div className="ai-explanation-icon">
                            AI
                        </div>

                        <div>

                            <div className="insight-label">
                                AIOS EXPLANATION
                            </div>

                            <div className="ai-explanation-text">
                                {
                                    explanation ||
                                    "Generating investigation..."
                                }
                            </div>

                        </div>

                    </div>

                </div>

            )}

        </div>
    );
}
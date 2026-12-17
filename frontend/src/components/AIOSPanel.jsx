import { useState } from "react";

import {
    runAIOSTask
} from "../services/api";

export default function AIOSPanel() {

    const [request, setRequest] =
        useState("");

    const [result, setResult] =
        useState(null);

    const [loading, setLoading] =
        useState(false);

    const [error, setError] =
        useState("");

    async function executeTask() {

        if (!request.trim()) {
            return;
        }

        try {

            setLoading(true);
            setError("");
            setResult(null);

            const response =
                await runAIOSTask(
                    request.trim()
                );

            setResult(
                response.data
            );

            setRequest("");

        } catch (err) {

            console.error(
                "AIOS task error:",
                err
            );

            setError(
                err.response?.data?.error ||
                "AIOS task failed."
            );

        } finally {

            setLoading(false);
        }
    }

    const plan =
        result?.plan || [];

    const delegation =
        result?.delegation || {};

    const execution =
        result?.execution || [];

    const reflection =
        result?.reflection || {};

    return (

        <div className="aios-panel">

            <h2>
                Autonomous Enterprise AIOS
            </h2>

            <p>
                Submit a business goal and let AIOS
                plan, delegate, execute, review and reflect.
            </p>

            <div className="aios-input">

                <input
                    type="text"
                    value={request}
                    placeholder="Enter an enterprise goal..."
                    onChange={(e) =>
                        setRequest(e.target.value)
                    }
                    onKeyDown={(e) => {

                        if (e.key === "Enter") {
                            executeTask();
                        }

                    }}
                />

                <button
                    onClick={executeTask}
                    disabled={
                        loading ||
                        !request.trim()
                    }
                >
                    {loading
                        ? "AIOS Working..."
                        : "Run AIOS"}
                </button>

            </div>

            {error && (

                <div className="aios-error">
                    {error}
                </div>

            )}

            {result && (

                <div className="aios-result">

                    <h3>
                        Status :
                        {" "}
                        {result.status}
                    </h3>

                    <p>
                        <strong>Request:</strong>{" "}
                        {result.request}
                    </p>

                    <hr />

                    <h3>Planner</h3>

                    {plan.map(
                        (step, index) => (

                            <div
                                key={index}
                                className="aios-step"
                            >

                                <strong>
                                    Step {step.step}
                                </strong>

                                {" — "}

                                {step.action}

                                <p>
                                    {step.description}
                                </p>

                            </div>

                        )
                    )}

                    <hr />

                    <h3>Department Delegation</h3>

                    {Object.entries(
                        delegation
                    ).map(
                        ([department, data]) => (

                            <div
                                key={department}
                                className="aios-department"
                            >

                                <strong>
                                    {department}
                                </strong>

                                {" — "}

                                {data.status}

                                {data.tasks?.map(
                                    (task, index) => (

                                        <p
                                            key={index}
                                        >
                                            •{" "}
                                            {
                                                task.task ||
                                                task.description
                                            }
                                        </p>

                                    )
                                )}

                            </div>

                        )
                    )}

                    <hr />

                    <h3>Execution</h3>

                    {execution.map(
                        (item, index) => (

                            <div
                                key={index}
                                className="aios-execution"
                            >

                                <strong>
                                    {
                                        item.agent ||
                                        "Executor"
                                    }
                                </strong>

                                {" — "}

                                {item.status}

                                <p>
                                    {
                                        item.task ||
                                        item.result
                                    }
                                </p>

                            </div>

                        )
                    )}

                    <hr />

                    <h3>Reflection</h3>

                    <p>
                        Status :
                        {" "}
                        {reflection.status ||
                            "completed"}
                    </p>

                    {reflection.improvements
                        ?.slice(0, 3)
                        .map(
                            (item, index) => (

                                <p key={index}>
                                    • {item}
                                </p>

                            )
                        )}

                </div>

            )}

        </div>
    );
}
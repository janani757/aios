"""
services/orchestrator.py

Central Autonomous Enterprise AIOS orchestration engine.

Pipeline:

Request
  ↓
Memory
  ↓
Planner
  ↓
Department Delegation
  ↓
Enterprise Context
  ├── Fraud
  ├── SOC
  ├── Analytics
  ├── Notifications
  └── Realtime
  ↓
Business Impact
  ↓
Fraud Intelligence
  ├── Trend Prediction
  └── Anomaly Detection
  ↓
Customer / Transaction Risk Profiling
  ↓
Risk Governance
  ↓
Incident Workflow
  ├── Security
  ├── Finance
  ├── Operations
  └── Approval / Mitigation
  ↓
Autonomous Action Engine
  ├── Execute
  ├── Retry
  └── Verify
  ↓
Executor / Browser / Memory
  ↓
Supervisor
  ↓
Reflection
  ↓
Memory Save
  ↓
Governance Audit
  ↓
Final Result
"""

from uuid import uuid4

from agents.planner_agent import PlannerAgent
from agents.execution_agent import ExecutorAgent
from agents.memory_agent import MemoryAgent
from agents.browser_agent import BrowserAgent

from agents.delegation_agent import delegate_departments
from agents.supervisor_agent import review_tasks
from agents.reflection_agent import reflection_agent

from services.governance_service import GovernanceService
from services.risk_governance import RiskGovernanceEngine
from services.incident_service import IncidentService
from services.business_impact_service import BusinessImpactService
from services.fraud_intelligence_service import (
    FraudIntelligenceService
)
from services.customer_risk_service import (
    CustomerRiskService
)
from services.action_engine import ActionEngine


class AIOSOrchestrator:

    def __init__(self):

        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.memory = MemoryAgent()
        self.browser = BrowserAgent()

    # =========================================================
    # GOVERNANCE LOGGER
    # =========================================================

    @staticmethod
    def _log_governance(
        *,
        event_type,
        agent,
        action,
        reason="",
        data_used=None,
        confidence=None,
        policy="",
        approval_required=False,
        approval_status="not_required",
        final_action="",
        request_id="",
        metadata=None
    ):

        try:

            return GovernanceService.log_event(
                event_type=event_type,
                agent=agent,
                action=action,
                reason=reason,
                data_used=data_used,
                model="gemini-3.1-flash-lite",
                confidence=confidence,
                policy=policy,
                approval_required=approval_required,
                approval_status=approval_status,
                final_action=final_action,
                request_id=request_id,
                metadata=metadata
            )

        except Exception as exc:

            print(
                "[AIOS] Governance log error:",
                exc
            )

            return None

    # =========================================================
    # OPTIONAL SERVICE LOADER
    # =========================================================

    @staticmethod
    def _load_class(
        module_name,
        class_name
    ):

        try:

            module = __import__(
                module_name,
                fromlist=[class_name]
            )

            return getattr(
                module,
                class_name
            )

        except Exception as exc:

            print(
                f"[AIOS] Service load failed: "
                f"{module_name}.{class_name}: {exc}"
            )

            return None

    # =========================================================
    # REALTIME
    # =========================================================

    def get_realtime_context(self):

        service_class = self._load_class(
            "services.realtime_service",
            "RealtimeService"
        )

        if service_class is None:

            return {
                "status": "unavailable"
            }

        try:

            return service_class.get_aios_context()

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # FRAUD
    # =========================================================

    def get_fraud_context(self):

        service_class = self._load_class(
            "services.fraud_service",
            "FraudService"
        )

        if service_class is None:

            return {
                "status": "unavailable"
            }

        try:

            service = service_class()

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

        methods = [
            "get_stats",
            "get_fraud_stats",
            "get_summary",
            "get_dashboard"
        ]

        for method_name in methods:

            method = getattr(
                service,
                method_name,
                None
            )

            if not callable(method):

                continue

            try:

                return method()

            except Exception:

                continue

        return {
            "status": "available"
        }

    # =========================================================
    # SOC
    # =========================================================

    def get_soc_context(self):

        service_class = self._load_class(
            "services.soc_service",
            "SOCService"
        )

        if service_class is None:

            return {
                "status": "unavailable"
            }

        try:

            service = service_class()

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

        methods = [
            "get_status",
            "get_soc_status",
            "get_summary",
            "get_dashboard"
        ]

        for method_name in methods:

            method = getattr(
                service,
                method_name,
                None
            )

            if not callable(method):

                continue

            try:

                return method()

            except Exception:

                continue

        return {
            "status": "available"
        }

    # =========================================================
    # ANALYTICS
    # =========================================================

    def get_analytics_context(self):

        service_class = self._load_class(
            "services.analytics_service",
            "AnalyticsService"
        )

        if service_class is None:

            return {
                "status": "unavailable"
            }

        try:

            service = service_class()

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

        methods = [
            "get_summary",
            "get_analytics",
            "get_dashboard",
            "payment_analysis"
        ]

        for method_name in methods:

            method = getattr(
                service,
                method_name,
                None
            )

            if not callable(method):

                continue

            try:

                return method()

            except Exception:

                continue

        return {
            "status": "available"
        }

    # =========================================================
    # NOTIFICATIONS
    # =========================================================

    def get_notification_context(self):

        service_class = self._load_class(
            "services.notification_service",
            "NotificationService"
        )

        if service_class is None:

            return {
                "status": "unavailable"
            }

        try:

            service = service_class()

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

        method = getattr(
            service,
            "get_notifications",
            None
        )

        if not callable(method):

            return {
                "status": "unavailable"
            }

        try:

            return method(10)

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # ENTERPRISE CONTEXT
    # =========================================================

    def collect_enterprise_context(
        self,
        request_id=""
    ):

        context = {
            "fraud":
                self.get_fraud_context(),

            "soc":
                self.get_soc_context(),

            "analytics":
                self.get_analytics_context(),

            "notifications":
                self.get_notification_context(),

            "realtime":
                self.get_realtime_context()
        }

        self._log_governance(
            event_type="ENTERPRISE_CONTEXT_COLLECTED",
            agent="orchestrator",
            action="collect_context",
            reason=(
                "AIOS collected current enterprise "
                "operational and security context."
            ),
            data_used={
                "sources": list(
                    context.keys()
                )
            },
            request_id=request_id
        )

        return context

    # =========================================================
    # BUSINESS IMPACT
    # =========================================================

    def get_business_impact(self):

        try:

            return (
                BusinessImpactService
                .get_business_impact()
            )

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # FRAUD INTELLIGENCE
    # =========================================================

    def get_fraud_intelligence(self):

        try:

            return (
                FraudIntelligenceService
                .get_intelligence()
            )

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # CUSTOMER / TRANSACTION RISK
    # =========================================================

    def get_customer_risk(self):

        try:

            return (
                CustomerRiskService
                .summary()
            )

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # RISK GOVERNANCE + INCIDENT WORKFLOW
    # =========================================================

    def evaluate_risk_governance(
        self,
        enterprise_context,
        request_id
    ):

        realtime = enterprise_context.get(
            "realtime",
            {}
        )

        if not isinstance(
            realtime,
            dict
        ):

            realtime = {}

        transactions = realtime.get(
            "latest_transactions",
            []
        )

        if not isinstance(
            transactions,
            list
        ):

            transactions = []

        try:

            summary = (
                RiskGovernanceEngine
                .executive_summary(
                    transactions
                )
            )

        except Exception as exc:

            return {
                "status": "failed",
                "error": str(exc),
                "summary": {},
                "approvals": [],
                "incidents": []
            }

        evaluations = summary.get(
            "evaluations",
            []
        )

        if not isinstance(
            evaluations,
            list
        ):

            evaluations = []

        approvals = []
        incidents = []

        for evaluation in evaluations:

            if not isinstance(
                evaluation,
                dict
            ):

                continue

            transaction_id = (
                evaluation.get(
                    "transaction_id"
                )
            )

            self._log_governance(
                event_type="RISK_DECISION",
                agent="risk-governance",
                action=evaluation.get(
                    "decision",
                    "UNKNOWN"
                ),
                reason=(
                    "AIOS evaluated transaction risk "
                    "using enterprise governance policy."
                ),
                data_used=evaluation.get(
                    "components",
                    {}
                ),
                policy=evaluation.get(
                    "policy",
                    ""
                ),
                approval_required=evaluation.get(
                    "approval_required",
                    False
                ),
                approval_status=(
                    "pending"
                    if evaluation.get(
                        "approval_required",
                        False
                    )
                    else "not_required"
                ),
                final_action=evaluation.get(
                    "decision",
                    ""
                ),
                request_id=request_id,
                metadata={
                    "risk_score":
                        evaluation.get(
                            "risk_score"
                        ),
                    "risk_level":
                        evaluation.get(
                            "risk_level"
                        ),
                    "transaction_id":
                        transaction_id,
                    "reasons":
                        evaluation.get(
                            "reasons",
                            []
                        )
                }
            )

            transaction = next(
                (
                    item
                    for item in transactions
                    if isinstance(
                        item,
                        dict
                    )
                    and item.get(
                        "TransactionID"
                    ) == transaction_id
                ),
                None
            )

            # Elevated risk enters incident workflow.
            if (
                transaction is None
                or evaluation.get(
                    "risk_score",
                    0
                ) < 60
            ):

                continue

            try:

                incident = (
                    IncidentService
                    .create_incident(
                        request_id=request_id,
                        transaction=transaction,
                        risk_result=evaluation
                    )
                )

                incident_id = incident.get(
                    "incident_id"
                )

                # ---------------------------------------------
                # SECURITY
                # ---------------------------------------------

                security_result = (
                    IncidentService
                    .security_investigation(
                        incident_id,
                        device_risk=transaction.get(
                            "DeviceScore"
                        ),
                        notes=(
                            "Initial automated "
                            "security investigation."
                        )
                    )
                )

                incident["security"] = (
                    security_result.get(
                        "security",
                        {}
                    )
                )

                # ---------------------------------------------
                # FINANCE
                # ---------------------------------------------

                finance_result = (
                    IncidentService
                    .finance_analysis(
                        incident_id,
                        transaction_amount=transaction.get(
                            "Amount",
                            0
                        ),
                        prevented_amount=0,
                        recovery_amount=0
                    )
                )

                incident["finance"] = (
                    finance_result.get(
                        "finance",
                        {}
                    )
                )

                # ---------------------------------------------
                # OPERATIONS
                # ---------------------------------------------

                operations_result = (
                    IncidentService
                    .operations_check(
                        incident_id,
                        settlement_status="PENDING_REVIEW",
                        settlement_released=False,
                        notes=(
                            "Awaiting operational "
                            "settlement verification."
                        )
                    )
                )

                incident["operations"] = (
                    operations_result.get(
                        "operations",
                        {}
                    )
                )

                # ---------------------------------------------
                # APPROVAL
                # ---------------------------------------------

                if evaluation.get(
                    "approval_required",
                    False
                ):

                    approval = (
                        RiskGovernanceEngine
                        .create_approval_if_required(
                            evaluation=evaluation,
                            request_id=request_id
                        )
                    )

                    if approval:

                        IncidentService.attach_approval(
                            incident_id,
                            approval
                        )

                        approvals.append(
                            approval
                        )

                else:

                    # Safe demo mode.
                    IncidentService.mitigate(
                        incident_id,
                        action=(
                            "Flag transaction for "
                            "automated review"
                        ),
                        approved_by="AIOS",
                        dry_run=True
                    )

                incidents.append(
                    incident
                )

            except Exception as exc:

                self._log_governance(
                    event_type="INCIDENT_WORKFLOW_FAILED",
                    agent="incident-manager",
                    action="workflow",
                    reason=str(exc),
                    request_id=request_id,
                    metadata={
                        "transaction_id":
                            transaction_id
                    }
                )

        return {
            "status": "completed",
            "summary": summary,
            "approvals": approvals,
            "incidents": incidents
        }

    # =========================================================
    # AUTONOMOUS ACTION + VERIFICATION
    # =========================================================

    def execute_autonomous_actions(
        self,
        risk_governance,
        request_id
    ):

        incidents = risk_governance.get(
            "incidents",
            []
        )

        if not isinstance(
            incidents,
            list
        ):

            incidents = []

        actions = []

        for incident in incidents:

            if not isinstance(
                incident,
                dict
            ):

                continue

            incident_id = incident.get(
                "incident_id"
            )

            transaction = incident.get(
                "transaction",
                {}
            )

            risk = incident.get(
                "risk",
                {}
            )

            transaction_id = (
                transaction.get(
                    "TransactionID"
                )
            )

            risk_score = risk.get(
                "risk_score",
                0
            )

            risk_level = risk.get(
                "risk_level",
                "UNKNOWN"
            )

            approval = incident.get(
                "approval"
            )

            # ---------------------------------------------
            # HUMAN APPROVAL GATE
            # ---------------------------------------------

            if (
                isinstance(
                    approval,
                    dict
                )
                and approval.get(
                    "status"
                ) == "pending"
            ):

                self._log_governance(
                    event_type="ACTION_BLOCKED",
                    agent="action-engine",
                    action="await_approval",
                    reason=(
                        "Autonomous action blocked because "
                        "human approval is required."
                    ),
                    policy=risk.get(
                        "policy",
                        ""
                    ),
                    approval_required=True,
                    approval_status="pending",
                    request_id=request_id,
                    metadata={
                        "incident_id":
                            incident_id,
                        "transaction_id":
                            transaction_id,
                        "risk_score":
                            risk_score
                    }
                )

                actions.append({
                    "incident_id":
                        incident_id,

                    "transaction_id":
                        transaction_id,

                    "status":
                        "approval_pending",

                    "risk_score":
                        risk_score
                })

                continue

            # ---------------------------------------------
            # FLAG TRANSACTION
            # ---------------------------------------------

            flag_result = ActionEngine.execute(
                action="flag_transaction",
                payload={
                    "transaction_id":
                        transaction_id,

                    "risk_score":
                        risk_score,

                    "reason": (
                        f"AIOS automatic risk action "
                        f"for {risk_level} transaction."
                    )
                },
                request_id=request_id,
                max_retries=2
            )

            # ---------------------------------------------
            # SECURITY NOTIFICATION
            # ---------------------------------------------

            notify_result = ActionEngine.execute(
                action="notify_security",
                payload={
                    "transaction_id":
                        transaction_id,

                    "severity":
                        risk_level,

                    "message": (
                        f"AIOS detected elevated-risk "
                        f"transaction {transaction_id}."
                    )
                },
                request_id=request_id,
                max_retries=2
            )

            # ---------------------------------------------
            # SECURITY CASE
            # ---------------------------------------------

            case_result = ActionEngine.execute(
                action="create_security_case",
                payload={
                    "transaction_id":
                        transaction_id,

                    "risk_score":
                        risk_score,

                    "risk_level":
                        risk_level
                },
                request_id=request_id,
                max_retries=2
            )

            success = (
                flag_result.get(
                    "success"
                )
                and notify_result.get(
                    "success"
                )
                and case_result.get(
                    "success"
                )
            )

            action_record = {

                "incident_id":
                    incident_id,

                "transaction_id":
                    transaction_id,

                "status":
                    (
                        "verified"
                        if success
                        else "failed"
                    ),

                "actions": [
                    flag_result,
                    notify_result,
                    case_result
                ]
            }

            actions.append(
                action_record
            )

        return {
            "status": "completed",
            "actions": actions
        }

    # =========================================================
    # EXECUTE NORMAL AIOS STEP
    # =========================================================

    def _execute_step(
        self,
        step
    ):

        action = str(
            step.get(
                "action",
                "execute"
            )
        ).lower().strip()

        if action == "memory":

            return self.memory.execute(
                step
            )

        if action in {
            "research",
            "browser",
            "web"
        }:

            return self.browser.execute(
                step
            )

        return self.executor.execute(
            step
        )

    # =========================================================
    # MAIN AIOS RUN
    # =========================================================

    def run(
        self,
        user_request
    ):

        if (
            not user_request
            or not str(
                user_request
            ).strip()
        ):

            return {
                "status": "failed",
                "error": (
                    "User request is required."
                )
            }

        user_request = str(
            user_request
        ).strip()

        request_id = (
            f"AIOS-{uuid4().hex[:12].upper()}"
        )

        # =====================================================
        # REQUEST
        # =====================================================

        self._log_governance(
            event_type="REQUEST_RECEIVED",
            agent="orchestrator",
            action="start",
            reason=(
                "Enterprise AIOS request received."
            ),
            data_used={
                "user_request": user_request
            },
            request_id=request_id
        )

        # =====================================================
        # MEMORY
        # =====================================================

        try:

            memories = (
                self.memory.retrieve(
                    user_request
                )
            )

            if not isinstance(
                memories,
                list
            ):

                memories = []

        except Exception as exc:

            memories = []

            self._log_governance(
                event_type="MEMORY_RETRIEVAL_FAILED",
                agent="memory",
                action="retrieve",
                reason=str(exc),
                request_id=request_id
            )

        self._log_governance(
            event_type="MEMORY_RETRIEVED",
            agent="memory",
            action="retrieve",
            reason=(
                "Relevant AIOS memory retrieved."
            ),
            data_used={
                "memory_count": len(
                    memories
                )
            },
            request_id=request_id
        )

        # =====================================================
        # PLANNER
        # =====================================================

        try:

            plan = (
                self.planner.create_plan(
                    user_request=user_request,
                    memories=memories
                )
            )

            if not isinstance(
                plan,
                list
            ):

                plan = []

        except Exception as exc:

            plan = []

            self._log_governance(
                event_type="PLAN_FAILED",
                agent="planner",
                action="plan",
                reason=str(exc),
                request_id=request_id
            )

        if not plan:

            plan = [{
                "step": 1,
                "action": "execute",
                "query": "",
                "description": user_request
            }]

        self._log_governance(
            event_type="PLAN_CREATED",
            agent="planner",
            action="plan",
            reason=(
                "Planner generated execution plan."
            ),
            data_used={
                "plan_steps": len(
                    plan
                )
            },
            request_id=request_id
        )

        # =====================================================
        # DELEGATION
        # =====================================================

        departments = [
            "Sales",
            "Marketing",
            "Operations",
            "Security",
            "Technology"
        ]

        try:

            delegation = (
                delegate_departments(
                    goal=user_request,
                    departments=departments
                )
            )

        except Exception as exc:

            delegation = {
                "status": "failed",
                "error": str(exc)
            }

        self._log_governance(
            event_type="DELEGATION_CREATED",
            agent="delegation",
            action="delegate",
            reason=(
                "AIOS assigned departmental tasks."
            ),
            data_used={
                "departments": departments
            },
            request_id=request_id
        )

        # =====================================================
        # ENTERPRISE CONTEXT
        # =====================================================

        enterprise_context = (
            self.collect_enterprise_context(
                request_id
            )
        )

        # =====================================================
        # BUSINESS IMPACT
        # =====================================================

        business_impact = (
            self.get_business_impact()
        )

        self._log_governance(
            event_type="BUSINESS_IMPACT_CALCULATED",
            agent="business-impact",
            action="calculate",
            reason=(
                "AIOS translated fraud activity "
                "into business impact."
            ),
            data_used=business_impact,
            request_id=request_id
        )

        # =====================================================
        # FRAUD INTELLIGENCE
        # =====================================================

        fraud_intelligence = (
            self.get_fraud_intelligence()
        )

        self._log_governance(
            event_type="FRAUD_INTELLIGENCE_ANALYZED",
            agent="fraud-intelligence",
            action="analyze",
            reason=(
                "AIOS analyzed fraud trend and "
                "transaction anomalies."
            ),
            data_used=fraud_intelligence,
            request_id=request_id
        )

        # =====================================================
        # CUSTOMER / TRANSACTION RISK
        # =====================================================

        customer_risk = (
            self.get_customer_risk()
        )

        self._log_governance(
            event_type="CUSTOMER_RISK_PROFILED",
            agent="customer-risk",
            action="profile",
            reason=(
                "AIOS calculated entity-level fraud "
                "risk profiles using transaction behavior."
            ),
            data_used=customer_risk,
            request_id=request_id
        )

        # =====================================================
        # RISK GOVERNANCE
        # =====================================================

        risk_governance = (
            self.evaluate_risk_governance(
                enterprise_context,
                request_id
            )
        )

        # =====================================================
        # AUTONOMOUS SAFE ACTIONS
        # =====================================================

        autonomous_actions = (
            self.execute_autonomous_actions(
                risk_governance,
                request_id
            )
        )

        self._log_governance(
            event_type="AUTONOMOUS_ACTIONS_COMPLETED",
            agent="action-engine",
            action="execute_and_verify",
            reason=(
                "AIOS executed eligible safe actions, "
                "applied retry policy, and verified results."
            ),
            data_used=autonomous_actions,
            request_id=request_id
        )

        # =====================================================
        # NORMAL EXECUTION PLAN
        # =====================================================

        execution_results = []

        for step in plan:

            if not isinstance(
                step,
                dict
            ):

                continue

            action = str(
                step.get(
                    "action",
                    "execute"
                )
            ).lower().strip()

            task = {
                "step": step.get(
                    "step",
                    len(
                        execution_results
                    ) + 1
                ),

                "action":
                    action,

                "query":
                    step.get(
                        "query",
                        ""
                    ),

                "description": (
                    step.get(
                        "description"
                    )
                    or step.get(
                        "task"
                    )
                    or step.get(
                        "query"
                    )
                    or ""
                )
            }

            if action in {
                "research",
                "browser",
                "web"
            }:

                agent_name = "browser"

            elif action == "memory":

                agent_name = "memory"

            else:

                agent_name = "executor"

            self._log_governance(
                event_type="EXECUTION_STARTED",
                agent=agent_name,
                action=action,
                reason=task[
                    "description"
                ],
                data_used=task,
                request_id=request_id
            )

            try:

                result = (
                    self._execute_step(
                        task
                    )
                )

                if not isinstance(
                    result,
                    dict
                ):

                    result = {
                        "agent":
                            agent_name,

                        "status":
                            "completed",

                        "result":
                            result
                    }

            except Exception as exc:

                result = {
                    "agent":
                        agent_name,

                    "action":
                        action,

                    "status":
                        "failed",

                    "task":
                        task[
                            "description"
                        ],

                    "error":
                        str(exc)
                }

            execution_results.append(
                result
            )

            self._log_governance(
                event_type="EXECUTION_COMPLETED",
                agent=result.get(
                    "agent",
                    agent_name
                ),
                action=action,
                reason=task[
                    "description"
                ],
                data_used={
                    "task": task,
                    "status": result.get(
                        "status"
                    )
                },
                request_id=request_id,
                metadata={
                    "execution_mode":
                        result.get(
                            "mode"
                        )
                }
            )

        # =====================================================
        # SUPERVISOR
        # =====================================================

        try:

            supervisor_input = []

            for item in execution_results:

                if not isinstance(
                    item,
                    dict
                ):

                    continue

                supervisor_input.append({
                    "task": (
                        item.get(
                            "task"
                        )
                        or item.get(
                            "query"
                        )
                        or item.get(
                            "result",
                            ""
                        )
                    ),

                    "action":
                        item.get(
                            "action",
                            "execute"
                        )
                })

            supervisor_review = (
                review_tasks(
                    supervisor_input
                )
            )

        except Exception as exc:

            supervisor_review = {
                "status":
                    "failed",

                "error":
                    str(exc)
            }

        self._log_governance(
            event_type="SUPERVISOR_REVIEW",
            agent="supervisor",
            action="review",
            reason=(
                "Execution results reviewed "
                "for priority and risk."
            ),
            data_used=supervisor_review,
            request_id=request_id
        )

        # =====================================================
        # REFLECTION
        # =====================================================

        try:

            reflection = (
                reflection_agent(
                    goal=user_request,
                    ceo={},
                    plan=plan,
                    execution=execution_results
                )
            )

        except Exception as exc:

            reflection = {
                "status":
                    "failed",

                "error":
                    str(exc)
            }

        self._log_governance(
            event_type="REFLECTION_COMPLETED",
            agent="reflection",
            action="reflect",
            reason=(
                "AIOS generated execution improvements."
            ),
            data_used=reflection,
            request_id=request_id
        )

        # =====================================================
        # MEMORY SAVE
        # =====================================================

        memory_payload = {

            "request":
                user_request,

            "plan":
                plan,

            "delegation":
                delegation,

            "enterprise_context":
                enterprise_context,

            "business_impact":
                business_impact,

            "fraud_intelligence":
                fraud_intelligence,

            "customer_risk":
                customer_risk,

            "risk_governance":
                risk_governance,

            "autonomous_actions":
                autonomous_actions,

            "execution":
                execution_results,

            "supervisor_review":
                supervisor_review,

            "reflection":
                reflection
        }

        try:

            self.memory.store(
                user_request,
                memory_payload
            )

            memory_saved = True

        except Exception as exc:

            memory_saved = False

            self._log_governance(
                event_type="MEMORY_SAVE_FAILED",
                agent="memory",
                action="store",
                reason=str(exc),
                request_id=request_id
            )

        if memory_saved:

            self._log_governance(
                event_type="MEMORY_SAVED",
                agent="memory",
                action="store",
                reason=(
                    "AIOS stored execution context."
                ),
                data_used={
                    "memory_saved": True
                },
                request_id=request_id
            )

        # =====================================================
        # STATUS
        # =====================================================

        execution_failed = any(
            isinstance(
                item,
                dict
            )
            and item.get(
                "status"
            ) == "failed"
            for item in execution_results
        )

        action_failed = any(
            isinstance(
                item,
                dict
            )
            and item.get(
                "status"
            ) == "failed"
            for item in autonomous_actions.get(
                "actions",
                []
            )
        )

        reflection_failed = (
            isinstance(
                reflection,
                dict
            )
            and reflection.get(
                "status"
            ) == "failed"
        )

        status = (
            "partial"
            if (
                execution_failed
                or action_failed
                or reflection_failed
            )
            else "completed"
        )

        # =====================================================
        # FINAL AUDIT
        # =====================================================

        self._log_governance(
            event_type="REQUEST_COMPLETED",
            agent="orchestrator",
            action="complete",
            reason=(
                "AIOS execution pipeline completed."
            ),
            data_used={
                "status":
                    status,

                "memory_saved":
                    memory_saved,

                "autonomous_actions":
                    len(
                        autonomous_actions.get(
                            "actions",
                            []
                        )
                    )
            },
            final_action=status,
            request_id=request_id
        )

        # =====================================================
        # GOVERNANCE
        # =====================================================

        governance = {

            "request_id":
                request_id,

            "audit_trail": (
                GovernanceService
                .get_request_events(
                    request_id
                )
            ),

            "summary": (
                GovernanceService
                .summary()
            )
        }

        # =====================================================
        # FINAL RESPONSE
        # =====================================================

        return {

            "status":
                status,

            "request":
                user_request,

            "memory":
                memories,

            "plan":
                plan,

            "delegation":
                delegation,

            "enterprise_context":
                enterprise_context,

            "business_impact":
                business_impact,

            "fraud_intelligence":
                fraud_intelligence,

            "customer_risk":
                customer_risk,

            "risk_governance":
                risk_governance,

            "autonomous_actions":
                autonomous_actions,

            "execution":
                execution_results,

            "supervisor_review":
                supervisor_review,

            "reflection":
                reflection,

            "memory_saved":
                memory_saved,

            "governance":
                governance
        }
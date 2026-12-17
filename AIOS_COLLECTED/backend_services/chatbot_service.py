import json
import re
from typing import Any, Dict, Optional


from services.gemini_service import (
    call_llm_with_context,
)

from services.realtime_service import (
    RealtimeService,
)

from services.fraud_service import (
    FraudService,
)

from services.analytics_service import (
    AnalyticsService,
)

from services.soc_service import (
    SOCService,
)

from services.notification_service import (
    NotificationService,
)

from services.customer_risk_service import (
    CustomerRiskService,
)

from services.business_impact_service import (
    BusinessImpactService,
)


class ChatBotService:

    # ========================================================
    # SAFE SERVICE CALL
    # ========================================================

    @staticmethod
    def _safe_call(
        function,
        default=None,
    ):

        try:
            result = function()

            if result is None:
                return default

            return result

        except Exception as exc:

            return {
                "status": "unavailable",
                "error": str(exc),
            }


    # ========================================================
    # BUILD LIVE AIOS CONTEXT
    # ========================================================

    @staticmethod
    def build_context() -> Dict[str, Any]:

        context = {}

        context["realtime"] = (
            ChatBotService._safe_call(
                RealtimeService.get_aios_context,
                {},
            )
        )

        context["fraud"] = (
            ChatBotService._safe_call(
                FraudService.get_stats,
                {},
            )
        )

        context["analytics"] = (
            ChatBotService._safe_call(
                AnalyticsService.get_dashboard,
                {},
            )
        )

        context["soc"] = (
            ChatBotService._safe_call(
                SOCService.get_status,
                {},
            )
        )

        context["notifications"] = (
            ChatBotService._safe_call(
                NotificationService.get_notifications,
                [],
            )
        )

        context["customer_risk"] = (
            ChatBotService._safe_call(
                CustomerRiskService.summary,
                {},
            )
        )

        context["business_impact"] = (
            ChatBotService._safe_call(
                BusinessImpactService.executive_summary,
                {},
            )
        )

        return context


    # ========================================================
    # FORMAT CONTEXT
    # ========================================================

    @staticmethod
    def format_context(
        context: Dict[str, Any]
    ) -> str:

        try:
            return json.dumps(
                context,
                indent=2,
                default=str,
            )

        except Exception:
            return str(context)


    # ========================================================
    # NUMBER HELPERS
    # ========================================================

    @staticmethod
    def _number(
        value,
        default=0.0,
    ):

        try:
            return float(value)

        except Exception:
            return default


    @staticmethod
    def _int(
        value,
        default=0,
    ):

        try:
            return int(float(value))

        except Exception:
            return default


    # ========================================================
    # DISTRICT EXTRACTION
    # ========================================================

    @staticmethod
    def _get_district_rows(
        context: Dict[str, Any]
    ):

        analytics = context.get(
            "analytics",
            {},
        )

        if not isinstance(
            analytics,
            dict,
        ):
            return []

        rows = (
            analytics.get("districts")
            or analytics.get("data")
            or analytics.get("value")
            or []
        )

        if isinstance(
            rows,
            dict,
        ):
            rows = (
                rows.get("districts")
                or rows.get("data")
                or []
            )

        if not isinstance(
            rows,
            list,
        ):
            return []

        return rows


    @staticmethod
    def _district_name(
        row: Dict[str, Any]
    ) -> str:

        return str(
            row.get("District")
            or row.get("district")
            or row.get("name")
            or "Unknown"
        )


    @staticmethod
    def _district_risk(
        row: Dict[str, Any]
    ) -> float:

        return ChatBotService._number(
            row.get("risk")
            if row.get("risk") is not None
            else row.get("fraud_rate")
        )


    # ========================================================
    # LOCAL INTENT DETECTION
    #
    # IMPORTANT:
    # This does NOT call Gemini.
    # ========================================================

    @staticmethod
    def detect_local_intent(
        message: str
    ) -> str:

        q = (
            str(message or "")
            .strip()
            .lower()
        )

        if not q:
            return "general"

        if (
            "highest risk" in q
            or "top risk district" in q
            or "most risky district" in q
            or "highest fraud district" in q
        ):
            return "highest_risk_district"

        if (
            "lowest risk" in q
            or "lowest fraud district" in q
            or "safest district" in q
        ):
            return "lowest_risk_district"

        if (
            "lowest anomaly" in q
            or "least anomaly" in q
            or "lowest anomalies" in q
        ):
            return "lowest_anomaly"

        if (
            "highest anomaly" in q
            or "most anomaly" in q
            or "highest anomalies" in q
        ):
            return "highest_anomaly"

        if (
            "fraud trend" in q
            or "current fraud trend" in q
            or "fraud rate trend" in q
        ):
            return "fraud_trend"

        if (
            "today's fraud" in q
            or "todays fraud" in q
            or "today fraud" in q
            or "show today's fraud" in q
        ):
            return "today_fraud"

        if (
            "fraud rate" in q
            or "risk score" in q
        ):
            return "fraud_rate"

        if (
            "fraud exposure" in q
            or "protected revenue" in q
            or "business impact" in q
            or "potential loss" in q
        ):
            return "business_impact"

        if (
            "transaction" in q
            and (
                "#" in q
                or re.search(
                    r"\b\d{1,10}\b",
                    q,
                )
            )
        ):
            return "transaction"

        if (
            "what should aios do next" in q
            or "what should ai do next" in q
            or "what should we do next" in q
            or "recommended action" in q
            or "recommendation" in q
        ):
            return "recommendation"

        if (
            "incident" in q
            or "security case" in q
            or "security cases" in q
        ):
            return "incident"

        if (
            "alert" in q
            or "notification" in q
        ):
            return "alerts"

        if (
            "customer risk" in q
            or "customer risk profile" in q
            or "critical customer" in q
        ):
            return "customer_risk"

        if (
            "realtime" in q
            or "real time" in q
            or "system status" in q
            or "system online" in q
        ):
            return "realtime"

        if (
            "district" in q
        ):
            return "district"

        return "general"


    # ========================================================
    # DIRECT LOCAL ANSWERS
    # ========================================================

    @staticmethod
    def local_response(
        message: str,
        context: Dict[str, Any],
    ) -> Optional[str]:

        intent = (
            ChatBotService
            .detect_local_intent(
                message
            )
        )

        # ----------------------------------------------------
        # CORE STATS
        # ----------------------------------------------------

        realtime = context.get(
            "realtime",
            {},
        )

        if not isinstance(
            realtime,
            dict,
        ):
            realtime = {}

        realtime_stats = realtime.get(
            "stats",
            {},
        )

        if not isinstance(
            realtime_stats,
            dict,
        ):
            realtime_stats = {}

        fraud = context.get(
            "fraud",
            {},
        )

        if not isinstance(
            fraud,
            dict,
        ):
            fraud = {}

        transactions = (
            ChatBotService._int(
                realtime_stats.get(
                    "transactions"
                )
                if realtime_stats.get(
                    "transactions"
                ) is not None
                else fraud.get(
                    "transactions",
                    fraud.get(
                        "total_transactions",
                        0,
                    ),
                )
            )
        )

        frauds = (
            ChatBotService._int(
                realtime_stats.get(
                    "frauds"
                )
                if realtime_stats.get(
                    "frauds"
                ) is not None
                else fraud.get(
                    "frauds",
                    fraud.get(
                        "fraud_transactions",
                        0,
                    ),
                )
            )
        )

        fraud_rate = (
            ChatBotService._number(
                realtime_stats.get(
                    "fraud_rate"
                )
                if realtime_stats.get(
                    "fraud_rate"
                ) is not None
                else fraud.get(
                    "fraud_rate",
                    0,
                )
            )
        )

        districts = (
            ChatBotService
            ._get_district_rows(
                context
            )
        )

        # ----------------------------------------------------
        # HIGHEST RISK DISTRICT
        # ----------------------------------------------------

        if intent == "highest_risk_district":

            if not districts:
                return (
                    "AIOS has no district risk "
                    "data available right now."
                )

            ranked = sorted(
                districts,
                key=lambda row:
                    ChatBotService
                    ._district_risk(row),
                reverse=True,
            )

            top = ranked[0]

            name = (
                ChatBotService
                ._district_name(top)
            )

            risk = (
                ChatBotService
                ._district_risk(top)
            )

            fraud_count = (
                ChatBotService._int(
                    top.get(
                        "frauds",
                        top.get(
                            "fraud",
                            0,
                        ),
                    )
                )
            )

            tx_count = (
                ChatBotService._int(
                    top.get(
                        "transactions",
                        0,
                    )
                )
            )

            return (
                "### Highest Risk District\n\n"
                f"**{name}** is currently the "
                "highest-risk district.\n\n"
                f"- Risk / Fraud Rate: **{risk:.2f}%**\n"
                f"- Fraud Cases: **{fraud_count:,}**\n"
                f"- Transactions: **{tx_count:,}**\n\n"
                "**AIOS Recommendation:** "
                "Increase monitoring and verification "
                "for high-value and anomalous transactions."
            )


        # ----------------------------------------------------
        # LOWEST RISK DISTRICT
        # ----------------------------------------------------

        if intent == "lowest_risk_district":

            if not districts:
                return (
                    "AIOS has no district risk "
                    "data available right now."
                )

            ranked = sorted(
                districts,
                key=lambda row:
                    ChatBotService
                    ._district_risk(row),
            )

            bottom = ranked[0]

            name = (
                ChatBotService
                ._district_name(bottom)
            )

            risk = (
                ChatBotService
                ._district_risk(bottom)
            )

            return (
                "### Lowest Risk District\n\n"
                f"**{name}** currently has the "
                f"lowest observed fraud risk at "
                f"**{risk:.2f}%**."
            )


        # ----------------------------------------------------
        # TODAY'S FRAUD
        # ----------------------------------------------------

        if intent == "today_fraud":

            return (
                "### Today's Enterprise Fraud Summary\n\n"
                f"- Transactions: **{transactions:,}**\n"
                f"- Fraud Cases: **{frauds:,}**\n"
                f"- Fraud Rate: **{fraud_rate:.2f}%**\n\n"
                "**AIOS Recommendation:** "
                "Increase monitoring and verification "
                "for high-value and anomalous transactions."
            )


        # ----------------------------------------------------
        # FRAUD RATE
        # ----------------------------------------------------

        if intent == "fraud_rate":

            return (
                "### Current Fraud Position\n\n"
                f"- Fraud Rate: **{fraud_rate:.2f}%**\n"
                f"- Fraud Cases: **{frauds:,}**\n"
                f"- Transactions: **{transactions:,}**"
            )


        # ----------------------------------------------------
        # FRAUD TREND
        # ----------------------------------------------------

        if intent == "fraud_trend":

            fraud_context = context.get(
                "fraud",
                {},
            )

            analytics = context.get(
                "analytics",
                {},
            )

            trend = None
            current_rate = fraud_rate
            previous_rate = None
            change = None

            if isinstance(
                fraud_context,
                dict,
            ):

                trend = (
                    fraud_context.get(
                        "trend"
                    )
                    or fraud_context.get(
                        "fraud_trend"
                    )
                )

                current_rate = (
                    ChatBotService._number(
                        fraud_context.get(
                            "recent_fraud_rate",
                            fraud_context.get(
                                "fraud_rate",
                                current_rate,
                            ),
                        )
                    )
                )

                previous_rate = (
                    fraud_context.get(
                        "previous_fraud_rate"
                    )
                )

                change = (
                    fraud_context.get(
                        "change"
                    )
                )

            if isinstance(
                analytics,
                dict,
            ):

                trend_data = (
                    analytics.get(
                        "trend"
                    )
                    or analytics.get(
                        "fraud_trend"
                    )
                )

                if isinstance(
                    trend_data,
                    dict,
                ):

                    trend = (
                        trend_data.get(
                            "trend",
                            trend,
                        )
                    )

                    previous_rate = (
                        trend_data.get(
                            "previous_rate",
                            previous_rate,
                        )
                    )

                    change = (
                        trend_data.get(
                            "change",
                            change,
                        )
                    )

            if not trend:

                if (
                    previous_rate is not None
                ):

                    prev = (
                        ChatBotService
                        ._number(
                            previous_rate
                        )
                    )

                    diff = (
                        current_rate - prev
                    )

                    change = (
                        diff
                        if change is None
                        else change
                    )

                    if diff > 0.5:
                        trend = "RISING"
                    elif diff < -0.5:
                        trend = "FALLING"
                    else:
                        trend = "STABLE"

                else:

                    trend = "STABLE"

            response = (
                "### Current Fraud Trend\n\n"
                f"- Trend: **{str(trend).upper()}**\n"
                f"- Current Fraud Rate: **{current_rate:.2f}%**"
            )

            if previous_rate is not None:

                response += (
                    f"\n- Previous Rate: **"
                    f"{ChatBotService._number(previous_rate):.2f}%**"
                )

            if change is not None:

                response += (
                    f"\n- Change: **"
                    f"{ChatBotService._number(change):.2f}**"
                )

            return response


        # ----------------------------------------------------
        # BUSINESS IMPACT
        # ----------------------------------------------------

        if intent == "business_impact":

            business = context.get(
                "business_impact",
                {},
            )

            if not isinstance(
                business,
                dict,
            ):
                business = {}

            exposure = (
                ChatBotService._number(
                    business.get(
                        "fraud_exposure",
                        business.get(
                            "fraud_amount",
                            0,
                        ),
                    )
                )
            )

            protected = (
                ChatBotService._number(
                    business.get(
                        "estimated_protected_revenue",
                        business.get(
                            "estimated_protected",
                            0,
                        ),
                    )
                )
            )

            potential_loss = (
                ChatBotService._number(
                    business.get(
                        "potential_loss",
                        business.get(
                            "remaining_exposure",
                            0,
                        ),
                    )
                )
            )

            return (
                "### Business Impact\n\n"
                f"- Fraud Exposure: **₹{exposure:,.2f}**\n"
                f"- Estimated Protected Revenue: **₹{protected:,.2f}**\n"
                f"- Potential Loss / Exposure: **₹{potential_loss:,.2f}**\n"
                f"- Transactions: **{transactions:,}**\n"
                f"- Fraud Transactions: **{frauds:,}**"
            )


        # ----------------------------------------------------
        # REALTIME
        # ----------------------------------------------------

        if intent == "realtime":

            status = (
                realtime.get(
                    "status",
                    "ONLINE",
                )
                if isinstance(
                    realtime,
                    dict,
                )
                else "ONLINE"
            )

            alerts = (
                realtime.get(
                    "active_alerts",
                    realtime.get(
                        "alerts",
                        0,
                    ),
                )
                if isinstance(
                    realtime,
                    dict,
                )
                else 0
            )

            return (
                "### Realtime Enterprise Status\n\n"
                f"- Status: **{str(status).upper()}**\n"
                f"- Transactions: **{transactions:,}**\n"
                f"- Fraud Cases: **{frauds:,}**\n"
                f"- Fraud Rate: **{fraud_rate:.2f}%**\n"
                f"- Active Alerts: **{ChatBotService._int(alerts):,}**"
            )


        # ----------------------------------------------------
        # ALERTS
        # ----------------------------------------------------

        if intent == "alerts":

            notifications = context.get(
                "notifications",
                [],
            )

            count = (
                len(notifications)
                if isinstance(
                    notifications,
                    list,
                )
                else 0
            )

            return (
                "### AIOS Notifications\n\n"
                f"Current notification records: **{count:,}**"
            )


        # ----------------------------------------------------
        # CUSTOMER RISK
        # ----------------------------------------------------

        if intent == "customer_risk":

            customer = context.get(
                "customer_risk",
                {},
            )

            if not isinstance(
                customer,
                dict,
            ):
                customer = {}

            total = (
                customer.get(
                    "total_entities",
                    customer.get(
                        "total",
                        transactions,
                    ),
                )
            )

            avg = (
                customer.get(
                    "average_risk",
                    customer.get(
                        "avg_risk",
                        0,
                    ),
                )
            )

            low = (
                customer.get(
                    "low",
                    0,
                )
            )

            medium = (
                customer.get(
                    "medium",
                    0,
                )
            )

            high = (
                customer.get(
                    "high",
                    0,
                )
            )

            critical = (
                customer.get(
                    "critical",
                    0,
                )
            )

            return (
                "### Customer Risk Profile\n\n"
                f"- Total Entities: **{ChatBotService._int(total):,}**\n"
                f"- Average Risk: **{ChatBotService._number(avg):.2f}**\n"
                f"- Low: **{ChatBotService._int(low):,}**\n"
                f"- Medium: **{ChatBotService._int(medium):,}**\n"
                f"- High: **{ChatBotService._int(high):,}**\n"
                f"- Critical: **{ChatBotService._int(critical):,}**"
            )


        # ----------------------------------------------------
        # RECOMMENDATION
        # ----------------------------------------------------

        if intent == "recommendation":

            business = context.get(
                "business_impact",
                {},
            )

            if not isinstance(
                business,
                dict,
            ):
                business = {}

            recommendation = (
                business.get(
                    "recommendation"
                )
                or business.get(
                    "recommended_action"
                )
            )

            if not recommendation:

                recommendation = (
                    "Increase monitoring and verification "
                    "for high-value and anomalous transactions."
                )

            return (
                "### AIOS Recommendation\n\n"
                f"{recommendation}"
            )


        # ----------------------------------------------------
        # INCIDENTS
        # ----------------------------------------------------

        if intent == "incident":

            soc = context.get(
                "soc",
                {},
            )

            if not isinstance(
                soc,
                dict,
            ):
                soc = {}

            incidents = (
                soc.get(
                    "workflow_incidents",
                    soc.get(
                        "incidents",
                        0,
                    ),
                )
            )

            security_cases = (
                soc.get(
                    "security_cases",
                    0,
                )
            )

            active_cases = (
                soc.get(
                    "active_cases",
                    0,
                )
            )

            return (
                "### Enterprise Incident Status\n\n"
                f"- Workflow Incidents: **{ChatBotService._int(incidents):,}**\n"
                f"- Security Cases: **{ChatBotService._int(security_cases):,}**\n"
                f"- Active Cases: **{ChatBotService._int(active_cases):,}**"
            )


        # ----------------------------------------------------
        # TRANSACTION
        # ----------------------------------------------------

        if intent == "transaction":

            match = re.search(
                r"#?\s*(\d{1,10})",
                question := (
                    str(message)
                    .lower()
                ),
            )

            if match:

                transaction_id = (
                    int(match.group(1))
                )

                # We deliberately don't call Gemini here.
                # The transaction page/API should handle
                # actual detailed lookup.

                return (
                    f"### Transaction Investigation\n\n"
                    f"Transaction **#{transaction_id}** "
                    "was requested.\n\n"
                    "Use the Transaction Investigation panel "
                    "to load the complete transaction record "
                    "and its evidence-based risk assessment."
                )


        # ----------------------------------------------------
        # DISTRICT GENERAL
        # ----------------------------------------------------

        if intent == "district":

            if not districts:

                return (
                    "AIOS currently has no district "
                    "analytics available."
                )

            top = sorted(
                districts,
                key=lambda row:
                    ChatBotService
                    ._district_risk(row),
                reverse=True,
            )[:5]

            lines = [
                "### District Risk Overview",
                "",
            ]

            for index, row in enumerate(
                top,
                start=1,
            ):

                name = (
                    ChatBotService
                    ._district_name(row)
                )

                risk = (
                    ChatBotService
                    ._district_risk(row)
                )

                lines.append(
                    f"{index}. **{name}** — "
                    f"{risk:.2f}%"
                )

            return "\n".join(
                lines
            )


        return None


    # ========================================================
    # CHAT
    # ========================================================

    @staticmethod
    def chat(
        message: str
    ) -> Dict[str, Any]:

        message = str(
            message or ""
        ).strip()

        if not message:

            return {
                "success": False,
                "reply": "Please enter a question.",
            }


        # ----------------------------------------------------
        # BUILD INTERNAL CONTEXT
        # ----------------------------------------------------

        context = (
            ChatBotService.build_context()
        )


        # ----------------------------------------------------
        # LOCAL-FIRST RESPONSE
        #
        # THIS IS THE IMPORTANT FIX.
        #
        # Known AIOS questions get instant answers.
        # Gemini is NOT called for these.
        # ----------------------------------------------------

        local_reply = (
            ChatBotService.local_response(
                message,
                context,
            )
        )

        if local_reply:

            return {
                "success": True,
                "reply": local_reply,
                "source": "aios-live",
                "intent": (
                    ChatBotService
                    .detect_local_intent(
                        message
                    )
                ),
                "live_context": True,
            }


        # ----------------------------------------------------
        # GEMINI ONLY FOR DEEP REASONING
        # ----------------------------------------------------

        context_text = (
            ChatBotService.format_context(
                context
            )
        )

        try:

            reply = (
                call_llm_with_context(
                    question=message,
                    context=(
                        f"{context_text}\n\n"
                        "IMPORTANT:\n"
                        "Use the supplied live AIOS data "
                        "as the source of truth."
                    ),
                )
            )

            if reply:

                return {
                    "success": True,
                    "reply": reply,
                    "source": "gemini",
                    "intent": "general",
                    "live_context": True,
                }

        except Exception as exc:

            # Do not expose a huge Gemini exception
            # to the dashboard.
            return {
                "success": True,
                "reply": (
                    ChatBotService
                    .fallback_response(
                        message,
                        context,
                    )
                ),
                "source": "aios-live-fallback",
                "intent": "general",
                "live_context": True,
                "ai_error": str(exc),
            }


        # ----------------------------------------------------
        # FINAL FALLBACK
        # ----------------------------------------------------

        return {
            "success": True,
            "reply": (
                ChatBotService
                .fallback_response(
                    message,
                    context,
                )
            ),
            "source": "aios-live-fallback",
            "intent": "general",
            "live_context": True,
        }


    # ========================================================
    # GENERAL FALLBACK
    # ========================================================

    @staticmethod
    def fallback_response(
        message: str,
        context: Dict[str, Any],
    ) -> str:

        realtime = context.get(
            "realtime",
            {},
        )

        if not isinstance(
            realtime,
            dict,
        ):
            realtime = {}

        stats = realtime.get(
            "stats",
            {},
        )

        if not isinstance(
            stats,
            dict,
        ):
            stats = {}

        fraud = context.get(
            "fraud",
            {},
        )

        if not isinstance(
            fraud,
            dict,
        ):
            fraud = {}

        transactions = (
            ChatBotService._int(
                stats.get(
                    "transactions",
                    fraud.get(
                        "transactions",
                        0,
                    ),
                )
            )
        )

        frauds = (
            ChatBotService._int(
                stats.get(
                    "frauds",
                    fraud.get(
                        "frauds",
                        0,
                    ),
                )
            )
        )

        fraud_rate = (
            ChatBotService._number(
                stats.get(
                    "fraud_rate",
                    fraud.get(
                        "fraud_rate",
                        0,
                    ),
                )
            )
        )

        return (
            "### AIOS Live Enterprise Context\n\n"
            f"- Transactions: **{transactions:,}**\n"
            f"- Fraud Cases: **{frauds:,}**\n"
            f"- Fraud Rate: **{fraud_rate:.2f}%**\n\n"
            "AIOS has returned the latest internal "
            "enterprise intelligence available."
        )


    # ========================================================
    # COMPATIBILITY METHODS
    # ========================================================

    @staticmethod
    def ask(message: str):

        return ChatBotService.chat(
            message
        )


    @staticmethod
    def respond(message: str):

        return ChatBotService.chat(
            message
        )


    @staticmethod
    def handle_message(message: str):

        return ChatBotService.chat(
            message
        )
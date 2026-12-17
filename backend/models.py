from dataclasses import dataclass
from datetime import datetime


# -------------------------
# Existing Models
# -------------------------

@dataclass
class FraudRecord:
    district: str
    transactions: int
    frauds: int
    risk: int


@dataclass
class Dashboard:
    transactions: int
    frauds: int
    revenue_saved: float
    risk_score: int


# -------------------------
# Enterprise Models
# -------------------------

@dataclass
class Notification:
    id: int
    title: str
    message: str
    severity: str
    status: str
    created: datetime


@dataclass
class Analytics:
    district: str
    transactions: int
    frauds: int
    risk_score: float
    created: datetime


@dataclass
class Prediction:
    prediction: str
    confidence: float
    risk: int


@dataclass
class RealtimeStatus:
    cpu_usage: float
    memory_usage: float
    active_users: int
    alerts: int


@dataclass
class DistrictRisk:
    district: str
    risk: int
    transactions: int
    frauds: int
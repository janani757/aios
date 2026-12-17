import numpy as np
from sklearn.ensemble import IsolationForest

model = IsolationForest(contamination=0.1)


def train(data):
    model.fit(data)


def predict(transaction_features):
    score = model.decision_function([transaction_features])[0]

    return {
        "fraud_score": float(score),
        "is_fraud": score < -0.2
    }
from sklearn.ensemble import IsolationForest
import numpy as np

model = IsolationForest(contamination=0.1)


def train_model(data):
    model.fit(data)


def predict(transaction):
    score = model.decision_function([transaction])[0]

    return {
        "fraud_score": float(score),
        "is_fraud": score < -0.2
    }
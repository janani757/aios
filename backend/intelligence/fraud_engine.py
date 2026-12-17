import numpy as np

def detect_fraud(transaction):
    score = np.random.normal(0.3, 0.2)

    if score > 0.7:
        status = "HIGH RISK"
    elif score > 0.4:
        status = "MEDIUM"
    else:
        status = "SAFE"

    return {
        "fraud_score": float(score),
        "status": status
    }
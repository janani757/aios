import joblib
import pandas as pd

MODEL_PATH = "backend/ml/models/fraud_model.pkl"

model = joblib.load(MODEL_PATH)

def predict_fraud(
    amount,
    frequency=1,
    device_change=0
):

    sample = pd.DataFrame({
        "amount": [amount],
        "frequency": [frequency],
        "device_change": [device_change]
    })

    prediction = model.predict(sample)[0]

    probability = model.predict_proba(sample)[0][1]

    return {
        "fraud": bool(prediction),
        "score": round(float(probability) * 100, 2),
        "risk":
            "HIGH"
            if probability > 0.7
            else "MEDIUM"
            if probability > 0.4
            else "LOW"
    }
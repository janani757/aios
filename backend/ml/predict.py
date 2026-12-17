import joblib
import pandas as pd
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "fraud_model.pkl")
model = joblib.load(MODEL_PATH)

class FraudPredictor:
    @staticmethod
    def predict(transaction):
        amount = float(transaction["amount"])
        hour = int(transaction["hour"])
        device_score = float(transaction["device_score"])

        if amount < 0 or not 0 <= hour <= 23 or not 0 <= device_score <= 100:
            raise ValueError("Invalid amount, hour or device score.")

        data = pd.DataFrame([{
            "Amount": amount,
            "Hour": hour,
            "DeviceScore": device_score
        }])

        prediction = int(model.predict(data)[0])
        probabilities = model.predict_proba(data)[0] if hasattr(model, "predict_proba") else None

        fraud_probability = None
        confidence = None

        if probabilities is not None:
            classes = list(model.classes_)
            fraud_probability = round(float(probabilities[classes.index(1)]), 4)
            confidence = round(float(max(probabilities)), 4)

        return {
            "prediction": "Fraud" if prediction == 1 else "Safe",
            "fraud": prediction,
            "fraud_probability": fraud_probability,
            "confidence": confidence
        }

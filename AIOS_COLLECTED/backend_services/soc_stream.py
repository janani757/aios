import random

def generate_live_data():
    return {
        "transactions": random.randint(1000, 5000),
        "fraud": random.randint(0, 50),
        "alerts": [
            "UPI anomaly detected",
            "Suspicious login attempt"
        ]
    }
import time

SOC_STATE = {
    "transactions": 0,
    "fraud": 0,
    "alerts": []
}

def update_soc():
    SOC_STATE["transactions"] += 1

    if SOC_STATE["transactions"] % 10 == 0:
        SOC_STATE["fraud"] += 1
        SOC_STATE["alerts"].append("⚠ Fraud detected")


def get_soc():
    return SOC_STATE
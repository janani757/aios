import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Load dataset
df = pd.read_csv("data/fraud.csv")

# Features
X = df[["Amount", "Hour", "DeviceScore"]]

# Target
y = df["Fraud"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Train model
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# Test accuracy
pred = model.predict(X_test)

print("Accuracy :", accuracy_score(y_test, pred))

# Save model
joblib.dump(model, "backend/ml/models/fraud_model.pkl")

print("Model Saved Successfully")
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

data = pd.DataFrame({
    "amount":[100,500,1000,15000,20000],
    "fraud":[0,0,0,1,1]
})

X = data[["amount"]]
y = data["fraud"]

model = RandomForestClassifier()

model.fit(X,y)

joblib.dump(model,"fraud_model.pkl")
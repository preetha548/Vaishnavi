import numpy as np
import pandas as pd
import os
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Generate demonstration dataset
np.random.seed(42)

data = []

for i in range(2000):

    encryption = np.random.choice([0, 1, 2, 3])
    password = np.random.randint(0, 2)
    https = np.random.randint(0, 2)
    firewall = np.random.randint(0, 2)
    isolation = np.random.randint(0, 2)
    auto_connect = np.random.randint(0, 2)

    score = 0

    score += {0: 40, 1: 35, 2: 12, 3: 2}[encryption]
    score += 0 if password else 20
    score += 0 if https else 10
    score += 0 if firewall else 12
    score += 0 if isolation else 8
    score += 0 if auto_connect else 8

    if score >= 65:
        risk = "High"
    elif score >= 35:
        risk = "Medium"
    else:
        risk = "Low"

    data.append([
        encryption,
        password,
        https,
        firewall,
        isolation,
        auto_connect,
        risk
    ])

columns = [
    "encryption",
    "password",
    "https",
    "firewall",
    "isolation",
    "auto_connect",
    "risk"
]

df = pd.DataFrame(data, columns=columns)

df.to_csv("wifi_dataset.csv", index=False)

X = df.drop("risk", axis=1)
y = df["risk"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=150,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Model Training Completed")
print("Accuracy:", accuracy * 100, "%")
print(classification_report(y_test, predictions))

os.makedirs("model", exist_ok=True)

joblib.dump(model, "model/wifi_model.pkl")

print("Model saved successfully!")
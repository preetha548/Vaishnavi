
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

# Create output folder
os.makedirs("static/charts", exist_ok=True)

# Sample demonstration dataset
data = {
    "toxic_words": [0, 3, 5, 1, 7, 0, 4, 6, 2, 8,
                    0, 5, 3, 7, 1, 6, 2, 9, 0, 4],
    "threat_words": [0, 1, 2, 0, 3, 0, 1, 2, 0, 4,
                     0, 2, 1, 3, 0, 2, 0, 4, 0, 1],
    "negative_words": [0, 3, 5, 1, 6, 0, 4, 7, 2, 8,
                       0, 5, 3, 7, 1, 6, 2, 9, 0, 4],
    "message_length": [5, 12, 20, 8, 25, 4, 18, 22, 10, 30,
                       6, 21, 15, 28, 7, 24, 9, 32, 5, 19],
    "label": [0, 1, 1, 0, 1, 0, 1, 1, 0, 1,
              0, 1, 1, 1, 0, 1, 0, 1, 0, 1]
}

df = pd.DataFrame(data)

X = df.drop("label", axis=1)
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

# Train Random Forest
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)

# 1. Category distribution
plt.figure(figsize=(7, 5))
df["label"].map({
    0: "Non-Cyberbullying",
    1: "Cyberbullying"
}).value_counts().plot(kind="bar")
plt.title("Cyberbullying Category Distribution")
plt.xlabel("Category")
plt.ylabel("Number of Messages")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("static/charts/category_distribution.png")
plt.close()

# 2. Performance chart
metrics = [
    accuracy_score(y_test, predictions),
    precision_score(y_test, predictions, zero_division=0),
    recall_score(y_test, predictions, zero_division=0),
    f1_score(y_test, predictions, zero_division=0)
]

plt.figure(figsize=(8, 5))
plt.bar(
    ["Accuracy", "Precision", "Recall", "F1 Score"],
    np.array(metrics) * 100
)
plt.ylim(0, 110)
plt.ylabel("Score (%)")
plt.title("Random Forest Model Performance")
plt.tight_layout()
plt.savefig("static/charts/model_performance.png")
plt.close()

# 3. Confusion matrix
cm = confusion_matrix(y_test, predictions)

plt.figure(figsize=(6, 5))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Non-Bullying", "Bullying"],
    yticklabels=["Non-Bullying", "Bullying"]
)
plt.title("Cyberbullying Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.tight_layout()
plt.savefig("static/charts/confusion_matrix.png")
plt.close()

# 4. Detection pie chart
plt.figure(figsize=(6, 6))
df["label"].value_counts().rename({
    0: "Non-Cyberbullying",
    1: "Cyberbullying"
}).plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Cyberbullying Detection Distribution")
plt.ylabel("")
plt.tight_layout()
plt.savefig("static/charts/detection_distribution.png")
plt.close()

# 5. Feature importance
plt.figure(figsize=(8, 5))
importance = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values()

importance.plot(kind="barh")
plt.title("Random Forest Feature Importance")
plt.xlabel("Importance")
plt.tight_layout()
plt.savefig("static/charts/feature_importance.png")
plt.close()

print("Cyberbullying chart generation completed!")
print("Accuracy:", round(metrics[0] * 100, 2), "%")
print("Precision:", round(metrics[1] * 100, 2), "%")
print("Recall:", round(metrics[2] * 100, 2), "%")
print("F1 Score:", round(metrics[3] * 100, 2), "%")
print("Charts saved in static/charts/")

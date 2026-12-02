
import os
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix,
    roc_curve, auc, precision_recall_curve
)

# ==========================================
# 1. LOAD DATASET
# ==========================================

file_path = r"C:\Users\USER PC\Desktop\SMS Spam Collection\spam.csv"

data = pd.read_csv(file_path, encoding="latin-1")

data = data.iloc[:, :2].copy()
data.columns = ["label", "message"]

data.dropna(inplace=True)
data["label"] = data["label"].str.strip().str.lower()
data["message"] = data["message"].astype(str)

data = data[data["label"].isin(["ham", "spam"])].copy()

data["target"] = data["label"].map({
    "ham": 0,
    "spam": 1
})

data.reset_index(drop=True, inplace=True)

# ==========================================
# 2. FEATURE ENGINEERING
# ==========================================

data["char_length"] = data["message"].str.len()

data["word_count"] = data["message"].apply(
    lambda x: len(x.split())
)

data["sentence_count"] = data["message"].apply(
    lambda x: len(re.findall(r'[.!?]+', x))
)

data["uppercase_count"] = data["message"].apply(
    lambda x: sum(1 for c in x if c.isupper())
)

data["digit_count"] = data["message"].apply(
    lambda x: sum(1 for c in x if c.isdigit())
)

data["special_count"] = data["message"].apply(
    lambda x: sum(1 for c in x if not c.isalnum() and not c.isspace())
)

data["url_count"] = data["message"].apply(
    lambda x: len(re.findall(r'https?://|www\.', x.lower()))
)

data["exclamation_count"] = data["message"].str.count("!")

data["question_count"] = data["message"].str.count(r"\?")

data["uppercase_ratio"] = (
    data["uppercase_count"] /
    data["char_length"].replace(0, 1)
)

data["length_category"] = pd.cut(
    data["char_length"],
    bins=[-1, 50, 100, 150, 500, np.inf],
    labels=["Very Short", "Short", "Medium", "Long", "Very Long"]
)

os.makedirs("spam_charts", exist_ok=True)

sns.set_theme(style="whitegrid")

print("Dataset Loaded Successfully!")
print(data.head())
print("\nDataset Shape:", data.shape)
print("\nDataset Information:")
print(data.info())
print("\nLabel Distribution:")
print(data["label"].value_counts())

# ==========================================
# 3. MODEL TRAINING
# ==========================================

X = data["message"]
y = data["target"]

X_train_text, X_test_text, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=5000
)

X_train = vectorizer.fit_transform(X_train_text)
X_test = vectorizer.transform(X_test_text)

model = MultinomialNB()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("\nMODEL PERFORMANCE")
print("Accuracy:", round(accuracy * 100, 2), "%")
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))

print("\nClassification Report:")
print(classification_report(
    y_test, y_pred,
    target_names=["Ham", "Spam"]
))

# ==========================================
# CHART SAVING FUNCTION
# ==========================================

chart_number = 0

def save_chart(title):
    global chart_number
    chart_number += 1

    plt.title(title, fontsize=13, fontweight="bold")
    plt.tight_layout()

    filename = f"spam_charts/chart_{chart_number:02d}.png"

    plt.savefig(filename, dpi=150, bbox_inches="tight")
    print("Saved:", filename)

    plt.close()


# ==========================================
# CHART 1: LABEL DISTRIBUTION
# ==========================================

plt.figure(figsize=(7, 5))
sns.countplot(data=data, x="label")
plt.xlabel("Message Type")
plt.ylabel("Number of Messages")
save_chart("1. Spam and Ham Distribution")


# ==========================================
# CHART 2: LABEL PIE CHART
# ==========================================

plt.figure(figsize=(7, 5))
data["label"].value_counts().plot(
    kind="pie",
    autopct="%1.1f%%",
    labels=["Ham", "Spam"],
    startangle=90
)
plt.ylabel("")
save_chart("2. Spam and Ham Percentage")


# ==========================================
# CHART 3: MESSAGE LENGTH DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))
sns.histplot(data=data, x="char_length", bins=40, kde=True)
plt.xlabel("Characters")
plt.ylabel("Frequency")
save_chart("3. Message Length Distribution")


# ==========================================
# CHART 4: WORD COUNT DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))
sns.histplot(data=data, x="word_count", bins=30, kde=True)
plt.xlabel("Word Count")
plt.ylabel("Frequency")
save_chart("4. Word Count Distribution")


# ==========================================
# CHART 5: MESSAGE LENGTH BY LABEL
# ==========================================

plt.figure(figsize=(7, 5))
sns.boxplot(data=data, x="label", y="char_length")
save_chart("5. Message Length by Spam and Ham")


# ==========================================
# CHART 6: WORD COUNT BY LABEL
# ==========================================

plt.figure(figsize=(7, 5))
sns.boxplot(data=data, x="label", y="word_count")
save_chart("6. Word Count by Message Type")


# ==========================================
# CHART 7: CHARACTER LENGTH VIOLIN
# ==========================================

plt.figure(figsize=(7, 5))
sns.violinplot(data=data, x="label", y="char_length")
save_chart("7. Character Length Comparison")


# ==========================================
# CHART 8: WORD COUNT VIOLIN
# ==========================================

plt.figure(figsize=(7, 5))
sns.violinplot(data=data, x="label", y="word_count")
save_chart("8. Word Count Comparison")


# ==========================================
# CHART 9: AVERAGE MESSAGE LENGTH
# ==========================================

plt.figure(figsize=(7, 5))
sns.barplot(data=data, x="label", y="char_length", estimator=np.mean)
plt.ylabel("Average Characters")
save_chart("9. Average Message Length")


# ==========================================
# CHART 10: AVERAGE WORD COUNT
# ==========================================

plt.figure(figsize=(7, 5))
sns.barplot(data=data, x="label", y="word_count", estimator=np.mean)
plt.ylabel("Average Words")
save_chart("10. Average Word Count")


# ==========================================
# CHART 11: DIGIT COUNT DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))
sns.boxplot(data=data, x="label", y="digit_count")
save_chart("11. Digit Count by Message Type")


# ==========================================
# CHART 12: UPPERCASE COUNT
# ==========================================

plt.figure(figsize=(8, 5))
sns.boxplot(data=data, x="label", y="uppercase_count")
save_chart("12. Uppercase Character Analysis")


# ==========================================
# CHART 13: SPECIAL CHARACTER COUNT
# ==========================================

plt.figure(figsize=(8, 5))
sns.boxplot(data=data, x="label", y="special_count")
save_chart("13. Special Character Analysis")


# ==========================================
# CHART 14: URL COUNT
# ==========================================

plt.figure(figsize=(7, 5))
sns.countplot(data=data, x="url_count", hue="label")
plt.xlim(-0.5, 5.5)
save_chart("14. URL Frequency Analysis")


# ==========================================
# CHART 15: EXCLAMATION COUNT
# ==========================================

plt.figure(figsize=(7, 5))
sns.boxplot(data=data, x="label", y="exclamation_count")
save_chart("15. Exclamation Mark Analysis")


# ==========================================
# CHART 16: QUESTION MARK COUNT
# ==========================================

plt.figure(figsize=(7, 5))
sns.boxplot(data=data, x="label", y="question_count")
save_chart("16. Question Mark Analysis")


# ==========================================
# CHART 17: MESSAGE LENGTH VS WORD COUNT
# ==========================================

plt.figure(figsize=(8, 5))
sns.scatterplot(
    data=data,
    x="word_count",
    y="char_length",
    hue="label",
    alpha=0.5
)
save_chart("17. Message Length vs Word Count")


# ==========================================
# CHART 18: LENGTH CATEGORY
# ==========================================

plt.figure(figsize=(8, 5))
sns.countplot(
    data=data,
    x="length_category",
    hue="label"
)
plt.xticks(rotation=20)
save_chart("18. Message Length Categories")


# ==========================================
# CHART 19: SENTENCE COUNT
# ==========================================

plt.figure(figsize=(8, 5))
sns.boxplot(data=data, x="label", y="sentence_count")
save_chart("19. Sentence Count Analysis")


# ==========================================
# CHART 20: TOP 15 COMMON WORDS
# ==========================================

count_vectorizer = CountVectorizer(
    stop_words="english",
    max_features=15
)

word_matrix = count_vectorizer.fit_transform(data["message"])

word_frequency = np.asarray(
    word_matrix.sum(axis=0)
).flatten()

words = count_vectorizer.get_feature_names_out()

top_words = pd.Series(
    word_frequency,
    index=words
).sort_values(ascending=True)

plt.figure(figsize=(9, 6))
top_words.plot(kind="barh")
plt.xlabel("Frequency")
save_chart("20. Top 15 Common Words")


# ==========================================
# CHART 21: TOP SPAM WORDS
# ==========================================

spam_text = data[data["label"] == "spam"]["message"]

spam_vectorizer = CountVectorizer(
    stop_words="english",
    max_features=15
)

spam_matrix = spam_vectorizer.fit_transform(spam_text)

spam_frequency = np.asarray(
    spam_matrix.sum(axis=0)
).flatten()

spam_words = spam_vectorizer.get_feature_names_out()

spam_top = pd.Series(
    spam_frequency,
    index=spam_words
).sort_values()

plt.figure(figsize=(9, 6))
spam_top.plot(kind="barh")
plt.xlabel("Frequency")
save_chart("21. Top 15 Spam Words")


# ==========================================
# CHART 22: TOP HAM WORDS
# ==========================================

ham_text = data[data["label"] == "ham"]["message"]

ham_vectorizer = CountVectorizer(
    stop_words="english",
    max_features=15
)

ham_matrix = ham_vectorizer.fit_transform(ham_text)

ham_frequency = np.asarray(
    ham_matrix.sum(axis=0)
).flatten()

ham_words = ham_vectorizer.get_feature_names_out()

ham_top = pd.Series(
    ham_frequency,
    index=ham_words
).sort_values()

plt.figure(figsize=(9, 6))
ham_top.plot(kind="barh")
plt.xlabel("Frequency")
save_chart("22. Top 15 Ham Words")


# ==========================================
# CHART 23: CONFUSION MATRIX
# ==========================================

cm = confusion_matrix(y_test, y_pred)

plt.figure(figsize=(7, 5))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Ham", "Spam"],
    yticklabels=["Ham", "Spam"]
)
plt.xlabel("Predicted")
plt.ylabel("Actual")
save_chart("23. Confusion Matrix")


# ==========================================
# CHART 24: NORMALIZED CONFUSION MATRIX
# ==========================================

cm_normalized = confusion_matrix(
    y_test, y_pred, normalize="true"
)

plt.figure(figsize=(7, 5))
sns.heatmap(
    cm_normalized,
    annot=True,
    fmt=".2f",
    cmap="Greens",
    xticklabels=["Ham", "Spam"],
    yticklabels=["Ham", "Spam"]
)
plt.xlabel("Predicted")
plt.ylabel("Actual")
save_chart("24. Normalized Confusion Matrix")


# ==========================================
# CHART 25: MODEL PERFORMANCE
# ==========================================

metrics = pd.DataFrame({
    "Metric": ["Accuracy", "Precision", "Recall", "F1 Score"],
    "Score": [accuracy, precision, recall, f1]
})

plt.figure(figsize=(8, 5))
sns.barplot(data=metrics, x="Metric", y="Score")
plt.ylim(0, 1.05)
save_chart("25. Model Performance Metrics")


# ==========================================
# CHART 26: PRECISION RECALL F1
# ==========================================

report = classification_report(
    y_test,
    y_pred,
    output_dict=True,
    zero_division=0
)

report_df = pd.DataFrame({
    "Metric": ["Precision", "Recall", "F1 Score"],
    "Ham": [
        report["0"]["precision"],
        report["0"]["recall"],
        report["0"]["f1-score"]
    ],
    "Spam": [
        report["1"]["precision"],
        report["1"]["recall"],
        report["1"]["f1-score"]
    ]
})

plt.figure(figsize=(8, 5))
report_df.set_index("Metric").plot(kind="bar")
plt.ylim(0, 1.05)
plt.ylabel("Score")
plt.tight_layout()
chart_number += 1
plt.savefig(
    f"spam_charts/chart_{chart_number:02d}.png",
    dpi=150,
    bbox_inches="tight"
)
plt.close()
print("Saved: chart_26.png")


# ==========================================
# CHART 27: ROC CURVE
# ==========================================

fpr, tpr, thresholds = roc_curve(
    y_test, y_probability
)

roc_auc = auc(fpr, tpr)

plt.figure(figsize=(7, 5))
plt.plot(
    fpr, tpr,
    label=f"ROC AUC = {roc_auc:.3f}"
)
plt.plot([0, 1], [0, 1], linestyle="--")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.legend()
save_chart("27. ROC Curve")


# ==========================================
# CHART 28: PRECISION RECALL CURVE
# ==========================================

pr, rc, thresholds = precision_recall_curve(
    y_test, y_probability
)

plt.figure(figsize=(7, 5))
plt.plot(rc, pr)
plt.xlabel("Recall")
plt.ylabel("Precision")
save_chart("28. Precision Recall Curve")


# ==========================================
# CHART 29: PREDICTED PROBABILITY
# ==========================================

plt.figure(figsize=(8, 5))

probability_df = pd.DataFrame({
    "Spam Probability": y_probability,
    "Actual Label": y_test.map({
        0: "Ham",
        1: "Spam"
    }).values
})

sns.histplot(
    data=probability_df,
    x="Spam Probability",
    hue="Actual Label",
    bins=30,
    kde=True,
    element="step"
)

save_chart("29. Spam Prediction Probability")


# ==========================================
# CHART 30: CORRECT VS WRONG PREDICTIONS
# ==========================================

correct = (y_test.values == y_pred)

prediction_result = pd.Series(
    correct
).map({
    True: "Correct",
    False: "Incorrect"
}).value_counts()

plt.figure(figsize=(7, 5))
prediction_result.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)
plt.ylabel("")
save_chart("30. Correct vs Incorrect Predictions")


# ==========================================
# FINAL OUTPUT
# ==========================================

print("\n" + "=" * 50)
print("SMS SPAM DETECTION - COMPLETED")
print("=" * 50)

print("Total Charts Generated:", chart_number)
print("Chart Folder: spam_charts")
print("Model: Multinomial Naive Bayes")
print("Accuracy:", round(accuracy * 100, 2), "%")
print("ROC AUC:", round(roc_auc, 4))

# ==========================================
# CUSTOM SMS PREDICTION
# ==========================================

print("\nSMS SPAM DETECTION SYSTEM")

while True:

    message = input(
        "\nEnter SMS Message (type exit to stop): "
    )

    if message.strip().lower() == "exit":
        print("Program Terminated.")
        break

    message_vector = vectorizer.transform([message])

    prediction = model.predict(message_vector)[0]

    probabilities = model.predict_proba(
        message_vector
    )[0]

    print("\nPrediction Result:")

    if prediction == 1:
        print("SPAM MESSAGE")
    else:
        print("HAM (NOT SPAM)")

    print(
        "Ham Probability:",
        round(probabilities[0] * 100, 2), "%"
    )

    print(
        "Spam Probability:",
        round(probabilities[1] * 100, 2), "%"
    )

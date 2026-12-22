
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load dataset
df = pd.read_csv("cybersecurity_intrusion_data.csv")

# Create output folder
os.makedirs("Cybersecurity_Charts", exist_ok=True)

sns.set_theme(style="whitegrid")

# 1. Attack Detection Distribution - Pie Chart
counts = df["attack_detected"].value_counts().reindex(
    [0, 1], fill_value=0
)

plt.figure(figsize=(7, 5))
plt.pie(
    counts.values,
    labels=["Normal", "Attack"],
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Attack Detection Distribution")
plt.savefig("Cybersecurity_Charts/chart1_attack_distribution.png")
plt.show()
plt.close()

# 2. Network Protocol Distribution - Bar Chart
plt.figure(figsize=(8, 5))
sns.countplot(data=df, x="protocol_type")
plt.title("Network Protocol Distribution")
plt.xlabel("Protocol Type")
plt.ylabel("Number of Records")
plt.tight_layout()
plt.savefig("Cybersecurity_Charts/chart2_protocol_distribution.png")
plt.show()
plt.close()

# 3. Login Attempts Distribution - Histogram
plt.figure(figsize=(8, 5))
sns.histplot(df["login_attempts"].dropna(), bins=20, kde=True)
plt.title("Login Attempts Distribution")
plt.xlabel("Login Attempts")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("Cybersecurity_Charts/chart3_login_attempts.png")
plt.show()
plt.close()

# 4. IP Reputation Score by Attack Status - Box Plot
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="attack_detected", y="ip_reputation_score")
plt.title("IP Reputation Score by Attack Status")
plt.xlabel("Attack Detected (0 = Normal, 1 = Attack)")
plt.ylabel("IP Reputation Score")
plt.tight_layout()
plt.savefig("Cybersecurity_Charts/chart4_ip_reputation.png")
plt.show()
plt.close()

# 5. Numerical Feature Correlation - Heatmap
numeric_df = df.select_dtypes(include="number")

plt.figure(figsize=(10, 7))
sns.heatmap(
    numeric_df.corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)
plt.title("Cybersecurity Feature Correlation")
plt.tight_layout()
plt.savefig("Cybersecurity_Charts/chart5_correlation_heatmap.png")
plt.show()
plt.close()

print("Successfully generated all 5 charts!")
print("Check the Cybersecurity_Charts folder.")

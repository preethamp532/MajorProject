import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    precision_recall_curve,
    f1_score,
    auc
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

# =========================
# 1️⃣ Load and preprocess dataset
# =========================
df = pd.read_csv("heart.csv")  # Change file name if needed
X = df.drop("target", axis=1)
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# =========================
# 2️⃣ Define models
# =========================
models = {
    "RandomForest": RandomForestClassifier(random_state=42),
    "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42),
    "SVM": SVC(kernel="rbf", probability=True, random_state=42),
    "KNN": KNeighborsClassifier(n_neighbors=5),
    "DecisionTree": DecisionTreeClassifier(random_state=42)
}

# =========================
# 3️⃣ Train, Evaluate, Save
# =========================
results = {}

for name, model in models.items():
    print(f"\n=== Training {name} ===")
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    results[name] = {"accuracy": acc, "f1": f1}

    print(f"Accuracy: {acc:.4f} | F1 Score: {f1:.4f}")
    print("Classification Report:\n", classification_report(y_test, y_pred))

    # -------------------------
    # Save trained model
    # -------------------------
    joblib.dump(model, f"{name}_model.pkl")
    print(f"✅ Saved model as {name}_model.pkl")

    # -------------------------
    # Confusion Matrix
    # -------------------------
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False)
    plt.title(f"{name} - Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.tight_layout()
    plt.savefig(f"{name}_confusion_matrix.png")
    plt.close()
    print(f"✅ Saved confusion matrix as {name}_confusion_matrix.png")

    # -------------------------
    # F1 Curve (Precision-Recall Curve)
    # -------------------------
    precision, recall, thresholds = precision_recall_curve(y_test, y_prob)
    f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)
    plt.figure(figsize=(6, 4))
    plt.plot(thresholds, f1_scores[:-1], color='darkorange')
    plt.title(f"{name} - F1 Score Curve")
    plt.xlabel("Threshold")
    plt.ylabel("F1 Score")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{name}_f1_curve.png")
    plt.close()
    print(f"✅ Saved F1 curve as {name}_f1_curve.png")

# =========================
# 4️⃣ Summary of all models
# =========================
print("\n=== Model Performance Summary ===")
summary_df = pd.DataFrame(results).T
print(summary_df)

# Save summary as CSV
summary_df.to_csv("model_performance_summary.csv")
print("\n✅ Saved model performance summary as model_performance_summary.csv")

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    precision_recall_curve,
    f1_score,
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

# =========================
# 1️⃣ Load and preprocess dataset
# =========================
df = pd.read_csv("heart.csv")

# Identify feature types
# Numerical features (to be scaled)
numerical_features = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak']
# Categorical features (to be One-Hot Encoded)
categorical_features = ['sex', 'cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']

X = df.drop("target", axis=1)
y = df["target"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Create preprocessing pipeline using ColumnTransformer
preprocessor = ColumnTransformer(
    transformers=[
        # Apply standard scaling to numerical features
        ('num', StandardScaler(), numerical_features),
        # Apply one-hot encoding to categorical features, ignoring one category to avoid multicollinearity
        ('cat', OneHotEncoder(handle_unknown='ignore', drop='first'), categorical_features)
    ],
    remainder='passthrough'  # Keep other columns (if any, though none are expected here)
)

# =========================
# 2️⃣ Define models and pipelines with hyperparameter search (GridSearchCV)
# =========================

# Define a list of models to train
models = {
    "LogisticRegression": (
        LogisticRegression(max_iter=1000, random_state=42),
        {'model__C': [0.01, 0.1, 1, 10, 100], 'model__solver': ['liblinear', 'lbfgs']}
    ),
    "DecisionTree": (
        DecisionTreeClassifier(random_state=42),
        {'model__max_depth': [3, 5, 7, 9], 'model__min_samples_leaf': [1, 5, 10]}
    ),
    "RandomForest": (
        RandomForestClassifier(random_state=42),
        {'model__n_estimators': [50, 100, 200], 'model__max_depth': [5, 10, None]}
    ),
    "SVM": (
        SVC(probability=True, random_state=42),
        {'model__C': [0.1, 1, 10], 'model__kernel': ['linear', 'rbf']}
    ),
    "KNN": (
        KNeighborsClassifier(),
        # Key Change: Use only ODD values for n_neighbors to prevent ties, ensuring stable confidence scores.
        {'model__n_neighbors': [3, 5, 7, 9, 11, 13, 15], 'model__weights': ['uniform', 'distance']}
    )
}

results = {}
best_estimators = {}

print("Starting model training and hyperparameter tuning...")

for name, (model, param_grid) in models.items():
    print(f"\n--- Training {name} ---")

    # Create a pipeline: Preprocessing -> Model
    pipe = Pipeline(steps=[('preprocessor', preprocessor),
                           ('model', model)])

    # Use GridSearchCV for hyperparameter tuning
    # This finds the best parameters and retrains the model on the whole training set
    grid_search = GridSearchCV(pipe, param_grid, cv=5, scoring='f1', n_jobs=-1, verbose=1)
    grid_search.fit(X_train, y_train)

    best_model = grid_search.best_estimator_
    best_estimators[name] = best_model

    # Prediction on test set
    y_pred = best_model.predict(X_test)
    # The probability extraction is correct for all models, including the fixed KNN
    y_prob = best_model.predict_proba(X_test)[:, 1] if hasattr(best_model, "predict_proba") else (best_model.decision_function(X_test) > 0.5).astype(int)

    # Evaluate
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)

    results[name] = {
        'accuracy': accuracy,
        'f1_score': f1,
        'best_params': grid_search.best_params_
    }

    print(f"✅ Best Parameters: {grid_search.best_params_}")
    print(f"✅ Test Accuracy: {accuracy:.4f}")
    print(f"✅ Test F1 Score: {f1:.4f}")

    # -------------------------
    # Save model and results
    # -------------------------
    joblib.dump(best_model, f"{name}_model.pkl")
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

# =========================
# 3️⃣ Summary of Results
# =========================
print("\n" + "="*50)
print("             FINAL MODEL ACCURACY SUMMARY")
print("="*50)
for name, res in results.items():
    print(f"Model: {name:<20} | Accuracy: {res['accuracy']:.4f} | F1 Score: {res['f1_score']:.4f}")
print("="*50)
print("Training complete. Models and confusion matrices saved.")
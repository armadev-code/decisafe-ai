from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "audio_features_v3.csv"
MODEL_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

FEATURE_COLUMNS = df.columns.drop(
    ["class", "fold", "fsID", "file_name"]
)

# Split dataset
train_df = df[df["fold"] <= 8]
test_df = df[df["fold"] >= 9]

# Prevent source recording leakage
overlapping_ids = set(train_df["fsID"]) & set(test_df["fsID"])

train_df = train_df[
    ~train_df["fsID"].isin(overlapping_ids)
].copy()

X_train = train_df[FEATURE_COLUMNS]
y_train = train_df["class"]

X_test = test_df[FEATURE_COLUMNS]
y_test = test_df["class"]

# Create optimized model
model = make_pipeline(
    StandardScaler(),
    SVC(
        kernel="rbf",
        C=10,
        gamma=0.001,
        class_weight="balanced"
    )
)

# Train final model
print("Training final SVM model...")

model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
macro_f1 = f1_score(y_test, y_pred, average="macro")

print(f"\nAccuracy: {accuracy:.4f}")
print(f"Macro F1: {macro_f1:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, digits=4))

# Save trained model
joblib.dump(
    model,
    MODEL_DIR / "decisafe_svm_v2.joblib"
)

# Save evaluation results
report = classification_report(
    y_test,
    y_pred,
    output_dict=True
)

pd.DataFrame(report).transpose().to_csv(
    RESULTS_DIR / "final_model_report_v2.csv"
)

print("\nModel successfully saved.")
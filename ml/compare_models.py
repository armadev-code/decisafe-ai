from pathlib import Path

import pandas as pd

from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier
)
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold, cross_validate

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "audio_features_v2.csv"


df = pd.read_csv(DATA_PATH)

FEATURE_COLUMNS = df.columns.drop(
    ["class", "fold", "fsID", "file_name"]
)

train_df = df[df["fold"] <= 8]
test_df = df[df["fold"] >= 9]

# Prevent source recording leakage
overlapping_ids = set(train_df["fsID"]) & set(test_df["fsID"])

train_df = train_df[
    ~train_df["fsID"].isin(overlapping_ids)
].copy()

X_train = train_df[FEATURE_COLUMNS]
y_train = train_df["class"]

groups = train_df["fsID"]



models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    ),

    "SVM": make_pipeline(
        StandardScaler(),
        SVC(
            kernel="rbf",
            C=10,
            class_weight="balanced"
        )
    )
}


cv = GroupKFold(n_splits=5)

results = []

for name, model in models.items():

    print(f"\nEvaluating {name}...")

    scores = cross_validate(
        model,
        X_train,
        y_train,
        groups=groups,
        cv=cv,
        scoring=["accuracy", "f1_macro"]
    )

    results.append({
        "Model": name,
        "Accuracy": scores["test_accuracy"].mean(),
        "Macro F1": scores["test_f1_macro"].mean(),
        "F1 Std": scores["test_f1_macro"].std()
    })

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro F1",
    ascending=False
)

print("\nModel Comparison:")
print(results_df.round(4).to_string(index=False))

results_dir = BASE_DIR / "results"
results_dir.mkdir(exist_ok=True)

results_df.to_csv(
    results_dir / "model_comparison_v2.csv",
    index=False
)
from pathlib import Path

import pandas as pd

from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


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

# Create SVM pipeline
pipeline = make_pipeline(
    StandardScaler(),
    SVC(
        kernel="rbf",
        class_weight="balanced"
    )
)

# Define parameter combinations
param_grid = {
    "svc__C": [1, 10, 50, 100],
    "svc__gamma": ["scale", 0.001, 0.01, 0.1]
}

# Group-based cross-validation
cv = GroupKFold(n_splits=5)

# Search for the best parameters
grid_search = GridSearchCV(
    estimator=pipeline,
    param_grid=param_grid,
    scoring="f1_macro",
    cv=cv,
    n_jobs=2,
    verbose=2
)

print("Starting SVM optimization...")

grid_search.fit(
    X_train,
    y_train,
    groups=groups
)

print("\nBest parameters:")
print(grid_search.best_params_)

print("\nBest Macro F1:")
print(grid_search.best_score_)

# Save optimization results
results_dir = BASE_DIR / "results"
results_dir.mkdir(exist_ok=True)

results = pd.DataFrame(grid_search.cv_results_)

results.to_csv(
    results_dir / "svm_optimization.csv",
    index=False
)
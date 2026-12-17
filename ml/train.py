from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "audio_features.csv"

df = pd.read_csv(DATA_PATH)

FEATURE_COLUMNS = df.columns.drop(
    ["class", "fold", "fsID", "file_name"]
)

train_df = df[df["fold"] <= 8]
test_df = df[df["fold"] >= 9]

# Prevent source recording leakage between training and test sets
overlapping_ids = set(train_df["fsID"]) & set(test_df["fsID"])

train_df = train_df[
    ~train_df["fsID"].isin(overlapping_ids)
].copy()

X_train = train_df[FEATURE_COLUMNS]
y_train = train_df["class"]

X_test = test_df[FEATURE_COLUMNS]
y_test = test_df["class"]

print("Training data:", X_train.shape)
print("Test data:", X_test.shape)

print("\nTraining classes:")
print(y_train.value_counts())

print("\nTest classes:")
print(y_test.value_counts())

overlap = set(train_df["fsID"]) & set(test_df["fsID"])

print("\nOverlapping source recordings:", len(overlap))



# Initialize the Random Forest classifier
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

# Train the model
print("\nTraining the model...")

model.fit(X_train, y_train)

print("Training completed.")

# Predict sound classes
y_pred = model.predict(X_test)

# Evaluate model performance
accuracy = accuracy_score(y_test, y_pred)

print(f"\nAccuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, digits=4))


# Create the confusion matrix
fig, ax = plt.subplots(figsize=(12, 9))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_pred,
    display_labels=model.classes_,
    cmap="Blues",
    xticks_rotation=45,
    ax=ax
)

ax.set_title("DeciSafe AI - Random Forest Confusion Matrix")

plt.tight_layout()

# Save the confusion matrix
results_dir = BASE_DIR / "results"
results_dir.mkdir(exist_ok=True)

plt.savefig(
    results_dir / "random_forest_confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
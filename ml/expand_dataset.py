from pathlib import Path

import librosa
import numpy as np
import pandas as pd

from extract_features import extract_features


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K"
PROCESSED_PATH = BASE_DIR / "data" / "processed"

# Load existing features
existing_df = pd.read_csv(
    PROCESSED_PATH / "audio_features_v2.csv"
)

# Load original dataset metadata
metadata = pd.read_csv(
    DATA_PATH / "metadata" / "UrbanSound8K.csv"
)

# Select additional sound classes
new_classes = ["dog_bark", "gun_shot"]

new_df = metadata[
    metadata["class"].isin(new_classes)
].reset_index(drop=True)

print("Existing samples:", len(existing_df))
print("New samples:", len(new_df))

feature_columns = existing_df.columns.drop(
    ["class", "fold", "fsID", "file_name"]
)

feature_list = []

# Extract features from additional audio files
for index, row in new_df.iterrows():

    file_path = (
        DATA_PATH
        / "audio"
        / f"fold{row['fold']}"
        / row["slice_file_name"]
    )

    audio, sample_rate = librosa.load(
        file_path,
        sr=22050,
        mono=True
    )

    features = extract_features(audio, sample_rate)

    if len(features) != len(feature_columns):
        raise ValueError(f"Invalid feature count: {file_path}")

    if not np.isfinite(features).all():
        raise ValueError(f"Invalid features: {file_path}")

    feature_list.append(features)

    if (index + 1) % 100 == 0:
        print(f"Processed {index + 1}/{len(new_df)} files")

# Create additional feature dataframe
new_features_df = pd.DataFrame(
    feature_list,
    columns=feature_columns
)

new_features_df["class"] = new_df["class"]
new_features_df["fold"] = new_df["fold"]
new_features_df["fsID"] = new_df["fsID"]
new_features_df["file_name"] = new_df["slice_file_name"]

# Combine existing and additional features
combined_df = pd.concat(
    [existing_df, new_features_df],
    ignore_index=True
)

# Validate combined dataset
if combined_df["file_name"].duplicated().any():
    raise ValueError("Duplicate audio files detected.")

if len(combined_df) != len(metadata):
    raise ValueError("Unexpected dataset size.")

# Save expanded dataset
combined_df.to_csv(
    PROCESSED_PATH / "audio_features_v3.csv",
    index=False
)

print("\nDataset expansion completed.")
print("Dataset shape:", combined_df.shape)

print("\nClass distribution:")
print(combined_df["class"].value_counts())
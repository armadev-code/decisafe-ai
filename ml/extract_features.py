from pathlib import Path

import librosa
import numpy as np
import pandas as pd


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K" / "audio"
CSV_PATH = BASE_DIR / "data" / "processed" / "urbansound_filtered.csv"


# Extract acoustic features
def extract_features(audio, sample_rate):

    # Mel-frequency cepstral coefficients
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=20
    )

    # Temporal features
    delta = librosa.feature.delta(
        mfcc,
        order=1,
        mode="nearest"
    )

    delta2 = librosa.feature.delta(
        mfcc,
        order=2,
        mode="nearest"
    )

    # Energy features
    rms = librosa.feature.rms(y=audio)

    zcr = librosa.feature.zero_crossing_rate(y=audio)

    # Spectral features
    centroid = librosa.feature.spectral_centroid(
        y=audio,
        sr=sample_rate
    )

    bandwidth = librosa.feature.spectral_bandwidth(
        y=audio,
        sr=sample_rate
    )

    rolloff = librosa.feature.spectral_rolloff(
        y=audio,
        sr=sample_rate
    )

    contrast = librosa.feature.spectral_contrast(
        y=audio,
        sr=sample_rate
    )

    flatness = librosa.feature.spectral_flatness(
        y=audio
    )

    # Combine all 106 features
    features = np.concatenate([
        np.mean(mfcc, axis=1),
        np.std(mfcc, axis=1),
        np.std(delta, axis=1),
        np.std(delta2, axis=1),
        np.mean(contrast, axis=1),
        np.std(contrast, axis=1),
        [
            np.mean(rms),
            np.std(rms),
            np.mean(zcr),
            np.std(zcr),
            np.mean(centroid),
            np.std(centroid),
            np.mean(bandwidth),
            np.std(bandwidth),
            np.mean(rolloff),
            np.std(rolloff),
            np.mean(flatness),
            np.std(flatness)
        ]
    ])

    return features


if __name__ == "__main__":

    # Load filtered dataset
    df = pd.read_csv(CSV_PATH)

    output_path = (
        BASE_DIR / "data" / "processed" / "audio_features_v2.csv"
    )

    feature_list = []

    # Process audio files
    for index, row in df.iterrows():

        file_path = (
            AUDIO_PATH
            / f"fold{row['fold']}"
            / row["slice_file_name"]
        )

        audio, sample_rate = librosa.load(
            file_path,
            sr=22050,
            mono=True
        )

        features = extract_features(audio, sample_rate)

        # Validate extracted features
        if len(features) != 106:
            raise ValueError(f"Invalid feature count: {file_path}")

        if not np.isfinite(features).all():
            raise ValueError(f"Invalid features: {file_path}")

        feature_list.append(features)

        # Display progress
        if (index + 1) % 100 == 0:
            print(f"Processed {index + 1}/{len(df)} files")

    # Define feature column names
    feature_columns = [
        f"mfcc_mean_{i}" for i in range(1, 21)
    ] + [
        f"mfcc_std_{i}" for i in range(1, 21)
    ] + [
        f"delta_std_{i}" for i in range(1, 21)
    ] + [
        f"delta2_std_{i}" for i in range(1, 21)
    ] + [
        f"contrast_mean_{i}" for i in range(1, 8)
    ] + [
        f"contrast_std_{i}" for i in range(1, 8)
    ] + [
        "rms_mean",
        "rms_std",
        "zcr_mean",
        "zcr_std",
        "centroid_mean",
        "centroid_std",
        "bandwidth_mean",
        "bandwidth_std",
        "rolloff_mean",
        "rolloff_std",
        "flatness_mean",
        "flatness_std"
    ]

    # Create feature dataframe
    features_df = pd.DataFrame(
        feature_list,
        columns=feature_columns
    )

    # Add metadata
    features_df["class"] = df["class"]
    features_df["fold"] = df["fold"]
    features_df["fsID"] = df["fsID"]
    features_df["file_name"] = df["slice_file_name"]

    # Save extracted features
    features_df.to_csv(output_path, index=False)

    print("\nFeature extraction completed.")
    print("Dataset shape:", features_df.shape)
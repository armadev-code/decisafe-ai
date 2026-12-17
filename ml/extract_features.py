from pathlib import Path

import librosa
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K" / "audio"
CSV_PATH = BASE_DIR / "data" / "processed" / "urbansound_filtered.csv"

df = pd.read_csv(CSV_PATH)





def extract_features(audio, sample_rate):
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=20
    )

    rms = librosa.feature.rms(y=audio)

    zcr = librosa.feature.zero_crossing_rate(y=audio)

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

    features = np.concatenate([
        np.mean(mfcc, axis=1),
        np.std(mfcc, axis=1),
        [
            np.mean(rms),
            np.mean(zcr),
            np.mean(centroid),
            np.mean(bandwidth),
            np.mean(rolloff)
        ]
    ])

    return features




if __name__ == "__main__":

    output_path = BASE_DIR / "data" / "processed" / "audio_features.csv"

    feature_list = []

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

        if not np.isfinite(features).all():
            raise ValueError(f"Invalid features: {file_path}")

        feature_list.append(features)

        if (index + 1) % 100 == 0:
            print(f"Processed {index + 1}/{len(df)} files")

    feature_columns = [
        f"mfcc_mean_{i}" for i in range(1, 21)
    ] + [
        f"mfcc_std_{i}" for i in range(1, 21)
    ] + [
        "rms",
        "zcr",
        "spectral_centroid",
        "spectral_bandwidth",
        "spectral_rolloff"
    ]

    features_df = pd.DataFrame(
        feature_list,
        columns=feature_columns
    )

    features_df["class"] = df["class"]
    features_df["fold"] = df["fold"]
    features_df["fsID"] = df["fsID"]
    features_df["file_name"] = df["slice_file_name"]

    features_df.to_csv(output_path, index=False)

    print("\nFeature extraction completed.")
    print("Dataset shape:", features_df.shape)
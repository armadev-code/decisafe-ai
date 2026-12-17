from pathlib import Path
import argparse
import joblib
import librosa
import pandas as pd

if __package__:
    from .extract_features import extract_features
else:
    from extract_features import extract_features


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "decisafe_svm_v2.joblib"

AUDIO_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K" / "audio"

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_sound(file_path):

    # Load audio
    audio, sample_rate = librosa.load(
        file_path,
        sr=22050,
        mono=True
    )

    # Extract acoustic features
    features = extract_features(audio, sample_rate)

    # Match training feature names
    features_df = pd.DataFrame(
        [features],
        columns=model.feature_names_in_
    )

    # Predict sound class
    prediction = model.predict(features_df)

    return prediction[0]


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="DeciSafe AI sound classification"
    )

    parser.add_argument(
        "--file",
        type=Path,
        help="Path to an external audio file"
    )

    args = parser.parse_args()

    if args.file:

        if not args.file.is_file():
            parser.error("Audio file not found.")

        prediction = predict_sound(args.file)

        print("File:", args.file.name)
        print("Predicted class:", prediction)

    else:

        csv_path = (
            BASE_DIR / "data" / "processed" / "audio_features_v3.csv"
        )

        df = pd.read_csv(csv_path)

        sample = df[df["fold"] >= 9].sample(1).iloc[0]

        file_path = (
            AUDIO_PATH
            / f"fold{sample['fold']}"
            / sample["file_name"]
        )

        prediction = predict_sound(file_path)

        print("File:", sample["file_name"])
        print("Actual class:", sample["class"])
        print("Predicted class:", prediction)
        print("Correct:", prediction == sample["class"])
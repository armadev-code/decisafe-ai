from pathlib import Path

import pandas as pd

from predict import predict_sound


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K"

df = pd.read_csv(
    DATA_PATH / "metadata" / "UrbanSound8K.csv"
)

# Select unseen sound samples
unknown_samples = df[df["class"] == "dog_bark"].sample(
    n=5,
    random_state=42
)

for _, row in unknown_samples.iterrows():

    file_path = (
        DATA_PATH
        / "audio"
        / f"fold{row['fold']}"
        / row["slice_file_name"]
    )

    print("\n" + "=" * 40)
    print("File:", row["slice_file_name"])
    print("Actual class:", row["class"])

    prediction = predict_sound(file_path)

    print("Predicted class:", prediction)


    
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "UrbanSound8K"
OUTPUT_PATH = BASE_DIR / "data" / "processed"

SELECTED_CLASSES = [
    "children_playing",
    "air_conditioner",
    "street_music",
    "engine_idling",
    "jackhammer",
    "drilling",
    "siren",
    "car_horn"
]

df = pd.read_csv(DATA_PATH / "metadata" / "UrbanSound8K.csv")

filtered_df = df[df["class"].isin(SELECTED_CLASSES)].copy()

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

filtered_df.to_csv(
    OUTPUT_PATH / "urbansound_filtered.csv",
    index=False
)

print("Original dataset shape:", df.shape)
print("Filtered dataset shape:", filtered_df.shape)

print("\nSelected classes:")
print(filtered_df["class"].value_counts())

print("\nDataset successfully prepared.")
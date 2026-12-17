from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "UrbanSound8K"

df = pd.read_csv(DATA_PATH / "metadata" / "UrbanSound8K.csv")

print("Dataset shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

print("\nClass distribution:")
print(df["class"].value_counts())


print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

missing_files = 0

for row in df.itertuples():
    audio_path = DATA_PATH / "audio" / f"fold{row.fold}" / row.slice_file_name

    if not audio_path.exists():
        missing_files += 1

print("\nMissing audio files:", missing_files)
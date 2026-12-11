
import pandas as pd
from pathlib import Path
from collections import Counter

DATASET_DIR = Path("datasets/CIC-DDoS2019")

files = sorted(DATASET_DIR.rglob("*.csv"))

total_counts = Counter()

print(f"Found {len(files)} CSV files")

for file in files:

    print(f"\nProcessing: {file.name}")

    file_counts = Counter()

    try:
        for chunk in pd.read_csv(
            file,
            chunksize=200_000,
            usecols=lambda c: c.strip() == "Label",
            low_memory=False
        ):

            labels = chunk.iloc[:, 0].astype(str).str.strip()

            file_counts.update(labels.value_counts().to_dict())

        print("Labels:", dict(file_counts))
        total_counts.update(file_counts)

    except Exception as error:
        print(f"Error processing {file.name}: {error}")

print("\n========== TOTAL CLASS DISTRIBUTION ==========")

for label, count in total_counts.most_common():
    print(f"{label}: {count:,}")

print("\nTotal records:", f"{sum(total_counts.values()):,}")
print("\nDATASET ANALYSIS COMPLETE")


import pandas as pd
from pathlib import Path
from collections import Counter

DATASET_DIR = Path("datasets/CIC-DDoS2019")
OUTPUT_DIR = Path("datasets/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "cicddos_sample.csv"

CHUNK_SIZE = 100_000
BENIGN_LIMIT = 50_000
ATTACK_LIMIT = 8_000
RANDOM_SEED = 42

files = sorted(DATASET_DIR.rglob("*.csv"))

samples = {}
chunk_number = 0

print(f"Found {len(files)} CSV files")

for file in files:

    print(f"\nProcessing: {file.name}")

    try:

        for chunk in pd.read_csv(
            file,
            chunksize=CHUNK_SIZE,
            low_memory=False
        ):

            chunk_number += 1

            # Normalize column names
            chunk.columns = chunk.columns.str.strip()

            if "Label" not in chunk.columns:
                print("Skipping: Label column missing")
                continue

            chunk["Label"] = (
                chunk["Label"].astype(str).str.strip()
            )

            chunk = chunk.dropna(subset=["Label"])

            # Remove unnecessary identifiers
            drop_columns = [
                "Unnamed: 0",
                "Flow ID",
                "Source IP",
                "Destination IP",
                "Timestamp",
                "SimillarHTTP"
            ]

            chunk = chunk.drop(
                columns=drop_columns,
                errors="ignore"
            )

            # Preserve original file information
            chunk["source_file"] = file.name

            # Sample each label independently
            for label, group in chunk.groupby("Label"):

                limit = (
                    BENIGN_LIMIT
                    if label.upper() == "BENIGN"
                    else ATTACK_LIMIT
                )

                previous = samples.get(
                    label,
                    pd.DataFrame()
                )

                combined = pd.concat(
                    [previous, group],
                    ignore_index=True
                )

                if len(combined) > limit:

                    combined = combined.sample(
                        n=limit,
                        random_state=RANDOM_SEED + chunk_number
                    )

                samples[label] = combined

            print(
                f"Processed chunk {chunk_number}",
                end="\r"
            )

    except Exception as error:

        print(f"\nError in {file.name}: {error}")

print("\n\nCombining sampled records...")

if not samples:
    raise RuntimeError("No records were collected.")

final_data = pd.concat(
    samples.values(),
    ignore_index=True
)

# Shuffle records
final_data = final_data.sample(
    frac=1,
    random_state=RANDOM_SEED
).reset_index(drop=True)

# Save dataset
final_data.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n========== DATASET PREPARATION COMPLETE ==========")

print("\nLabel distribution:")

print(
    final_data["Label"].value_counts().to_string()
)

print("\nTotal records:", len(final_data))

print("\nDataset shape:", final_data.shape)

print("\nSaved to:", OUTPUT_FILE)

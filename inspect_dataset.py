
import pandas as pd
from pathlib import Path

DATA_DIR = Path("datasets/CIC-DDoS2019")

files = list(DATA_DIR.rglob("*.csv"))

print("Found CSV files:", len(files))

for file in files:

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("SIZE:", round(file.stat().st_size / (1024**2), 2), "MB")

    try:
        df = pd.read_csv(
            file,
            nrows=5,
            low_memory=False
        )

        print("\nCOLUMNS:")
        for column in df.columns:
            print("-", column)

        print("\nSAMPLE DATA:")
        print(df.head(2).to_string(index=False))

        label_columns = [
            col for col in df.columns
            if "label" in col.lower()
        ]

        for col in label_columns:
            print("\nLABEL COLUMN:", col)
            print(df[col].value_counts().to_dict())

    except Exception as e:
        print("ERROR:", e)

print("\nDATASET INSPECTION COMPLETE")


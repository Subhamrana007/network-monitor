
import pandas as pd
import numpy as np
from pathlib import Path

FILE = Path("datasets/processed/cicddos_sample.csv")

print("Loading processed dataset...")

df = pd.read_csv(FILE, low_memory=False)

print("\n========== DATASET OVERVIEW ==========")

print("Shape:", df.shape)
print("Memory usage:", round(df.memory_usage(deep=True).sum() / (1024**2), 2), "MB")

print("\n========== LABEL DISTRIBUTION ==========")

print(df["Label"].value_counts())

# Missing values
print("\n========== MISSING VALUES ==========")

missing = df.isnull().sum()

print(missing[missing > 0].sort_values(ascending=False))

# Infinite values
numeric_df = df.select_dtypes(include=np.number)

print("\n========== INFINITE VALUES ==========")

infinite = np.isinf(numeric_df).sum()

print(infinite[infinite > 0].sort_values(ascending=False))

# Duplicate rows
print("\n========== DUPLICATE RECORDS ==========")

print("Duplicates:", df.duplicated().sum())

# Non-numeric columns
print("\n========== NON-NUMERIC COLUMNS ==========")

print(df.select_dtypes(exclude=np.number).columns.tolist())

# Constant columns
print("\n========== CONSTANT COLUMNS ==========")

constant = [
    col for col in df.columns
    if df[col].nunique(dropna=False) <= 1
]

print(constant)

# Binary target distribution
df["target"] = (
    df["Label"].str.upper() != "BENIGN"
).astype(int)

print("\n========== BINARY CLASS DISTRIBUTION ==========")

print(df["target"].value_counts())

print("\n0 = BENIGN")
print("1 = ATTACK")

print("\nINSPECTION COMPLETE")

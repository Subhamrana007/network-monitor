
import pandas as pd
import numpy as np
import os

INPUT = "datasets/processed/cicddos_sample.csv"
OUTPUT = "datasets/processed/cicddos_cleaned.csv"

print("Loading dataset...")

df = pd.read_csv(INPUT)

print("Original shape:", df.shape)

# Create binary target
df["target"] = (
    df["Label"].astype(str).str.strip().str.upper() != "BENIGN"
).astype(int)

# Remove irrelevant identification columns
drop_columns = [
    "Unnamed: 0",
    "Flow ID",
    "Source IP",
    "Destination IP",
    "Timestamp",
    "SimillarHTTP",
    "Label",
    "source_file"
]

df.drop(
    columns=drop_columns,
    errors="ignore",
    inplace=True
)

# Keep only numeric features
for column in df.columns:
    if column != "target":
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

# Replace infinite values
df.replace(
    [np.inf, -np.inf],
    np.nan,
    inplace=True
)

# Remove completely empty columns
df.dropna(axis=1, how="all", inplace=True)

# Separate target
y = df["target"]
X = df.drop(columns=["target"])

# Fill missing values using median
X = X.fillna(X.median())

# Remove constant features
constant_columns = [
    col for col in X.columns
    if X[col].nunique() <= 1
]

X.drop(
    columns=constant_columns,
    inplace=True
)

# Recombine features and target
df = X.copy()
df["target"] = y

# Remove duplicate records
before = len(df)

df.drop_duplicates(inplace=True)

duplicates_removed = before - len(df)

# Save cleaned dataset
os.makedirs(
    "datasets/processed",
    exist_ok=True
)

df.to_csv(OUTPUT, index=False)

print("\n========== CLEANING COMPLETE ==========")

print("Final shape:", df.shape)

print("\nRemaining missing values:")
print(df.isnull().sum().sum())

print("\nRemaining infinite values:")
print(np.isinf(df.select_dtypes(include=np.number)).sum().sum())

print("\nDuplicates removed:", duplicates_removed)

print("\nRemoved constant columns:")
print(constant_columns)

print("\nTarget distribution:")
print(df["target"].value_counts())

print("\nSaved to:", OUTPUT)


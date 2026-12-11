
import pandas as pd
from sklearn.model_selection import train_test_split

INPUT = "datasets/processed/cicddos_cleaned.csv"

print("Loading cleaned dataset...")

df = pd.read_csv(INPUT)

# Separate features and target
X = df.drop(columns=["target"])
y = df["target"]

print("Dataset shape:", df.shape)
print("Features:", X.shape[1])

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\n========== DATASET SPLIT ==========")

print("Training features:", X_train.shape)
print("Testing features:", X_test.shape)

print("\nTraining distribution:")
print(y_train.value_counts())

print("\nTesting distribution:")
print(y_test.value_counts())

# Save datasets
X_train.to_csv(
    "datasets/processed/X_train.csv",
    index=False
)

X_test.to_csv(
    "datasets/processed/X_test.csv",
    index=False
)

y_train.to_csv(
    "datasets/processed/y_train.csv",
    index=False
)

y_test.to_csv(
    "datasets/processed/y_test.csv",
    index=False
)

print("\nAll datasets saved successfully!")

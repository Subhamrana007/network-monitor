import joblib
import pandas as pd

print("Loading trained model...")

model = joblib.load(
    "models/ddos_random_forest.pkl"
)

X_train = pd.read_csv(
    "datasets/processed/X_train.csv"
)

importance = pd.DataFrame({
    "Feature": X_train.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\n========== TOP 20 IMPORTANT FEATURES ==========")

print(importance.head(20).to_string(index=False))

# Save results
importance.to_csv(
    "models/feature_importance.csv",
    index=False
)

print("\nSaved to models/feature_importance.csv")

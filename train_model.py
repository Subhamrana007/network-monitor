from pathlib import Path
import time

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "datasets" / "processed"
MODEL_PATH = PROJECT_DIR / "models" / "ddos_random_forest.pkl"
CLASS_LABELS = [0, 1]
CLASS_NAMES = ["BENIGN", "ATTACK"]


def train_model(
    data_dir: Path = DATA_DIR,
    model_path: Path = MODEL_PATH,
) -> RandomForestClassifier:
    print("Loading training and testing data...")

    X_train = pd.read_csv(data_dir / "X_train.csv")
    X_test = pd.read_csv(data_dir / "X_test.csv")
    y_train_frame = pd.read_csv(data_dir / "y_train.csv")
    y_test_frame = pd.read_csv(data_dir / "y_test.csv")

    if y_train_frame.shape[1] != 1 or y_test_frame.shape[1] != 1:
        raise ValueError("Each target CSV must contain exactly one column.")

    y_train = y_train_frame.iloc[:, 0]
    y_test = y_test_frame.iloc[:, 0]

    if X_train.empty or X_test.empty or X_train.shape[1] == 0:
        raise ValueError("Training and testing features must not be empty.")
    if len(X_train) != len(y_train) or len(X_test) != len(y_test):
        raise ValueError("Feature and target row counts do not match.")
    if not X_train.columns.equals(X_test.columns):
        raise ValueError("Training and testing feature columns do not match.")
    if y_train.isna().any() or y_test.isna().any():
        raise ValueError("Target data contains missing labels.")
    if set(y_train.unique()) != set(CLASS_LABELS):
        raise ValueError("Training labels must contain both classes 0 and 1.")
    if not set(y_test.unique()).issubset(CLASS_LABELS):
        raise ValueError("Testing labels must be 0 or 1.")

    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))
    print("Features:", X_train.shape[1])

    print("\nInitializing Random Forest...")

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced",
    )

    print("\nTraining model...")
    start_time = time.time()
    model.fit(X_train, y_train)
    training_time = time.time() - start_time

    print(f"Training completed in {training_time:.2f} seconds")
    print("\nEvaluating model...")

    y_pred = model.predict(X_test)

    print("\n========== MODEL PERFORMANCE ==========")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(
        "Precision: "
        f"{precision_score(y_test, y_pred, pos_label=1, zero_division=0):.4f}"
    )
    print(
        "Recall:    "
        f"{recall_score(y_test, y_pred, pos_label=1, zero_division=0):.4f}"
    )
    print(
        "F1 Score:  "
        f"{f1_score(y_test, y_pred, pos_label=1, zero_division=0):.4f}"
    )

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred, labels=CLASS_LABELS))

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
            labels=CLASS_LABELS,
            target_names=CLASS_NAMES,
            zero_division=0,
        )
    )

    print("\nSaving trained model...")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

    return model


if __name__ == "__main__":
    train_model()

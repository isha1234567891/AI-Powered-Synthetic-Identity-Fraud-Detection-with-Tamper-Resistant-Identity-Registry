import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score
import os

DATA_PATH = "data/payslim.csv"
MODEL_PATH = "models/fraud_model.pkl"
FEATURE_NAMES_PATH = "models/feature_names.pkl"

# oldbalanceDest and newbalanceDest removed to avoid data leakage.
# type_risk removed — it was a rule-based shortcut that let the model cheat
# by directly encoding fraud-prone types instead of learning behavior.
# One-hot encoding of type is used instead so the model learns patterns per type.
TYPE_COLS = ["type_CASH_IN", "type_CASH_OUT", "type_DEBIT", "type_PAYMENT", "type_TRANSFER"]

FEATURE_COLS = [
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "balance_error",       # captures inconsistency in financial behavior
    "transaction_ratio",   # relative transaction size — large ratio is suspicious
] + TYPE_COLS


def load_data(path):
    print("Loading dataset...")
    df = pd.read_csv(path)
    print(f"Shape: {df.shape}")
    print(f"Fraud cases: {df['isFraud'].sum()} / {len(df)}")
    return df


def clean_data(df):
    # Remove rows where both origin balances are zero —
    # these create trivially detectable fraud patterns the model memorizes instead of learning
    df = df[~((df["oldbalanceOrg"] == 0) & (df["newbalanceOrig"] == 0))]
    print(f"After removing zero-balance rows: {df.shape}")
    return df


def balance_data(df):
    # Separate fraud and non-fraud
    fraud = df[df["isFraud"] == 1]
    non_fraud = df[df["isFraud"] == 0]

    # Undersample non-fraud to match fraud count —
    # prevents model from being biased toward always predicting non-fraud
    non_fraud_sampled = non_fraud.sample(n=len(fraud), random_state=42)

    # Combine and shuffle
    balanced = pd.concat([fraud, non_fraud_sampled]).sample(frac=1, random_state=42).reset_index(drop=True)
    print(f"Balanced dataset: {balanced.shape} | Fraud: {len(fraud)} | Non-fraud: {len(non_fraud_sampled)}")

    return balanced


def add_noise(df):
    # Small noise prevents the model from memorizing exact values in the balanced dataset
    # Noise is proportional (0.1%) so it doesn't distort the data meaningfully
    for col in ["amount", "oldbalanceOrg", "newbalanceOrig"]:
        df[col] = df[col] + np.random.normal(0, df[col].std() * 0.001, size=len(df))
        df[col] = df[col].clip(lower=0)
    return df


def engineer_features(df):
    # balance_error: captures inconsistency — legitimate txns should balance out
    df["balance_error"] = df["oldbalanceOrg"] - df["amount"] - df["newbalanceOrig"]

    # transaction_ratio: how large is this transaction relative to available balance
    # +1 avoids division by zero; high ratio is a fraud signal
    df["transaction_ratio"] = df["amount"] / (df["oldbalanceOrg"] + 1)

    # one-hot encode type — model learns per-type behavior instead of a hardcoded rule
    type_dummies = pd.get_dummies(df["type"], prefix="type")
    for col in TYPE_COLS:
        if col not in type_dummies.columns:
            type_dummies[col] = 0
    df = pd.concat([df, type_dummies[TYPE_COLS]], axis=1)

    return df


def prepare_data(df):
    df = engineer_features(df)

    # Drop rows with missing values if any
    df = df.dropna(subset=FEATURE_COLS + ["isFraud"])

    X = df[FEATURE_COLS]
    y = df["isFraud"]

    return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)


def train(X_train, y_train):
    print("\nTraining RandomForestClassifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced"  # handles fraud class imbalance without oversampling
    )
    model.fit(X_train, y_train)
    return model


def evaluate(model, X_test, y_test):
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\n--- Evaluation Metrics ---")
    print(f"Accuracy : {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall   : {recall_score(y_test, y_pred):.4f}")

    return y_prob


IDENTITY_PROFILES_PATH = "models/identity_profiles.pkl"


PROPAGATION_PROFILES_PATH = "models/propagation_profiles.pkl"


def build_propagation_profiles(df):
    """Precompute network-based fraud risk per user from the full dataset."""
    print("\nBuilding propagation profiles...")

    # fraud_history: user was directly involved in a fraud transaction
    # highest weight (0.5) — direct fraud involvement is the strongest signal
    fraud_history = df.groupby("nameOrig")["isFraud"].max().rename("fraud_history")

    # connection_risk: user sent money to a known fraud destination
    # fraud destinations are users who appear as nameOrig in fraud transactions
    fraud_users = set(df[df["isFraud"] == 1]["nameOrig"].unique())
    df["dest_is_fraud"] = df["nameDest"].isin(fraud_users).astype(int)
    connection_risk = df.groupby("nameOrig")["dest_is_fraud"].max().rename("connection_risk")

    # connection_count: how many times user transacted with fraud destinations
    # normalized 0-1 — more connections = higher indirect risk
    connection_count = df.groupby("nameOrig")["dest_is_fraud"].sum().rename("connection_count")
    connection_count = (connection_count - connection_count.min()) / (connection_count.max() - connection_count.min() + 1e-9)

    profiles = pd.concat([fraud_history, connection_risk, connection_count], axis=1).fillna(0)

    profiles["propagation_score"] = (
        0.5 * profiles["fraud_history"] +
        0.3 * profiles["connection_risk"] +
        0.2 * profiles["connection_count"]
    ).clip(0, 1)

    os.makedirs("models", exist_ok=True)
    joblib.dump(profiles["propagation_score"].to_dict(), PROPAGATION_PROFILES_PATH)
    print(f"Propagation profiles saved to {PROPAGATION_PROFILES_PATH} ({len(profiles)} users)")


def build_identity_profiles(df):
    """Compute per-user behavioral features from the full dataset and save profiles."""
    print("\nBuilding identity profiles...")

    profiles = pd.DataFrame()

    # Frequency: how many transactions a user makes — high frequency is suspicious
    profiles["freq"] = df.groupby("nameOrig")["amount"].transform("count")

    # Avg amount: users with consistently high amounts are riskier
    profiles["avg_amount"] = df.groupby("nameOrig")["amount"].transform("mean")

    # Velocity: average time gap between transactions — smaller gap = faster = riskier
    # We use step column; smaller std of step diff means bursts of activity
    step_std = df.groupby("nameOrig")["step"].transform("std").fillna(0)
    # Invert so that low std (fast bursts) = high velocity score
    profiles["velocity"] = 1 / (step_std + 1)

    # Keep one row per user
    profiles["nameOrig"] = df["nameOrig"]
    profiles = profiles.drop_duplicates(subset="nameOrig").set_index("nameOrig")

    # Normalize all features to 0-1
    for col in ["freq", "avg_amount", "velocity"]:
        col_min, col_max = profiles[col].min(), profiles[col].max()
        profiles[col] = (profiles[col] - col_min) / (col_max - col_min + 1e-9)

    # Weighted identity score
    profiles["identity_score"] = (
        0.5 * profiles["freq"] +
        0.3 * profiles["avg_amount"] +
        0.2 * profiles["velocity"]
    ).clip(0, 1)

    os.makedirs("models", exist_ok=True)
    joblib.dump(profiles["identity_score"].to_dict(), IDENTITY_PROFILES_PATH)
    print(f"Identity profiles saved to {IDENTITY_PROFILES_PATH} ({len(profiles)} users)")


def save_model(model):
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(FEATURE_COLS, FEATURE_NAMES_PATH)
    print(f"\nModel saved to {MODEL_PATH}")
    print(f"Feature names saved to {FEATURE_NAMES_PATH}")


if __name__ == "__main__":
    df = load_data(DATA_PATH)
    df = clean_data(df)                  # remove zero-balance rows only
    build_propagation_profiles(df)       # build on full 4M+ user dataset
    build_identity_profiles(df)          # build on full 4M+ user dataset
    df = balance_data(df)                # now balance for training
    df = add_noise(df)
    X_train, X_test, y_train, y_test = prepare_data(df)
    model = train(X_train, y_train)
    evaluate(model, X_test, y_test)
    save_model(model)

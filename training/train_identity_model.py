"""
Synthetic Identity Detection Model Training Script
Trains a Random Forest classifier on identity verification features
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report, confusion_matrix

# Configuration
DATA_PATH = "data/identity_dataset.csv"
MODEL_OUTPUT_PATH = "backend/models/identity_model.pkl"
FEATURE_NAMES_PATH = "backend/models/identity_feature_names.pkl"
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Feature columns
FEATURE_COLS = [
    "pan_name_match",
    "email_name_match", 
    "is_disposable_email",
    "combined_mismatch_score"
]

TARGET_COL = "label"


def load_data(path):
    """Load and validate dataset."""
    print(f"Loading dataset from: {path}")
    
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found at {path}")
    
    df = pd.read_csv(path)
    
    # Validate required columns
    required_cols = FEATURE_COLS + [TARGET_COL]
    missing_cols = set(required_cols) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    print(f"Dataset shape: {df.shape}")
    print(f"Features: {FEATURE_COLS}")
    print(f"Target distribution:\n{df[TARGET_COL].value_counts()}")
    
    return df


def prepare_data(df):
    """Prepare features and target for training."""
    print("\nPreparing data...")
    
    # Extract features and target
    X = df[FEATURE_COLS].copy()
    y = df[TARGET_COL].copy()
    
    # Handle missing values
    if X.isnull().any().any():
        print("Warning: Missing values detected. Filling with 0.")
        X = X.fillna(0)
    
    # Check for infinite values
    if np.isinf(X.values).any():
        print("Warning: Infinite values detected. Replacing with 0.")
        X = X.replace([np.inf, -np.inf], 0)
    
    print(f"Feature matrix shape: {X.shape}")
    print(f"Target shape: {y.shape}")
    
    return X, y


def train_model(X_train, y_train):
    """Train Random Forest classifier."""
    print("\nTraining Random Forest Classifier...")
    
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        class_weight="balanced"  # Handle class imbalance
    )
    
    model.fit(X_train, y_train)
    
    print("Training completed!")
    print(f"Number of trees: {model.n_estimators}")
    print(f"Number of features: {model.n_features_in_}")
    
    return model


def evaluate_model(model, X_test, y_test):
    """Evaluate model performance."""
    print("\n" + "="*60)
    print("MODEL EVALUATION")
    print("="*60)
    
    # Predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    # Metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    
    print(f"\nAccuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    
    # Classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    
    # Confusion matrix
    print("Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    
    # Feature importance
    print("\nFeature Importance:")
    feature_importance = sorted(
        zip(FEATURE_COLS, model.feature_importances_),
        key=lambda x: x[1],
        reverse=True
    )
    for feature, importance in feature_importance:
        print(f"  {feature:30s}: {importance:.4f}")
    
    return accuracy, precision, recall


def save_model(model, model_path, feature_names_path):
    """Save trained model and feature names."""
    print(f"\nSaving model to: {model_path}")
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    # Save model
    joblib.dump(model, model_path)
    
    # Save feature names
    joblib.dump(FEATURE_COLS, feature_names_path)
    
    # Verify save
    model_size = os.path.getsize(model_path) / (1024 * 1024)  # MB
    print(f"Model saved successfully! Size: {model_size:.2f} MB")
    print(f"Feature names saved to: {feature_names_path}")


def main():
    """Main training pipeline."""
    print("="*60)
    print("SYNTHETIC IDENTITY DETECTION MODEL TRAINING")
    print("="*60)
    
    try:
        # Load data
        df = load_data(DATA_PATH)
        
        # Prepare data
        X, y = prepare_data(df)
        
        # Split data
        print(f"\nSplitting data (test_size={TEST_SIZE})...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=y  # Maintain class distribution
        )
        print(f"Train set: {X_train.shape[0]} samples")
        print(f"Test set : {X_test.shape[0]} samples")
        
        # Train model
        model = train_model(X_train, y_train)
        
        # Evaluate model
        accuracy, precision, recall = evaluate_model(model, X_test, y_test)
        
        # Save model
        save_model(model, MODEL_OUTPUT_PATH, FEATURE_NAMES_PATH)
        
        print("\n" + "="*60)
        print("TRAINING COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"Final Metrics:")
        print(f"  Accuracy : {accuracy:.4f}")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall   : {recall:.4f}")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

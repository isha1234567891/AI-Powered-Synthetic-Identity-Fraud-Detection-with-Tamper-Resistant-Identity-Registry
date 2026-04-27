"""
Generate sample synthetic identity dataset for testing
"""

import pandas as pd
import numpy as np
import os

# Configuration
OUTPUT_PATH = "data/identity_dataset.csv"
NUM_SAMPLES = 1000
FRAUD_RATIO = 0.3  # 30% fraud cases

np.random.seed(42)


def generate_sample_data(n_samples, fraud_ratio):
    """Generate synthetic identity verification data."""
    
    n_fraud = int(n_samples * fraud_ratio)
    n_legit = n_samples - n_fraud
    
    data = []
    
    # Generate legitimate identities
    for _ in range(n_legit):
        data.append({
            'pan_name_match': np.random.choice([0, 1], p=[0.1, 0.9]),  # 90% match
            'email_name_match': np.random.choice([0, 1], p=[0.15, 0.85]),  # 85% match
            'is_disposable_email': np.random.choice([0, 1], p=[0.95, 0.05]),  # 5% disposable
            'combined_mismatch_score': np.random.uniform(0, 0.3),  # Low mismatch
            'label': 0  # Legitimate
        })
    
    # Generate fraudulent identities
    for _ in range(n_fraud):
        data.append({
            'pan_name_match': np.random.choice([0, 1], p=[0.7, 0.3]),  # 30% match
            'email_name_match': np.random.choice([0, 1], p=[0.6, 0.4]),  # 40% match
            'is_disposable_email': np.random.choice([0, 1], p=[0.4, 0.6]),  # 60% disposable
            'combined_mismatch_score': np.random.uniform(0.5, 1.0),  # High mismatch
            'label': 1  # Fraud
        })
    
    df = pd.DataFrame(data)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df


def main():
    print("Generating sample identity dataset...")
    
    # Generate data
    df = generate_sample_data(NUM_SAMPLES, FRAUD_RATIO)
    
    # Create directory if needed
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    
    # Save to CSV
    df.to_csv(OUTPUT_PATH, index=False)
    
    print(f"Dataset saved to: {OUTPUT_PATH}")
    print(f"   Total samples: {len(df)}")
    print(f"   Fraud cases: {df['label'].sum()} ({df['label'].mean()*100:.1f}%)")
    print(f"   Legitimate cases: {(df['label']==0).sum()} ({(df['label']==0).mean()*100:.1f}%)")
    print("\nSample data:")
    print(df.head(10))
    print("\nColumn statistics:")
    print(df.describe())


if __name__ == "__main__":
    main()

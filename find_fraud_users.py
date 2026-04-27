import pandas as pd
import joblib

# Load propagation profiles
profiles = joblib.load("models/propagation_profiles.pkl")

# Find users with high propagation scores
high_risk_users = [(user, score) for user, score in profiles.items() if score > 0.5]
medium_risk_users = [(user, score) for user, score in profiles.items() if 0.2 < score <= 0.5]

print("="*60)
print("HIGH RISK USERS (Propagation Score > 0.5):")
print("="*60)
for user, score in sorted(high_risk_users, key=lambda x: x[1], reverse=True)[:10]:
    print(f"{user}: {score:.4f}")

print("\n" + "="*60)
print("MEDIUM RISK USERS (Propagation Score 0.2-0.5):")
print("="*60)
for user, score in sorted(medium_risk_users, key=lambda x: x[1], reverse=True)[:10]:
    print(f"{user}: {score:.4f}")

print("\n" + "="*60)
print(f"Total users in profiles: {len(profiles)}")
print(f"Users with risk > 0: {len([s for s in profiles.values() if s > 0])}")
print(f"Users with risk = 1.0 (confirmed fraudsters): {len([s for s in profiles.values() if s == 1.0])}")

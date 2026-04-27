"""
Threshold Tuning Script for Face Verification
==============================================
Run this script AFTER placing reference images in face_data/ to find
the best similarity threshold for your specific users and dataset.

Usage:
    cd backend
    python tune_face_threshold.py

What it does:
  1. Loads all reference images from face_data/
  2. For every user, computes same-user similarity (GENUINE pairs)
  3. For every pair of different users, computes cross-user similarity (IMPOSTOR pairs)
  4. Prints a summary table
  5. Recommends a threshold based on your actual data

Genuine score  → high (aim for > 0.65)
Impostor score → low  (aim for < 0.50)
Best threshold → midpoint between the two
"""

import os
import sys
import itertools

# Make sure we can import from the backend directory
sys.path.insert(0, os.path.dirname(__file__))

# ── Try importing dependencies ─────────────────────────────────────────────────
try:
    import face_recognition
    import numpy as np
except ImportError as e:
    print(f"\n[ERROR] Missing dependency: {e}")
    print("Install with:")
    print("  pip install cmake")
    print("  pip install dlib")
    print("  pip install face_recognition numpy")
    sys.exit(1)

# ── Configuration ─────────────────────────────────────────────────────────────
FACE_DATA_DIR = os.path.join(os.path.dirname(__file__), "face_data")
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_embeddings_for_all_users():
    """Load face embeddings for every user in face_data/."""
    if not os.path.isdir(FACE_DATA_DIR):
        print(f"[ERROR] face_data/ directory not found at: {FACE_DATA_DIR}")
        sys.exit(1)

    all_users = {}

    user_dirs = [
        d for d in sorted(os.listdir(FACE_DATA_DIR))
        if os.path.isdir(os.path.join(FACE_DATA_DIR, d)) and not d.startswith(".")
    ]

    if not user_dirs:
        print("[ERROR] No user folders found in face_data/.")
        print("Create a folder per user, e.g.: face_data/USER_12345678/img1.jpg")
        sys.exit(1)

    print(f"\nFound {len(user_dirs)} user(s): {', '.join(user_dirs)}\n")

    for user_id in user_dirs:
        user_folder = os.path.join(FACE_DATA_DIR, user_id)
        image_files = [
            f for f in sorted(os.listdir(user_folder))
            if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS
        ]

        if not image_files:
            print(f"  [{user_id}] No images found — skipping")
            continue

        embeddings = []
        for fname in image_files:
            fpath = os.path.join(user_folder, fname)
            try:
                img = face_recognition.load_image_file(fpath)
                locs = face_recognition.face_locations(img, model="hog")
                if not locs:
                    print(f"  [{user_id}] {fname} — NO FACE DETECTED (skipped)")
                    continue
                encs = face_recognition.face_encodings(img, known_face_locations=locs)
                if encs:
                    embeddings.append((fname, np.array(encs[0])))
                    print(f"  [{user_id}] {fname} — embedding OK")
            except Exception as exc:
                print(f"  [{user_id}] {fname} — ERROR: {exc}")

        if embeddings:
            all_users[user_id] = embeddings

    return all_users


def cosine_similarity(a, b):
    """Cosine similarity between two 128-d vectors, clamped to [0, 1]."""
    norm_a, norm_b = np.linalg.norm(a), np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    sim = float(np.dot(a, b) / (norm_a * norm_b))
    return max(0.0, min(1.0, sim))


def compute_genuine_scores(user_embeddings):
    """All same-user pairs (genuine comparisons)."""
    scores = []
    for user_id, emb_list in user_embeddings.items():
        for (name_a, vec_a), (name_b, vec_b) in itertools.combinations(emb_list, 2):
            sim = cosine_similarity(vec_a, vec_b)
            scores.append({
                "type": "GENUINE",
                "user_a": user_id,
                "img_a": name_a,
                "user_b": user_id,
                "img_b": name_b,
                "similarity": round(sim, 4)
            })
    return scores


def compute_impostor_scores(user_embeddings):
    """All cross-user pairs (impostor comparisons)."""
    scores = []
    user_ids = list(user_embeddings.keys())
    for uid_a, uid_b in itertools.combinations(user_ids, 2):
        for (name_a, vec_a) in user_embeddings[uid_a]:
            for (name_b, vec_b) in user_embeddings[uid_b]:
                sim = cosine_similarity(vec_a, vec_b)
                scores.append({
                    "type": "IMPOSTOR",
                    "user_a": uid_a,
                    "img_a": name_a,
                    "user_b": uid_b,
                    "img_b": name_b,
                    "similarity": round(sim, 4)
                })
    return scores


def print_score_table(scores, label):
    """Pretty-print a table of comparison scores."""
    if not scores:
        print(f"  (no {label} pairs found)\n")
        return

    print(f"{'User A':<20} {'Img A':<12} {'User B':<20} {'Img B':<12} {'Similarity':>10}")
    print("-" * 80)
    for s in scores:
        print(
            f"{s['user_a']:<20} {s['img_a']:<12} "
            f"{s['user_b']:<20} {s['img_b']:<12} "
            f"{s['similarity']:>10.4f}"
        )


def recommend_threshold(genuine_scores, impostor_scores):
    """
    Recommend a threshold based on observed scores.

    Strategy:
      - threshold should be ABOVE all impostor scores (to reject impostors)
      - threshold should be BELOW all genuine scores (to accept genuine pairs)
      - We use: midpoint between (min genuine) and (max impostor)
    """
    if not genuine_scores and not impostor_scores:
        return None, None, None

    gen_values = [s["similarity"] for s in genuine_scores] if genuine_scores else []
    imp_values = [s["similarity"] for s in impostor_scores] if impostor_scores else []

    min_genuine = min(gen_values) if gen_values else None
    max_impostor = max(imp_values) if imp_values else None

    if min_genuine is not None and max_impostor is not None:
        recommended = round((min_genuine + max_impostor) / 2, 3)
    elif min_genuine is not None:
        recommended = round(min_genuine - 0.05, 3)
    else:
        recommended = 0.60  # Default fallback

    return recommended, min_genuine, max_impostor


def main():
    print("=" * 80)
    print("FACE VERIFICATION — THRESHOLD TUNING SCRIPT")
    print("=" * 80)

    # 1. Load all embeddings
    user_embeddings = load_embeddings_for_all_users()

    if not user_embeddings:
        print("\n[ERROR] No valid face embeddings loaded. Check your images.")
        sys.exit(1)

    total_images = sum(len(v) for v in user_embeddings.values())
    print(f"\nLoaded embeddings: {total_images} images across {len(user_embeddings)} user(s)")

    # 2. Genuine pairs (same user)
    genuine_scores = compute_genuine_scores(user_embeddings)
    print(f"\n{'='*80}")
    print(f"GENUINE PAIRS (same user) — {len(genuine_scores)} comparisons")
    print(f"{'='*80}")
    print_score_table(genuine_scores, "genuine")

    # 3. Impostor pairs (different users)
    impostor_scores = compute_impostor_scores(user_embeddings)
    print(f"\n{'='*80}")
    print(f"IMPOSTOR PAIRS (different users) — {len(impostor_scores)} comparisons")
    print(f"{'='*80}")
    print_score_table(impostor_scores, "impostor")

    # 4. Summary statistics
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")

    if genuine_scores:
        gen_vals = [s["similarity"] for s in genuine_scores]
        print(f"  Genuine  → min={min(gen_vals):.4f}  max={max(gen_vals):.4f}  "
              f"avg={sum(gen_vals)/len(gen_vals):.4f}")
    else:
        print("  Genuine  → no pairs (need ≥ 2 images per user)")

    if impostor_scores:
        imp_vals = [s["similarity"] for s in impostor_scores]
        print(f"  Impostor → min={min(imp_vals):.4f}  max={max(imp_vals):.4f}  "
              f"avg={sum(imp_vals)/len(imp_vals):.4f}")
    else:
        print("  Impostor → no pairs (need ≥ 2 users)")

    # 5. Threshold recommendation
    recommended, min_genuine, max_impostor = recommend_threshold(genuine_scores, impostor_scores)

    print(f"\n{'='*80}")
    print("THRESHOLD RECOMMENDATION")
    print(f"{'='*80}")

    if min_genuine is not None:
        print(f"  Lowest genuine similarity  : {min_genuine:.4f}")
    if max_impostor is not None:
        print(f"  Highest impostor similarity: {max_impostor:.4f}")

    print(f"\n  ✅ Recommended threshold: {recommended}")
    print(f"\n  To apply this threshold, either:")
    print(f"    A) Call /verify-face with  {{ \"threshold\": {recommended} }}")
    print(f"    B) Edit DEFAULT_THRESHOLD in services/face_verification_service.py:")
    print(f"         DEFAULT_THRESHOLD = {recommended}")

    if min_genuine is not None and max_impostor is not None:
        gap = round(min_genuine - max_impostor, 4)
        if gap > 0.1:
            print(f"\n  ✅ Good separation! Gap = {gap:.4f} — threshold is reliable.")
        elif gap > 0:
            print(f"\n  ⚠️  Small gap ({gap:.4f}). Threshold is borderline — add more reference images.")
        else:
            print(f"\n  ❌ Overlap detected! Genuine and impostor scores overlap.")
            print(f"     Try: better lighting, more reference images, or different angle shots.")

    print(f"\n{'='*80}\n")


if __name__ == "__main__":
    main()

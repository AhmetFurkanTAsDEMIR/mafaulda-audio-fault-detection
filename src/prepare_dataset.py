"""
Dosya Bazlı Stratified Split (%70 Train / %15 Val / %15 Test) +
1 Saniyelik Pencereleme + Log-Mel Spektrogram Üretimi.

Önemli: Veri sızıntısını (data leakage) önlemek için bölme işlemi
pencerelemeden önce 5 saniyelik dosya bazında yapılır.
"""

import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from tqdm import tqdm

from audio_features import compute_log_mel, load_wav
from config import (
    AUDIO_DIR,
    CLASS_6_NAMES,
    METADATA_PATH,
    PROCESSED_DIR,
    RANDOM_SEED,
    TARGET_SAMPLE_RATE,
    WINDOW_SEC,
)


def slice_windows(sig: np.ndarray, win_samples: int, hop_samples: int) -> list[np.ndarray]:
    return [
        sig[start : start + win_samples]
        for start in range(0, len(sig) - win_samples + 1, hop_samples)
    ]


def build_split_arrays(df_split: pd.DataFrame, split_name: str, label_to_idx: dict):
    win_samples = int(WINDOW_SEC * TARGET_SAMPLE_RATE)
    specs, labels, file_ids = [], [], []

    for row in tqdm(df_split.itertuples(index=False), total=len(df_split), desc=f"Spektrogram ({split_name})"):
        sig, sr = load_wav(AUDIO_DIR / row.rel_wav_path)
        cls = row.class_6
        y = label_to_idx[cls]

        # Train setinde azınlık sınıflar için örtüşmeli pencereleme ile veri dengeleme
        if split_name == "train" and cls == "normal":
            hop = int(0.25 * sr)   # 5 sn -> 17 pencere
        elif split_name == "train" and cls == "horizontal-misalignment":
            hop = int(0.50 * sr)   # 5 sn -> 9 pencere
        else:
            hop = win_samples      # 5 sn -> 5 örtüşmesiz pencere

        for w in slice_windows(sig, win_samples, hop):
            specs.append(compute_log_mel(w, sr=sr))
            labels.append(y)
            file_ids.append(row.file_id)

    return (
        np.stack(specs, axis=0).astype(np.float32),
        np.array(labels, dtype=np.int64),
        np.array(file_ids),
    )


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(METADATA_PATH)

    # Dosya bazlı Stratified Split (tüm alt arızalar dengeli dağılır)
    df_train, df_temp = train_test_split(
        df, test_size=0.30, random_state=RANDOM_SEED, stratify=df["class_10"]
    )
    df_val, df_test = train_test_split(
        df_temp, test_size=0.50, random_state=RANDOM_SEED, stratify=df_temp["class_10"]
    )

    df_splits = pd.concat(
        [df_train.assign(split="train"), df_val.assign(split="val"), df_test.assign(split="test")],
        ignore_index=True,
    )
    df_splits.to_csv(PROCESSED_DIR / "splits.csv", index=False, encoding="utf-8")

    print("Dosya Bazlı Split Özeti:")
    print(pd.crosstab(df_splits["class_6"], df_splits["split"]).reindex(CLASS_6_NAMES))

    label_to_idx = {c: i for i, c in enumerate(CLASS_6_NAMES)}
    X_tr, y_tr, fid_tr = build_split_arrays(df_train, "train", label_to_idx)
    X_va, y_va, fid_va = build_split_arrays(df_val, "val", label_to_idx)
    X_te, y_te, fid_te = build_split_arrays(df_test, "test", label_to_idx)

    # Standardizasyon sadece Train setinden hesaplanır
    spec_mean = float(X_tr.mean())
    spec_std = float(X_tr.std() + 1e-8)

    X_tr = (X_tr - spec_mean) / spec_std
    X_va = (X_va - spec_mean) / spec_std
    X_te = (X_te - spec_mean) / spec_std

    np.save(PROCESSED_DIR / "X_train_spec.npy", X_tr)
    np.save(PROCESSED_DIR / "X_val_spec.npy", X_va)
    np.save(PROCESSED_DIR / "X_test_spec.npy", X_te)

    np.save(PROCESSED_DIR / "y_train.npy", y_tr)
    np.save(PROCESSED_DIR / "y_val.npy", y_va)
    np.save(PROCESSED_DIR / "y_test.npy", y_te)

    np.save(PROCESSED_DIR / "fid_train.npy", fid_tr)
    np.save(PROCESSED_DIR / "fid_val.npy", fid_va)
    np.save(PROCESSED_DIR / "fid_test.npy", fid_te)

    stats = {
        "spec_mean": spec_mean,
        "spec_std": spec_std,
        "spec_shape": list(X_tr.shape[1:]),
        "class_names": CLASS_6_NAMES,
        "train_windows": int(len(y_tr)),
        "val_windows": int(len(y_va)),
        "test_windows": int(len(y_te)),
    }
    (PROCESSED_DIR / "norm_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"\nTamamlandı! Train: {X_tr.shape} | Val: {X_va.shape} | Test: {X_te.shape}")


if __name__ == "__main__":
    main()

"""
2D-CNN ve CRNN + Attention modellerinin eğitim ve değerlendirme scripti.

Kullanım:
    python src/train.py --model cnn2d
    python src/train.py --model crnn_attention
    python src/train.py --model all
"""

import argparse
import json
import os
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)
from sklearn.utils.class_weight import compute_class_weight
from tensorflow import keras

from config import CLASS_6_NAMES, CLASS_6_TR, FIGURES_DIR, MODELS_DIR, PROCESSED_DIR, RANDOM_SEED
from models import get_model


def set_seeds(seed: int = RANDOM_SEED):
    np.random.seed(seed)
    tf.random.set_seed(seed)


def aggregate_file_level(probs: np.ndarray, y_true: np.ndarray, file_ids: np.ndarray):
    """Aynı 5 sn'lik kayda ait 1 sn'lik pencerelerin olasılıklarını ortalar."""
    unique_fids = np.unique(file_ids)
    file_probs = np.vstack([probs[file_ids == fid].mean(axis=0) for fid in unique_fids])
    file_y = np.array([y_true[file_ids == fid][0] for fid in unique_fids], dtype=np.int64)
    return file_probs, file_y, unique_fids


def compute_metrics(probs: np.ndarray, y_true: np.ndarray) -> dict:
    preds = probs.argmax(axis=1)
    return {
        "accuracy": float(accuracy_score(y_true, preds)),
        "macro_f1": float(f1_score(y_true, preds, average="macro")),
        "weighted_f1": float(f1_score(y_true, preds, average="weighted")),
        "roc_auc": float(roc_auc_score(y_true, probs, multi_class="ovr", average="macro")),
    }


def save_training_curves(history: dict, model_name: str):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=160)
    epochs = range(1, len(history["loss"]) + 1)

    axes[0].plot(epochs, history["loss"], label="Eğitim Kaybı (Train)", linewidth=2)
    axes[0].plot(epochs, history["val_loss"], label="Doğrulama Kaybı (Val)", linewidth=2)
    axes[0].set_title(f"{model_name} — Kayıp (Loss) Eğrisi", fontweight="bold")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(epochs, [a * 100 for a in history["accuracy"]], label="Eğitim Doğruluğu", linewidth=2)
    axes[1].plot(epochs, [a * 100 for a in history["val_accuracy"]], label="Doğrulama Doğruluğu", linewidth=2)
    axes[1].set_title(f"{model_name} — Doğruluk (Accuracy) Eğrisi", fontweight="bold")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Doğruluk (%)")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / f"curves_{model_name}.png", bbox_inches="tight")
    plt.close(fig)


def save_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, model_name: str):
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(CLASS_6_NAMES))))
    cm_norm = cm.astype(float) / np.maximum(cm.sum(axis=1, keepdims=True), 1)
    labels_tr = [CLASS_6_TR[c] for c in CLASS_6_NAMES]

    fig, ax = plt.subplots(figsize=(8.0, 6.5), dpi=170)
    sns.heatmap(
        cm_norm, annot=True, fmt=".1%", cmap="Blues",
        xticklabels=labels_tr, yticklabels=labels_tr, ax=ax,
    )
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j + 0.5, i + 0.72, f"({cm[i, j]})",
                ha="center", va="center", fontsize=8,
                color="white" if cm_norm[i, j] > 0.5 else "black",
            )

    ax.set_xlabel("Tahmin Edilen Sınıf", fontweight="bold")
    ax.set_ylabel("Gerçek Sınıf", fontweight="bold")
    ax.set_title(f"{model_name} — Karmaşıklık Matrisi (Test Seti - 293 Dosya)", fontweight="bold")
    plt.xticks(rotation=25, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / f"cm_{model_name}.png", bbox_inches="tight")
    plt.close(fig)


def train_one(model_name: str, epochs: int, batch_size: int, lr: float):
    set_seeds(RANDOM_SEED)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # Önceden hazırlanmış Log-Mel spektrogramları yükle
    X_tr = np.load(PROCESSED_DIR / "X_train_spec.npy")[..., np.newaxis]
    y_tr = np.load(PROCESSED_DIR / "y_train.npy")
    X_va = np.load(PROCESSED_DIR / "X_val_spec.npy")[..., np.newaxis]
    y_va = np.load(PROCESSED_DIR / "y_val.npy")
    X_te = np.load(PROCESSED_DIR / "X_test_spec.npy")[..., np.newaxis]
    y_te = np.load(PROCESSED_DIR / "y_test.npy")
    fid_te = np.load(PROCESSED_DIR / "fid_test.npy")

    # Sınıf dengesizliği için ağırlıklar
    cw = compute_class_weight("balanced", classes=np.arange(len(CLASS_6_NAMES)), y=y_tr)
    class_weight = {i: float(w) for i, w in enumerate(cw)}

    model = get_model(model_name, input_shape=X_tr.shape[1:], num_classes=len(CLASS_6_NAMES))
    n_params = int(model.count_params())

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    ckpt_path = MODELS_DIR / f"{model_name}_best.keras"
    callbacks = [
        keras.callbacks.ModelCheckpoint(str(ckpt_path), monitor="val_loss", save_best_only=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-5, verbose=1),
        keras.callbacks.EarlyStopping(monitor="val_loss", patience=8, restore_best_weights=True, verbose=1),
    ]

    print(f"\n{'='*60}")
    print(f"Model: {model_name} | Parametre: {n_params:,} | Epochs: {epochs} | Batch: {batch_size}")
    print(f"{'='*60}")

    t0 = time.time()
    hist = model.fit(
        X_tr, y_tr,
        validation_data=(X_va, y_va),
        epochs=epochs,
        batch_size=batch_size,
        class_weight=class_weight,
        callbacks=callbacks,
        verbose=2,
    )
    train_sec = time.time() - t0

    # En iyi ağırlıklarla test değerlendirmesi
    best_model = keras.models.load_model(ckpt_path)
    probs_win = best_model.predict(X_te, batch_size=batch_size, verbose=0)
    probs_file, y_file, fids_file = aggregate_file_level(probs_win, y_te, fid_te)

    m_win = compute_metrics(probs_win, y_te)
    m_file = compute_metrics(probs_file, y_file)

    save_training_curves(hist.history, model_name)
    save_confusion_matrix(y_file, probs_file.argmax(axis=1), model_name)

    print(f"\n[{model_name}] Süre: {train_sec:.1f} sn ({len(hist.history['loss'])} epoch)")
    print(f"  Pencere Test -> Acc: {m_win['accuracy']*100:.2f}% | Macro-F1: {m_win['macro_f1']*100:.2f}% | AUC: {m_win['roc_auc']:.4f}")
    print(f"  Dosya Test   -> Acc: {m_file['accuracy']*100:.2f}% | Macro-F1: {m_file['macro_f1']*100:.2f}% | AUC: {m_file['roc_auc']:.4f}")
    print("\nDosya Bazlı Sınıflandırma Raporu:")
    print(classification_report(y_file, probs_file.argmax(axis=1), target_names=CLASS_6_NAMES, digits=4))

    preds_file = probs_file.argmax(axis=1)
    misclassified = [
        {
            "file_id": str(fid),
            "true_class": CLASS_6_NAMES[int(yt)],
            "pred_class": CLASS_6_NAMES[int(yp)],
            "pred_conf": round(float(pvec[yp]), 4),
            "true_prob": round(float(pvec[yt]), 4),
        }
        for fid, yt, yp, pvec in zip(fids_file, y_file, preds_file, probs_file)
        if yt != yp
    ]

    result = {
        "model_name": model_name,
        "params": n_params,
        "epochs_ran": len(hist.history["loss"]),
        "train_sec": round(train_sec, 1),
        "window_test": m_win,
        "file_test": m_file,
        "misclassified_count": len(misclassified),
        "misclassified_files": misclassified[:20],
    }
    (MODELS_DIR / f"results_{model_name}.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="all", choices=["cnn2d", "crnn_attention", "all"])
    parser.add_argument("--epochs", type=int, default=28)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=1e-3)
    args = parser.parse_args()

    targets = ["cnn2d", "crnn_attention"] if args.model == "all" else [args.model]
    for m in targets:
        train_one(m, epochs=args.epochs, batch_size=args.batch_size, lr=args.lr)


if __name__ == "__main__":
    main()

"""
MAFAULDA .zip arşivinden (13 GB CSV'yi diske açmadan) sadece 8. sütundaki
mikrofon ses sinyalini okuyup 25 kHz mono .wav dosyalarına dönüştürür ve
data/metadata.csv dosyasını oluşturur.
"""

from __future__ import annotations

import argparse
import os
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import wavfile
from scipy.signal import resample_poly
from tqdm import tqdm

from config import (
    AUDIO_DIR,
    DEFAULT_ZIP_PATH,
    METADATA_PATH,
    MIC_COLUMN_INDEX,
    ORIG_SAMPLE_RATE,
    TARGET_SAMPLE_RATE,
)


def parse_labels(zip_member: str) -> dict:
    """
    Zip içindeki dosya yolundan 6-sınıflı, 10-sınıflı etiket ve alt koşulları çıkarır.
    Örnek yollar:
      mafaulda/normal/12.288.csv
      mafaulda/imbalance/10g/14.5408.csv
      mafaulda/overhang/ball_fault/20g/18.8416.csv
    """
    parts = zip_member.strip("/").split("/")
    # İlk parça genelde 'mafaulda'
    rel_parts = parts[1:] if parts[0].lower() == "mafaulda" else parts
    class_6 = rel_parts[0]
    filename = rel_parts[-1]
    stem = Path(filename).stem

    try:
        rpm_hz = float(stem)
    except ValueError:
        rpm_hz = np.nan

    if class_6 in ("underhang", "overhang") and len(rel_parts) >= 4:
        bearing_fault = rel_parts[1]      # ball_fault, cage_fault, outer_race
        subcondition = rel_parts[2]       # 0g, 6g, 20g, 35g
        class_10 = f"{class_6}_{bearing_fault}"
    elif len(rel_parts) >= 3:
        subcondition = rel_parts[1]       # 0.5mm, 10g vb.
        class_10 = class_6
    else:
        subcondition = "none"
        class_10 = class_6

    # Benzersiz dosya adı üret (çakışma olmaması için alt klasörleri dahil et)
    safe_sub = "_".join(rel_parts[1:-1]).replace(".", "p")
    wav_stem = f"{safe_sub}_{stem}".strip("_") if safe_sub else stem
    rel_wav_path = Path(class_6) / f"{wav_stem}.wav"

    return {
        "zip_member": zip_member,
        "class_6": class_6,
        "class_10": class_10,
        "subcondition": subcondition,
        "rpm_hz": rpm_hz,
        "rel_wav_path": rel_wav_path.as_posix(),
    }


def process_chunk(args: tuple[str, list[str], str]) -> list[dict]:
    """Bir işçi (worker) sürecinde bir grup CSV dosyasını zip içinden okuyup .wav yazar."""
    zip_path_str, members, audio_dir_str = args
    audio_dir = Path(audio_dir_str)
    records = []

    with zipfile.ZipFile(zip_path_str, "r") as zf:
        for member in members:
            info = parse_labels(member)
            out_path = audio_dir / info["rel_wav_path"]
            out_path.parent.mkdir(parents=True, exist_ok=True)

            with zf.open(member) as f:
                df_mic = pd.read_csv(
                    f,
                    header=None,
                    usecols=[MIC_COLUMN_INDEX],
                    dtype=np.float32,
                    engine="c",
                )
            sig = df_mic.iloc[:, 0].to_numpy(dtype=np.float32)

            # DC offset kaldır (medyan tabanlı: dev ADC sıçramalarından etkilenmez)
            med = float(np.median(sig))
            sig = sig - np.float32(med)
            raw_rms = float(np.sqrt(np.mean(sig ** 2)))
            raw_peak = float(np.max(np.abs(sig)))

            # MAD tabanlı aykırı ADC sıçrama temizliği (despiking) — resample öncesinde kritik!
            mad = float(np.median(np.abs(sig)))
            robust_sigma = 1.4826 * mad
            n_spikes = 0
            if robust_sigma > 1e-6:
                thresh = 6.0 * robust_sigma
                spike_mask = np.abs(sig) > thresh
                n_spikes = int(np.sum(spike_mask))
                if n_spikes > 0:
                    sig = np.clip(sig, -thresh, thresh)

            # Temizlenmiş sinyalin ortalamasını sıfırla
            sig = sig - np.mean(sig, dtype=np.float64).astype(np.float32)

            # 50 kHz -> 25 kHz (anti-aliasing FIR filtreli 2x decimation)
            if TARGET_SAMPLE_RATE != ORIG_SAMPLE_RATE:
                g = np.gcd(TARGET_SAMPLE_RATE, ORIG_SAMPLE_RATE)
                sig_rs = resample_poly(
                    sig,
                    up=TARGET_SAMPLE_RATE // g,
                    down=ORIG_SAMPLE_RATE // g,
                ).astype(np.float32)
            else:
                sig_rs = sig

            # 16-bit PCM WAV olarak kaydet (temizlenmiş tepe değeri ile normalize)
            peak = float(np.max(np.abs(sig_rs)))
            if peak > 1e-8:
                sig_norm = sig_rs / peak * 0.95
            else:
                sig_norm = sig_rs

            pcm16 = np.clip(sig_norm * 32767.0, -32768, 32767).astype(np.int16)
            wavfile.write(out_path, TARGET_SAMPLE_RATE, pcm16)

            info["n_samples"] = int(len(pcm16))
            info["duration_sec"] = round(len(pcm16) / TARGET_SAMPLE_RATE, 4)
            info["raw_rms"] = round(raw_rms, 6)
            info["raw_peak"] = round(raw_peak, 6)
            info["n_spikes_clipped"] = n_spikes
            records.append(info)

    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="MAFAULDA zip'inden mikrofon .wav dosyalarını çıkar.")
    parser.add_argument("--zip-path", type=str, default=str(DEFAULT_ZIP_PATH))
    parser.add_argument("--workers", type=int, default=min(6, max(1, (os.cpu_count() or 4) - 2)))
    parser.add_argument("--limit", type=int, default=0, help="Test için dosya sınırı (0 = tümü)")
    args = parser.parse_args()

    zip_path = Path(args.zip_path)
    if not zip_path.exists():
        raise FileNotFoundError(f"Zip dosyası bulunamadı: {zip_path}")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_members = sorted(m for m in zf.namelist() if m.lower().endswith(".csv"))

    if args.limit > 0:
        csv_members = csv_members[: args.limit]

    print(f"Toplam CSV: {len(csv_members)} | İşçi sayısı: {args.workers} | Hedef SR: {TARGET_SAMPLE_RATE} Hz")

    # İşçilere dengeli küçük paketler (chunk=25) halinde dağıt
    chunk_size = 25
    chunks = [csv_members[i : i + chunk_size] for i in range(0, len(csv_members), chunk_size)]
    tasks = [(str(zip_path), ch, str(AUDIO_DIR)) for ch in chunks]

    all_records: list[dict] = []
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futures = [ex.submit(process_chunk, t) for t in tasks]
        with tqdm(total=len(csv_members), desc="CSV -> WAV", unit="dosya") as pbar:
            for fut in as_completed(futures):
                recs = fut.result()
                all_records.extend(recs)
                pbar.update(len(recs))

    df = pd.DataFrame(all_records).sort_values("rel_wav_path").reset_index(drop=True)
    df.insert(0, "file_id", [f"rec_{i:04d}" for i in range(len(df))])
    df.to_csv(METADATA_PATH, index=False, encoding="utf-8")

    total_mb = sum((AUDIO_DIR / p).stat().st_size for p in df["rel_wav_path"]) / (1024 * 1024)
    print(f"\nTamamlandı! {len(df)} adet .wav dosyası oluşturuldu ({total_mb:.1f} MB).")
    print(f"Metadata kaydedildi: {METADATA_PATH}")
    print("\n6-Sınıf Dağılımı:")
    print(df["class_6"].value_counts())


if __name__ == "__main__":
    main()

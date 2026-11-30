"""
Fase 1: Evaluación Estadística Pareada entre las 5 Arquitecturas CNN en SIPaKMeD
================================================================================
- Evalúa los 5 modelos entrenados (fair_*_sipakmed.pth) sobre el mismo conjunto
  de prueba estratificado (n = 608, seed = 42).
- Calcula intervalos de confianza al 95% (método de Wilson) para la exactitud.
- Ejecuta la prueba exacta bilateral de McNemar para los 10 pares de modelos,
  con corrección por comparaciones múltiples de Holm-Bonferroni.
- Guarda los resultados en mcnemar_cnn_results.json.
"""

import os
import json
import math
from itertools import combinations

import numpy as np
from scipy.stats import binomtest
from sklearn.model_selection import train_test_split

import torch
from torch.utils.data import DataLoader
from torchvision import transforms

from entrenamiento_justo_cnn_sipakmed import (
    SEED,
    BATCH_SIZE,
    get_device,
    collect_sipakmed_cropped,
    PathImageDataset,
    build_model,
)
from entrenar_inceptionv3_sipakmed import build_inceptionv3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def wilson_ci(k: int, n: int, z: float = 1.959963984540054):
    """Intervalo de confianza de Wilson al 95% para una proporción k/n."""
    p = k / n
    denom = 1.0 + (z ** 2) / n
    center = (p + (z ** 2) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z ** 2) / (4.0 * n)) / n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def holm_bonferroni(p_values):
    """Ajuste de p-valores por el procedimiento secuencial de Holm-Bonferroni."""
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, pval) in enumerate(indexed):
        adj = min(1.0, pval * (m - rank))
        running_max = max(running_max, adj)
        adjusted[orig_idx] = running_max
    return adjusted


def main():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)

    device = get_device()
    print(f"Dispositivo activo: {device}", flush=True)

    sipakmed_dir = os.path.join(BASE_DIR, "Media", "SIPaKMeD")
    samples, classes = collect_sipakmed_cropped(sipakmed_dir)
    labels = [lbl for _, lbl in samples]
    num_classes = len(classes)

    idx_all = np.arange(len(samples))
    _, idx_temp, _, y_temp = train_test_split(idx_all, labels, test_size=0.30, stratify=labels, random_state=SEED)
    _, idx_test = train_test_split(idx_temp, test_size=0.50, stratify=y_temp, random_state=SEED)
    test_samples = [samples[i] for i in idx_test]
    y_true = np.array([lbl for _, lbl in test_samples])
    n_test = len(y_true)

    imagenet_mean = [0.485, 0.456, 0.406]
    imagenet_std = [0.229, 0.224, 0.225]

    tf_224 = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])
    tf_299 = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])

    loader_224 = DataLoader(PathImageDataset(test_samples, tf_224), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    loader_299 = DataLoader(PathImageDataset(test_samples, tf_299), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    ordered_results = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    correct_by_model = {}
    ci_summary = []

    for r in ordered_results:
        arch = r["model"]
        if arch == "InceptionV3":
            model = build_inceptionv3(num_classes)
            loader = loader_299
        else:
            model = build_model(arch, num_classes)
            loader = loader_224

        model.load_state_dict(torch.load(r["weights_path"], map_location=device))
        model.to(device)
        model.eval()

        preds = []
        with torch.no_grad():
            for x, _ in loader:
                logits = model(x.to(device))
                preds.extend(logits.argmax(dim=1).cpu().numpy().tolist())
        preds = np.array(preds)
        correct = (preds == y_true)
        correct_by_model[arch] = correct

        k = int(correct.sum())
        acc = k / n_test
        lo, hi = wilson_ci(k, n_test)
        ci_summary.append({
            "model": arch,
            "correct": k,
            "errors": n_test - k,
            "n_test": n_test,
            "accuracy_pct": round(acc * 100, 2),
            "ci95_low_pct": round(lo * 100, 2),
            "ci95_high_pct": round(hi * 100, 2),
            "half_width_pct": round(((hi - lo) / 2.0) * 100, 2),
        })
        print(
            f"  {arch:<16}: {k}/{n_test} ({acc*100:.2f}%) | IC 95% Wilson: [{lo*100:.2f}%, {hi*100:.2f}%] (±{((hi-lo)/2)*100:.2f} pp)",
            flush=True,
        )

    # Prueba exacta de McNemar para los 10 pares
    arch_names = [entry["model"] for entry in ci_summary]
    pairwise = []
    raw_pvals = []
    for a, b in combinations(arch_names, 2):
        ca = correct_by_model[a]
        cb = correct_by_model[b]
        n10 = int(np.sum(ca & (~cb)))  # A acierta, B falla
        n01 = int(np.sum((~ca) & cb))  # A falla, B acierta
        n_disc = n10 + n01
        if n_disc == 0:
            p_raw = 1.0
        else:
            p_raw = float(binomtest(min(n10, n01), n_disc, 0.5, alternative="two-sided").pvalue)
        raw_pvals.append(p_raw)
        pairwise.append({
            "model_a": a,
            "model_b": b,
            "a_right_b_wrong": n10,
            "a_wrong_b_right": n01,
            "discordant_total": n_disc,
            "diff_images": n10 - n01,
            "p_value_exact": round(p_raw, 4),
        })

    adj_pvals = holm_bonferroni(raw_pvals)
    for row, p_adj in zip(pairwise, adj_pvals):
        row["p_value_holm"] = round(p_adj, 4)
        row["significant_005"] = bool(p_adj < 0.05)

    print("\n=== PRUEBA EXACTA DE McNEMAR (10 PARES, HOLM-BONFERRONI) ===")
    print(f"{'Par de modelos':<36} {'b (A+,B-)':>9} {'c (A-,B+)':>9} {'Δ img':>6} {'p exacto':>9} {'p Holm':>9}")
    print("-" * 82)
    for row in pairwise:
        pair_lbl = f"{row['model_a']} vs. {row['model_b']}"
        print(
            f"{pair_lbl:<36} {row['a_right_b_wrong']:>9d} {row['a_wrong_b_right']:>9d} "
            f"{row['diff_images']:>+6d} {row['p_value_exact']:>9.4f} {row['p_value_holm']:>9.4f}"
        )

    out_path = os.path.join(BASE_DIR, "mcnemar_cnn_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "n_test": n_test,
                "seed": SEED,
                "wilson_ci95": ci_summary,
                "mcnemar_pairwise": pairwise,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    print(f"\n[+] Guardado en: {out_path}")


if __name__ == "__main__":
    main()

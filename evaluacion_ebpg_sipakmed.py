"""
Fase 2: Energy-Based Pointing Game (EBPG) usando contornos reales de SIPaKMeD
=============================================================================
Implementa la métrica Energy-Based Pointing Game introducida en el artículo
original de Score-CAM (Wang et al., 2020) aprovechando los contornos poligonales
de núcleo (*_nuc.dat) y citoplasma (*_cyt.dat) provistos en SIPaKMeD CROPPED.

Para cada célula y mapa de activación no negativo L(x, y):
  - Energía en Núcleo      = sum(L[mask_nuc]) / sum(L)
  - Energía en Citoplasma  = sum(L[mask_cyt_only]) / sum(L)
  - Energía en Célula      = sum(L[mask_nuc | mask_cyt]) / sum(L)
  - Energía en Fondo       = 1 - Energía en Célula

Alcance experimental:
  - Grad-CAM: evaluado sobre TODAS las células de prueba con contornos (n = 608).
  - Score-CAM: evaluado sobre una muestra estratificada amplia de n = 100 células
    de prueba (20 por clase, semilla 42), idéntica para las 5 arquitecturas.
  - Comparación estadística pareada: prueba global de Friedman + Wilcoxon
    signed-rank por pares con corrección Holm-Bonferroni.

Salidas:
  - ebpg_sipakmed_results.json
  - figura_ebpg_localizacion_sipakmed.png
"""

import os
import json
import time
from itertools import combinations

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"

import numpy as np
from PIL import Image, ImageDraw
from scipy.stats import friedmanchisquare, wilcoxon
from sklearn.model_selection import train_test_split

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import torch
from torchvision import transforms

from entrenamiento_justo_cnn_sipakmed import (
    SEED,
    get_device,
    collect_sipakmed_cropped,
    build_model,
)
from entrenar_inceptionv3_sipakmed import build_inceptionv3
from xai_modules.grad_cam import GradCAM
from xai_modules.score_cam import ScoreCAM

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCORECAM_PER_CLASS = 10  # 10 x 5 clases = 50 imágenes estratificadas idénticas


def holm_bonferroni(p_values):
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, pval) in enumerate(indexed):
        adj = min(1.0, pval * (m - rank))
        running_max = max(running_max, adj)
        adjusted[orig_idx] = running_max
    return adjusted


def load_contour_points(dat_path: str):
    pts = []
    with open(dat_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.replace(";", ",").split(",")
            if len(parts) >= 2:
                try:
                    pts.append((float(parts[0]), float(parts[1])))
                except ValueError:
                    continue
    return pts


def rasterize_cell_masks(img_path: str, target_size: int):
    """
    Rasteriza las máscaras binarias de núcleo, citoplasma (sin núcleo), célula
    total y fondo escaladas al tamaño de entrada de la red (target_size x target_size).
    """
    stem, _ = os.path.splitext(img_path)
    nuc_path = stem + "_nuc.dat"
    cyt_path = stem + "_cyt.dat"
    if not (os.path.exists(nuc_path) and os.path.exists(cyt_path)):
        return None

    with Image.open(img_path) as im:
        orig_w, orig_h = im.size

    nuc_pts = load_contour_points(nuc_path)
    cyt_pts = load_contour_points(cyt_path)
    if len(nuc_pts) < 3 or len(cyt_pts) < 3:
        return None

    sx = target_size / float(orig_w)
    sy = target_size / float(orig_h)

    nuc_scaled = [(x * sx, y * sy) for x, y in nuc_pts]
    cyt_scaled = [(x * sx, y * sy) for x, y in cyt_pts]

    m_nuc = Image.new("L", (target_size, target_size), 0)
    ImageDraw.Draw(m_nuc).polygon(nuc_scaled, fill=1)
    mask_nuc = np.array(m_nuc, dtype=bool)

    m_cyt = Image.new("L", (target_size, target_size), 0)
    ImageDraw.Draw(m_cyt).polygon(cyt_scaled, fill=1)
    mask_cyt_full = np.array(m_cyt, dtype=bool)

    mask_cell = mask_nuc | mask_cyt_full
    mask_cyt_only = mask_cell & (~mask_nuc)
    mask_bg = ~mask_cell

    return mask_nuc, mask_cyt_only, mask_cell, mask_bg


def compute_ebpg(saliency_map: np.ndarray, mask_nuc, mask_cyt_only, mask_cell):
    """Calcula proporciones de energía en núcleo, citoplasma, célula total y fondo."""
    sal = np.maximum(saliency_map.astype(np.float64), 0.0)
    total = float(sal.sum())
    if total <= 1e-12:
        return 0.0, 0.0, 0.0, 1.0
    e_nuc = float(sal[mask_nuc].sum()) / total
    e_cyt = float(sal[mask_cyt_only].sum()) / total
    e_cell = float(sal[mask_cell].sum()) / total
    e_bg = max(0.0, 1.0 - e_cell)
    return e_nuc, e_cyt, e_cell, e_bg


def get_target_layer(model, arch_name: str):
    if arch_name == "ResNet50":
        return model.layer4[-1]
    if arch_name == "InceptionV3":
        return model.Mixed_7c
    return model.features[-1]


def summarize_array(arr):
    a = np.array(arr, dtype=np.float64) * 100.0
    return {
        "mean_pct": round(float(np.mean(a)), 2),
        "std_pct": round(float(np.std(a, ddof=1)), 2),
        "median_pct": round(float(np.median(a)), 2),
        "iqr_pct": round(float(np.percentile(a, 75) - np.percentile(a, 25)), 2),
    }


def run_paired_stats(per_model_values: dict):
    archs = list(per_model_values.keys())
    arrays = [np.array(per_model_values[a], dtype=np.float64) for a in archs]
    stat_f, p_f = friedmanchisquare(*arrays)

    pairs = []
    raw_p = []
    for a, b in combinations(archs, 2):
        va = np.array(per_model_values[a], dtype=np.float64)
        vb = np.array(per_model_values[b], dtype=np.float64)
        diff = va - vb
        if np.allclose(diff, 0.0):
            p_val = 1.0
        else:
            _, p_val = wilcoxon(va, vb, alternative="two-sided")
            p_val = float(p_val)
        raw_p.append(p_val)
        pairs.append({
            "model_a": a,
            "model_b": b,
            "mean_diff_pct": round(float(np.mean(diff) * 100.0), 2),
            "p_raw": round(p_val, 5),
        })

    adj = holm_bonferroni(raw_p)
    for row, pa in zip(pairs, adj):
        row["p_holm"] = round(pa, 5)
        row["significant_005"] = bool(pa < 0.05)

    return {
        "friedman_stat": round(float(stat_f), 4),
        "friedman_p": float(p_f),
        "wilcoxon_pairwise": pairs,
    }


def main():
    t_start = time.time()
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)

    device = get_device()
    print(f"Dispositivo activo EBPG: {device}", flush=True)

    sipakmed_dir = os.path.join(BASE_DIR, "Media", "SIPaKMeD")
    samples, classes = collect_sipakmed_cropped(sipakmed_dir)
    labels = [lbl for _, lbl in samples]
    num_classes = len(classes)

    idx_all = np.arange(len(samples))
    _, idx_temp, _, y_temp = train_test_split(idx_all, labels, test_size=0.30, stratify=labels, random_state=SEED)
    _, idx_test = train_test_split(idx_temp, test_size=0.50, stratify=y_temp, random_state=SEED)
    test_samples = [samples[i] for i in idx_test]

    # Filtrar solo células de prueba con contornos válidos de núcleo y citoplasma
    valid_test = []
    area_nuc_list, area_cyt_list, area_cell_list = [], [], []
    for path, lbl in test_samples:
        masks = rasterize_cell_masks(path, 224)
        if masks is not None:
            m_nuc, m_cyt, m_cell, _ = masks
            valid_test.append((path, lbl))
            area_nuc_list.append(float(m_nuc.mean()))
            area_cyt_list.append(float(m_cyt.mean()))
            area_cell_list.append(float(m_cell.mean()))

    print(f"Células de prueba con contornos válidos: {len(valid_test)} / {len(test_samples)}", flush=True)
    print(
        f"Área geométrica media (azar uniforme): Núcleo={np.mean(area_nuc_list)*100:.2f}%, "
        f"Citoplasma={np.mean(area_cyt_list)*100:.2f}%, Célula={np.mean(area_cell_list)*100:.2f}%, "
        f"Fondo={(1-np.mean(area_cell_list))*100:.2f}%",
        flush=True,
    )

    # Subconjunto estratificado determinista para Score-CAM (20 por clase = 100 células)
    per_cls = {c: [] for c in range(num_classes)}
    for item in valid_test:
        if len(per_cls[item[1]]) < SCORECAM_PER_CLASS:
            per_cls[item[1]].append(item)
    scorecam_subset = [item for c in range(num_classes) for item in per_cls[c]]
    print(f"Muestra estratificada Score-CAM: n = {len(scorecam_subset)} ({SCORECAM_PER_CLASS} por clase)", flush=True)

    # Pre-rasterizar máscaras para 224 y 299 para no repetir I/O por arquitectura
    masks_224 = {p: rasterize_cell_masks(p, 224) for p, _ in valid_test}
    masks_299 = {p: rasterize_cell_masks(p, 299) for p, _ in valid_test}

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

    ordered_results = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)

    grad_summary = {}
    score_summary = {}
    grad_nuc_raw, grad_cell_raw = {}, {}
    score_nuc_raw, score_cell_raw = {}, {}

    for r in ordered_results:
        arch = r["model"]
        t0 = time.time()
        if arch == "InceptionV3":
            model = build_inceptionv3(num_classes)
            tf = tf_299
            m_dict = masks_299
        else:
            model = build_model(arch, num_classes)
            tf = tf_224
            m_dict = masks_224

        model.load_state_dict(torch.load(r["weights_path"], map_location=device))
        model.to(device)
        model.eval()
        target_layer = get_target_layer(model, arch)

        # 1. Grad-CAM en TODAS las células válidas de prueba (n = 608)
        gcam = GradCAM(model, target_layer)
        g_nuc, g_cyt, g_cell, g_bg = [], [], [], []
        for img_path, _ in valid_test:
            with Image.open(img_path) as im:
                inp = tf(im.convert("RGB")).unsqueeze(0).to(device)
            smap = gcam.generate(inp)
            m_nuc, m_cyt, m_cell, _ = m_dict[img_path]
            en, ec, et, eb = compute_ebpg(smap, m_nuc, m_cyt, m_cell)
            g_nuc.append(en)
            g_cyt.append(ec)
            g_cell.append(et)
            g_bg.append(eb)
        gcam.remove_hooks()

        grad_nuc_raw[arch] = g_nuc
        grad_cell_raw[arch] = g_cell
        grad_summary[arch] = {
            "n_images": len(valid_test),
            "nucleus": summarize_array(g_nuc),
            "cytoplasm": summarize_array(g_cyt),
            "cell_total": summarize_array(g_cell),
            "background": summarize_array(g_bg),
        }
        print(
            f"  [Grad-CAM n={len(valid_test)}] {arch:<16} | Núcleo={grad_summary[arch]['nucleus']['mean_pct']:5.2f}% | "
            f"Citoplasma={grad_summary[arch]['cytoplasm']['mean_pct']:5.2f}% | "
            f"Célula={grad_summary[arch]['cell_total']['mean_pct']:5.2f}% | "
            f"Fondo={grad_summary[arch]['background']['mean_pct']:5.2f}% ({time.time()-t0:.1f}s)",
            flush=True,
        )

        # 2. Score-CAM en muestra estratificada amplia (n = 100)
        t1 = time.time()
        scam = ScoreCAM(model, target_layer)
        s_nuc, s_cyt, s_cell, s_bg = [], [], [], []
        for idx_sc, (img_path, _) in enumerate(scorecam_subset, 1):
            with Image.open(img_path) as im:
                inp = tf(im.convert("RGB")).unsqueeze(0).to(device)
            smap = scam.generate(inp, batch_size=64)
            m_nuc, m_cyt, m_cell, _ = m_dict[img_path]
            en, ec, et, eb = compute_ebpg(smap, m_nuc, m_cyt, m_cell)
            s_nuc.append(en)
            s_cyt.append(ec)
            s_cell.append(et)
            s_bg.append(eb)
            if idx_sc % 10 == 0:
                print(f"    Score-CAM {arch}: {idx_sc}/{len(scorecam_subset)} ({time.time()-t1:.1f}s)", flush=True)
        scam.remove_hook()

        score_nuc_raw[arch] = s_nuc
        score_cell_raw[arch] = s_cell
        score_summary[arch] = {
            "n_images": len(scorecam_subset),
            "nucleus": summarize_array(s_nuc),
            "cytoplasm": summarize_array(s_cyt),
            "cell_total": summarize_array(s_cell),
            "background": summarize_array(s_bg),
        }
        print(
            f"  [Score-CAM n={len(scorecam_subset)}] {arch:<15} | Núcleo={score_summary[arch]['nucleus']['mean_pct']:5.2f}% | "
            f"Citoplasma={score_summary[arch]['cytoplasm']['mean_pct']:5.2f}% | "
            f"Célula={score_summary[arch]['cell_total']['mean_pct']:5.2f}% | "
            f"Fondo={score_summary[arch]['background']['mean_pct']:5.2f}% ({time.time()-t1:.1f}s)",
            flush=True,
        )

    # Pruebas estadísticas pareadas (Friedman + Wilcoxon Holm-Bonferroni)
    stats_out = {
        "gradcam_nucleus": run_paired_stats(grad_nuc_raw),
        "gradcam_cell_total": run_paired_stats(grad_cell_raw),
        "scorecam_nucleus": run_paired_stats(score_nuc_raw),
        "scorecam_cell_total": run_paired_stats(score_cell_raw),
    }

    output = {
        "n_gradcam": len(valid_test),
        "n_scorecam": len(scorecam_subset),
        "geometric_area_baseline_pct": {
            "nucleus": round(float(np.mean(area_nuc_list) * 100.0), 2),
            "cytoplasm": round(float(np.mean(area_cyt_list) * 100.0), 2),
            "cell_total": round(float(np.mean(area_cell_list) * 100.0), 2),
            "background": round(float((1.0 - np.mean(area_cell_list)) * 100.0), 2),
        },
        "gradcam_ebpg": grad_summary,
        "scorecam_ebpg": score_summary,
        "paired_statistics": stats_out,
        "elapsed_sec": round(time.time() - t_start, 1),
    }

    out_json = os.path.join(BASE_DIR, "ebpg_sipakmed_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\n[+] Resultados EBPG guardados en: {out_json}", flush=True)

    # Generar gráfico limpio (sin prefijo "Figura X:")
    archs = list(grad_summary.keys())
    labels_plot = ["Área geométrica\n(referencia)"] + archs

    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), sharey=True)
    for ax, title, summ in [
        (axes[0], f"(A) Grad-CAM (n = {len(valid_test)} células de prueba)", grad_summary),
        (axes[1], f"(B) Score-CAM (n = {len(scorecam_subset)} células estratificadas)", score_summary),
    ]:
        nuc_vals = [output["geometric_area_baseline_pct"]["nucleus"]] + [summ[a]["nucleus"]["mean_pct"] for a in archs]
        cyt_vals = [output["geometric_area_baseline_pct"]["cytoplasm"]] + [summ[a]["cytoplasm"]["mean_pct"] for a in archs]
        bg_vals = [output["geometric_area_baseline_pct"]["background"]] + [summ[a]["background"]["mean_pct"] for a in archs]

        x = np.arange(len(labels_plot))
        p1 = ax.bar(x, nuc_vals, width=0.58, label="Núcleo", color="#d62728", edgecolor="black", alpha=0.88)
        p2 = ax.bar(x, cyt_vals, width=0.58, bottom=nuc_vals, label="Citoplasma", color="#1f77b4", edgecolor="black", alpha=0.88)
        bottom_bg = [n + c for n, c in zip(nuc_vals, cyt_vals)]
        p3 = ax.bar(x, bg_vals, width=0.58, bottom=bottom_bg, label="Fondo (fuera de la célula)", color="#cbd5e1", edgecolor="black", alpha=0.9)

        for i in range(len(labels_plot)):
            if nuc_vals[i] >= 6:
                ax.text(i, nuc_vals[i] / 2, f"{nuc_vals[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
            if cyt_vals[i] >= 8:
                ax.text(i, nuc_vals[i] + cyt_vals[i] / 2, f"{cyt_vals[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
            if bg_vals[i] >= 8:
                ax.text(i, bottom_bg[i] + bg_vals[i] / 2, f"{bg_vals[i]:.1f}%", ha="center", va="center", color="#1e293b", fontsize=8.5, fontweight="bold")

        ax.set_xticks(x)
        ax.set_xticklabels(labels_plot, fontsize=9, rotation=18, ha="right")
        ax.set_ylim(0, 105)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

    axes[0].set_ylabel("Proporción de energía de activación (%)", fontsize=10.5, fontweight="bold")
    axes[1].legend(loc="upper right", fontsize=9, framealpha=0.95)
    plt.suptitle(
        "Distribución de Energía de Activación (Energy-Based Pointing Game) sobre Contornos de SIPaKMeD",
        fontsize=12.5, fontweight="bold", y=1.02,
    )
    plt.tight_layout()
    fig_path = os.path.join(BASE_DIR, "figura_ebpg_localizacion_sipakmed.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Gráfico EBPG guardado en: {fig_path}", flush=True)


if __name__ == "__main__":
    main()

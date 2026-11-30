"""
Generates English-labeled versions of the two figures embedded in the English
Taller de Tesis II / ANID documents:
  - figura4_comparacion_justa_cnn_sipakmed_EN.png
  - figura2_explicabilidad_visual_xai_EN.png
Uses the already-saved fair_cnn_sipakmed_results.json and fair_resnet50_sipakmed.pth
so execution takes only a few seconds on MPS.
"""

import os
import json
import numpy as np
from PIL import Image

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import torch
import torch.nn.functional as F
from torchvision import transforms

from entrenamiento_justo_cnn_sipakmed import build_model, get_device, collect_sipakmed_cropped, SEED
from sklearn.model_selection import train_test_split
from xai_modules.score_cam import ScoreCAM
from xai_modules.grad_cam import GradCAM
from xai_modules.quantitative_metrics import calculate_deletion_auc

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        data = json.load(f)

    classes = data["protocol"]["classes"]
    short_classes = [c.replace("im_", "") for c in classes]
    results = data["results"]

    # 1. English Figure 4 (5-CNN Controlled Comparison + Validation Curves)
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))
    archs = [r["model"] for r in results]
    x = np.arange(len(archs))
    w = 0.25
    accs = [r["accuracy"] for r in results]
    f1s = [r["f1"] for r in results]
    aucs = [r["auc_roc"] for r in results]

    b1 = axes[0].bar(x - w, accs, w, label="Accuracy (%)", color="#1f77b4", edgecolor="black", alpha=0.88)
    b2 = axes[0].bar(x, f1s, w, label="Macro F1-Score (%)", color="#2ca02c", edgecolor="black", alpha=0.88)
    b3 = axes[0].bar(x + w, aucs, w, label="Macro AUC-ROC (%)", color="#d62728", edgecolor="black", alpha=0.88)

    for bars in [b1, b2, b3]:
        for bar in bars:
            h = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.4, f"{h:.1f}", ha="center", va="bottom", fontsize=8.5)

    axes[0].set_xticks(x)
    axes[0].set_xticklabels(archs, fontsize=10, fontweight="bold")
    axes[0].set_ylim(min(min(accs), min(f1s)) - 8, 103)
    axes[0].set_ylabel("Percentage (%)", fontsize=10.5, fontweight="bold")
    axes[0].set_title("(A) Held-Out Test Performance (15%, n=608) — Unified Protocol", fontsize=11, fontweight="bold")
    axes[0].legend(loc="lower right", fontsize=9)
    axes[0].grid(axis="y", linestyle="--", alpha=0.5)

    palette = {
        "AlexNet": "#ff7f0e",
        "MobileNetV2": "#2ca02c",
        "ResNet50": "#d62728",
        "EfficientNet_B0": "#1f77b4",
        "InceptionV3": "#9467bd",
    }
    for r in results:
        ep = range(1, len(r["history"]["val_acc"]) + 1)
        axes[1].plot(ep, r["history"]["val_acc"], marker="o", linewidth=2, label=r["model"], color=palette.get(r["model"]))
    axes[1].set_xlabel("Epoch", fontsize=10.5, fontweight="bold")
    axes[1].set_ylabel("Validation Accuracy (%)", fontsize=10.5, fontweight="bold")
    axes[1].set_title("(B) Validation Convergence (AdamW, Batch=32, End-to-End Fine-Tuning)", fontsize=11, fontweight="bold")
    axes[1].legend(loc="lower right", fontsize=9.5)
    axes[1].grid(True, linestyle="--", alpha=0.5)

    plt.suptitle(
        "Controlled Comparison of Pretrained CNN Architectures on SIPaKMeD (CROPPED, 5 Classes)",
        fontsize=12.5, fontweight="bold", y=1.02
    )
    plt.tight_layout()
    fig4_en = os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed_EN.png")
    plt.savefig(fig4_en, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Saved: {fig4_en}", flush=True)

    # 2. English Figure 2 (Real Grad-CAM & Score-CAM from ResNet50)
    device = get_device()
    best_res = max(results, key=lambda r: (r["f1"], r["accuracy"]))
    best_arch = best_res["model"]

    model = build_model(best_arch, len(classes))
    model.load_state_dict(torch.load(best_res["weights_path"], map_location=device))
    model.to(device)
    model.eval()

    sipakmed_dir = os.path.join(BASE_DIR, "Media", "SIPaKMeD")
    samples, _ = collect_sipakmed_cropped(sipakmed_dir)
    labels = [lbl for _, lbl in samples]
    idx_all = np.arange(len(samples))
    _, idx_temp, _, y_temp = train_test_split(idx_all, labels, test_size=0.30, stratify=labels, random_state=SEED)
    _, idx_test = train_test_split(idx_temp, test_size=0.50, stratify=y_temp, random_state=SEED)
    test_samples = [samples[i] for i in idx_test]

    eval_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    target_layer = model.layer4[-1]
    grad_cam = GradCAM(model, target_layer)
    score_cam = ScoreCAM(model, target_layer)

    chosen_cases = []
    for target_cls_idx in [0, 1]:
        for img_path, lbl in test_samples:
            if lbl != target_cls_idx:
                continue
            img = Image.open(img_path).convert("RGB")
            inp = eval_tf(img).unsqueeze(0).to(device)
            with torch.no_grad():
                probs = F.softmax(model(inp), dim=1)[0]
                pred_cls = probs.argmax().item()
                conf = probs[pred_cls].item()
            if pred_cls == lbl and conf >= 0.85:
                chosen_cases.append((img_path, lbl, pred_cls, conf))
                break

    fig, axes = plt.subplots(len(chosen_cases), 4, figsize=(16, 4.2 * len(chosen_cases)))
    cmap = plt.get_cmap("jet")
    for row_idx, (img_path, true_lbl, pred_cls, conf) in enumerate(chosen_cases):
        raw_img = Image.open(img_path).convert("RGB").resize((224, 224))
        img_np = np.array(raw_img) / 255.0
        inp = eval_tf(raw_img).unsqueeze(0).to(device)

        g_map = grad_cam.generate(inp, target_class=pred_cls)
        s_map = score_cam.generate(inp, target_class=pred_cls, batch_size=32)

        del_g = calculate_deletion_auc(model, inp, g_map, pred_cls, steps=50)
        del_s = calculate_deletion_auc(model, inp, s_map, pred_cls, steps=50)

        overlay_g = np.clip(0.55 * img_np + 0.45 * cmap(g_map)[:, :, :3], 0, 1)
        overlay_s = np.clip(0.55 * img_np + 0.45 * cmap(s_map)[:, :, :3], 0, 1)

        cls_label = short_classes[true_lbl]
        fname = os.path.basename(img_path)

        axes[row_idx, 0].imshow(img_np)
        axes[row_idx, 0].set_title(f"Original: {cls_label}\n({fname} | Conf: {conf*100:.1f}%)", fontsize=10, fontweight="bold")
        axes[row_idx, 0].axis("off")

        axes[row_idx, 1].imshow(overlay_g)
        axes[row_idx, 1].set_title(f"Real Grad-CAM ({best_arch})\nDeletion AUC = {del_g:.3f}", fontsize=10, fontweight="bold")
        axes[row_idx, 1].axis("off")

        im_s = axes[row_idx, 2].imshow(s_map, cmap="jet", vmin=0.0, vmax=1.0)
        axes[row_idx, 2].set_title("Real Score-CAM Map\n(Final Conv. Activations)", fontsize=10, fontweight="bold")
        axes[row_idx, 2].axis("off")
        fig.colorbar(im_s, ax=axes[row_idx, 2], fraction=0.046, pad=0.04)

        axes[row_idx, 3].imshow(overlay_s)
        axes[row_idx, 3].set_title(f"Score-CAM Overlay\nDeletion AUC = {del_s:.3f}", fontsize=10, fontweight="bold")
        axes[row_idx, 3].axis("off")

    grad_cam.remove_hooks()
    score_cam.remove_hook()

    plt.suptitle(
        f"Real Visual Explainability (Grad-CAM and Score-CAM) from {best_arch} on SIPaKMeD (Test)",
        fontsize=12.5, fontweight="bold", y=1.01
    )
    plt.tight_layout()
    fig2_en = os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai_EN.png")
    plt.savefig(fig2_en, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Saved: {fig2_en}", flush=True)


if __name__ == "__main__":
    main()

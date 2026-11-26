"""
Generación de Explicabilidad Visual Real (Score-CAM y Grad-CAM) y Gráficos
Comparativos desde los Modelos CNN Entrenados en Condiciones Justas.
==========================================================================
Reemplaza completamente la simulación gaussiana anterior en Figura 2 por
mapas de activación reales calculados directamente desde los pesos entrenados
en PyTorch, acompañados de su evaluación cuantitativa de fidelidad (Deletion AUC).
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
from entrenar_inceptionv3_sipakmed import build_inceptionv3
from sklearn.model_selection import train_test_split
from xai_modules.score_cam import ScoreCAM
from xai_modules.grad_cam import GradCAM
from xai_modules.quantitative_metrics import calculate_deletion_auc


def get_target_layer(model, arch_name: str):
    if arch_name == "AlexNet":
        return model.features[-1]
    if arch_name == "MobileNetV2":
        return model.features[-1]
    if arch_name == "ResNet50":
        return model.layer4[-1]
    if arch_name == "EfficientNet_B0":
        return model.features[-1]
    if arch_name == "InceptionV3":
        return model.Mixed_7c
    raise ValueError(f"Arquitectura desconocida: {arch_name}")


def load_trained_model(arch_name: str, weights_path: str, num_classes: int, device):
    if arch_name == "InceptionV3":
        model = build_inceptionv3(num_classes)
    else:
        model = build_model(arch_name, num_classes)
    state = torch.load(weights_path, map_location=device)
    model.load_state_dict(state)
    model.to(device)
    model.eval()
    return model


def get_eval_transform(arch_name: str):
    size = (299, 299) if arch_name == "InceptionV3" else (224, 224)
    return transforms.Compose([
        transforms.Resize(size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])


def generate_figures_and_xai():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    results_json = os.path.join(base_dir, "fair_cnn_sipakmed_results.json")
    if not os.path.exists(results_json):
        raise FileNotFoundError(f"No se encontró {results_json}. Ejecute primero entrenamiento_justo_cnn_sipakmed.py")

    with open(results_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    classes = data["protocol"]["classes"]
    short_classes = [c.replace("im_", "") for c in classes]
    results = data["results"]
    device = get_device()
    print(f"Dispositivo XAI: {device}", flush=True)

    # Reconstruir exactamente el mismo split de test (15%, seed=42)
    sipakmed_dir = os.path.join(base_dir, "Media", "SIPaKMeD")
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

    # Seleccionar el mejor modelo según F1-Macro en test
    best_res = max(results, key=lambda r: (r["f1"], r["accuracy"]))
    best_arch = best_res["model"]
    print(f"Mejor arquitectura en condiciones justas: {best_arch} (F1={best_res['f1']:.2f}%, Acc={best_res['accuracy']:.2f}%)", flush=True)

    # -------------------------------------------------------------------------
    # 1. Evaluación cuantitativa de XAI (Grad-CAM vs Score-CAM Deletion AUC)
    #    sobre 10 imágenes reales de test (2 por clase) para el mejor modelo,
    #    y 5 imágenes (1 por clase) para comparar las 4 arquitecturas.
    # -------------------------------------------------------------------------
    per_class_samples = {c: [] for c in range(len(classes))}
    for path, lbl in test_samples:
        if len(per_class_samples[lbl]) < 2:
            per_class_samples[lbl].append((path, lbl))
        if all(len(v) == 2 for v in per_class_samples.values()):
            break

    eval_subset_10 = [item for c in range(len(classes)) for item in per_class_samples[c]]
    eval_subset_5 = [per_class_samples[c][0] for c in range(len(classes))]

    xai_summary = []
    for r in results:
        arch = r["model"]
        model = load_trained_model(arch, r["weights_path"], len(classes), device)
        target_layer = get_target_layer(model, arch)

        grad_cam = GradCAM(model, target_layer)
        score_cam = ScoreCAM(model, target_layer)

        del_grad_list = []
        del_score_list = []
        subset = eval_subset_10 if arch == best_arch else eval_subset_5

        arch_tf = get_eval_transform(arch)
        for img_path, true_lbl in subset:
            img = Image.open(img_path).convert("RGB")
            inp = arch_tf(img).unsqueeze(0).to(device)
            with torch.no_grad():
                logits = model(inp)
                pred_cls = logits.argmax(dim=1).item()

            g_map = grad_cam.generate(inp, target_class=pred_cls)
            s_map = score_cam.generate(inp, target_class=pred_cls, batch_size=32)

            del_grad = calculate_deletion_auc(model, inp, g_map, pred_cls, steps=50)
            del_score = calculate_deletion_auc(model, inp, s_map, pred_cls, steps=50)
            del_grad_list.append(float(del_grad))
            del_score_list.append(float(del_score))

        grad_cam.remove_hooks()
        score_cam.remove_hook()

        entry = {
            "model": arch,
            "n_images": len(subset),
            "gradcam_deletion_auc_mean": round(float(np.mean(del_grad_list)), 4),
            "gradcam_deletion_auc_std": round(float(np.std(del_grad_list)), 4),
            "scorecam_deletion_auc_mean": round(float(np.mean(del_score_list)), 4),
            "scorecam_deletion_auc_std": round(float(np.std(del_score_list)), 4),
        }
        xai_summary.append(entry)
        print(
            f"  [XAI] {arch} (n={len(subset)}): Grad-CAM Del-AUC={entry['gradcam_deletion_auc_mean']:.4f} | "
            f"Score-CAM Del-AUC={entry['scorecam_deletion_auc_mean']:.4f}",
            flush=True,
        )

    xai_json_path = os.path.join(base_dir, "fair_xai_sipakmed_metrics.json")
    with open(xai_json_path, "w", encoding="utf-8") as f:
        json.dump({"best_model": best_arch, "xai_metrics": xai_summary}, f, indent=2, ensure_ascii=False)

    # -------------------------------------------------------------------------
    # 2. Figura 2 REAL: Score-CAM y Grad-CAM salidos del mejor modelo entrenado
    #    sobre 2 imágenes reales del conjunto de prueba (Dyskeratotic y Koilocytotic)
    # -------------------------------------------------------------------------
    best_model = load_trained_model(best_arch, best_res["weights_path"], len(classes), device)
    target_layer = get_target_layer(best_model, best_arch)
    grad_cam = GradCAM(best_model, target_layer)
    score_cam = ScoreCAM(best_model, target_layer)

    best_tf = get_eval_transform(best_arch)
    best_size = (299, 299) if best_arch == "InceptionV3" else (224, 224)

    # Elegir 2 casos anormales correctamente clasificados del conjunto de prueba
    chosen_cases = []
    for target_cls_idx in [0, 1]:  # 0: Dyskeratotic, 1: Koilocytotic
        for img_path, lbl in test_samples:
            if lbl != target_cls_idx:
                continue
            img = Image.open(img_path).convert("RGB")
            inp = best_tf(img).unsqueeze(0).to(device)
            with torch.no_grad():
                probs = F.softmax(best_model(inp), dim=1)[0]
                pred_cls = probs.argmax().item()
                conf = probs[pred_cls].item()
            if pred_cls == lbl and conf >= 0.85:
                chosen_cases.append((img_path, lbl, pred_cls, conf))
                break

    fig, axes = plt.subplots(len(chosen_cases), 4, figsize=(16, 4.2 * len(chosen_cases)))
    if len(chosen_cases) == 1:
        axes = np.expand_dims(axes, axis=0)

    cmap = plt.get_cmap("jet")
    for row_idx, (img_path, true_lbl, pred_cls, conf) in enumerate(chosen_cases):
        raw_img = Image.open(img_path).convert("RGB").resize(best_size)
        img_np = np.array(raw_img) / 255.0
        inp = best_tf(raw_img).unsqueeze(0).to(device)

        g_map = grad_cam.generate(inp, target_class=pred_cls)
        s_map = score_cam.generate(inp, target_class=pred_cls, batch_size=32)

        del_g = calculate_deletion_auc(best_model, inp, g_map, pred_cls, steps=50)
        del_s = calculate_deletion_auc(best_model, inp, s_map, pred_cls, steps=50)

        overlay_g = np.clip(0.55 * img_np + 0.45 * cmap(g_map)[:, :, :3], 0, 1)
        overlay_s = np.clip(0.55 * img_np + 0.45 * cmap(s_map)[:, :, :3], 0, 1)

        cls_label = short_classes[true_lbl]
        fname = os.path.basename(img_path)

        axes[row_idx, 0].imshow(img_np)
        axes[row_idx, 0].set_title(
            f"Original: {cls_label}\n({fname} | Conf: {conf*100:.1f}%)",
            fontsize=10, fontweight="bold"
        )
        axes[row_idx, 0].axis("off")

        axes[row_idx, 1].imshow(overlay_g)
        axes[row_idx, 1].set_title(
            f"Grad-CAM real ({best_arch})\nDeletion AUC = {del_g:.3f}",
            fontsize=10, fontweight="bold"
        )
        axes[row_idx, 1].axis("off")

        im_s = axes[row_idx, 2].imshow(s_map, cmap="jet", vmin=0.0, vmax=1.0)
        axes[row_idx, 2].set_title(
            f"Mapa Score-CAM real\n(Activaciones capa final)",
            fontsize=10, fontweight="bold"
        )
        axes[row_idx, 2].axis("off")
        fig.colorbar(im_s, ax=axes[row_idx, 2], fraction=0.046, pad=0.04)

        axes[row_idx, 3].imshow(overlay_s)
        axes[row_idx, 3].set_title(
            f"Superposición Score-CAM\nDeletion AUC = {del_s:.3f}",
            fontsize=10, fontweight="bold"
        )
        axes[row_idx, 3].axis("off")

    grad_cam.remove_hooks()
    score_cam.remove_hook()

    plt.suptitle(
        f"Figura 2: Explicabilidad Visual Real (Grad-CAM y Score-CAM) desde {best_arch} en SIPaKMeD (Test)",
        fontsize=12.5, fontweight="bold", y=1.01
    )
    plt.tight_layout()
    fig2_path = os.path.join(base_dir, "figura2_explicabilidad_visual_xai.png")
    plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Figura 2 (XAI REAL) guardada en: {fig2_path}", flush=True)

    # -------------------------------------------------------------------------
    # 3. Figura 4: Comparación Justa de las 4 CNNs en SIPaKMeD + Curvas val_acc
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

    archs = [r["model"] for r in results]
    x = np.arange(len(archs))
    w = 0.25
    accs = [r["accuracy"] for r in results]
    f1s = [r["f1"] for r in results]
    aucs = [r["auc_roc"] for r in results]

    b1 = axes[0].bar(x - w, accs, w, label="Accuracy (%)", color="#1f77b4", edgecolor="black", alpha=0.88)
    b2 = axes[0].bar(x, f1s, w, label="F1-Score Macro (%)", color="#2ca02c", edgecolor="black", alpha=0.88)
    b3 = axes[0].bar(x + w, aucs, w, label="AUC-ROC Macro (%)", color="#d62728", edgecolor="black", alpha=0.88)

    for bars in [b1, b2, b3]:
        for bar in bars:
            h = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.4, f"{h:.1f}", ha="center", va="bottom", fontsize=8.5)

    axes[0].set_xticks(x)
    axes[0].set_xticklabels(archs, fontsize=10, fontweight="bold")
    axes[0].set_ylim(min(min(accs), min(f1s)) - 8, 103)
    axes[0].set_ylabel("Porcentaje (%)", fontsize=10.5, fontweight="bold")
    axes[0].set_title("(A) Desempeño en Prueba (15%, n=608) — Condiciones Idénticas", fontsize=11, fontweight="bold")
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
    axes[1].set_xlabel("Época", fontsize=10.5, fontweight="bold")
    axes[1].set_ylabel("Accuracy en Validación (%)", fontsize=10.5, fontweight="bold")
    axes[1].set_title("(B) Convergencia en Validación (Mismo AdamW, Batch=32, Fine-Tuning)", fontsize=11, fontweight="bold")
    axes[1].legend(loc="lower right", fontsize=9.5)
    axes[1].grid(True, linestyle="--", alpha=0.5)

    plt.suptitle(
        "Figura 4: Comparación Controlada de Arquitecturas CNN en SIPaKMeD (CROPPED, 5 Clases)",
        fontsize=12.5, fontweight="bold", y=1.02
    )
    plt.tight_layout()
    fig4_path = os.path.join(base_dir, "figura4_comparacion_justa_cnn_sipakmed.png")
    plt.savefig(fig4_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Figura 4 guardada en: {fig4_path}", flush=True)

    # -------------------------------------------------------------------------
    # 4. Figura 5: Matriz de Confusión del Mejor Modelo CNN en SIPaKMeD (Test)
    # -------------------------------------------------------------------------
    cm = np.array(best_res["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(8, 6.5))
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Cantidad de células", fontsize=10)
    ax.set_xticks(np.arange(len(short_classes)))
    ax.set_yticks(np.arange(len(short_classes)))
    ax.set_xticklabels(short_classes, rotation=25, ha="right", fontsize=9.5)
    ax.set_yticklabels(short_classes, fontsize=9.5)
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j, i, format(cm[i, j], "d"),
                ha="center", va="center", fontsize=10.5, fontweight="bold",
                color="white" if cm[i, j] > thresh else "black",
            )
    ax.set_xlabel("Clase Predicha", fontsize=11, fontweight="bold")
    ax.set_ylabel("Clase Real", fontsize=11, fontweight="bold")
    ax.set_title(
        f"Figura 5: Matriz de Confusión de {best_arch} en SIPaKMeD (Test, n=608 | Acc={best_res['accuracy']:.2f}%)",
        fontsize=11.5, fontweight="bold", pad=12
    )
    plt.tight_layout()
    fig5_path = os.path.join(base_dir, "figura5_matriz_confusion_mejor_cnn.png")
    plt.savefig(fig5_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Figura 5 guardada en: {fig5_path}", flush=True)


if __name__ == "__main__":
    generate_figures_and_xai()

"""
Entrenamiento Comparativo Justo de Arquitecturas CNN en SIPaKMeD (PyTorch)
==========================================================================
Corrige la observación metodológica sobre la desigualdad en las condiciones de
entrenamiento entre AlexNet y el resto de arquitecturas.

Protocolo experimental unificado (idéntico para AlexNet, MobileNetV2, ResNet50
y EfficientNet-B0):
  - Dataset principal: SIPaKMeD (células individuales CROPPED, 5 clases).
  - Partición estratificada fija (seed=42): 70% Train / 15% Val / 15% Test.
  - Preprocesamiento idéntico: Resize(224x224) + Normalización ImageNet.
  - Data Augmentation idéntico en Train: RandomHorizontalFlip, RandomVerticalFlip,
    RandomRotation(15).
  - Transfer Learning unificado: pesos ImageNet1K_V1, cabeza Dropout(0.3)+Linear,
    fine-tuning completo en todas las arquitecturas.
  - Optimización idéntica: AdamW(lr=1e-4, weight_decay=1e-4), CrossEntropyLoss,
    batch_size=32, ReduceLROnPlateau, EarlyStopping(patience=4) sobre val_loss.
"""

import os
import json
import time
import copy
import random
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    recall_score,
    precision_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms

SEED = 42
BATCH_SIZE = 32
EPOCHS = 12
PATIENCE = 4
LR = 1e-4
WEIGHT_DECAY = 1e-4


def set_seed(seed: int = SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if torch.backends.mps.is_available():
        torch.mps.manual_seed(seed)


def get_device():
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def collect_sipakmed_cropped(root_dir: str):
    """Recopila únicamente las imágenes de células individuales (carpetas CROPPED)."""
    root = Path(root_dir)
    class_dirs = sorted([d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")])
    classes = [d.name for d in class_dirs]
    samples = []
    valid_ext = {".bmp", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}

    for cls_idx, cls_dir in enumerate(class_dirs):
        cropped_dirs = list(cls_dir.rglob("CROPPED"))
        search_dirs = cropped_dirs if cropped_dirs else [cls_dir]
        for sdir in search_dirs:
            for p in sorted(sdir.iterdir()):
                if p.is_file() and p.suffix.lower() in valid_ext:
                    samples.append((str(p), cls_idx))

    return samples, classes


class PathImageDataset(Dataset):
    def __init__(self, samples, transform=None):
        self.samples = samples
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]
        with Image.open(path) as img:
            img = img.convert("RGB")
            if self.transform:
                img = self.transform(img)
        return img, label


def build_model(arch_name: str, num_classes: int):
    """Construye cada arquitectura con pesos ImageNet y cabeza equivalente."""
    if arch_name == "AlexNet":
        model = models.alexnet(weights=models.AlexNet_Weights.IMAGENET1K_V1)
        in_f = model.classifier[6].in_features
        model.classifier[6] = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_f, num_classes),
        )
    elif arch_name == "MobileNetV2":
        model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
        in_f = model.classifier[1].in_features
        model.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_f, num_classes),
        )
    elif arch_name == "ResNet50":
        model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
        in_f = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_f, num_classes),
        )
    elif arch_name == "EfficientNet_B0":
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
        in_f = model.classifier[1].in_features
        model.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_f, num_classes),
        )
    else:
        raise ValueError(f"Arquitectura no soportada: {arch_name}")

    # Todas las capas descongeladas (fine-tuning completo unificado)
    for p in model.parameters():
        p.requires_grad = True
    return model


def compute_metrics(y_true, y_pred, y_prob, num_classes):
    acc = accuracy_score(y_true, y_pred)
    sens = recall_score(y_true, y_pred, average="macro", zero_division=0)
    prec = precision_score(y_true, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)

    cm = confusion_matrix(y_true, y_pred, labels=list(range(num_classes)))
    specs = []
    for i in range(num_classes):
        tp = cm[i, i]
        fp = cm[:, i].sum() - tp
        fn = cm[i, :].sum() - tp
        tn = cm.sum() - (tp + fp + fn)
        specs.append(tn / (tn + fp) if (tn + fp) > 0 else 0.0)
    spec = float(np.mean(specs))

    try:
        auc_roc = roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro")
    except Exception:
        auc_roc = 0.0

    return {
        "accuracy": round(acc * 100, 2),
        "sensitivity": round(sens * 100, 2),
        "specificity": round(spec * 100, 2),
        "precision": round(prec * 100, 2),
        "f1": round(f1 * 100, 2),
        "auc_roc": round(auc_roc * 100, 2),
        "confusion_matrix": cm.tolist(),
    }


def evaluate_loader(model, loader, criterion, device):
    model.eval()
    total_loss = 0.0
    all_true, all_pred, all_prob = [], [], []
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            loss = criterion(logits, y)
            total_loss += loss.item() * x.size(0)
            probs = F.softmax(logits, dim=1)
            preds = logits.argmax(dim=1)
            all_true.extend(y.cpu().numpy().tolist())
            all_pred.extend(preds.cpu().numpy().tolist())
            all_prob.extend(probs.cpu().numpy().tolist())
    avg_loss = total_loss / len(loader.dataset)
    return avg_loss, np.array(all_true), np.array(all_pred), np.array(all_prob)


def train_one_architecture(arch_name, train_loader, val_loader, test_loader, num_classes, device, models_dir):
    print("\n" + "=" * 76, flush=True)
    print(f" Entrenando {arch_name} (Condiciones Unificadas - SIPaKMeD CROPPED)", flush=True)
    print("=" * 76, flush=True)

    set_seed(SEED)
    model = build_model(arch_name, num_classes).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=2
    )

    best_val_loss = float("inf")
    best_weights = copy.deepcopy(model.state_dict())
    best_epoch = 0
    epochs_no_improve = 0
    history = {"train_loss": [], "val_loss": [], "val_acc": []}

    t0 = time.time()
    for epoch in range(1, EPOCHS + 1):
        model.train()
        running_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * x.size(0)

        train_loss = running_loss / len(train_loader.dataset)
        val_loss, y_val_true, y_val_pred, _ = evaluate_loader(model, val_loader, criterion, device)
        val_acc = accuracy_score(y_val_true, y_val_pred) * 100.0
        scheduler.step(val_loss)

        history["train_loss"].append(round(train_loss, 4))
        history["val_loss"].append(round(val_loss, 4))
        history["val_acc"].append(round(val_acc, 2))

        print(
            f"  Época {epoch:02d}/{EPOCHS} | train_loss={train_loss:.4f} | "
            f"val_loss={val_loss:.4f} | val_acc={val_acc:.2f}% | lr={optimizer.param_groups[0]['lr']:.1e}",
            flush=True,
        )

        if val_loss < best_val_loss - 1e-4:
            best_val_loss = val_loss
            best_weights = copy.deepcopy(model.state_dict())
            best_epoch = epoch
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= PATIENCE:
                print(f"  EarlyStopping activado en época {epoch} (mejor época: {best_epoch}).", flush=True)
                break

    elapsed_sec = round(time.time() - t0, 1)
    model.load_state_dict(best_weights)

    # Guardar pesos del mejor modelo
    save_path = os.path.join(models_dir, f"fair_{arch_name.lower()}_sipakmed.pth")
    torch.save(model.state_dict(), save_path)

    # Evaluación final en Test (15% nunca visto)
    test_loss, y_true, y_pred, y_prob = evaluate_loader(model, test_loader, criterion, device)
    metrics = compute_metrics(y_true, y_pred, y_prob, num_classes)
    metrics.update({
        "model": arch_name,
        "dataset": "SIPaKMeD_CROPPED",
        "test_loss": round(test_loss, 4),
        "best_epoch": best_epoch,
        "epochs_run": len(history["train_loss"]),
        "train_time_sec": elapsed_sec,
        "total_params": total_params,
        "trainable_params": trainable_params,
        "weights_path": save_path,
        "history": history,
    })

    print(
        f"  [TEST] {arch_name}: Acc={metrics['accuracy']:.2f}% | Sens={metrics['sensitivity']:.2f}% | "
        f"Spec={metrics['specificity']:.2f}% | F1={metrics['f1']:.2f}% | AUC={metrics['auc_roc']:.2f}% "
        f"({elapsed_sec}s)",
        flush=True,
    )
    return metrics


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sipakmed_dir = os.path.join(base_dir, "Media", "SIPaKMeD")
    models_dir = os.path.join(base_dir, "Media", "models")
    os.makedirs(models_dir, exist_ok=True)

    set_seed(SEED)
    device = get_device()
    print(f"Dispositivo activo: {device}", flush=True)

    samples, classes = collect_sipakmed_cropped(sipakmed_dir)
    labels = [lbl for _, lbl in samples]
    num_classes = len(classes)
    print(f"SIPaKMeD (CROPPED): {len(samples)} células en {num_classes} clases: {classes}", flush=True)

    # Partición estratificada fija: 70% Train / 15% Val / 15% Test
    idx_all = np.arange(len(samples))
    idx_train, idx_temp, y_train, y_temp = train_test_split(
        idx_all, labels, test_size=0.30, stratify=labels, random_state=SEED
    )
    idx_val, idx_test = train_test_split(
        idx_temp, test_size=0.50, stratify=y_temp, random_state=SEED
    )

    train_samples = [samples[i] for i in idx_train]
    val_samples = [samples[i] for i in idx_val]
    test_samples = [samples[i] for i in idx_test]

    print(
        f"Partición estratificada (seed={SEED}): Train={len(train_samples)} (70%), "
        f"Val={len(val_samples)} (15%), Test={len(test_samples)} (15%)",
        flush=True,
    )

    imagenet_mean = [0.485, 0.456, 0.406]
    imagenet_std = [0.229, 0.224, 0.225]

    train_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])
    eval_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])

    train_loader = DataLoader(PathImageDataset(train_samples, train_tf), batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
    val_loader = DataLoader(PathImageDataset(val_samples, eval_tf), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    test_loader = DataLoader(PathImageDataset(test_samples, eval_tf), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    architectures = ["AlexNet", "MobileNetV2", "ResNet50", "EfficientNet_B0"]
    results = []
    for arch in architectures:
        res = train_one_architecture(
            arch, train_loader, val_loader, test_loader, num_classes, device, models_dir
        )
        results.append(res)

    output = {
        "protocol": {
            "dataset": "SIPaKMeD (CROPPED - células individuales)",
            "total_images": len(samples),
            "classes": classes,
            "split": {"train": len(train_samples), "val": len(val_samples), "test": len(test_samples)},
            "seed": SEED,
            "input_size": [224, 224],
            "normalization": {"mean": imagenet_mean, "std": imagenet_std},
            "augmentation": "RandomHorizontalFlip(0.5), RandomVerticalFlip(0.5), RandomRotation(15)",
            "optimizer": f"AdamW(lr={LR}, weight_decay={WEIGHT_DECAY})",
            "scheduler": "ReduceLROnPlateau(factor=0.5, patience=2)",
            "batch_size": BATCH_SIZE,
            "max_epochs": EPOCHS,
            "early_stopping_patience": PATIENCE,
            "fine_tuning": "Full fine-tuning (todas las capas entrenables en todas las arquitecturas)",
            "device": str(device),
        },
        "test_samples_preview": test_samples[:20],
        "results": results,
    }

    out_path = os.path.join(base_dir, "fair_cnn_sipakmed_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 76)
    print(" RESUMEN COMPARATIVO JUSTO EN SIPaKMeD (CONJUNTO DE PRUEBA - 15%)")
    print("=" * 76)
    header = f"{'Arquitectura':<18} {'Acc':>7} {'Sens':>7} {'Spec':>7} {'Prec':>7} {'F1':>7} {'AUC':>7} {'Época':>6} {'Tiempo':>7}"
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r['model']:<18} {r['accuracy']:6.2f}% {r['sensitivity']:6.2f}% "
            f"{r['specificity']:6.2f}% {r['precision']:6.2f}% {r['f1']:6.2f}% "
            f"{r['auc_roc']:6.2f}% {r['best_epoch']:>6d} {r['train_time_sec']:6.1f}s"
        )
    print(f"\nResultados guardados en: {out_path}")


if __name__ == "__main__":
    main()

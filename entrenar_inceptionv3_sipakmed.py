"""
Entrenamiento de InceptionV3 en PyTorch bajo el mismo protocolo unificado
sobre SIPaKMeD (CROPPED, 4.049 células, 5 clases).
Nota metodológica: InceptionV3 exige resolución nativa de 299x299 px en
torchvision; todas las demás condiciones (split 70/15/15 con seed=42,
normalización ImageNet, data augmentation, fine-tuning completo, AdamW,
batch_size=32, ReduceLROnPlateau y EarlyStopping) son idénticas al resto
de arquitecturas de entrenamiento_justo_cnn_sipakmed.py.
"""

import os
import json
import time
import copy

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import models, transforms

from entrenamiento_justo_cnn_sipakmed import (
    SEED,
    BATCH_SIZE,
    EPOCHS,
    PATIENCE,
    LR,
    WEIGHT_DECAY,
    set_seed,
    get_device,
    collect_sipakmed_cropped,
    PathImageDataset,
    compute_metrics,
)


def build_inceptionv3(num_classes: int):
    model = models.inception_v3(
        weights=models.Inception_V3_Weights.IMAGENET1K_V1,
        aux_logits=True,
    )
    in_f = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_f, num_classes),
    )
    if model.AuxLogits is not None:
        aux_in = model.AuxLogits.fc.in_features
        model.AuxLogits.fc = nn.Linear(aux_in, num_classes)

    for p in model.parameters():
        p.requires_grad = True
    return model


def evaluate_inception(model, loader, criterion, device):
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

    imagenet_mean = [0.485, 0.456, 0.406]
    imagenet_std = [0.229, 0.224, 0.225]

    train_tf = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])
    eval_tf = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.ToTensor(),
        transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
    ])

    train_loader = DataLoader(PathImageDataset(train_samples, train_tf), batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
    val_loader = DataLoader(PathImageDataset(val_samples, eval_tf), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    test_loader = DataLoader(PathImageDataset(test_samples, eval_tf), batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    print("=" * 76, flush=True)
    print(" Entrenando InceptionV3 (PyTorch, 299x299, Condiciones Unificadas - SIPaKMeD)", flush=True)
    print("=" * 76, flush=True)

    set_seed(SEED)
    model = build_inceptionv3(num_classes).to(device)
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
            out = model(x)
            loss = criterion(out.logits, y) + 0.4 * criterion(out.aux_logits, y)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * x.size(0)

        train_loss = running_loss / len(train_loader.dataset)
        val_loss, y_val_true, y_val_pred, _ = evaluate_inception(model, val_loader, criterion, device)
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

    save_path = os.path.join(models_dir, "fair_inceptionv3_sipakmed.pth")
    torch.save(model.state_dict(), save_path)

    test_loss, y_true, y_pred, y_prob = evaluate_inception(model, test_loader, criterion, device)
    metrics = compute_metrics(y_true, y_pred, y_prob, num_classes)
    metrics.update({
        "model": "InceptionV3",
        "dataset": "SIPaKMeD_CROPPED",
        "input_size": [299, 299],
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
        f"  [TEST] InceptionV3: Acc={metrics['accuracy']:.2f}% | Sens={metrics['sensitivity']:.2f}% | "
        f"Spec={metrics['specificity']:.2f}% | F1={metrics['f1']:.2f}% | AUC={metrics['auc_roc']:.2f}% "
        f"({elapsed_sec}s)",
        flush=True,
    )

    # 1. Actualizar fair_cnn_sipakmed_results.json
    fair_json_path = os.path.join(base_dir, "fair_cnn_sipakmed_results.json")
    with open(fair_json_path, "r", encoding="utf-8") as f:
        fair_data = json.load(f)

    fair_data["results"] = [r for r in fair_data["results"] if r["model"] != "InceptionV3"]
    fair_data["results"].append(metrics)
    fair_data["protocol"]["inceptionv3_note"] = "InceptionV3 utiliza su resolución nativa 299x299 px en PyTorch; el resto del protocolo es idéntico."
    with open(fair_json_path, "w", encoding="utf-8") as f:
        json.dump(fair_data, f, indent=2, ensure_ascii=False)
    print(f"[+] Actualizado {fair_json_path}", flush=True)

    # 2. Actualizar image_metrics.json
    img_json_path = os.path.join(base_dir, "image_metrics.json")
    with open(img_json_path, "r", encoding="utf-8") as f:
        img_metrics = json.load(f)

    img_metrics = [m for m in img_metrics if not (m.get("dataset") == "SIPaKMeD" and m.get("model") == "InceptionV3")]
    img_metrics.append({
        "dataset": "SIPaKMeD",
        "model": "InceptionV3",
        "accuracy": f"{metrics['accuracy']:.2f}%",
        "sensitivity": f"{metrics['sensitivity']:.2f}%",
        "specificity": f"{metrics['specificity']:.2f}%",
        "precision": f"{metrics['precision']:.2f}%",
        "f1": f"{metrics['f1']:.2f}%",
        "auc_roc": f"{metrics['auc_roc']:.2f}%",
    })
    with open(img_json_path, "w", encoding="utf-8") as f:
        json.dump(img_metrics, f, indent=4)
    print(f"[+] Actualizado {img_json_path}", flush=True)


if __name__ == "__main__":
    main()

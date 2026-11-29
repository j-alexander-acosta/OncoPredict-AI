"""
Calibración de umbrales de decisión (Threshold Moving) sin fuga de datos
sobre la extensión tabular UCI (Random Forest, XGBoost y Regresión Logística).

El umbral óptimo p* se selecciona únicamente mediante validación cruzada
estratificada (5-fold) sobre el conjunto de entrenamiento (maximización del
índice de Youden J = Sensibilidad + Especificidad - 1), y luego se aplica una
sola vez sobre el conjunto de prueba reservado (15%, n=129).
"""

import os
import json
import warnings
warnings.filterwarnings("ignore")

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    recall_score,
    precision_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SEED = 42


def eval_at_threshold(y_true, y_prob, thr):
    y_pred = (y_prob >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    acc = accuracy_score(y_true, y_pred)
    sens = recall_score(y_true, y_pred, zero_division=0)
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    prec = precision_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    auc = roc_auc_score(y_true, y_prob)
    return {
        "threshold": round(float(thr), 3),
        "accuracy": round(acc * 100, 2),
        "sensitivity": round(sens * 100, 2),
        "specificity": round(spec * 100, 2),
        "precision": round(prec * 100, 2),
        "f1": round(f1 * 100, 2),
        "auc_roc": round(auc * 100, 2),
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
    }


def find_oof_youden_threshold(model_fn, X_train_raw, y_train):
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    oof_probs = np.zeros(len(y_train))

    for tr_idx, va_idx in skf.split(X_train_raw, y_train):
        X_tr, X_va = X_train_raw.iloc[tr_idx], X_train_raw.iloc[va_idx]
        y_tr = y_train.iloc[tr_idx]

        imp = SimpleImputer(strategy="median")
        X_tr_i = imp.fit_transform(X_tr)
        X_va_i = imp.transform(X_va)

        sc = StandardScaler()
        X_tr_s = sc.fit_transform(X_tr_i)
        X_va_s = sc.transform(X_va_i)

        sm = SMOTE(random_state=SEED)
        X_tr_b, y_tr_b = sm.fit_resample(X_tr_s, y_tr)

        clf = model_fn()
        clf.fit(X_tr_b, y_tr_b)
        oof_probs[va_idx] = clf.predict_proba(X_va_s)[:, 1]

    best_thr, best_j = 0.5, -1.0
    for thr in np.linspace(0.05, 0.80, 151):
        y_p = (oof_probs >= thr).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_train, y_p).ravel()
        sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        j = sens + spec - 1.0
        if j > best_j:
            best_j = j
            best_thr = thr
    return float(best_thr), float(best_j)


def main():
    csv_path = os.path.join(BASE_DIR, "Media", "risk_factors_cervical_cancer.csv")
    df = pd.read_csv(csv_path).replace("?", np.nan)
    df = df.drop(columns=["Hinselmann", "Schiller", "Citology"], errors="ignore")
    X = df.drop(columns=["Biopsy"]).astype(float)
    y = df["Biopsy"].astype(int)

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=SEED
    )

    imp = SimpleImputer(strategy="median")
    X_train_i = imp.fit_transform(X_train_raw)
    X_test_i = imp.transform(X_test_raw)

    sc = StandardScaler()
    X_train_s = sc.fit_transform(X_train_i)
    X_test_s = sc.transform(X_test_i)

    sm = SMOTE(random_state=SEED)
    X_train_b, y_train_b = sm.fit_resample(X_train_s, y_train)

    model_specs = {
        "Regresión Logística": lambda: LogisticRegression(max_iter=1000, random_state=SEED),
        "Random Forest": lambda: RandomForestClassifier(n_estimators=100, random_state=SEED),
        "XGBoost": lambda: XGBClassifier(eval_metric="logloss", random_state=SEED),
    }

    results = []
    curves = {}
    for name, fn in model_specs.items():
        opt_thr, oof_j = find_oof_youden_threshold(fn, X_train_raw, y_train)
        clf = fn()
        clf.fit(X_train_b, y_train_b)
        y_prob = clf.predict_proba(X_test_s)[:, 1]

        res_default = eval_at_threshold(y_test, y_prob, 0.50)
        res_opt = eval_at_threshold(y_test, y_prob, opt_thr)
        results.append({
            "model": name,
            "oof_youden_j": round(oof_j, 4),
            "default_050": res_default,
            "calibrated_oof": res_opt,
        })

        thrs = np.linspace(0.02, 0.90, 89)
        sens_c, spec_c = [], []
        for t in thrs:
            m = eval_at_threshold(y_test, y_prob, t)
            sens_c.append(m["sensitivity"])
            spec_c.append(m["specificity"])
        curves[name] = (thrs, sens_c, spec_c, opt_thr)

        print(
            f"{name:<22} | p=0.50: Sens={res_default['sensitivity']:5.1f}%, Spec={res_default['specificity']:5.1f}%, TP={res_default['tp']}/8"
            f" || p*={opt_thr:.2f} (CV): Sens={res_opt['sensitivity']:5.1f}%, Spec={res_opt['specificity']:5.1f}%, TP={res_opt['tp']}/8, FP={res_opt['fp']}"
        )

    out_json = os.path.join(BASE_DIR, "tabular_threshold_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    # Figura 6: Curvas de Sensibilidad y Especificidad vs. Umbral en Random Forest y XGBoost
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    for ax, mname in zip(axes, ["Random Forest", "XGBoost"]):
        thrs, sens_c, spec_c, opt_thr = curves[mname]
        ax.plot(thrs, sens_c, label="Sensibilidad (Recall %)", color="#d62728", linewidth=2.2)
        ax.plot(thrs, spec_c, label="Especificidad (%)", color="#1f77b4", linewidth=2.2)
        ax.axvline(0.50, color="gray", linestyle=":", linewidth=1.6, label="Umbral estándar (0.50)")
        ax.axvline(opt_thr, color="#2ca02c", linestyle="--", linewidth=2.0, label=f"Umbral calibrado CV (p*={opt_thr:.3f})")
        ax.set_xlabel("Umbral de decisión (probabilidad)", fontsize=10.5, fontweight="bold")
        ax.set_ylabel("Porcentaje (%)", fontsize=10.5, fontweight="bold")
        ax.set_title(f"{mname} — Prueba UCI (n=129)", fontsize=11.5, fontweight="bold")
        ax.set_ylim(-3, 105)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="best", fontsize=8.8)

    plt.suptitle(
        "Efecto de la Calibración de Umbral (Youden en CV 5-Fold) sobre Sensibilidad y Especificidad (UCI)",
        fontsize=12, fontweight="bold", y=1.02,
    )
    plt.tight_layout()
    fig6_path = os.path.join(BASE_DIR, "figura6_calibracion_umbrales_uci.png")
    plt.savefig(fig6_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[+] Figura 6 guardada en: {fig6_path}")


if __name__ == "__main__":
    main()

"""
Script de Entrenamiento y Exportación Visual de Reglas de Decisión (CART)
para el Cribado Clínico de Cáncer Cervicouterino (OncoPredict AI).

Genera:
1. Diagrama vectorial/alta resolución del árbol de ruteo (PNG a 300 DPI y SVG).
2. Archivo Graphviz (.dot) opcional para compilación en LaTeX / IEEE.
3. Reglas de decisión booleanas en texto plano para auditoría clínica.
"""

import os
import warnings

# Configurar caché de Matplotlib en directorio temporal escribible para ejecución rápida
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_cache")
os.makedirs("/tmp/matplotlib_cache", exist_ok=True)
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text, export_graphviz
from imblearn.over_sampling import SMOTE

# ==============================================================================
# 1. CONFIGURACIÓN DE RUTAS Y NOMBRES CLÍNICOS LEGIBLES
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "Media", "risk_factors_cervical_cancer.csv")
if not os.path.exists(CSV_PATH):
    CSV_PATH = os.path.join(BASE_DIR, "risk_factors_cervical_cancer.csv")

OUTPUT_PNG = os.path.join(BASE_DIR, "static", "arbol_decision_clinico.png")
OUTPUT_SVG = os.path.join(BASE_DIR, "Reportes_XAI", "arbol_decision_clinico.svg")
OUTPUT_DOT = os.path.join(BASE_DIR, "Reportes_XAI", "arbol_decision_clinico.dot")

# Traducción de variables clave al español médico para visualización en UI/Paper
NOMBRES_CLINICOS_ES = {
    "Age": "Edad (años)",
    "Number of sexual partners": "N° Parejas Sexuales",
    "First sexual intercourse": "Edad 1ra Relación Sexual",
    "Num of pregnancies": "N° Embarazos",
    "Smokes": "Fuma (0/1)",
    "Smokes (years)": "Años Fumando",
    "Smokes (packs/year)": "Paquetes/Año",
    "Hormonal Contraceptives": "Anticonceptivos Horm. (0/1)",
    "Hormonal Contraceptives (years)": "Años Anticonceptivos Horm.",
    "IUD": "DIU (0/1)",
    "IUD (years)": "Años con DIU",
    "STDs": "Historial ITS (0/1)",
    "STDs (number)": "N° de ITS",
    "STDs:condylomatosis": "ITS: Condilomatosis",
    "STDs:cervical condylomatosis": "ITS: Condilomatosis Cervical",
    "STDs:vaginal condylomatosis": "ITS: Condilomatosis Vaginal",
    "STDs:vulvo-perineal condylomatosis": "ITS: Condil. Vulvoperineal",
    "STDs:syphilis": "ITS: Sífilis",
    "STDs:pelvic inflammatory disease": "ITS: Enf. Pélvica Inflam.",
    "STDs:genital herpes": "ITS: Herpes Genital",
    "STDs:molluscum contagiosum": "ITS: Molusco Contagioso",
    "STDs:AIDS": "ITS: SIDA",
    "STDs:HIV": "ITS: VIH",
    "STDs:Hepatitis B": "ITS: Hepatitis B",
    "STDs:HPV": "ITS: VPH",
    "STDs: Number of diagnosis": "N° Diagnósticos ITS",
    "STDs: Time since first diagnosis": "Tiempo desde 1er Diag. ITS",
    "STDs: Time since last diagnosis": "Tiempo desde Últ. Diag. ITS",
    "Dx:Cancer": "Dx Previo: Cáncer (0/1)",
    "Dx:CIN": "Dx Previo: NIC/CIN (0/1)",
    "Dx:HPV": "Dx Previo: VPH (0/1)",
    "Dx": "Dx Previo General (0/1)"
}

# Variables continuas (años/dosis); el resto son conteos enteros o indicadores binarios {0, 1}
CONTINUOUS_COLS = {
    "Smokes (years)",
    "Smokes (packs/year)",
    "Hormonal Contraceptives (years)",
    "IUD (years)",
    "STDs: Time since first diagnosis",
    "STDs: Time since last diagnosis"
}


def entrenar_y_exportar_arbol(max_depth: int = 3, random_state: int = 42):
    """
    Entrena un Árbol de Decisión interpretable sobre el dataset UCI y exporta
    visualmente las reglas de decisión para interfaz web e investigación.
    """
    # --------------------------------------------------------------------------
    # 2. CARGA Y PREPROCESAMIENTO CLÍNICO (SIN FUGA DE DATOS)
    # --------------------------------------------------------------------------
    df = pd.read_csv(CSV_PATH).replace("?", np.nan)

    # Excluir pruebas concomitantes (evitar data leakage)
    leakage_cols = ["Hinselmann", "Schiller", "Citology"]
    df = df.drop(columns=leakage_cols, errors="ignore")

    target_col = "Biopsy"
    X = df.drop(columns=[target_col]).astype(float)
    y = df[target_col].astype(int)

    feature_names_es = [NOMBRES_CLINICOS_ES.get(col, col) for col in X.columns]

    # Partición estratificada 85% entrenamiento / 15% prueba
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=random_state
    )

    # Imputación por mediana en unidades clínicas reales (preserva legibilidad médica)
    imputer = SimpleImputer(strategy="median")
    X_train_imp = imputer.fit_transform(X_train)

    # Balanceo de clases con SMOTE en entrenamiento
    smote = SMOTE(random_state=random_state)
    X_train_res, y_train_res = smote.fit_resample(X_train_imp, y_train)

    # Discretizar variables binarias y de conteo tras la interpolación de SMOTE
    # para que los umbrales de partición sean clínicamente exactos (ej. <= 0.50)
    for idx, col_name in enumerate(X.columns):
        if col_name not in CONTINUOUS_COLS:
            X_train_res[:, idx] = np.round(X_train_res[:, idx])

    # --------------------------------------------------------------------------
    # 3. ENTRENAMIENTO DEL ÁRBOL DE DECISIÓN INTERPRETABLE (CART)
    # --------------------------------------------------------------------------
    clf_tree = DecisionTreeClassifier(
        criterion="gini",
        max_depth=max_depth,
        min_samples_leaf=10,
        random_state=random_state
    )
    clf_tree.fit(X_train_res, y_train_res)

    # --------------------------------------------------------------------------
    # 4. EXPORTACIÓN VISUAL CON MATPLOTLIB (ALTA RESOLUCIÓN PARA UI Y PAPER)
    # --------------------------------------------------------------------------
    os.makedirs(os.path.dirname(OUTPUT_PNG), exist_ok=True)
    os.makedirs(os.path.dirname(OUTPUT_SVG), exist_ok=True)

    fig, ax = plt.subplots(figsize=(22, 11), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    plot_tree(
        clf_tree,
        feature_names=feature_names_es,
        class_names=["Bajo Riesgo (Biopsia -)", "Alto Riesgo (Biopsia +)"],
        filled=True,
        rounded=True,
        proportion=True,
        precision=2,
        fontsize=10,
        impurity=True,
        ax=ax
    )

    plt.title(
        f"Árbol de Ruteo Clínico (CART - Profundidad Máxima = {max_depth})\n"
        "Reglas de Decisión para Cribado de Cáncer Cervicouterino (Dataset UCI)",
        fontsize=14,
        fontweight="bold",
        pad=20,
        color="#1E293B"
    )
    plt.tight_layout()

    plt.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    plt.savefig(OUTPUT_SVG, format="svg", bbox_inches="tight")
    plt.close(fig)

    # --------------------------------------------------------------------------
    # 5. EXPORTACIÓN EN FORMATO GRAPHVIZ (.DOT) Y REGLAS DE TEXTO
    # --------------------------------------------------------------------------
    export_graphviz(
        clf_tree,
        out_file=OUTPUT_DOT,
        feature_names=feature_names_es,
        class_names=["Biopsia Negativa", "Biopsia Positiva"],
        filled=True,
        rounded=True,
        special_characters=True,
        proportion=True,
        precision=2
    )

    reglas_texto = export_text(
        clf_tree,
        feature_names=feature_names_es,
        decimals=2,
        show_weights=True
    )

    print("=" * 75)
    print("ÁRBOL DE REGLAS DE DECISIÓN CLÍNICA EXPORTADO EXITOSAMENTE")
    print("=" * 75)
    print(f" -> Imagen UI (PNG 300 DPI): {OUTPUT_PNG}")
    print(f" -> Gráfico Vectorial (SVG): {OUTPUT_SVG}")
    print(f" -> Archivo Graphviz (DOT) : {OUTPUT_DOT}")
    print("\n--- ESTRUCTURA LÓGICA DEL ÁRBOL DE RUTEO (IF-THEN) ---\n")
    print(reglas_texto)


if __name__ == "__main__":
    entrenar_y_exportar_arbol(max_depth=3)

"""
Generates the three ANID-format proposal documents in English (US Letter,
Arial 10 pt, strict page limits, no blue/orange instruction text):
  1. 01_Proposal_Abstract_ANID.docx     (max 1 page)
  2. 02_Proposed_Research_ANID.docx     (max 10 pages, sections a–f + References)
  3. 03_Available_Resources_ANID.docx   (max 1 page)
"""

import os
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = RGBColor(0x14, 0x28, 0x4B)
DARK = RGBColor(0x1F, 0x1F, 0x1F)
MUTED = RGBColor(0x55, 0x55, 0x55)

PROPOSAL_TITLE = (
    "Evaluating the Predictive Performance–Explainability Trade-off in Cervical Cancer "
    "Screening Using Controlled Convolutional Neural Networks and Post-Hoc Visual and "
    "Tabular Attribution Methods"
)
PI_NAME = "Jacinto Alexander Acosta Zambrano"


def new_letter_arial10_doc(margin_in=0.75):
    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(margin_in)
        section.bottom_margin = Inches(margin_in)
        section.left_margin = Inches(margin_in)
        section.right_margin = Inches(margin_in)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(4.5)
    normal.paragraph_format.line_spacing = 1.12
    return doc


def shade_cell(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_section_banner(doc, title_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(title_text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(12)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="14284B"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.color.rgb = NAVY


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x1E, 0x4E, 0x79)


def add_bullet(doc, lead, body):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.1
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(10)
    r2 = p.add_run(body)
    r2.font.name = "Arial"
    r2.font.size = Pt(10)


def add_table(doc, headers, rows, caption=None, font_size=8.5, highlight_row=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(5)
        pc.paragraph_format.space_after = Pt(2)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.name = "Arial"
        rc.font.size = Pt(9)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Arial"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, "14284B")

    for r_idx, row in enumerate(rows):
        bg = "E6F4EA" if (highlight_row is not None and r_idx == highlight_row) else ("F4F7FA" if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(str(val))
            r.font.name = "Arial"
            r.font.size = Pt(font_size)
            if c_idx == 0:
                r.bold = True
            shade_cell(cell, bg)

    ps = doc.add_paragraph()
    ps.paragraph_format.space_after = Pt(3)


def add_figure(doc, img_path, caption, width_in=6.3):
    if not os.path.exists(img_path):
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(5)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.name = "Arial"
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED


# =============================================================================
# 1. PROPOSAL ABSTRACT (Max 1 page, Letter, Arial 10)
# =============================================================================
def build_proposal_abstract():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "PROPOSAL ABSTRACT")

    # Header metadata table matching ANID form
    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Name of Principal Investigator:", f"{PI_NAME} (Thesis Supervisor: Dr. Claudio Meneses Villegas)"),
        ("Proposal Title:", PROPOSAL_TITLE),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl.rows[idx].cells[0], tbl.rows[idx].cells[1]
        c0.width = Inches(2.25)
        c1.width = Inches(4.85)
        shade_cell(c0, "F1F5F9")
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.name = "Arial"
        r0.font.size = Pt(9.5)

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.bold = (idx == 1)
        r1.font.name = "Arial"
        r1.font.size = Pt(9.5)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

    paragraphs = [
        (
            "Problem Statement: ",
            "Cervical cancer causes approximately 340,000 deaths globally each year (including ~550 deaths annually "
            "in Chile), largely due to screening bottlenecks and wide variability in manual Papanicolaou smear "
            "sensitivity (51%–95%). Although convolutional neural networks (CNNs) and tree-based ensembles achieve "
            "high reported accuracy on public datasets, their translation into clinical decision support systems "
            "(CDSS) is impeded by three methodological weaknesses: (i) experimental confounders across heterogeneous "
            "training pipelines that invalidate architectural comparisons, (ii) reliance on qualitative saliency "
            "overlays without quantitative faithfulness audits, and (iii) severe class imbalance in tabular clinical "
            "data where default 0.50 cutoffs yield high accuracy (>93%) alongside near-zero sensitivity."
        ),
        (
            "Objectives: ",
            "The general objective is to design, implement, and empirically validate a reproducible benchmarking "
            "and explainability framework that quantifies the trade-off between diagnostic performance and "
            "explanation faithfulness in cervical cancer screening. Specific objectives include: (1) building "
            "leakage-free pipelines for single-cell cytology (SIPaKMeD CROPPED, primary domain) and clinical "
            "tabular data (UCI, complementary extension); (2) benchmarking five pretrained CNNs under a unified "
            "PyTorch fine-tuning protocol; (3) auditing real Grad-CAM and Score-CAM attributions via perturbation-based "
            "faithfulness metrics (Deletion and Insertion AUC); (4) applying out-of-fold threshold calibration and "
            "TreeSHAP attribution on imbalanced tabular data; and (5) testing cross-dataset generalization "
            "(SIPaKMeD → Herlev/RIVA) and consolidating audited models into the OncoPredict AI web prototype."
        ),
        (
            "Methodology: ",
            "The primary domain uses 4,049 cropped single cells from SIPaKMeD across five morphological classes, "
            "partitioned into fixed stratified splits (70% train, 15% validation, 15% held-out test, seed=42). "
            "Five architectures (ResNet50, InceptionV3 at native 299×299, EfficientNet-B0, AlexNet, and MobileNetV2) "
            "are trained end-to-end in PyTorch using identical ImageNet normalization, geometric augmentation, "
            "AdamW optimization, and validation-loss checkpointing. Real Grad-CAM and Score-CAM maps are extracted "
            "directly from trained weights and evaluated with 50-step Deletion AUC. In the UCI extension (858 "
            "patients, 32 leakage-free predictors), five classifiers are compared against a trivial baseline, "
            "audited with TreeSHAP and Gini importances, and calibrated via 5-fold out-of-fold Youden optimization."
        ),
        (
            "Preliminary Findings and Expected Outcomes: ",
            "Controlled preliminary experiments already demonstrate that eliminating pipeline confounders reverses "
            "prior rankings—raising ResNet50 from 33.17% to 97.53% and InceptionV3 from 41.86% to 97.37% test "
            "accuracy—while exposing a non-monotonic accuracy–explainability trade-off: InceptionV3 achieves the "
            "best overall balance (97.37% accuracy, 99.89% AUC-ROC, and lowest Score-CAM Deletion AUC of 0.3926 "
            "vs. 0.6161 for ResNet50). In UCI, out-of-fold calibration lifts Random Forest sensitivity from 12.50% "
            "to 75.00% (p*=0.130). Expected outcomes include a multi-objective model selection guideline, full-test "
            "and intermediate-layer XAI faithfulness benchmarks, cross-dataset domain-shift evidence, a peer-reviewed "
            "manuscript, and an open-source, auditable CDSS prototype."
        ),
    ]

    for lead, body in paragraphs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.08
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(9.8)
        r2 = p.add_run(body)
        r2.font.name = "Arial"
        r2.font.size = Pt(9.8)

    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(2)
    rk = p_kw.add_run("Keywords: ")
    rk.bold = True
    rk.font.size = Pt(9.5)
    rv = p_kw.add_run(
        "Cervical cancer screening; Convolutional neural networks; Explainable AI (XAI); Grad-CAM; Score-CAM; "
        "Deletion AUC; TreeSHAP; Threshold calibration; SIPaKMeD."
    )
    rv.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "01_Proposal_Abstract_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


# =============================================================================
# 2. PROPOSED RESEARCH (Max 10 pages, Letter, Arial 10, sections a–f + Refs)
# =============================================================================
def build_proposed_research():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    doc = new_letter_arial10_doc(margin_in=0.72)
    add_section_banner(doc, "PROPOSED RESEARCH")

    # a) Theoretical-conceptual foundations and state of the art
    add_h1(doc, "a) Theoretical-Conceptual Foundations and State of the Art")

    add_h2(doc, "a.1. Clinical Context and Systematic Literature Review")
    doc.add_paragraph(
        "Cervical cancer (CC) progresses through well-defined intraepithelial precursor stages driven primarily "
        "by persistent high-risk Human Papillomavirus (HPV) infection. Although Papanicolaou (Pap) cytology "
        "enables early intervention, global mortality remains near 340,000 deaths per year (GLOBOCAN), with "
        "roughly 550 annual deaths in Chile (DEIS–MINSAL; incidence 9.1 per 100,000 women). Manual cytological "
        "screening suffers from wide sensitivity variability (51%–95%) due to high cell volume per slide, "
        "staining heterogeneity, and observer fatigue."
    )
    doc.add_paragraph(
        "To ground this proposal, a systematic literature review (2017–2025) was conducted across IEEE Xplore, "
        "Scopus, PubMed, and ScienceDirect using the search query ('cervical cancer' OR 'Pap smear' OR "
        "'cytology') AND ('deep learning' OR 'CNN' OR 'machine learning') AND ('explainable' OR 'XAI' OR "
        "'Grad-CAM' OR 'Score-CAM' OR 'SHAP'). Peer-reviewed empirical studies evaluating public benchmarks "
        "(SIPaKMeD, Herlev, RIVA, UCI) were synthesized along three axes: (1) CNN transfer learning in cytology, "
        "(2) imbalanced tabular modeling, and (3) quantitative XAI faithfulness."
    )

    add_h2(doc, "a.2. Theoretical-Conceptual Foundations")
    add_bullet(
        doc,
        "Cytological Morphology and CNN Transfer Learning: ",
        "Single-cell cervical classification distinguishes normal squamous cells (superficial-intermediate, "
        "parabasal), benign reactive cells (metaplastic), and abnormal cells presenting nuclear hyperchromasia, "
        "enlarged nucleus-to-cytoplasm ratios, and perinuclear halos (koilocytotic, dyskeratotic) (Plissiti "
        "et al., 2018). Transfer learning initializes CNNs with ImageNet-1K weights across five architectural "
        "paradigms: sequential convolutions (AlexNet), residual skip connections (ResNet50; He et al., 2016), "
        "multi-scale inception blocks with auxiliary loss at 299×299 resolution (InceptionV3; Szegedy et al., "
        "2016), depthwise separable inverted residuals (MobileNetV2; Sandler et al., 2018), and compound-scaled "
        "blocks (EfficientNet-B0; Tan & Le, 2019). Because stained cytological textures diverge sharply from "
        "natural photographs, end-to-end fine-tuning with consistent ImageNet normalization is required so "
        "Batch Normalization statistics and convolutional filters adapt properly.",
    )
    add_bullet(
        doc,
        "Imbalanced Tabular Learning and Calibration: ",
        "In low-prevalence tabular screening data (~6.2% positives in UCI; Fernandes et al., 2017), default "
        "0.50 decision thresholds induce the accuracy paradox. While SMOTE (Chawla et al., 2002) balances "
        "training classes in feature space, it shifts posterior priors and can produce overconfident "
        "probabilities in gradient boosting. Out-of-fold threshold calibration (e.g., maximizing Youden's "
        "J = Sensitivity + Specificity − 1 inside cross-validation) separates operating-point selection from "
        "test evaluation.",
    )
    add_bullet(
        doc,
        "Explainable AI (XAI) and Quantitative Faithfulness: ",
        "Following Arrieta et al. (2020), clinical trust requires transparency, interpretability, and "
        "auditability. For tree ensembles, TreeSHAP (Lundberg & Lee, 2017) yields exact Shapley attributions "
        "in log-odds space. For CNNs, Grad-CAM (Selvaraju et al., 2017) weights final convolutional activations "
        "by pooled class gradients, whereas Score-CAM (Wang et al., 2020) weights upsampled activation masks "
        "by forward-pass class probabilities to avoid gradient noise. Crucially, visual plausibility must be "
        "audited quantitatively via Deletion AUC—progressively masking pixels from highest to lowest attributed "
        "saliency—where a lower AUC indicates faster confidence drop and higher spatial faithfulness.",
    )

    add_h2(doc, "a.3. Updated State of the Art and Research Gaps")
    add_table(
        doc,
        ["Research Area", "Current State of the Art", "Identified Gap / Limitation", "Proposal Contribution"],
        [
            [
                "CNN Cytology (SIPaKMeD / Herlev / RIVA)",
                "Fine-tuned CNNs and ViTs reporting 92%–98% accuracy on cropped cells; lower accuracy on 8-class full smears (RIVA).",
                "Heterogeneous frameworks, mismatched normalization (1/255 vs. ImageNet), frozen backbones, and mixed full/cropped splits.",
                "Confounder-free PyTorch protocol across 5 CNN families on SIPaKMeD CROPPED + planned cross-dataset validation.",
            ],
            [
                "Visual XAI in Digital Pathology",
                "Qualitative Grad-CAM overlays shown on anecdotal positive cells.",
                "Lack of perturbation-based faithfulness audits; accuracy–localization trade-off rarely quantified across architectures.",
                "Real Grad-CAM and Score-CAM audited via Deletion/Insertion AUC on identical stratified test samples across 5 CNNs.",
            ],
            [
                "Tabular Risk Prediction (UCI)",
                "RF, XGBoost, and SVM with SMOTE oversampling.",
                "Frequent leakage (retaining Hinselmann/Schiller/Citology or SMOTE before splitting) and uncalibrated 0.50 cutoffs.",
                "Leakage-free pipeline, Dummy baseline contrast, 5-fold out-of-fold Youden calibration, and TreeSHAP vs. Gini audit.",
            ],
        ],
        caption="Table 1. Critical synthesis of the updated state of the art and research gaps addressed.",
    )

    # b) Research hypotheses/questions and objectives
    add_h1(doc, "b) Research Questions, Hypotheses, and Objectives")

    add_h2(doc, "b.1. Research Questions")
    add_bullet(doc, "RQ1: ", "Under a strictly unified PyTorch training protocol, how do five pretrained CNN architectures compare in macro F1-score, AUC-ROC, and parameter efficiency on single-cell cervical cytology (SIPaKMeD CROPPED)?")
    add_bullet(doc, "RQ2: ", "Does higher classification accuracy among CNN architectures translate into higher spatial faithfulness of real Grad-CAM and Score-CAM maps (lower Deletion AUC), or does a non-monotonic trade-off emerge?")
    add_bullet(doc, "RQ3: ", "In the complementary tabular domain (UCI), how effectively does leakage-free out-of-fold threshold calibration recover sensitivity under 15.1:1 imbalance, and how consistent are TreeSHAP and Gini attributions?")

    add_h2(doc, "b.2. Falsifiable Research Hypotheses")
    add_bullet(
        doc,
        "H1 (Controlled Architectural Convergence): ",
        "Under unified framework, ImageNet normalization, fixed stratified splits, and end-to-end fine-tuning "
        "on SIPaKMeD CROPPED, deeper residual and multi-scale architectures (ResNet50, InceptionV3) achieve "
        "equal or superior macro F1 and AUC-ROC compared to shallower baselines (AlexNet), demonstrating that "
        "prior depth-related collapse was a pipeline confounder rather than an architectural limitation.",
    )
    add_bullet(
        doc,
        "H2 (Non-Monotonic Accuracy–Faithfulness Trade-off): ",
        "Maximizing classification accuracy in deeper CNNs does not strictly minimize Deletion AUC; networks "
        "with coarser final spatial grids (ResNet50 at 7×7) exhibit higher Deletion AUC (more diffuse maps) "
        "than multi-scale or more localized architectures (InceptionV3, AlexNet, MobileNetV2), requiring "
        "multi-objective selection for auditable clinical deployment.",
    )
    add_bullet(
        doc,
        "H3 (Out-of-Fold Calibration and Attribution Stability): ",
        "In imbalanced UCI clinical data, out-of-fold Youden threshold calibration increases test sensitivity "
        "over p = 0.50 in well-calibrated ensembles (Random Forest), while post-SMOTE boosting (XGBoost) "
        "requires explicit probability calibration; concurrently, TreeSHAP and Gini rankings converge on the "
        "same top five HPV-related risk factors.",
    )

    add_h2(doc, "b.3. General and Specific Objectives")
    doc.add_paragraph(
        "General Objective: To design, implement, and empirically validate a reproducible benchmarking and "
        "explainability framework that quantifies the trade-off between diagnostic accuracy and explanation "
        "faithfulness in deep learning models for cervical cytology screening, complemented by a clinical "
        "tabular extension."
    )
    add_bullet(doc, "SO1: ", "Standardize leakage-free preprocessing and fixed stratified splits (seed=42) for SIPaKMeD CROPPED (primary domain) and UCI (tabular extension).")
    add_bullet(doc, "SO2: ", "Train and benchmark five pretrained CNNs (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, MobileNetV2) under unified PyTorch fine-tuning conditions.")
    add_bullet(doc, "SO3: ", "Generate real Grad-CAM and Score-CAM attributions directly from trained CNN weights and evaluate spatial faithfulness via Deletion AUC (and Insertion AUC across final and intermediate layers).")
    add_bullet(doc, "SO4: ", "Evaluate five tabular classifiers against a Dummy baseline on UCI, perform 5-fold out-of-fold threshold calibration, and audit TreeSHAP vs. Gini consistency.")
    add_bullet(doc, "SO5: ", "Assess cross-dataset generalization (SIPaKMeD → Herlev/RIVA) with slide-level grouping where traceable, and integrate audited models into the OncoPredict AI Flask prototype.")

    # c) Methodology
    add_h1(doc, "c) Methodology and Preliminary Validation")

    add_h2(doc, "c.1. Primary Domain Protocol (SIPaKMeD CROPPED — 5 CNNs + Real XAI)")
    doc.add_paragraph(
        "To prevent cross-scale leakage between full smears (966 images) and cropped cells, only the 4,049 "
        "single-cell images in SIPaKMeD CROPPED are used (Dyskeratotic: 813, Koilocytotic: 825, Metaplastic: "
        "793, Parabasal: 787, Superficial-Intermediate: 831). Data are split once with fixed stratification "
        "(seed=42) into 70% train (2,834), 15% validation (607), and 15% held-out test (608). All five models "
        "use PyTorch 2.8 IMAGENET1K_V1 weights, ImageNet normalization (mean [0.485, 0.456, 0.406], std [0.229, "
        "0.224, 0.225]), identical geometric augmentation on train (horizontal/vertical flips p=0.5, rotation "
        "±15°), Dropout(0.3) + Linear(5) head, end-to-end fine-tuning, AdamW (lr=1e-4, weight_decay=1e-4), "
        "batch size 32, ReduceLROnPlateau (factor=0.5, patience=2), max 12 epochs, and best-checkpoint selection "
        "by validation loss. Input resolution is 224×224 except for InceptionV3, which requires native 299×299 "
        "and auxiliary loss (0.4·L_aux) in torchvision."
    )
    doc.add_paragraph(
        "Visual explainability extracts activations directly from each model's final convolutional block "
        "(layer4[-1] for ResNet50, Mixed_7c for InceptionV3, features[-1] for AlexNet, MobileNetV2, and "
        "EfficientNet-B0). Both Grad-CAM and batched Score-CAM are evaluated using 50-step Deletion AUC on an "
        "identical stratified subset of test cells (one per class in preliminary runs, expanding to the full "
        "test set with Insertion AUC and ResNet50 layer3 14×14 comparisons in Phase 2)."
    )

    add_h2(doc, "c.2. Complementary Tabular Extension (UCI)")
    doc.add_paragraph(
        "On the UCI dataset (858 patients, 36 attributes), concurrent diagnostic columns (Hinselmann, Schiller, "
        "Citology) are dropped to prevent target leakage, leaving 32 predictors and Biopsy as target. After an "
        "85/15 stratified split (train n=729; test n=129 with 8 positives, 15.1:1 ratio), median imputation, "
        "standard scaling, and SMOTE (1,364 balanced training rows) are fitted exclusively on training folds. "
        "Logistic Regression, SVM (RBF), Decision Tree, Random Forest, and XGBoost are compared against a "
        "most-frequent Dummy classifier. Decision thresholds p* are tuned via 5-fold stratified CV inside train "
        "(maximizing Youden's J) and evaluated once on test; XGBoost is audited via exact TreeSHAP."
    )

    add_h2(doc, "c.3. Preliminary Controlled Results Supporting Feasibility")
    xai_map = {x["model"]: x for x in xai_data["xai_metrics"]}
    prev_map = {
        "ResNet50": "33.17%*",
        "InceptionV3": "41.86%*",
        "EfficientNet_B0": "94.42%",
        "AlexNet": "93.63%",
        "MobileNetV2": "49.35%*",
    }
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    rows = []
    for r in ordered:
        m = r["model"]
        xm = xai_map[m]
        rows.append([
            m + (" (299px)" if m == "InceptionV3" else ""),
            prev_map[m],
            f"{r['accuracy']:.2f}%",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{xm['gradcam_deletion_auc_mean']:.4f}",
            f"{xm['scorecam_deletion_auc_mean']:.4f}",
        ])

    add_table(
        doc,
        ["Architecture", "Prior Acc.", "Unified Acc.", "Macro F1", "AUC-ROC", "Params", "Grad-CAM (↓)", "Score-CAM (↓)"],
        rows,
        caption="Table 2. Preliminary controlled results on SIPaKMeD CROPPED (test n=608) and real XAI Deletion AUC (identical n=5 stratified subset). *Prior runs used frozen Keras backbones with 1/255 rescaling.",
        highlight_row=1,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed_EN.png"),
        "Figure 1. Preliminary controlled 5-CNN benchmark on SIPaKMeD (test n=608) and validation accuracy curves.",
        width_in=6.0,
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai_EN.png"),
        "Figure 2. Real Grad-CAM and Score-CAM maps computed from ResNet50 (layer4[-1]) on held-out test cells.",
        width_in=6.0,
    )

    doc.add_paragraph(
        "Preliminary data support H1–H3: unifying the PyTorch protocol raised ResNet50 by +64.36 pp and "
        "InceptionV3 by +55.51 pp; InceptionV3 achieved the strongest accuracy–faithfulness balance (97.37% "
        "accuracy, Score-CAM Deletion AUC 0.3926 vs. 0.6161 for ResNet50); and out-of-fold Youden calibration "
        "on UCI raised Random Forest sensitivity from 12.50% to 75.00% (p*=0.130, 6/8 positives), while "
        "XGBoost (p*=0.105) remained at 12.50% due to post-SMOTE overconfidence—motivating explicit probability "
        "calibration (Platt/isotonic) in Phase 3."
    )

    # d) Work plan / Gantt chart
    add_h1(doc, "d) Work Plan and Gantt Chart")
    add_table(
        doc,
        ["Stage / Activity", "SO", "Oct–Dec 26", "Jan–Feb 27", "Mar–Apr 27", "May–Jun 27", "Deliverable"],
        [
            ["1. SLR, leakage-free pipelines & protocol design", "SO1", "██ Done", "", "", "", "Validated scripts & Taller Tesis II report"],
            ["2. Controlled 5-CNN SIPaKMeD benchmark", "SO2", "██ Done", "", "", "", "fair_cnn_sipakmed_results.json & weights"],
            ["3. Real Grad-CAM/Score-CAM + initial Del-AUC", "SO3", "██ Done", "", "", "", "xai_modules/ & preliminary XAI audit"],
            ["4. Full-test Deletion/Insertion AUC & layer3 tests", "SO3", "", "████", "", "", "Statistical XAI faithfulness comparison (95% CI)"],
            ["5. Slide-grouped splits & cross-dataset (Herlev/RIVA)", "SO5", "", "██", "████", "", "Domain-shift robustness benchmark"],
            ["6. Tabular probability calibration (Platt/Isotonic)", "SO4", "", "", "████", "", "Calibrated UCI screening thresholds"],
            ["7. OncoPredict AI full PyTorch/XAI integration", "SO5", "", "", "██", "██", "Auditable Flask CDSS release"],
            ["8. Thesis manuscript & journal/conference paper", "All", "", "", "", "████", "Final Thesis & submitted manuscript"],
        ],
        caption="Table 3. Gantt chart and execution milestones (October 2026 – June 2027).",
        font_size=8.2,
    )

    # e) Research team capacity
    add_h1(doc, "e) Research Team Capacity and Track Record")
    doc.add_paragraph(
        "The research is conducted within the Department of Systems and Computing Engineering (DISC) at "
        "Universidad Católica del Norte (UCN), Antofagasta, Chile, supported by the regional grant 'Formación "
        "de Capital Humano Avanzado en Inteligencia Artificial para la Revolución Digital de la Región de "
        "Antofagasta' (BIP 40074839-0)."
    )
    add_bullet(
        doc,
        "Principal Investigator (Jacinto Alexander Acosta Zambrano): ",
        "Graduate researcher in Computer Science / Data Science at UCN with demonstrated end-to-end engineering "
        "capability in PyTorch, Scikit-learn, XGBoost, Flask, and post-hoc XAI implementation. Already authored "
        "the complete reproducible OncoPredict AI repository (https://github.com/j-alexander-acosta/OncoPredict-AI), "
        "implemented custom batched Score-CAM, Grad-CAM, and Deletion AUC modules, and presented preliminary "
        "findings at the XVII International Conference on Computing and Informatics of Northern Chile (INFONOR).",
    )
    add_bullet(
        doc,
        "Thesis Supervisor (Dr. Claudio Meneses Villegas): ",
        "Senior faculty member at DISC–UCN with extensive academic supervision and publication experience in "
        "machine learning, data mining, and applied artificial intelligence, providing methodological oversight, "
        "experimental validation review, and scientific publication guidance.",
    )

    # f) Scientific or technological novelty
    add_h1(doc, "f) Scientific and Technological Novelty")
    add_bullet(
        doc,
        "Scientific Novelty — Controlled Quantification of the Accuracy–Faithfulness Trade-off: ",
        "Unlike prior cervical cytology studies that report accuracy in isolation or display anecdotal heatmaps, "
        "this proposal isolates architectural effects from framework/preprocessing confounders and demonstrates "
        "empirically that top-performing deep networks (ResNet50) do not necessarily yield the most spatially "
        "faithful explanations, establishing a multi-objective evaluation paradigm (Accuracy/F1 vs. Deletion/Insertion AUC).",
    )
    add_bullet(
        doc,
        "Technological Novelty — Auditable Dual-Domain CDSS Prototype (OncoPredict AI): ",
        "The project translates reproducible PyTorch models, real gradient-free Score-CAM/Grad-CAM modules, "
        "and TreeSHAP tabular attributions into an integrated web prototype designed for transparent clinician "
        "auditing rather than opaque black-box scoring, directly supporting future Human-in-the-Loop and "
        "resource-efficient regional screening workflows.",
    )

    # References
    add_h1(doc, "References")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82–115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321–357.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243–250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE/CVF CVPR, 770–778.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE ICIP, 3144–3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. IEEE/CVF CVPR, 4510–4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. IEEE/CVF ICCV, 618–626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. IEEE/CVF CVPR, 2818–2826.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. ICML, 6105–6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24–25.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.28)
        p.paragraph_format.space_after = Pt(2.5)
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(8.8)

    out_path = os.path.join(BASE_DIR, "02_Proposed_Research_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


# =============================================================================
# 3. AVAILABLE RESOURCES (Max 1 page, Letter, Arial 10)
# =============================================================================
def build_available_resources():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "AVAILABLE RESOURCES")

    doc.add_paragraph(
        "The Sponsoring Institution—Universidad Católica del Norte (UCN), through the Faculty of Engineering "
        "and Geological Sciences and the Department of Systems and Computing Engineering (DISC)—commits the "
        "following human, computational, bibliographic, and institutional resources to ensure the execution of "
        "the proposed research and achievement of all objectives (SO1–SO5)."
    )

    add_h2(doc, "1. Human Resources Committed by the Sponsoring Institution")
    add_bullet(
        doc,
        "Principal Investigator (Graduate Thesis Candidate): ",
        "Jacinto Alexander Acosta Zambrano, with dedicated research time for experimental design, deep learning "
        "training, XAI module development, statistical auditing, and manuscript preparation, supported by the "
        "regional human-capital initiative BIP 40074839-0.",
    )
    add_bullet(
        doc,
        "Thesis Supervisor and Academic Committee: ",
        "Dr. Claudio Meneses Villegas (DISC–UCN) provides continuous methodological supervision, code and "
        "experimental validation oversight, and publication guidance, complemented by qualitative and technical "
        "evaluation from the DISC–UCN Thesis Committee.",
    )

    add_h2(doc, "2. Material, Computational, and Infrastructure Resources")
    add_table(
        doc,
        ["Resource Category", "Available Institutional / Project Assets", "Role in Research Execution"],
        [
            [
                "Computing Hardware",
                "Local Apple Silicon (ARM64) workstation with Metal Performance Shaders (MPS) GPU acceleration, plus DISC–UCN laboratory workstations.",
                "Supports unified PyTorch fine-tuning of 5 CNNs (already executed on SIPaKMeD) and interactive Flask deployment.",
            ],
            [
                "Software & Reproducibility Stack",
                "Open-source stack (Python 3.9, PyTorch 2.8, Torchvision, Scikit-learn, XGBoost, Flask) and versioned GitHub repository (OncoPredict-AI).",
                "Zero licensing cost; guarantees deterministic reproducibility (seed=42) and modular XAI testing.",
            ],
            [
                "Curated Benchmark Datasets",
                "Local curated copies of SIPaKMeD (CROPPED & full smears), Herlev, RIVA (2025), and UCI Cervical Cancer Risk Factors.",
                "Enables immediate primary-domain experiments, tabular extension, and cross-dataset generalization tests.",
            ],
            [
                "Bibliographic & Physical Infrastructure",
                "UCN Library institutional subscriptions (IEEE Xplore, Scopus, ScienceDirect, PubMed) and DISC graduate workspace/meeting rooms.",
                "Supports continuous SLR updates, thesis committee defenses, and manuscript preparation.",
            ],
        ],
        caption="Table 1. Summary of material and institutional resources committed to the proposal.",
        font_size=8.6,
    )

    add_h2(doc, "3. Complementarity with Requested Resources")
    doc.add_paragraph(
        "The institutional resources committed by UCN fully cover baseline hardware, open-source software, "
        "curated public datasets, bibliographic access, and academic supervision, ensuring zero startup delay "
        "(Phase 1 is already complete). Any additional resources requested under the proposal—such as optional "
        "cloud GPU compute hours for full-test perturbation-based XAI evaluation (2,048-channel Score-CAM "
        "across all 608 test images and intermediate layers) and scientific dissemination fees (conference "
        "registration or open-access publication)—directly complement rather than duplicate existing UCN assets, "
        "maximizing cost efficiency and accelerating publication impact."
    )

    out_path = os.path.join(BASE_DIR, "03_Available_Resources_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


if __name__ == "__main__":
    build_proposal_abstract()
    build_proposed_research()
    build_available_resources()

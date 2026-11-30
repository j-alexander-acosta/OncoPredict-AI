"""
Generates the three ANID-format proposal documents in English (US Letter,
Arial 10 pt, natural academic prose without em-dashes or bold-lead bullet
lists, incorporating McNemar paired accuracy testing and Energy-Based Pointing
Game localization on SIPaKMeD cell contours):
  1. 01_Proposal_Abstract_ANID.docx     (max 1 page)
  2. 02_Proposed_Research_ANID.docx     (max 10 pages, sections a-f + References)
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
    "Evaluating Predictive Performance and Spatial Explainability in Cervical Cancer "
    "Cytology Screening Using Pretrained Convolutional Neural Networks and Post-Hoc "
    "Attribution Methods"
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


def add_figure(doc, img_path, caption, width_in=6.2):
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


def build_proposal_abstract():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "PROPOSAL ABSTRACT")

    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Name of Principal Investigator:", f"{PI_NAME} (Supervisor: Dr. Claudio Meneses Villegas)"),
        ("Proposal Title:", PROPOSAL_TITLE),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl.rows[idx].cells[0], tbl.rows[idx].cells[1]
        c0.width = Inches(2.25)
        c1.width = Inches(4.85)
        shade_cell(c0, "F1F5F9")
        r0 = c0.paragraphs[0].add_run(k)
        r0.bold = True
        r0.font.name = "Arial"
        r0.font.size = Pt(9.5)
        r1 = c1.paragraphs[0].add_run(v)
        r1.bold = (idx == 1)
        r1.font.name = "Arial"
        r1.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(3)

    paras = [
        (
            "Cervical cancer causes roughly 340,000 deaths per year worldwide, including around 550 annual "
            "deaths in Chile, largely due to screening bottlenecks and wide variability in manual Papanicolaou "
            "smear sensitivity (51% to 95%). Although convolutional neural networks (CNNs) and tree ensembles "
            "report high accuracy on public benchmarks, clinical adoption remains limited because accuracy "
            "differences across networks are rarely tested statistically, visual saliency maps are seldom "
            "audited against anatomical contours, and severe class imbalance in tabular risk data masks low "
            "sensitivity under default decision thresholds."
        ),
        (
            "The general objective of this proposal is to evaluate predictive performance and spatial "
            "explanation faithfulness jointly across deep learning models for cervical cytology screening, "
            "complemented by a tabular clinical risk extension. Single-cell classification on the SIPaKMeD "
            "cropped dataset (4,049 cells across five morphological classes with nucleus and cytoplasm contours) "
            "serves as the primary domain, while the UCI Cervical Cancer Risk Factors dataset (858 patients, "
            "32 clinical predictors) serves as a secondary extension."
        ),
        (
            "Five pretrained CNN architectures (AlexNet, MobileNetV2, ResNet50, EfficientNet-B0, and "
            "InceptionV3) are trained under a common PyTorch protocol on fixed stratified splits (70% train, "
            "15% validation, 15% test; seed 42). Predictive performance is compared with 95% Wilson confidence "
            "intervals and exact pairwise McNemar tests with Holm-Bonferroni correction. Spatial localization "
            "of Grad-CAM and Score-CAM maps is measured using the Energy-Based Pointing Game (EBPG) over "
            "SIPaKMeD nucleus and cytoplasm contours, tested via Friedman and pairwise Wilcoxon tests. In the "
            "UCI extension, five classifiers are compared against a majority-class baseline, calibrated via "
            "5-fold cross-validated Youden thresholds, and audited with TreeSHAP and Gini importances."
        ),
        (
            "Preliminary experiments on the 608 test cells show that all five CNNs achieve statistically "
            "indistinguishable accuracy between 96.38% and 97.53% (all Holm-adjusted McNemar p-values equal "
            "1.00). In contrast, EBPG localization differs strongly across architectures (Friedman p < 0.001): "
            "EfficientNet-B0 (4.01M parameters) and InceptionV3 place 73.5% to 79.2% of their activation energy "
            "inside the cell and 14.2% to 18.5% on the nucleus (versus 7.86% geometric area), whereas AlexNet "
            "behaves close to uniform chance (52.4% to 54.1% inside the cell). In UCI, cross-validated threshold "
            "calibration raises Random Forest sensitivity from 12.50% to 75.00%. Expected outcomes include "
            "cross-dataset generalization benchmarks (Herlev and RIVA), probability calibration for tabular "
            "models, a peer-reviewed manuscript, and an open-source clinical support prototype."
        ),
    ]
    for text in paras:
        p = doc.add_paragraph(text)
        p.paragraph_format.space_after = Pt(4.5)
        p.paragraph_format.line_spacing = 1.1

    p_kw = doc.add_paragraph()
    rk = p_kw.add_run("Keywords: ")
    rk.bold = True
    rk.font.size = Pt(9.5)
    rv = p_kw.add_run(
        "Cervical cancer screening; Convolutional neural networks; McNemar test; Explainable AI; "
        "Grad-CAM; Score-CAM; Energy-Based Pointing Game; TreeSHAP; SIPaKMeD."
    )
    rv.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "01_Proposal_Abstract_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


def build_proposed_research():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "mcnemar_cnn_results.json"), "r", encoding="utf-8") as f:
        mcnemar_data = json.load(f)
    with open(os.path.join(BASE_DIR, "ebpg_sipakmed_results.json"), "r", encoding="utf-8") as f:
        ebpg_data = json.load(f)

    doc = new_letter_arial10_doc(margin_in=0.72)
    add_section_banner(doc, "PROPOSED RESEARCH")

    # a) Foundations & State of the Art
    add_h1(doc, "a) Theoretical-Conceptual Foundations and State of the Art")
    doc.add_paragraph(
        "Cervical cancer develops through progressive intraepithelial lesions driven primarily by persistent "
        "high-risk Human Papillomavirus (HPV) infection. Although Papanicolaou (Pap) cytology enables early "
        "detection, GLOBOCAN reports roughly 340,000 deaths annually worldwide and Chilean health statistics "
        "(DEIS-MINSAL) record about 550 deaths per year (9.1 per 100,000 women). Manual slide reading suffers "
        "from wide sensitivity variation (51% to 95%) due to high cell density and observer fatigue. A "
        "systematic literature review (2017 to 2025) across IEEE Xplore, Scopus, PubMed, and ScienceDirect "
        "showed that transfer learning with convolutional neural networks (CNNs) achieves 91% to 98% accuracy "
        "on cropped single-cell benchmarks such as SIPaKMeD (Plissiti et al., 2018), while tree ensembles have "
        "been widely studied on clinical questionnaires such as the UCI dataset (Fernandes et al., 2017)."
    )
    doc.add_paragraph(
        "Single-cell cytological classification distinguishes normal squamous cells (superficial-intermediate "
        "and parabasal), benign reactive cells (metaplastic), and abnormal cells marked by nuclear "
        "hyperchromasia, altered nucleus-to-cytoplasm ratios, and perinuclear halos (koilocytotic and "
        "dyskeratotic). Five representative CNN families span classic sequential convolutions (AlexNet; "
        "Krizhevsky et al., 2012), residual skip connections (ResNet50; He et al., 2016), multi-scale inception "
        "blocks with 299x299 input and auxiliary supervision (InceptionV3; Szegedy et al., 2016), inverted "
        "separable residuals (MobileNetV2; Sandler et al., 2018), and compound-scaled blocks (EfficientNet-B0; "
        "Tan and Le, 2019). Because stained smears differ visually from natural photographs, end-to-end "
        "fine-tuning with consistent ImageNet normalization allows batch normalization statistics and high-level "
        "filters to adapt to cellular textures."
    )
    doc.add_paragraph(
        "Clinical adoption also depends on transparency, interpretability, and auditability (Arrieta et al., "
        "2020). In tabular risk modeling, severe class imbalance (6.2% positive prevalence in UCI) induces high "
        "accuracy alongside low sensitivity under default 0.50 thresholds; oversampling via SMOTE (Chawla et "
        "al., 2002) and post-training threshold selection are therefore paired with exact Shapley attributions "
        "from TreeSHAP (Lundberg and Lee, 2017). In visual modeling, Grad-CAM (Selvaraju et al., 2017) weights "
        "convolutional maps by pooled gradients, whereas Score-CAM (Wang et al., 2020) weights activation masks "
        "by forward-pass class scores. Despite widespread use, most cytology studies omit paired statistical "
        "tests of accuracy differences (McNemar, 1947) and rarely audit whether activation energy falls on "
        "cellular structures or background via the Energy-Based Pointing Game (EBPG) (Wang et al., 2020)."
    )

    add_table(
        doc,
        ["Research Area", "Current State of the Art", "Identified Limitation", "Proposal Contribution"],
        [
            ["CNN Cytology", "Pretrained CNNs and ViTs reporting 92% to 98% accuracy on cropped cells.", "Heterogeneous training setups and rankings based on small, untested accuracy gaps.", "Common PyTorch fine-tuning protocol across 5 CNNs with Wilson CIs and McNemar tests."],
            ["Visual XAI", "Qualitative Grad-CAM overlays on anecdotal cells.", "Lack of large-sample spatial audits against anatomical ground-truth masks.", "EBPG localization on SIPaKMeD nucleus and cytoplasm contours (Grad-CAM n=608, Score-CAM n=50)."],
            ["Tabular UCI", "RF, XGBoost, and SVM with SMOTE balancing.", "Concurrent diagnostic features retained in some studies and uncalibrated 0.50 cutoffs.", "32-predictor pipeline, Dummy baseline, 5-fold CV Youden calibration, and TreeSHAP audit."],
        ],
        caption="Table 1. Summary of the updated state of the art, gaps, and research contributions.",
    )

    # b) Questions, Hypotheses, Objectives
    add_h1(doc, "b) Research Questions, Hypotheses, and Objectives")
    doc.add_paragraph(
        "The study addresses three research questions. First (RQ1), under a common PyTorch fine-tuning "
        "protocol on SIPaKMeD cropped cells, do five representative CNN architectures exhibit statistically "
        "significant differences in accuracy, macro F1, or AUC-ROC? Second (RQ2), when saliency maps from "
        "Grad-CAM and Score-CAM are evaluated against SIPaKMeD nucleus and cytoplasm contours via EBPG, do "
        "architectures with equivalent accuracy differ significantly in spatial localization? Third (RQ3), in "
        "the UCI tabular extension, how much sensitivity can cross-validated threshold calibration recover under "
        "15.1:1 imbalance, and do TreeSHAP and Gini agree on the main risk factors?"
    )
    doc.add_paragraph(
        "Three falsifiable hypotheses guide the experimental design. Hypothesis H1 states that under identical "
        "fine-tuning conditions on SIPaKMeD, all five pretrained CNNs converge to high, statistically "
        "indistinguishable accuracy (Holm-adjusted McNemar p > 0.05), making secondary criteria necessary for "
        "model selection. Hypothesis H2 states that despite equivalent accuracy, architectures differ "
        "significantly in EBPG energy concentration on the nucleus and cell body (Friedman p < 0.05), with "
        "modern compact or multi-scale designs (EfficientNet-B0, InceptionV3) outperforming AlexNet and "
        "ResNet50. Hypothesis H3 states that cross-validated Youden threshold calibration increases UCI test "
        "sensitivity over p = 0.50 in well-calibrated ensembles (Random Forest), while TreeSHAP and Gini "
        "converge on the same five HPV-related epidemiological predictors."
    )
    doc.add_paragraph(
        "The general objective is to design, implement, and empirically validate a reproducible evaluation "
        "framework that jointly measures predictive performance and anatomical explanation localization in "
        "cervical cytology CNNs, complemented by a calibrated tabular risk extension. The five specific "
        "objectives are: (SO1) curate stratified splits for SIPaKMeD cropped cells and UCI clinical records; "
        "(SO2) train five CNNs under a common PyTorch protocol and compare them with Wilson CIs and McNemar "
        "tests; (SO3) evaluate Grad-CAM and Score-CAM localization over SIPaKMeD nucleus and cytoplasm contours "
        "using EBPG and paired non-parametric tests; (SO4) benchmark UCI classifiers against a Dummy baseline, "
        "calibrate decision thresholds in cross-validation, and compare TreeSHAP against Gini; and (SO5) "
        "evaluate cross-dataset generalization toward Herlev and RIVA and integrate the audited models into the "
        "OncoPredict AI web prototype."
    )

    # c) Methodology & Preliminary Validation
    add_h1(doc, "c) Methodology and Preliminary Validation")
    doc.add_paragraph(
        "On SIPaKMeD, only the 4,049 cropped single cells with polygon annotations are used (Dyskeratotic: 813, "
        "Koilocytotic: 825, Metaplastic: 793, Parabasal: 787, Superficial-Intermediate: 831), split once into "
        "70% train (2,834), 15% validation (607), and 15% test (608) with seed 42. All five models start from "
        "ImageNet-1K weights in PyTorch 2.8 and undergo end-to-end fine-tuning with ImageNet normalization, "
        "random flips (p = 0.5) and rotations (up to 15 degrees), Dropout(0.3) plus a linear head, AdamW "
        "(lr = 1e-4, weight decay = 1e-4), batch size 32, and ReduceLROnPlateau for up to 12 epochs, selecting "
        "the lowest validation-loss checkpoint. Input resolution is 224x224 except for InceptionV3 (native "
        "299x299 with 0.4 auxiliary loss). Accuracy uncertainty is estimated via 95% Wilson intervals (Wilson, "
        "1927), and pairwise comparisons use exact McNemar tests (McNemar, 1947) with Holm-Bonferroni adjustment."
    )
    doc.add_paragraph(
        "Visual attributions are extracted from each model's final convolutional block (layer4[-1] in ResNet50, "
        "Mixed_7c in InceptionV3, features[-1] in AlexNet, MobileNetV2, and EfficientNet-B0). Each cell's "
        "nucleus and cytoplasm polygons are rasterized into disjoint nucleus, cytoplasm-ring, and background "
        "masks (608 of 608 test cells valid; mean geometric area 7.86% nucleus, 45.51% cytoplasm, 53.37% total "
        "cell, 46.63% background). EBPG measures the share of total activation energy falling in each region "
        "across all 608 test cells for Grad-CAM and 50 stratified test cells (10 per class) for Score-CAM, "
        "tested with Friedman and Holm-adjusted Wilcoxon signed-rank tests. In the UCI extension (858 records), "
        "concurrent diagnostic tests (Hinselmann, Schiller, Citology) are excluded, median imputation, scaling, "
        "and SMOTE are fitted inside the 85% training set, and Youden thresholds are tuned via 5-fold CV before "
        "single evaluation on the 129 test patients (8 positives)."
    )

    ci_map = {c["model"]: c for c in mcnemar_data["wilson_ci95"]}
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    rows = []
    for r in ordered:
        m = r["model"]
        ci = ci_map[m]
        g = ebpg_data["gradcam_ebpg"][m]
        s = ebpg_data["scorecam_ebpg"][m]
        rows.append([
            m + (" (299px)" if m == "InceptionV3" else ""),
            f"{r['accuracy']:.2f}% [{ci['ci95_low_pct']:.1f}, {ci['ci95_high_pct']:.1f}]",
            f"{r['f1']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{g['nucleus']['mean_pct']:.2f}% / {g['cell_total']['mean_pct']:.2f}%",
            f"{s['nucleus']['mean_pct']:.2f}% / {s['cell_total']['mean_pct']:.2f}%",
        ])

    add_table(
        doc,
        ["Architecture", "Test Acc. [95% CI]", "Macro F1", "Params", "Grad-CAM Nuc / Cell (n=608)", "Score-CAM Nuc / Cell (n=50)"],
        rows,
        caption="Table 2. Preliminary test accuracy (n=608, all McNemar Holm p=1.00) and EBPG energy distribution (uniform area baseline: 7.86% nucleus / 53.37% cell).",
        highlight_row=2,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura_ebpg_localizacion_sipakmed_EN.png"),
        "Figure 1. Energy-Based Pointing Game distribution across nucleus, cytoplasm, and background on SIPaKMeD test contours.",
        width_in=6.1,
    )

    doc.add_paragraph(
        "Preliminary results strongly support H1 and H2. All ten pairwise McNemar tests yield Holm-adjusted "
        "p = 1.00 (smallest raw p = 0.1892 for ResNet50 vs. MobileNetV2, 14 vs. 7 discordant cells), confirming "
        "statistical equivalence in accuracy. Conversely, EBPG localization separates the architectures clearly "
        "(Grad-CAM Friedman p < 1e-236; all 10 Wilcoxon pairs p < 0.0001; Score-CAM cell-total Friedman "
        "p = 2.40e-23; all 10 pairs p <= 0.0176). EfficientNet-B0 (4.01M parameters) leads both Grad-CAM "
        "(77.45% cell, 15.65% nucleus) and Score-CAM (79.24% cell, 18.46% nucleus), followed by InceptionV3, "
        "MobileNetV2, and ResNet50, whereas AlexNet behaves near uniform chance (52.35% to 54.11% cell). In "
        "UCI (H3), 5-fold CV Youden calibration raises Random Forest sensitivity from 12.50% to 75.00% "
        "(p* = 0.130, 6/8 positives, 43 false positives), while XGBoost (p* = 0.105) remains at 12.50% due to "
        "post-SMOTE probability concentration, motivating explicit probability calibration in Phase 3."
    )

    # d) Work plan / Gantt chart
    add_h1(doc, "d) Work Plan and Gantt Chart")
    add_table(
        doc,
        ["Stage / Activity", "SO", "Oct-Dec 26", "Jan-Feb 27", "Mar-Apr 27", "May-Jun 27", "Deliverable"],
        [
            ["1. SLR, pipelines & 5-CNN SIPaKMeD benchmark", "SO1-2", "Done", "", "", "", "Validated code, Wilson CIs & McNemar tests"],
            ["2. EBPG on SIPaKMeD contours (Grad-CAM & Score-CAM)", "SO3", "Done", "", "", "", "ebpg_sipakmed_results.json & Figure 1"],
            ["3. Intermediate-layer EBPG (ResNet50 layer3) & full Score-CAM", "SO3", "", "Active", "", "", "Multi-depth localization analysis"],
            ["4. Slide-grouped splits & cross-dataset (Herlev/RIVA)", "SO5", "", "Prep", "Active", "", "Domain-shift robustness benchmark"],
            ["5. Tabular probability calibration (Platt/Isotonic)", "SO4", "", "", "Active", "", "Calibrated UCI screening thresholds"],
            ["6. OncoPredict AI PyTorch/XAI integration & thesis writing", "SO5", "", "", "Prep", "Final", "Auditable CDSS release & manuscript"],
        ],
        caption="Table 3. Work plan and execution milestones (October 2026 to June 2027).",
        font_size=8.2,
    )

    # e) Research team capacity
    add_h1(doc, "e) Research Team Capacity and Track Record")
    doc.add_paragraph(
        "This research is carried out in the Department of Systems and Computing Engineering (DISC) at "
        "Universidad Católica del Norte (UCN), Antofagasta, Chile, supported by regional grant BIP 40074839-0. "
        "The Principal Investigator, Jacinto Alexander Acosta Zambrano, has developed the reproducible "
        "OncoPredict AI codebase (https://github.com/j-alexander-acosta/OncoPredict-AI) in PyTorch, "
        "Scikit-learn, XGBoost, and Flask, implemented custom batched Score-CAM, Grad-CAM, and EBPG evaluation "
        "pipelines, and presented preliminary work at INFONOR. The Thesis Supervisor, Dr. Claudio Meneses "
        "Villegas (DISC-UCN), brings extensive experience supervising graduate theses and publishing in machine "
        "learning and data mining, ensuring rigorous experimental validation and publication quality."
    )

    # f) Scientific or technological novelty
    add_h1(doc, "f) Scientific and Technological Novelty")
    doc.add_paragraph(
        "Scientifically, this proposal combines paired statistical equivalence testing (McNemar) with "
        "anatomical contour-based Energy-Based Pointing Game evaluation across five CNN families, demonstrating "
        "that models with indistinguishable accuracy can differ by more than 25 percentage points in intracell "
        "activation energy. Technologically, it integrates the highest-localizing compact architecture "
        "(EfficientNet-B0), gradient-free visual attribution, and TreeSHAP tabular scoring into an interactive, "
        "open-source web prototype (OncoPredict AI) suited for auditable regional screening workflows."
    )

    # References
    add_h1(doc, "References")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82-115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321-357.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. IbPRIA, 243-250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE/CVF CVPR, 770-778.",
        "Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. NeurIPS, 25.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. NeurIPS, 30.",
        "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika, 12(2), 153-157.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE ICIP, 3144-3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. IEEE/CVF CVPR, 4510-4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. IEEE/CVF ICCV, 618-626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. IEEE/CVF CVPR, 2818-2826.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. ICML, 6105-6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24-25.",
        "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209-212.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.28)
        p.paragraph_format.space_after = Pt(2.5)
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(8.6)

    out_path = os.path.join(BASE_DIR, "02_Proposed_Research_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


def build_available_resources():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "AVAILABLE RESOURCES")

    doc.add_paragraph(
        "Universidad Católica del Norte (UCN), through the Faculty of Engineering and Geological Sciences and "
        "the Department of Systems and Computing Engineering (DISC), commits the human, computational, "
        "bibliographic, and physical resources detailed below to ensure the execution of this proposal and the "
        "fulfillment of objectives SO1 through SO5."
    )

    add_h2(doc, "1. Human Resources")
    doc.add_paragraph(
        "The Principal Investigator, Jacinto Alexander Acosta Zambrano, contributes dedicated graduate research "
        "time for experimental design, deep learning training, XAI localization evaluation, statistical analysis, "
        "and manuscript writing, supported by regional human-capital grant BIP 40074839-0. Academic supervision "
        "is provided by Dr. Claudio Meneses Villegas (DISC-UCN), alongside periodic technical review by the "
        "DISC-UCN Thesis Committee."
    )

    add_h2(doc, "2. Material, Computational, and Infrastructure Resources")
    add_table(
        doc,
        ["Category", "Institutional / Project Assets Available", "Contribution to Execution"],
        [
            ["Computing hardware", "Apple Silicon (ARM64) workstation with Metal (MPS) GPU acceleration and DISC-UCN lab stations.", "Supports unified PyTorch fine-tuning of 5 CNNs, Grad-CAM/Score-CAM EBPG audits, and local Flask hosting."],
            ["Software stack", "Open-source Python 3.9, PyTorch 2.8, Torchvision, Scikit-learn, XGBoost, SciPy, Flask, and GitHub repository.", "Zero licensing cost and full deterministic reproducibility (seed 42)."],
            ["Curated datasets", "Local copies of SIPaKMeD (cropped cells and nucleus/cytoplasm contours), Herlev, RIVA (2025), and UCI.", "Enables immediate primary-domain evaluation, tabular extension, and cross-dataset testing."],
            ["Library & workspace", "UCN Library access to IEEE Xplore, Scopus, ScienceDirect, and PubMed, plus DISC graduate facilities.", "Supports ongoing literature updates, committee defenses, and paper submission."],
        ],
        caption="Table 1. Material and institutional resources committed by Universidad Católica del Norte.",
        font_size=8.6,
    )

    add_h2(doc, "3. Complementarity with Requested Resources")
    doc.add_paragraph(
        "The resources already committed by UCN cover baseline compute, open-source software, curated datasets, "
        "bibliographic subscriptions, and supervision, allowing immediate progress with zero startup delay. Any "
        "supplementary resources requested under the proposal, such as cloud GPU compute hours to scale "
        "2,048-channel Score-CAM EBPG evaluations across all 608 test cells and intermediate layers or scientific "
        "dissemination fees for conference attendance and publication, complement existing institutional assets "
        "without duplication."
    )

    out_path = os.path.join(BASE_DIR, "03_Available_Resources_ANID.docx")
    doc.save(out_path)
    print(f"[+] Saved: {out_path}")


if __name__ == "__main__":
    build_proposal_abstract()
    build_proposed_research()
    build_available_resources()

"""
Generates the Thesis Progress Report for Taller de Tesis II (in English),
following an ANID/CORFO academic proposal structure and covering all mandatory
sections:
  1. Tentative Title
  2. Abstract
  3. Introduction (Motivation, Context, Problem Statement, Relevance, RQs)
  4. Systematic Literature Review (SLR Protocol & Synthesis)
  5. Theoretical Framework
  6. Updated State of the Art & Research Gaps
  7. Research Hypotheses (Testable & Falsifiable)
  8. General Objective and Specific Objectives
  9. Preliminary Experimental Progress & Work Plan (ANID-style Milestones)
  10. References

Output: Thesis_Progress_Report_Taller_Tesis_II_EN.docx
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
BLUE = RGBColor(0x1E, 0x4E, 0x79)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def configure_doc(doc: Document):
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.95)
        section.right_margin = Inches(0.95)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(5.5)
    normal.paragraph_format.line_spacing = 1.15


def add_cover_page(doc: Document):
    p_u = doc.add_paragraph()
    p_u.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u.paragraph_format.space_before = Pt(20)
    p_u.paragraph_format.space_after = Pt(4)
    r = p_u.add_run("UNIVERSIDAD CATÓLICA DEL NORTE")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = NAVY

    p_f = doc.add_paragraph()
    p_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f.paragraph_format.space_after = Pt(36)
    r = p_f.add_run(
        "Faculty of Engineering and Geological Sciences\n"
        "Department of Systems and Computing Engineering\n"
        "Course: Taller de Tesis II — Qualitative Research Progress Evaluation"
    )
    r.font.size = Pt(10.5)
    r.font.color.rgb = MUTED

    p_tag = doc.add_paragraph()
    p_tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tag.paragraph_format.space_after = Pt(10)
    r = p_tag.add_run("RESEARCH PROPOSAL & PROGRESS REPORT (ANID / CORFO REFERENCE FORMAT)")
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLUE

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_after = Pt(14)
    r = p_t.add_run(
        "Tentative Title:\n"
        "Evaluating the Predictive Performance–Explainability Trade-off in Cervical Cancer "
        "Screening Using Controlled Convolutional Neural Networks and Post-Hoc Visual and "
        "Tabular Attribution Methods"
    )
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = NAVY

    p_s = doc.add_paragraph()
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_after = Pt(42)
    r = p_s.add_run(
        "Written Research Progress Document Submitted for Thesis Committee Qualitative Assessment"
    )
    r.italic = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = MUTED

    meta = [
        ("Candidate / Student", "Jacinto Alexander Acosta Zambrano"),
        ("Thesis Supervisor", "Dr. Claudio Meneses Villegas"),
        ("Course", "Taller de Tesis II"),
        ("Submission Date", "December 23, 2026"),
        ("Code Repository", "https://github.com/j-alexander-acosta/OncoPredict-AI"),
        ("Location", "Antofagasta, Chile"),
    ]
    for k, v in meta:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_after = Pt(4)
        rk = pm.add_run(f"{k}: ")
        rk.bold = True
        rk.font.size = Pt(10.5)
        rv = pm.add_run(v)
        rv.font.size = Pt(10.5)

    doc.add_page_break()


def add_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13.5)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="14284B"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLUE


def add_bullet(doc: Document, lead: str, body: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3.5)
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
    p.add_run(body)


def style_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_table(doc: Document, headers: list, rows: list, caption: str = None, highlight_row: int = None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(7)
        pc.paragraph_format.space_after = Pt(3)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.size = Pt(9.5)
        rc.font.color.rgb = DARK

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(str(h))
        r.bold = True
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        style_cell_shading(cell, "14284B")

    for r_idx, row in enumerate(rows):
        if highlight_row is not None and r_idx == highlight_row:
            bg = "E6F4EA"
        else:
            bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True
            style_cell_shading(cell, bg)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: str, caption: str, width_in: float = 6.1):
    if not os.path.exists(img_path):
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(7)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED


def build_english_thesis_report():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    doc = Document()
    configure_doc(doc)
    add_cover_page(doc)

    # =========================================================================
    # 1. TENTATIVE TITLE & 2. ABSTRACT
    # =========================================================================
    add_h1(doc, "1. Tentative Title")
    p_tt = doc.add_paragraph()
    r = p_tt.add_run(
        "Evaluating the Predictive Performance–Explainability Trade-off in Cervical Cancer "
        "Screening Using Controlled Convolutional Neural Networks and Post-Hoc Visual and "
        "Tabular Attribution Methods"
    )
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = NAVY

    add_h1(doc, "2. Abstract")
    doc.add_paragraph(
        "Cervical cancer remains one of the leading preventable causes of oncological mortality among women "
        "worldwide, with approximately 340,000 deaths per year concentrated predominantly in low- and "
        "middle-income regions. Although machine learning and deep learning models have achieved high "
        "classification accuracy on cytological smears and clinical risk datasets, their translation into "
        "clinical decision support systems (CDSS) is hindered by three unresolved issues: (i) experimental "
        "confounders across heterogeneous training pipelines that distort architectural comparisons, "
        "(ii) reliance on qualitative or unverified visual saliency maps rather than quantitative faithfulness "
        "metrics, and (iii) severe class-imbalance effects in tabular screening data where high accuracy masks "
        "near-zero sensitivity."
    )
    doc.add_paragraph(
        "This thesis investigates the trade-off between diagnostic performance and quantitative explainability "
        "in early cervical cancer screening. To ensure experimental depth, the research establishes single-cell "
        "cytological classification on the SIPaKMeD dataset (4,049 cropped cells across five morphological "
        "classes) as the primary domain, while clinical tabular risk prediction on the UCI Cervical Cancer "
        "Risk Factors dataset (858 patients, 32 leakage-free predictors) serves as a complementary extension. "
        "Five pretrained convolutional neural network (CNN) architectures—ResNet50, InceptionV3, "
        "EfficientNet-B0, AlexNet, and MobileNetV2—are evaluated under a unified PyTorch training protocol, "
        "paired with real Gradient-weighted Class Activation Mapping (Grad-CAM) and Score-CAM attributions "
        "audited via Deletion Area Under the Curve (Deletion AUC). Preliminary controlled experiments show "
        "that eliminating pipeline confounders reverses earlier rankings (raising ResNet50 from 33.17% to "
        "97.53% and InceptionV3 from 41.86% to 97.37% test accuracy), while revealing a non-monotonic "
        "relationship between accuracy and spatial faithfulness: InceptionV3 achieves the best overall balance "
        "(97.37% accuracy, 99.89% AUC-ROC, and lowest Score-CAM Deletion AUC of 0.3926 vs. 0.6161 for "
        "ResNet50). In the tabular extension, out-of-fold Youden threshold calibration increases Random Forest "
        "sensitivity from 12.50% to 75.00%, while TreeSHAP and Gini importances converge on the same top five "
        "epidemiological predictors. These findings lay the foundation for multi-objective model selection and "
        "cross-dataset generalization studies in the next phase of the thesis."
    )
    p_kw = doc.add_paragraph()
    rk = p_kw.add_run("Keywords: ")
    rk.bold = True
    p_kw.add_run(
        "Cervical cancer screening; Convolutional neural networks; Explainable artificial intelligence (XAI); "
        "Grad-CAM; Score-CAM; Deletion AUC; TreeSHAP; Threshold calibration; SIPaKMeD."
    )

    # =========================================================================
    # 3. INTRODUCTION
    # =========================================================================
    add_h1(doc, "3. Introduction")

    add_h2(doc, "3.1. Motivation and Clinical Context")
    doc.add_paragraph(
        "Cervical cancer (CC) develops through a well-characterized progression of precursor intraepithelial "
        "lesions triggered primarily by persistent infection with high-risk Human Papillomavirus (HPV). "
        "Because this progression spans several years, population-wide cytological screening via the "
        "Papanicolaou (Pap) smear can prevent most invasive cases when abnormalities are detected early. "
        "Globally, however, GLOBOCAN estimates still report around 340,000 annual deaths, and national health "
        "statistics in Chile (DEIS–MINSAL) record approximately 550 deaths per year (an incidence rate of 9.1 "
        "per 100,000 women). A primary bottleneck in cytological screening is manual microscopic inspection: "
        "a single smear contains tens of thousands of cells, and reported Pap sensitivity ranges widely from "
        "51% to 95% due to inter-observer subjectivity, slide preparation variability, and visual fatigue."
    )

    add_h2(doc, "3.2. Problem Statement")
    doc.add_paragraph(
        "Deep learning—particularly transfer learning with pretrained CNNs—has demonstrated strong accuracy on "
        "digitized cervical cytology benchmarks such as SIPaKMeD and Herlev, while tree-based ensembles have "
        "been widely applied to clinical risk questionnaires such as the UCI Cervical Cancer dataset. Despite "
        "these reported gains, three technical barriers prevent reliable scientific comparison and clinical "
        "deployment:"
    )
    add_bullet(
        doc,
        "Experimental confounders in comparative benchmarks: ",
        "Published comparisons frequently mix frameworks, input normalization schemes, backbone freezing "
        "policies, and data splits. As confirmed in our own preliminary audit, comparing a PyTorch model "
        "trained end-to-end with ImageNet normalization against Keras models with frozen backbones and simple "
        "[0, 1] rescaling caused artificial drops exceeding 55 percentage points in deeper networks (ResNet50 "
        "and InceptionV3), leading to erroneous architectural conclusions.",
    )
    add_bullet(
        doc,
        "Unverified visual explainability: ",
        "Less than 5% of medical imaging studies audit their post-hoc saliency maps quantitatively. Visual "
        "plausibility alone is susceptible to confirmation bias, and deeper networks with low-resolution final "
        "feature maps (e.g., 7×7 grids) may produce diffuse heatmaps even when classification accuracy is high.",
    )
    add_bullet(
        doc,
        "The accuracy paradox in imbalanced clinical tabular data: ",
        "In clinical risk datasets with low positive prevalence (~6.2% in UCI), default decision thresholds "
        "(p = 0.50) yield high overall accuracy (>93%) by predicting almost exclusively the negative class, "
        "failing to detect most true positive cases.",
    )

    add_h2(doc, "3.3. Relevance and Scope Delimitation")
    doc.add_paragraph(
        "Addressing these gaps is directly relevant to both artificial intelligence methodology and regional "
        "public health infrastructure. Methodologically, this thesis contributes a reproducible, confounder-free "
        "benchmarking protocol that jointly evaluates predictive metrics and quantitative explainability "
        "faithfulness. Clinically, it establishes multi-objective selection criteria for screening support tools "
        "in resource-constrained settings where auditability and computational efficiency matter alongside "
        "accuracy. To guarantee experimental depth, single-cell cytology classification on SIPaKMeD (CROPPED) "
        "is designated as the primary domain, while tabular risk modeling on the UCI dataset serves as a "
        "secondary extension for cross-modal comparison."
    )

    add_h2(doc, "3.4. Research Questions")
    add_bullet(
        doc,
        "RQ1 (Controlled Predictive Performance): ",
        "Under a strictly unified training protocol (identical framework, data split, ImageNet normalization, "
        "augmentation, and end-to-end fine-tuning), how do standard pretrained CNN architectures (ResNet50, "
        "InceptionV3, EfficientNet-B0, AlexNet, and MobileNetV2) compare in accuracy, macro F1-score, "
        "AUC-ROC, and parameter efficiency on single-cell cervical cytology (SIPaKMeD)?",
    )
    add_bullet(
        doc,
        "RQ2 (Performance–Explainability Trade-off): ",
        "Does higher classification accuracy among CNN architectures correspond to higher spatial faithfulness "
        "of post-hoc visual explanations (Grad-CAM and Score-CAM) when measured quantitatively through "
        "perturbation-based metrics (Deletion AUC), or does a measurable trade-off emerge?",
    )
    add_bullet(
        doc,
        "RQ3 (Cross-Modal Extension and Threshold Calibration): ",
        "In the complementary tabular clinical domain (UCI), to what extent can leakage-free out-of-fold "
        "threshold calibration recover positive-class sensitivity under severe class imbalance, and how "
        "consistent are post-hoc TreeSHAP attributions with intrinsic/Gini rankings and epidemiological risk factors?",
    )

    # =========================================================================
    # 4. SYSTEMATIC LITERATURE REVIEW (SLR)
    # =========================================================================
    add_h1(doc, "4. Systematic Literature Review")
    doc.add_paragraph(
        "A structured literature review following PRISMA-inspired guidelines was conducted to map scientific "
        "advances in machine learning, deep learning, and explainable AI applied to cervical cancer screening "
        "between 2017 and 2025. The search targeted peer-reviewed journal articles and top-tier conference "
        "proceedings across four academic databases: IEEE Xplore, Scopus, PubMed, and ScienceDirect."
    )

    add_table(
        doc,
        ["Review Component", "Specification"],
        [
            ["Databases searched", "IEEE Xplore, Scopus, PubMed, ScienceDirect (2017–2025)."],
            ["Core search string", '("cervical cancer" OR "Pap smear" OR "cytology") AND ("deep learning" OR "CNN" OR "machine learning") AND ("explainable" OR "XAI" OR "Grad-CAM" OR "Score-CAM" OR "SHAP")'],
            ["Inclusion criteria", "Peer-reviewed English/Spanish articles evaluating public benchmarks (SIPaKMeD, Herlev, RIVA, UCI) with quantitative classification metrics and/or XAI evaluation."],
            ["Exclusion criteria", "Non-peer-reviewed preprints without experimental validation, studies using non-reproducible private data only, or surveys lacking empirical benchmarks."],
            ["Primary synthesis axes", "(1) Cytological CNN classification & transfer learning; (2) Tabular imbalance handling & leakage control; (3) Visual and tabular XAI faithfulness metrics."],
        ],
        caption="Table 1. Systematic Literature Review (SLR) protocol and selection criteria.",
    )

    add_h2(doc, "4.1. Synthesis of Key Findings in the Literature")
    add_bullet(
        doc,
        "Cytological Deep Learning Benchmarks: ",
        "Following the release of SIPaKMeD by Plissiti et al. (2018), transfer learning with architectures such "
        "as ResNet, InceptionV3, DenseNet, MobileNet, and EfficientNet became the dominant paradigm, reporting "
        "accuracies between 91% and 98% on cropped single cells. More recent multi-annotator benchmarks such as "
        "RIVA (2025) highlight the substantially higher difficulty of full-field Bethesda classification (8 "
        "categories) compared to isolated cell crops.",
    )
    add_bullet(
        doc,
        "Tabular Risk Factor Modeling: ",
        "Building on Fernandes et al. (2017), numerous studies applied Logistic Regression, SVM, Random Forest, "
        "and XGBoost to the UCI dataset. However, a recurring methodological flaw identified in the literature "
        "is the retention of concurrent diagnostic tests (Hinselmann, Schiller, Citology) as input features or "
        "the application of SMOTE prior to train–test splitting, both of which cause severe data leakage and "
        "inflated performance estimates.",
    )
    add_bullet(
        doc,
        "Explainable AI in Oncology: ",
        "Arrieta et al. (2020) formalized XAI dimensions around transparency, interpretability, and "
        "auditability. In medical imaging, Grad-CAM (Selvaraju et al., 2017) remains the most common visual "
        "tool, while gradient-free alternatives like Score-CAM (Wang et al., 2020) were introduced to mitigate "
        "gradient saturation and noise. Nonetheless, most cervical cytology papers present only anecdotal "
        "heatmaps without perturbation-based faithfulness metrics such as Deletion AUC or Insertion AUC.",
    )

    # =========================================================================
    # 5. THEORETICAL FRAMEWORK
    # =========================================================================
    add_h1(doc, "5. Theoretical Framework")

    add_h2(doc, "5.1. Cytological Classification and the Bethesda System")
    doc.add_paragraph(
        "Automated cervical cytology distinguishes normal squamous cells (superficial-intermediate and "
        "parabasal), benign reactive changes (metaplastic), and abnormal cells exhibiting nuclear enlargement, "
        "hyperchromasia, irregular nuclear contours, and perinuclear halos (koilocytotic and dyskeratotic "
        "cells). Capturing these fine-grained morphological cues requires models capable of representing both "
        "local nuclear texture and global nucleus-to-cytoplasm spatial ratios."
    )

    add_h2(doc, "5.2. Transfer Learning and Convolutional Neural Network Architectures")
    doc.add_paragraph(
        "Transfer learning initializes network weights from large-scale natural image pretraining (ImageNet-1K) "
        "and adapts them to medical imaging. Two regimes exist: feature extraction (freezing convolutional "
        "layers and training only the classification head) and end-to-end fine-tuning (updating all layers with "
        "a controlled learning rate). When target textures differ substantially from natural images—as in "
        "stained cytological smears—end-to-end fine-tuning with consistent input normalization is required so "
        "that Batch Normalization running statistics and high-level filters adapt to the cellular domain. Five "
        "representative architectural families are examined: classical sequential convolutions (AlexNet), "
        "residual skip connections (ResNet50; He et al., 2016), multi-scale inception modules with auxiliary "
        "supervision at 299×299 resolution (InceptionV3; Szegedy et al., 2016), depthwise separable inverted "
        "residuals (MobileNetV2), and compound-scaled mobile blocks (EfficientNet-B0)."
    )

    add_h2(doc, "5.3. Imbalanced Tabular Learning and Decision Threshold Calibration")
    doc.add_paragraph(
        "Under severe class imbalance (15.1:1 in UCI test data), standard cross-entropy or log-loss training "
        "coupled with a fixed 0.50 cutoff favors the majority class. Synthetic Minority Over-sampling Technique "
        "(SMOTE) balances the training manifold by interpolating minority instances in feature space, but it "
        "alters prior class probabilities and can induce overconfident posterior estimates in gradient-boosted "
        "trees. Cost-sensitive threshold moving addresses this post-training by selecting an operating threshold "
        "p* on out-of-fold validation probabilities—for instance, maximizing Youden's J statistic "
        "(J = Sensitivity + Specificity − 1)—without touching the held-out test set."
    )

    add_h2(doc, "5.4. Explainable AI (XAI) and Quantitative Faithfulness")
    add_bullet(
        doc,
        "TreeSHAP (Tabular Attribution): ",
        "Derived from cooperative game theory (Lundberg & Lee, 2017), TreeSHAP computes exact Shapley values "
        "in polynomial time for tree ensembles, decomposing each prediction in log-odds space into additive "
        "feature contributions while avoiding the high-cardinality bias of Mean Decrease in Impurity (Gini).",
    )
    add_bullet(
        doc,
        "Grad-CAM and Score-CAM (Visual Attribution): ",
        "Grad-CAM weights the feature maps of a target convolutional layer using global average pooled "
        "gradients of the target class logit. Score-CAM eliminates gradient dependence by upsampling each "
        "activation channel, masking the input image, and weighting each channel by the resulting forward-pass "
        "class probability.",
    )
    add_bullet(
        doc,
        "Deletion AUC (Quantitative Faithfulness): ",
        "To audit whether a saliency map reflects features genuinely used by the network, pixels are masked "
        "progressively from highest to lowest attributed importance across K steps, recording the target class "
        "probability curve. A lower Deletion AUC indicates sharper confidence drop and therefore higher spatial "
        "faithfulness.",
    )

    # =========================================================================
    # 6. UPDATED STATE OF THE ART & RESEARCH GAPS
    # =========================================================================
    add_h1(doc, "6. Updated State of the Art and Research Gaps")
    doc.add_paragraph(
        "Current state-of-the-art pipelines in cervical cancer AI show strong standalone accuracy on isolated "
        "benchmarks, yet critical methodological weaknesses persist across the literature. Table 2 synthesizes "
        "the main approaches, their limitations, and the concrete research opportunities addressed by this thesis."
    )

    add_table(
        doc,
        ["Research Line", "Representative State of the Art", "Identified Gap / Limitation", "Opportunity Addressed in Thesis"],
        [
            [
                "Single-cell CNN cytology (SIPaKMeD / Herlev)",
                "Fine-tuned ResNet, Inception, MobileNet, EfficientNet, and Vision Transformers (92%–98% Acc).",
                "Heterogeneous frameworks, inconsistent preprocessing, and mixed cropped/full-slide splits confound comparisons.",
                "Unified PyTorch protocol (identical split, normalization, augmentation, AdamW) across 5 CNN families.",
            ],
            [
                "Visual XAI in digital pathology",
                "Qualitative Grad-CAM overlays shown for selected positive examples.",
                "Absence of perturbation-based faithfulness metrics; accuracy–localization trade-off rarely quantified across architectures.",
                "Head-to-head Grad-CAM vs. Score-CAM audited via Deletion AUC on identical stratified test samples across 5 CNNs.",
            ],
            [
                "Clinical tabular risk prediction (UCI)",
                "Random Forest, XGBoost, and SVM with SMOTE balancing.",
                "Frequent data leakage (retaining Hinselmann/Schiller/Citology or applying SMOTE before splitting) and uncalibrated 0.50 cutoffs.",
                "Strict leakage-free pipeline, Dummy baseline contrast, out-of-fold Youden threshold calibration, and TreeSHAP vs. Gini audit.",
            ],
            [
                "Clinical deployment prototypes",
                "Offline Jupyter notebooks or single-model scripts.",
                "Lack of integrated interfaces exposing both model predictions and audited explanations to clinicians.",
                "Interactive Flask CDSS prototype (OncoPredict AI) integrating tabular consensus, image inference, and synchronized benchmarks.",
            ],
        ],
        caption="Table 2. Critical comparison of the updated state of the art, research gaps, and thesis contributions.",
    )

    # =========================================================================
    # 7. RESEARCH HYPOTHESES
    # =========================================================================
    add_h1(doc, "7. Research Hypotheses")
    doc.add_paragraph(
        "Based on the identified gaps and theoretical framework, three falsifiable hypotheses are formulated "
        "for formal experimental validation:"
    )

    add_bullet(
        doc,
        "H1 (Protocol-Controlled Architectural Convergence): ",
        "When pretrained CNN architectures (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, and MobileNetV2) "
        "are trained on SIPaKMeD single-cell cytology under identical framework, normalization, data split, and "
        "end-to-end fine-tuning conditions, deeper residual and multi-scale architectures (ResNet50, InceptionV3) "
        "will achieve equal or higher macro F1-score and AUC-ROC than shallower baselines (AlexNet), refuting "
        "apparent depth-induced collapse observed under frozen-backbone or mismatched-normalization regimes.",
    )
    add_bullet(
        doc,
        "H2 (Non-Monotonic Accuracy–Explainability Trade-off): ",
        "Maximizing classification accuracy in deeper CNNs does not strictly minimize perturbation-based "
        "Deletion AUC; specifically, architectures with coarser final convolutional grids (e.g., ResNet50 at "
        "7×7) will exhibit higher Deletion AUC (lower spatial localization faithfulness) than architectures "
        "with multi-scale or more direct receptive fields (InceptionV3, AlexNet, MobileNetV2), making "
        "multi-objective selection necessary for auditable CDSS deployment.",
    )
    add_bullet(
        doc,
        "H3 (Leakage-Free Threshold Calibration and Attribution Consistency in Tabular Data): ",
        "In the imbalanced UCI clinical domain, selecting decision thresholds via out-of-fold Youden "
        "optimization on well-ranked ensembles (Random Forest, XGBoost) will significantly increase test-set "
        "sensitivity over the default 0.50 cutoff—subject to probability calibration effects—while TreeSHAP "
        "and Gini feature rankings will converge on the same core HPV-related epidemiological predictors.",
    )

    add_table(
        doc,
        ["Hypothesis", "Independent Variables", "Dependent Metrics", "Validation Procedure"],
        [
            ["H1", "CNN architecture (5 models) & training regime (unequal vs. unified).", "Test Accuracy, Macro F1, Macro Sensitivity, AUC-ROC, parameters.", "Controlled benchmark on SIPaKMeD CROPPED (70/15/15, seed=42) + cross-dataset tests."],
            ["H2", "CNN architecture & XAI method (Grad-CAM vs. Score-CAM; final vs. intermediate layers).", "Deletion AUC (50 steps), Insertion AUC (planned), visual localization.", "Perturbation curves computed on identical stratified test subsets across all 5 CNNs."],
            ["H3", "Tabular classifier (5 models + Dummy) & decision threshold (0.50 vs. CV p*).", "Sensitivity, Specificity, F1, AUC-ROC, Top-k TreeSHAP/Gini overlap.", "5-fold stratified CV threshold tuning strictly inside train; single evaluation on held-out test (n=129)."],
        ],
        caption="Table 3. Experimental operationalization of the research hypotheses.",
    )

    # =========================================================================
    # 8. GENERAL OBJECTIVE AND SPECIFIC OBJECTIVES
    # =========================================================================
    add_h1(doc, "8. General Objective and Specific Objectives")

    add_h2(doc, "8.1. General Objective")
    doc.add_paragraph(
        "To design, implement, and empirically validate a reproducible benchmarking and explainability "
        "framework that quantifies the trade-off between diagnostic performance and explanation faithfulness "
        "in deep learning models for cervical cytology screening (with a complementary extension to clinical "
        "tabular risk factors)."
    )

    add_h2(doc, "8.2. Specific Objectives")
    add_bullet(
        doc,
        "SO1 (Leakage-Free Data Curation & Protocol Standardization): ",
        "Establish reproducible, leakage-free preprocessing and stratified partitioning pipelines for single-cell "
        "cytology (SIPaKMeD CROPPED) and clinical tabular data (UCI), eliminating experimental confounders.",
    )
    add_bullet(
        doc,
        "SO2 (Controlled CNN Benchmarking): ",
        "Train and evaluate five pretrained CNN architectures (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, "
        "and MobileNetV2) under unified PyTorch fine-tuning conditions, analyzing predictive performance, error "
        "patterns, and parameter efficiency.",
    )
    add_bullet(
        doc,
        "SO3 (Quantitative Visual Explainability Audit): ",
        "Implement and compare real Grad-CAM and Score-CAM attributions directly from trained CNN weights, "
        "evaluating spatial faithfulness via Deletion AUC (and extending to Insertion AUC and intermediate "
        "convolutional layers in the next phase).",
    )
    add_bullet(
        doc,
        "SO4 (Tabular Extension, Threshold Calibration & SHAP Audit): ",
        "Benchmark five tabular classifiers against a trivial baseline on UCI, apply out-of-fold threshold "
        "calibration to address severe class imbalance, and validate TreeSHAP attributions against Gini "
        "importances.",
    )
    add_bullet(
        doc,
        "SO5 (Cross-Dataset Generalization & CDSS Prototype Integration): ",
        "Evaluate cross-dataset robustness (SIPaKMeD → Herlev / RIVA) with slide-level grouping where "
        "available, and consolidate the audited models and XAI modules into the interactive OncoPredict AI "
        "web prototype.",
    )

    # =========================================================================
    # 9. PRELIMINARY EXPERIMENTAL PROGRESS & WORK PLAN
    # =========================================================================
    add_h1(doc, "9. Preliminary Experimental Progress and Work Plan")
    doc.add_paragraph(
        "In line with the formative goals of Taller de Tesis II, substantial empirical validation has already "
        "been completed to test the feasibility of H1–H3. Table 4 summarizes the controlled benchmark of the "
        "five CNN architectures on SIPaKMeD CROPPED (test set n = 608 cells) together with their quantitative "
        "Grad-CAM and Score-CAM Deletion AUC scores evaluated on an identical stratified five-cell subset."
    )

    acc_map = {r["model"]: r for r in fair_data["results"]}
    xai_map = {x["model"]: x for x in xai_data["xai_metrics"]}
    prev_map = {
        "ResNet50": "33.17%*",
        "InceptionV3": "41.86%*",
        "EfficientNet_B0": "94.42%",
        "AlexNet": "93.63%",
        "MobileNetV2": "49.35%*",
    }
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    prog_rows = []
    for r in ordered:
        m = r["model"]
        xm = xai_map[m]
        prog_rows.append([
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
        ["Architecture", "Prior Acc.", "Unified Acc.", "Macro F1", "AUC-ROC", "Params", "Grad-CAM Del-AUC (↓)", "Score-CAM Del-AUC (↓)"],
        prog_rows,
        caption="Table 4. Preliminary controlled results on SIPaKMeD CROPPED (test n = 608) and real XAI faithfulness (identical stratified subset, n = 5). *Prior runs used frozen Keras backbones with 1/255 rescaling.",
        highlight_row=1,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed_EN.png"),
        "Figure 1. Preliminary controlled CNN benchmark on SIPaKMeD (CROPPED): test-set metrics (n = 608) and validation accuracy convergence over 12 epochs.",
        width_in=6.1,
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai_EN.png"),
        "Figure 2. Real Grad-CAM and Score-CAM attributions extracted directly from ResNet50 (layer4[-1]) on held-out SIPaKMeD test cells with corresponding Deletion AUC scores.",
        width_in=6.1,
    )

    doc.add_paragraph(
        "These preliminary results provide strong initial support for H1 and H2: unifying the training protocol "
        "eliminated the prior collapse of ResNet50 (+64.36 pp) and InceptionV3 (+55.51 pp), while InceptionV3 "
        "emerged as the strongest multi-objective candidate (97.37% accuracy and best Score-CAM Deletion AUC "
        "of 0.3926). In the tabular extension (H3), out-of-fold Youden calibration lifted Random Forest test "
        "sensitivity from 12.50% to 75.00% (p* = 0.130, 6/8 positives detected, 43 false positives), whereas "
        "XGBoost (p* = 0.105) remained at 12.50% due to post-SMOTE probability overconfidence—highlighting "
        "probability calibration (Platt scaling / isotonic regression) as a concrete next step."
    )

    add_h2(doc, "9.1. Remaining Work Plan (Thesis Completion Milestones)")
    add_table(
        doc,
        ["Phase", "Planned Activities", "Expected Deliverable", "Target Period"],
        [
            ["Phase 1 (Completed)", "SLR, leakage-free pipelines, controlled 5-CNN SIPaKMeD benchmark, real Grad-CAM/Score-CAM + Deletion AUC, UCI threshold calibration, Flask prototype.", "Validated codebase, Taller de Tesis II report & oral defense.", "Oct–Dec 2026"],
            ["Phase 2", "Expand XAI faithfulness evaluation to full test set (Deletion & Insertion AUC with 95% CIs); test intermediate layers (ResNet50 layer3 14×14).", "Statistical XAI faithfulness comparison across depths.", "Jan–Feb 2027"],
            ["Phase 3", "Slide-grouped splitting & cross-dataset generalization experiments (SIPaKMeD → Herlev / RIVA); probability calibration (Platt/Isotonic) on tabular models.", "Domain-shift robustness and calibrated CDSS thresholds.", "Mar–Apr 2027"],
            ["Phase 4", "Final integration of PyTorch models in OncoPredict AI, thesis manuscript writing, and journal/conference paper submission.", "Final Thesis Document & Peer-Reviewed Manuscript.", "May–Jun 2027"],
        ],
        caption="Table 5. Research work plan and milestones aligned with ANID/CORFO project execution standards.",
    )

    # =========================================================================
    # 10. REFERENCES
    # =========================================================================
    add_h1(doc, "10. References")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82–115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321–357.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243–250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 770–778.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE International Conference on Image Processing (ICIP), 3144–3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 4510–4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 618–626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2818–2826.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. Proceedings of the 36th International Conference on Machine Learning (ICML), 6105–6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24–25.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            run.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "Thesis_Progress_Report_Taller_Tesis_II_EN.docx")
    doc.save(out_path)
    print(f"[+] Taller de Tesis II (English) report saved to: {out_path}")


if __name__ == "__main__":
    build_english_thesis_report()

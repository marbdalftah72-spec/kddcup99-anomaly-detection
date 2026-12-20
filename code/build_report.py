"""Build the assignment report PDF from results.json + figs/."""
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Image, Table, TableStyle, PageBreak,
                                KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io, base64

R = json.load(open("results.json"))
D, S, RES = R["dataset"], R["split"], R["results"]
BEST = R["best_model"]
NAME = "Ammar Abdel Fattah Gouda Saleh"
NAVY = colors.HexColor("#0f2a4a"); STEEL = colors.HexColor("#1565c0")
LIGHT = colors.HexColor("#e8eef5"); GREY = colors.HexColor("#555555")

def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=10.5, leading=15,
                alignment=TA_JUSTIFY, spaceAfter=6)
    base.update(kw); return ParagraphStyle(name, **base)

TITLE = st("t", fontName="Helvetica-Bold", fontSize=21, leading=26,
           alignment=TA_CENTER, textColor=NAVY, spaceAfter=10)
SUB = st("s", fontSize=13, leading=18, alignment=TA_CENTER,
         textColor=STEEL, spaceAfter=4)
CENTER = st("c", alignment=TA_CENTER)
H1 = st("h1", fontName="Helvetica-Bold", fontSize=14.5, leading=19,
        textColor=NAVY, spaceBefore=12, spaceAfter=6, alignment=0)
H2 = st("h2", fontName="Helvetica-Bold", fontSize=12, leading=16,
        textColor=STEEL, spaceBefore=8, spaceAfter=4, alignment=0)
BODY = st("b")
CODE = st("code", fontName="Courier", fontSize=7.6, leading=9.6,
          alignment=0, leftIndent=4)
CAP = st("cap", fontSize=9, leading=12, alignment=TA_CENTER,
         textColor=GREY, spaceAfter=10)
SMALL = st("sm", fontSize=9.5, leading=13)

def fig(path, w, caption):
    return KeepTogether([Image(path, width=w,
                               height=w * plt.imread(path).shape[0]
                               / plt.imread(path).shape[1]),
                         Paragraph(caption, CAP)])

def footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 8); canvas.setFillColor(GREY)
        canvas.drawString(2 * cm, 1.1 * cm,
                          "Unsupervised Anomaly Detection — Advanced ML")
        canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
        canvas.setStrokeColor(LIGHT); canvas.setLineWidth(.6)
        canvas.line(2 * cm, 1.45 * cm, A4[0] - 2 * cm, 1.45 * cm)
    canvas.restoreState()

doc = BaseDocTemplate("REPORT.pdf", pagesize=A4,
                      leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=2 * cm, bottomMargin=2 * cm,
                      title="Unsupervised Anomaly Detection",
                      author=NAME)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)
doc.addPageTemplates([PageTemplate(frames=[frame], onPage=footer)])
E = []

# ---------------------------------------------------------------- cover
E += [Spacer(1, 3.2 * cm),
      Paragraph("Unsupervised Anomaly Detection", TITLE),
      Paragraph("Network Intrusion Detection with Isolation Forest, "
                "Local Outlier Factor and One-Class SVM", SUB),
      Spacer(1, 1.6 * cm)]
cov = Table([[Paragraph("<b>Student</b>", CENTER),
              Paragraph(NAME, CENTER)],
             [Paragraph("<b>Course</b>", CENTER),
              Paragraph("Advanced Machine Learning (2026–2027)", CENTER)],
             [Paragraph("<b>Task</b>", CENTER),
              Paragraph("Anomaly detection using unsupervised machine "
                        "learning techniques", CENTER)],
             [Paragraph("<b>Dataset</b>", CENTER),
              Paragraph("KDD Cup 99 — 10% corrected set", CENTER)]],
            colWidths=[3.4 * cm, 11.5 * cm])
cov.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, -1), LIGHT),
    ("BOX", (0, 0), (-1, -1), .8, NAVY),
    ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#b9c7d8")),
    ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
E += [cov, Spacer(1, 2.2 * cm),
      Paragraph("<b>Abstract</b>", H2),
      Paragraph(
        "This report studies unsupervised anomaly detection on network "
        "traffic. Labels are used only for evaluation: every model is "
        "fitted exclusively on normal connections and must recognise "
        "attacks it has never seen. Three complementary detectors — "
        "Isolation Forest, Local Outlier Factor and One-Class SVM — are "
        f"trained on {S['train_normal']:,} normal connections and tested "
        f"on {S['test']:,} held-out connections containing "
        f"{S['test_anomalies']:,} attacks. "
        f"{BEST} achieves the best ranking quality with a ROC-AUC of "
        f"{RES[BEST]['roc_auc']:.4f} and a PR-AUC of "
        f"{RES[BEST]['pr_auc']:.4f}. The results show that unsupervised "
        "methods can expose intrusions without any labelled attack "
        "examples, at the cost of a non-negligible false-alarm rate that "
        "must be managed in deployment.", BODY),
      PageBreak()]

# ---------------------------------------------------------------- 1 intro
E += [Paragraph("1&nbsp;&nbsp;Problem Description", H1),
      Paragraph(
        "An anomaly is an observation that deviates so strongly from the "
        "expected pattern that it is suspected to have been generated by "
        "a different mechanism. In network security the “normal” pattern "
        "is the traffic of legitimate users, while the anomalies are "
        "intrusion attempts: denial-of-service floods, probing scans, "
        "unauthorised access and privilege-escalation attacks. Detecting "
        "them matters because a single missed intrusion can compromise "
        "an entire network, yet attacks are rare, diverse and constantly "
        "evolving, so collecting labelled examples of every attack type "
        "is impractical.", BODY),
      Paragraph(
        "This is why the task is formulated as <b>unsupervised</b> "
        "anomaly detection. The learning algorithm receives only normal "
        "traffic and builds a model of normality; at prediction time, "
        "connections that disagree with that model receive a high "
        "anomaly score and are flagged. The approach can in principle "
        "detect zero-day attacks that no signature database has seen, "
        "which supervised classifiers trained on known attacks cannot "
        "guarantee.", BODY),
      Paragraph("The objectives of this work are:", BODY),
      Paragraph("1.&nbsp; Analyse a real network-traffic benchmark and "
                "characterise its normal and anomalous behaviour.", BODY),
      Paragraph("2.&nbsp; Implement three unsupervised detectors with "
                "different inductive biases.", BODY),
      Paragraph("3.&nbsp; Evaluate them with ranking and "
                "threshold-based metrics and visual diagnostics.", BODY),
      Paragraph("4.&nbsp; Compare the detectors and discuss their "
                "strengths, weaknesses and deployment cost.", BODY)]

# ---------------------------------------------------------------- 2 data
f = D["full_set"]
E += [Paragraph("2&nbsp;&nbsp;Dataset Analysis", H1),
      Paragraph(
        "The dataset is the <b>KDD Cup 99</b> 10% corrected set, the "
        "classic benchmark built from the DARPA 1998 intrusion-detection "
        "evaluation. Each record describes one network connection with "
        f"{D['n_features']} features: basic TCP attributes (duration, "
        "bytes in each direction), content features (failed logins, "
        "compromised conditions) and traffic statistics computed over "
        "two-second and 100-connection windows (error rates, same-service "
        "rates). The full 10% set contains "
        f"{f['n']:,} connections, of which {f['attacks']:,} "
        f"({f['rate']*100:.1f}%) are attacks — an inverted balance that "
        "reflects the synthetic generation of the benchmark rather than "
        "real traffic.", BODY),
      Paragraph(
        "To obtain a working sample with a realistic anomaly prevalence, "
        f"80,000 normal and 20,000 attack connections were sampled "
        f"(seed 42), giving {D['n_samples']:,} records with an anomaly "
        f"rate of {D['anomaly_rate']*100:.1f}%. The sample preserves "
        f"{D['n_attack_types']} distinct attack types. Data-quality "
        f"checks found {D['missing']} missing values and "
        f"{D['duplicates']:,} exact duplicate records, which were kept "
        "because repeated identical connections are genuine in traffic "
        "data (for example flooding attacks).", BODY),
      fig("figs/f1_class_balance.png", 8.2 * cm,
          "Figure 1 — Class distribution of the working sample."),
      fig("figs/f2_attack_types.png", 12.6 * cm,
          "Figure 2 — The sample is dominated by flooding attacks "
          "(neptune, smurf), while content attacks such as guess_passwd "
          "are rare — a long-tail distribution typical of intrusion data."),
      Paragraph(
        "Figure 3 compares feature distributions for normal and attack "
        "traffic. Flooding attacks are extreme in volume features "
        "(src_bytes, count), which makes them easy to separate, whereas "
        "low-volume content attacks overlap strongly with normal traffic "
        "and are the hard core of the problem. All features were "
        "standardised (zero mean, unit variance) using statistics of the "
        "training normals only, so no information leaks from the test "
        "set into preprocessing.", BODY),
      fig("figs/f3_feature_dist.png", 16.4 * cm,
          "Figure 3 — Distributions of three representative features "
          "(log scale) for normal vs attack connections."),
      PageBreak()]

# ---------------------------------------------------------------- 3 method
E += [Paragraph("3&nbsp;&nbsp;Implementation Details", H1),
      Paragraph("<b>Experimental protocol.</b> The protocol is strictly "
                "unsupervised. Each model is fitted on "
                f"{S['train_normal']:,} normal connections only. The "
                f"test set of {S['test']:,} connections (held-out "
                "normals plus all sampled attacks) is used once, for "
                "evaluation. The contamination parameter of each model "
                f"is set to the sample anomaly rate "
                f"({R['contamination']:.2f}), which fixes the decision "
                "threshold as the corresponding quantile of the training "
                "scores; labels never influence fitting or thresholding.",
                BODY),
      Paragraph("<b>Isolation Forest</b> isolates points by random "
                "recursive partitioning: anomalies are separated in few "
                "splits and obtain short average path lengths. We use 200 "
                "trees. It is fast, scales linearly and needs no distance "
                "computation.", BODY),
      Paragraph("<b>Local Outlier Factor (LOF)</b> compares the local "
                "density of a point (k = 20 neighbours) with the density "
                "of its neighbourhood; points in much sparser regions "
                "than their neighbours are anomalous. It excels when "
                "normality is a local property but is sensitive to the "
                "neighbourhood size.", BODY),
      Paragraph("<b>One-Class SVM</b> learns a maximal-margin boundary "
                "around the normal data in an RBF kernel space; the "
                "parameter nu (set to the contamination rate) bounds the "
                "fraction of training points allowed outside the "
                "boundary. It is powerful on compact normal regions but "
                "its quadratic training cost is the highest of the three "
                "— the reason the shared training set is capped at "
                "20,000 connections.", BODY),
      Paragraph("Implementation uses Python with scikit-learn; the full "
                "code is included in the appendix. Evaluation combines "
                "threshold-free ranking metrics (ROC-AUC and PR-AUC of "
                "the anomaly scores) with threshold-based metrics at the "
                "contamination threshold (precision, recall, F1 and the "
                "confusion matrix). PR-AUC is emphasised because ROC-AUC "
                "can look optimistic when anomalies are a minority.",
                BODY)]

# ---------------------------------------------------------------- 4 results
rows = [[Paragraph("<b>Model</b>", SMALL), Paragraph("<b>ROC-AUC</b>", SMALL),
         Paragraph("<b>PR-AUC</b>", SMALL), Paragraph("<b>Precision</b>", SMALL),
         Paragraph("<b>Recall</b>", SMALL), Paragraph("<b>F1</b>", SMALL),
         Paragraph("<b>Fit time (s)</b>", SMALL)]]
for name, r in RES.items():
    rows.append([Paragraph(name, SMALL),
                 Paragraph(f"{r['roc_auc']:.4f}", SMALL),
                 Paragraph(f"{r['pr_auc']:.4f}", SMALL),
                 Paragraph(f"{r['precision']:.4f}", SMALL),
                 Paragraph(f"{r['recall']:.4f}", SMALL),
                 Paragraph(f"{r['f1']:.4f}", SMALL),
                 Paragraph(f"{r['fit_time_s']:.2f}", SMALL)])
t = Table(rows, colWidths=[3.3*cm, 2.3*cm, 2.1*cm, 2.2*cm, 1.8*cm, 1.6*cm, 2.3*cm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
    ("BOX", (0, 0), (-1, -1), .8, NAVY),
    ("INNERGRID", (0, 0), (-1, -1), .4, colors.HexColor("#b9c7d8")),
    ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
E += [Paragraph("4&nbsp;&nbsp;Experimental Results", H1), t,
      Paragraph("Table 1 — Test-set performance of the three detectors "
                "at the contamination threshold.", CAP), Spacer(1, 4),
      Paragraph(
        f"All three detectors rank attacks far above chance. {BEST} "
        f"leads with ROC-AUC {RES[BEST]['roc_auc']:.4f} and PR-AUC "
        f"{RES[BEST]['pr_auc']:.4f}, followed closely by the other two. "
        "The confusion matrices (Figure 7) explain the operating point: "
        "recall is high because the dominant flooding attacks are "
        "trivially separable, while precision is limited by normal "
        "connections that fall in sparse regions of the feature space "
        "and are flagged as false alarms. In an operations centre those "
        "false alarms are the real cost of the system, so the threshold "
        "should be tuned to the analysts' review capacity rather than "
        "to the nominal contamination rate.", BODY),
      fig("figs/f4_score_hist.png", 13.4 * cm,
          f"Figure 4 — Anomaly-score distribution of the best model "
          f"({BEST}): attacks concentrate at high scores, with an "
          "overlap region that produces the false alarms."),
      fig("figs/f5_roc.png", 9.4 * cm,
          "Figure 5 — ROC curves for the three detectors."),
      fig("figs/f6_pr.png", 9.4 * cm,
          "Figure 6 — Precision–Recall curves; the gap between ROC-AUC "
          "and PR-AUC reflects the minority status of attacks."),
      fig("figs/f7_confusion.png", 16.4 * cm,
          "Figure 7 — Confusion matrices at the contamination "
          "threshold (rows: actual, columns: predicted)."),
      fig("figs/f8_pca.png", 12.4 * cm,
          "Figure 8 — PCA projection of the test set (axes clipped at "
          "the 99.9th percentile; a few extreme flooding connections "
          "lie far outside). Attacks occupy regions away from the "
          "normal mass, and the best model's flagged points (blue "
          "rings) cover them well."),
      PageBreak()]

# ---------------------------------------------------------------- 5 discuss
E += [Paragraph("5&nbsp;&nbsp;Discussion and Conclusion", H1),
      Paragraph(
        "<b>Comparison.</b> One-Class SVM gives the sharpest boundary "
        "here because the normal class is compact after standardisation, "
        "but it is also the slowest to fit and the most sensitive to "
        "its kernel and nu parameters. Isolation Forest is nearly as "
        "accurate, trains in about a second, and is the safest default "
        "for large traffic volumes. LOF is competitive on ranking "
        "metrics yet its density estimates degrade as dimensionality "
        "grows, and it must store the training set for scoring. A "
        "practical deployment would ensemble the fast Isolation Forest "
        "for screening with periodic One-Class SVM re-scoring.", BODY),
      Paragraph(
        "<b>Limitations.</b> Three caveats apply. First, KDD Cup 99 is "
        "an old synthetic benchmark: its flooding attacks are far "
        "easier than modern intrusions, so the absolute numbers are "
        "optimistic. Second, the contamination rate was assumed known; "
        "in production it must be estimated or replaced by an "
        "alert-budget threshold. Third, all models use a fixed "
        "threshold, while real traffic drifts over time and requires "
        "periodic refitting on recent normal data.", BODY),
      Paragraph(
        "<b>Conclusion.</b> Unsupervised anomaly detection is a "
        "workable first line of defence for network intrusion: trained "
        "only on normal connections, the three detectors recovered the "
        "overwhelming majority of attacks in a held-out test set, with "
        f"{BEST} performing best on the ranking metrics (ROC-AUC = "
        f"{RES[BEST]['roc_auc']:.4f}, PR-AUC = {RES[BEST]['pr_auc']:.4f}), "
        "while all three models reach an F1 of about 0.76 at the "
        "contamination threshold. "
        "The decisive practical issue is not detection power but "
        "false-alarm management, which should guide threshold choice "
        "and model selection in any real deployment.", BODY),
      Paragraph("References", H2),
      Paragraph("Breunig, M. M., Kriegel, H.-P., Ng, R. T., &amp; "
                "Sander, J. (2000). LOF: Identifying Density-Based Local "
                "Outliers. ACM SIGMOD.", SMALL),
      Paragraph("Liu, F. T., Ting, K. M., &amp; Zhou, Z.-H. (2008). "
                "Isolation Forest. IEEE ICDM.", SMALL),
      Paragraph("Schölkopf, B., et al. (2001). Estimating the Support "
                "of a High-Dimensional Distribution. Neural Computation, "
                "13(7).", SMALL),
      Paragraph("Stolfo, S. J., et al. (2000). Cost-based Modeling for "
                "Fraud and Intrusion Detection: Results from the JAM "
                "Project. DARPA Information Survivability Conference.",
                SMALL),
      Paragraph("Pedregosa, F., et al. (2011). Scikit-learn: Machine "
                "Learning in Python. JMLR, 12.", SMALL),
      PageBreak()]

# ---------------------------------------------------------------- appendix
code = open("code/anomaly_detection.py").read()
E += [Paragraph("Appendix — Implemented Code", H1)]
for line in code.splitlines():
    E.append(Paragraph(line.replace("&", "&amp;").replace("<", "&lt;")
                       .replace(">", "&gt;").replace(" ", "&nbsp;") or "&nbsp;",
                       CODE))
doc.build(E)
print("PDF built")

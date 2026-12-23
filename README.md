# kddcup99-anomaly-detection

Software project by Ammar Studio.

---

<p align="center"><img src="assets/logo.svg" alt="KDD Cup 99 Anomaly Detection logo" width="160"></p>

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat&logo=scikitlearn&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)

## Network intrusion anomaly detection

Unsupervised anomaly detection on the KDD Cup 99 network-traffic benchmark,
comparing three detectors trained on normal traffic only:

| Model | ROC-AUC | PR-AUC | Precision | Recall | F1 | Fit time |
|---|---:|---:|---:|---:|---:|---:|
| ![Isolation Forest](https://img.shields.io/badge/Isolation%20Forest-0b2239?style=flat&logo=scikitlearn&logoColor=white) | 0.959 | 0.882 | 0.618 | 0.999 | 0.763 | 0.57 s |
| ![Local Outlier Factor](https://img.shields.io/badge/Local%20Outlier%20Factor-0b2239?style=flat&logo=scikitlearn&logoColor=white) | 0.969 | 0.855 | 0.613 | 0.999 | 0.760 | 1.68 s |
| ![One-Class SVM](https://img.shields.io/badge/One--Class%20SVM-0b2239?style=flat&logo=scikitlearn&logoColor=white) | **0.997** | **0.990** | 0.617 | **1.000** | 0.763 | 9.68 s |

Full precision numbers live in [`results.json`](results.json); method, data
split and honest limitations are documented in
[`docs/RESULTS_AND_METHOD.md`](docs/RESULTS_AND_METHOD.md).

## Data at a glance

- Full set: 494,021 connections, 396,743 attacks (80.3%).
- Working sample: 100,000 rows, 41 features, 20,000 anomalies (20%).
- Split: 20,000 normal rows for training; 80,000 rows for testing
  (20,000 of them anomalies). Contamination set to 0.2.
- Top attack types in the sample: smurf (14,107), neptune (5,433),
  back (119), ipsweep (75), satan (74).

## Repository map

- `code/anomaly_detection.py` — training and evaluation pipeline.
- `code/build_report.py` — report and figure generation.
- `figs/` — class balance, attack types, feature distributions, score
  histograms, ROC/PR curves, confusion matrices and PCA projection.
- `results.json` — machine-readable metrics for all three models.
- `docs/RESULTS_AND_METHOD.md` — method, reading of the results, limits.

## Reading the results honestly

Recall is near-perfect for all three detectors, while precision stays around
0.62 at the chosen threshold: many normal connections are flagged. That trade
is typical for a first-line intrusion screen, where missing an attack costs
more than reviewing a false alarm, but it is not a production alerting
threshold. KDD Cup 99 is also an old, heavily duplicated benchmark
(22,157 duplicate rows in the sample), so these scores describe this
benchmark, not modern traffic.
---

## Figures, reproduction and model card

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

### Figures from the committed run (`figs/`)

| ![GitHub](https://img.shields.io/badge/-ROC_curves-181717?style=flat&logo=github&logoColor=white) | ![GitHub](https://img.shields.io/badge/-Precision--Recall-181717?style=flat&logo=github&logoColor=white) |
|---|---|
| ![ROC curves for Isolation Forest, Local Outlier Factor and One-Class SVM](figs/f5_roc.png) | ![Precision-Recall curves for the three detectors](figs/f6_pr.png) |

| ![GitHub](https://img.shields.io/badge/-Confusion_matrices-181717?style=flat&logo=github&logoColor=white) | ![GitHub](https://img.shields.io/badge/-PCA_projection-181717?style=flat&logo=github&logoColor=white) |
|---|---|
| ![Confusion matrices for the three detectors](figs/f7_confusion.png) | ![PCA projection of the test set with flagged anomalies](figs/f8_pca.png) |

Also in `figs/`: class balance (`f1_class_balance.png`), most frequent attack
types (`f2_attack_types.png`), feature distributions (`f3_feature_dist.png`)
and anomaly-score histograms (`f4_score_hist.png`).

### Reproduce

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat&logo=scikitlearn&logoColor=white)

```bash
pip install -r requirements.txt
python code/anomaly_detection.py
python -m unittest discover -s tests -v
```

Run from the repository root: the script writes `results.json` and the eight
figures under `figs/` relative to the working directory, and
`fetch_kddcup99` downloads the dataset on first use. The tests do not retrain
anything; they verify that the committed `results.json` is internally
consistent (confusion matrices sum to the 80,000-row test set, and
precision/recall match the matrices exactly).

### Model card and one more limitation

![GitHub](https://img.shields.io/badge/-Model_card-181717?style=flat&logo=github&logoColor=white)
[`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) records hyperparameters, the full
confusion matrices, fit-time costs and the ranking-versus-operating-point
reading of the results.

One limitation worth stating next to the headline numbers: the three
categorical features (`protocol_type`, `service`, `flag`) are coerced with
`pd.to_numeric(errors="coerce")` and filled with 0 in
`code/anomaly_detection.py`, so they carry no signal in this run. One-hot
encoding them, deduplicating the 22,157 duplicate sample rows, and tuning the
contamination threshold on a validation split are the next experiments.

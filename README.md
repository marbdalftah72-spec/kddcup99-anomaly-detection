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

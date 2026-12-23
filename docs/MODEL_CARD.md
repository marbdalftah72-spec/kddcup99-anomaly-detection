# Model Card — KDD Cup 99 Anomaly Detection

<div align="center">

<img src="../assets/logo.svg" alt="KDD Cup 99 Anomaly Detection logo" width="640" />

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

</div>

## ![GitHub](https://img.shields.io/badge/-Purpose-181717?style=flat&logo=github&logoColor=white) Purpose

Compare three unsupervised anomaly detectors — Isolation Forest, Local Outlier
Factor and One-Class SVM — for network intrusion detection, under a strict
protocol: models are fitted on normal traffic only and evaluated on a held-out
mixed test set. Source of every number below: `results.json` at the repository
root, produced by `code/anomaly_detection.py` with `random_state=42`.

## ![scikit-learn](https://img.shields.io/badge/-Models-F7931E?style=flat&logo=scikitlearn&logoColor=white) Models and hyperparameters

| Model | Configuration |
|---|---|
| ![scikit-learn](https://img.shields.io/badge/-Isolation_Forest-F7931E?style=flat&logo=scikitlearn&logoColor=white) Isolation Forest | `n_estimators=200`, `contamination=0.20`, `random_state=42`, `n_jobs=-1` |
| ![scikit-learn](https://img.shields.io/badge/-LOF-F7931E?style=flat&logo=scikitlearn&logoColor=white) Local Outlier Factor | `n_neighbors=20`, `contamination=0.20`, `novelty=True` |
| ![scikit-learn](https://img.shields.io/badge/-One--Class_SVM-F7931E?style=flat&logo=scikitlearn&logoColor=white) One-Class SVM | `kernel="rbf"`, `gamma="scale"`, `nu=0.20` |

Features are scaled with `StandardScaler` fitted on the 20,000 normal training
connections only. The training size is capped at 20,000 because kernel SVM
training scales quadratically; all three models share the same training set so
the comparison stays fair.

## ![NumPy](https://img.shields.io/badge/-Data-013243?style=flat&logo=numpy&logoColor=white) Data

- KDD Cup 99, 10% corrected set, loaded with
  `sklearn.datasets.fetch_kddcup99(percent10=True, shuffle=True, random_state=42)`:
  494,021 connections, 396,743 attacks (80.31%).
- Working sample: 100,000 connections — 80,000 normal, 20,000 attacks, 41
  features, 16 attack types, 0 missing values, 22,157 duplicate rows.
- Most frequent sampled attacks: smurf 14,107; neptune 5,433; back 119;
  ipsweep 75; satan 74; warezclient 59; teardrop 54; portsweep 49.
- Split: train 20,000 normal only; test 80,000 (60,000 normal + 20,000 attacks).

## ![Matplotlib](https://img.shields.io/badge/-Metrics-11557C?style=flat&logo=github&logoColor=white) Metrics (test set, from `results.json`)

| Model | ROC AUC | PR AUC | Precision | Recall | F1 | TN | FP | FN | TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Isolation Forest | 0.9587 | 0.8817 | 0.6177 | 0.9987 | 0.7633 | 47,637 | 12,363 | 26 | 19,974 |
| Local Outlier Factor | 0.9686 | 0.8546 | 0.6134 | 0.9986 | 0.7600 | 47,415 | 12,585 | 29 | 19,971 |
| One-Class SVM | 0.9975 | 0.9903 | 0.6170 | 0.9998 | 0.7630 | 47,586 | 12,414 | 5 | 19,995 |

## ![Python](https://img.shields.io/badge/-Interpretation-3776AB?style=flat&logo=python&logoColor=white) Interpretation

- **Ranking vs operating point.** One-Class SVM separates attacks from normal
  traffic almost perfectly as a ranking (ROC AUC 0.9975, PR AUC 0.9903) and
  misses only 5 attacks. Precision is nevertheless capped near 0.62 for every
  model because the shared contamination threshold (0.20) forces roughly 20% of
  the 80,000 test connections to be flagged, producing about 12,400 false
  positives. A threshold tuned for a target false-positive rate would keep most
  of the recall while raising precision substantially.
- **Cost.** Fit times on the committed run: Isolation Forest 0.57 s, LOF 1.68 s,
  One-Class SVM 9.68 s for 20,000 training rows. The SVM's accuracy gain costs
  roughly 17x the Isolation Forest fit time and scales quadratically, which is
  why training was capped.
- **Class balance caveat.** The 20% attack rate in the sample is a documented
  subsampling choice, far above real network attack rates; precision at a
  realistic base rate would be much lower for the same false-positive rate.

## ![pandas](https://img.shields.io/badge/-Limitations-150458?style=flat&logo=pandas&logoColor=white) Limitations and next experiments

1. **Categorical features carry no signal.** `protocol_type`, `service` and
   `flag` are coerced via `pd.to_numeric(errors="coerce")` and filled with 0.
   One-hot encoding them is the first improvement to try.
2. **Duplicates.** 22,157 duplicate rows in the 100,000-row sample can flatter
   ranking metrics; a deduplicated run is the honest control.
3. **Benchmark age.** KDD Cup 99 (1999) does not reflect modern traffic or
   attacks. Treat results as a detector comparison, not a deployment claim.
4. **Single threshold, single seed.** No threshold sweep, no seed variance, no
   confidence intervals. A validation-based threshold and repeated seeds would
   strengthen every claim in the table above.
5. **Attack-type breakdown.** Aggregate recall hides per-type performance; rare
   types (for example warezclient, 59 samples) may be missed at higher rates
   than smurf/neptune floods.

## ![GitHub](https://img.shields.io/badge/-Reproduce-181717?style=flat&logo=github&logoColor=white) Reproduce

```bash
pip install -r requirements.txt
python code/anomaly_detection.py
python -m unittest discover -s tests -v
```

The first command regenerates `results.json` and `figs/f1`–`f8` from the
repository root (the dataset downloads on first use). The tests verify that the
committed `results.json` is internally consistent — confusion matrices sum to
the test size, and precision/recall match the matrices exactly.

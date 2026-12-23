# Results and method

<p align="center"><img src="../assets/logo.svg" alt="Project logo" width="120"></p>

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat&logo=scikitlearn&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)

## Setup

- Dataset: KDD Cup 99. Full set 494,021 connections (396,743 attacks, 80.3%).
- Working sample: 100,000 rows, 41 features, 0 missing values,
  22,157 duplicate rows, 16 attack types, 20,000 anomalies (20%).
- Training uses 20,000 normal connections only (unsupervised setting).
- Test set: 80,000 connections including 20,000 anomalies.
- Contamination parameter: 0.2 for all three detectors.

## Results (from `results.json`, rounded to 3 decimals)

| Model | ROC-AUC | PR-AUC | Precision | Recall | F1 | Confusion [TN, FP, FN, TP] | Fit |
|---|---:|---:|---:|---:|---:|---|---:|
| ![Isolation Forest](https://img.shields.io/badge/Isolation%20Forest-0b2239?style=flat&logo=scikitlearn&logoColor=white) | 0.959 | 0.882 | 0.618 | 0.999 | 0.763 | 47637, 12363, 26, 19974 | 0.57 s |
| ![Local Outlier Factor](https://img.shields.io/badge/Local%20Outlier%20Factor-0b2239?style=flat&logo=scikitlearn&logoColor=white) | 0.969 | 0.855 | 0.613 | 0.999 | 0.760 | 47415, 12585, 29, 19971 | 1.68 s |
| ![One-Class SVM](https://img.shields.io/badge/One--Class%20SVM-0b2239?style=flat&logo=scikitlearn&logoColor=white) | 0.997 | 0.990 | 0.617 | 1.000 | 0.763 | 47586, 12414, 5, 19995 | 9.68 s |

Best model by ROC-AUC and PR-AUC: One-Class SVM, at roughly 17x the fit
time of Isolation Forest.

## Interpretation

- Ranking quality (ROC-AUC / PR-AUC) is strong, best for One-Class SVM.
- At the operating threshold, recall is ~0.999 but precision is ~0.62:
  about 12.4k of 60k normal test connections are false alarms.
- F1 is nearly identical (~0.76) for all three, so threshold tuning, not
  model choice, is the lever that matters for alert volume.

## Limitations

- KDD Cup 99 (1999) does not represent modern encrypted traffic, and its
  heavy duplication inflates apparent performance.
- Attack mix is dominated by smurf and neptune; rare attack types
  (back, ipsweep, satan, warezclient, teardrop, portsweep) are barely
  represented, so per-attack recall is not established here.
- No threshold sweep or cost-sensitive operating point is reported yet;
  that is the natural next experiment.

## Figures

`figs/f1_class_balance.png`, `f2_attack_types.png`, `f3_feature_dist.png`,
`f4_score_hist.png`, `f5_roc.png`, `f6_pr.png`, `f7_confusion.png`,
`f8_pca.png`.

"""
Unsupervised Anomaly Detection — Advanced ML Assignment
Dataset : KDD Cup 99 (10% corrected set) — network intrusion benchmark
Protocol: models are fitted on NORMAL traffic only; attacks are never
          shown during training. Evaluation on a held-out mixed test set
          with an 80:20 normal-to-attack ratio (documented subsampling).
Models  : Isolation Forest, Local Outlier Factor, One-Class SVM
"""
import json, time, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_kddcup99
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.decomposition import PCA
from sklearn.metrics import (roc_auc_score, average_precision_score, roc_curve,
                             precision_recall_curve, confusion_matrix,
                             precision_score, recall_score, f1_score)

warnings.filterwarnings("ignore")
rng = np.random.RandomState(42)
FIG = "figs"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10,
                     "axes.titlesize": 12, "axes.labelsize": 10})
FEATS = ["duration", "protocol_type", "service", "flag", "src_bytes",
         "dst_bytes", "land", "wrong_fragment", "urgent", "hot",
         "num_failed_logins", "logged_in", "num_compromised", "root_shell",
         "su_attempted", "num_root", "num_file_creations", "num_shells",
         "num_access_files", "num_outbound_cmds", "is_host_login",
         "is_guest_login", "count", "srv_count", "serror_rate",
         "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
         "diff_srv_rate", "srv_diff_host_rate", "dst_host_count",
         "dst_host_srv_count", "dst_host_same_srv_rate",
         "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
         "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
         "dst_host_srv_serror_rate", "dst_host_rerror_rate",
         "dst_host_srv_rerror_rate"]

# ---------------------------------------------------------------- load data
print("Loading KDD Cup 99 (10% corrected) ...")
ds = fetch_kddcup99(shuffle=True, random_state=42, percent10=True)
X = pd.DataFrame(ds.data).apply(pd.to_numeric, errors="coerce").fillna(0.0)
X.columns = FEATS
labels = np.array([t.decode().rstrip(".") for t in ds.target])
y_all = (labels != "normal").astype(int)
full = {"n": int(len(X)), "attacks": int(y_all.sum()),
        "rate": float(y_all.mean())}
print(f"full set: {full}")

# Documented subsample: 80,000 normal + 20,000 attacks (stratified by type)
ni = rng.choice(np.where(y_all == 0)[0], 80_000, replace=False)
ai = rng.choice(np.where(y_all == 1)[0], 20_000, replace=False)
keep = np.sort(np.concatenate([ni, ai]))
X, y, labels = X.iloc[keep].reset_index(drop=True), y_all[keep], labels[keep]
atk_types = pd.Series(labels[y == 1]).value_counts()
desc = {"full_set": full, "n_samples": int(len(X)),
        "n_features": int(X.shape[1]), "n_anomalies": int(y.sum()),
        "n_normal": int((y == 0).sum()), "anomaly_rate": float(y.mean()),
        "missing": int(X.isna().sum().sum()),
        "duplicates": int(X.duplicated().sum()),
        "top_attacks": {k: int(v) for k, v in atk_types.head(8).items()},
        "n_attack_types": int(len(atk_types))}
print("sample:", desc["n_samples"], "anomaly rate:", round(desc["anomaly_rate"], 4))

# ------------------------------------------------------------------- splits
Xn = X[y == 0]
# Kernel SVM scales quadratically, so all models share a 20,000-sample
# normal-only training set (documented in the report); the rest of the
# sampled normals go to the test set.
Xn_train_pool, Xn_rest = train_test_split(Xn, train_size=20_000, random_state=42)
X_train, Xn_test = Xn_train_pool, Xn_rest
X_test = pd.concat([Xn_test, X[y == 1]])
y_test = np.array([0] * len(Xn_test) + [1] * int(y.sum()))
idx = rng.permutation(len(X_test)); X_test, y_test = X_test.iloc[idx], y_test[idx]
scaler = StandardScaler().fit(X_train)
Ztr, Zte = scaler.transform(X_train), scaler.transform(X_test)
cont = float(y.mean())

# ------------------------------------------------------------------- models
models = {
    "Isolation Forest": IsolationForest(n_estimators=200, contamination=cont,
                                        random_state=42, n_jobs=-1),
    "Local Outlier Factor": LocalOutlierFactor(n_neighbors=20,
                                               contamination=cont, novelty=True),
    "One-Class SVM": OneClassSVM(kernel="rbf", gamma="scale", nu=cont),
}
results, scores = {}, {}
for name, m in models.items():
    t0 = time.time(); m.fit(Ztr); fit_t = time.time() - t0
    s = -m.decision_function(Zte)
    pred = (m.predict(Zte) == -1).astype(int)
    cm = confusion_matrix(y_test, pred).ravel()
    results[name] = {
        "roc_auc": float(roc_auc_score(y_test, s)),
        "pr_auc": float(average_precision_score(y_test, s)),
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred, zero_division=0)),
        "f1": float(f1_score(y_test, pred, zero_division=0)),
        "cm": [int(v) for v in cm], "fit_time_s": round(fit_t, 2)}
    scores[name] = s
    print(name, {k: round(v, 4) if isinstance(v, float) else v
                 for k, v in results[name].items()})
best = max(results, key=lambda k: results[k]["roc_auc"])

# ------------------------------------------------------------------ figures
fig, ax = plt.subplots(figsize=(4.2, 3.2))
ax.bar(["Normal", "Attack (anomaly)"], [(y == 0).sum(), y.sum()],
       color=["#2e7d32", "#c62828"])
for i, v in enumerate([(y == 0).sum(), y.sum()]):
    ax.text(i, v * 1.02, f"{v:,}", ha="center", fontweight="bold")
ax.set_ylabel("Samples"); ax.set_title("Class distribution — working sample")
plt.tight_layout(); plt.savefig(f"{FIG}/f1_class_balance.png"); plt.close()

fig, ax = plt.subplots(figsize=(6.6, 3.4))
top = atk_types.head(8)[::-1]
ax.barh(top.index, top.values, color="#c62828")
for i, v in enumerate(top.values):
    ax.text(v * 1.01, i, f"{v:,}", va="center", fontweight="bold")
ax.set_xlabel("Samples"); ax.set_title("Most frequent attack types in the sample")
plt.tight_layout(); plt.savefig(f"{FIG}/f2_attack_types.png"); plt.close()

fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.0))
for ax, c in zip(axes, ["src_bytes", "dst_bytes", "count"]):
    ax.hist(np.log1p(X.loc[y == 0, c]), bins=40, alpha=.7, label="Normal",
            color="#2e7d32")
    ax.hist(np.log1p(X.loc[y == 1, c]), bins=40, alpha=.7, label="Attack",
            color="#c62828")
    ax.set_title(c); ax.set_xlabel("log(1 + value)")
axes[0].set_ylabel("Count"); axes[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(f"{FIG}/f3_feature_dist.png"); plt.close()

s = scores[best]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.hist(s[y_test == 0], bins=60, alpha=.75, label="Normal", color="#2e7d32")
ax.hist(s[y_test == 1], bins=60, alpha=.75, label="Attack", color="#c62828")
ax.set_xlabel(f"Anomaly score ({best})"); ax.set_ylabel("Count")
ax.set_title("Anomaly score distribution — test set"); ax.legend()
plt.tight_layout(); plt.savefig(f"{FIG}/f4_score_hist.png"); plt.close()

fig, ax = plt.subplots(figsize=(4.6, 4.2))
for name in models:
    fpr, tpr, _ = roc_curve(y_test, scores[name])
    ax.plot(fpr, tpr, label=f"{name} (AUC={results[name]['roc_auc']:.3f})")
ax.plot([0, 1], [0, 1], "k--", lw=1)
ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate")
ax.set_title("ROC curves"); ax.legend(fontsize=8, loc="lower right")
plt.tight_layout(); plt.savefig(f"{FIG}/f5_roc.png"); plt.close()

fig, ax = plt.subplots(figsize=(4.6, 4.2))
for name in models:
    p, r, _ = precision_recall_curve(y_test, scores[name])
    ax.plot(r, p, label=f"{name} (AP={results[name]['pr_auc']:.3f})")
ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
ax.set_title("Precision–Recall curves"); ax.legend(fontsize=8, loc="lower left")
plt.tight_layout(); plt.savefig(f"{FIG}/f6_pr.png"); plt.close()

fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.1))
for ax, name in zip(axes, models):
    cm = np.array(results[name]["cm"]).reshape(2, 2)
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    fontweight="bold")
    ax.set_xticks([0, 1], ["Normal", "Attack"])
    ax.set_yticks([0, 1], ["Normal", "Attack"])
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    ax.set_title(name, fontsize=10)
plt.tight_layout(); plt.savefig(f"{FIG}/f7_confusion.png"); plt.close()

pca = PCA(n_components=2, random_state=42)
Z2 = pca.fit_transform(Zte)
det = (scores[best] >= np.quantile(scores[best], 1 - cont)).astype(int)
fig, ax = plt.subplots(figsize=(6.2, 4.6))
ax.scatter(Z2[y_test == 0, 0], Z2[y_test == 0, 1], s=4, alpha=.35,
           label="Normal", color="#2e7d32")
ax.scatter(Z2[y_test == 1, 0], Z2[y_test == 1, 1], s=10, alpha=.8,
           label="True attack", color="#c62828")
ax.scatter(Z2[det == 1, 0], Z2[det == 1, 1], s=26, facecolors="none",
           edgecolors="#1565c0", linewidths=.7, label=f"Flagged by {best}")
ax.set_xlim(np.percentile(Z2[:, 0], .1) - 5, np.percentile(Z2[:, 0], 99.9) + 5)
ax.set_ylim(np.percentile(Z2[:, 1], .1) - 5, np.percentile(Z2[:, 1], 99.9) + 5)
ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% var)")
ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% var)")
ax.set_title("PCA projection of the test set"); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(f"{FIG}/f8_pca.png"); plt.close()

json.dump({"dataset": desc, "split": {"train_normal": int(len(X_train)),
                                      "test": int(len(X_test)),
                                      "test_anomalies": int(y_test.sum())},
           "contamination": cont, "best_model": best, "results": results},
          open("results.json", "w"), indent=2)
print("DONE  best =", best)

# evaluate_all.py
import os, pickle
import numpy as np
import pandas as pd
import networkx as nx
from collections import Counter
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, confusion_matrix

# Set the threshold used to GENERATE each graph file.
# If one scenario used a different threshold, change it here.
SCENARIOS = {
    "echo_chamber":       2500,
    "ineligible_cluster": 2500,
    "colluding_clique":   2500,
    "chain_of_trust":     2500,
}

TARGET_CSV = "twitch/PTBR/musae_PTBR_target.csv"

def evaluate_one(name: str, thr: int):
    """Load graph for a scenario, extract features, train/test a DecisionTree, return metrics row."""
    path = f"out/{name}_{thr}.pkl"
    if not os.path.exists(path):
        print(f"[WARN] Missing file: {path}. Skipping.")
        return None

    # Load graph
    with open(path, "rb") as f:
        G = pickle.load(f)

    # Labels from views threshold
    df = pd.read_csv(TARGET_CSV)
    df["new_id"] = df["new_id"].astype(int)
    labels = {int(r["new_id"]): 0 if int(r["views"]) >= thr else 1 for _, r in df.iterrows()}

    # Fast graph features: degree + PageRank + clustering
    pr = nx.pagerank(G, alpha=0.85)
    cl = nx.clustering(G.to_undirected())

    X, y = [], []
    for n in G.nodes():
        in_deg  = G.in_degree(n)
        out_deg = G.out_degree(n)
        total   = in_deg + out_deg
        X.append([in_deg, out_deg, total, pr.get(n, 0.0), cl.get(n, 0.0)])
        y.append(labels.get(n, 0))
    X = np.array(X); y = np.array(y)

    # Need both classes for evaluation
    if len(np.unique(y)) < 2 or len(y) < 10:
        print(f"[WARN] {name}: not enough classes/samples (n={len(y)}). Skipping.")
        return None

    # Train/test (stratified)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Simple, imbalance-aware model
    clf = DecisionTreeClassifier(class_weight="balanced", random_state=42).fit(Xtr, ytr)
    yhat = clf.predict(Xte)

    # Metrics
    report = classification_report(yte, yhat, output_dict=True, zero_division=0)
    cm = confusion_matrix(yte, yhat, labels=[0, 1])
    cnt = Counter(y)

    return {
        "scenario": name,
        "threshold": thr,
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "class0_count": cnt.get(0, 0),
        "class1_count": cnt.get(1, 0),
        "accuracy": report["accuracy"],
        "macro_f1": report["macro avg"]["f1-score"],
        "weighted_f1": report["weighted avg"]["f1-score"],
        "class1_precision": report["1"]["precision"],
        "class1_recall": report["1"]["recall"],
        "class1_f1": report["1"]["f1-score"],
        "cm_00": int(cm[0, 0]),  # true eligible predicted eligible
        "cm_01": int(cm[0, 1]),  # eligible predicted ineligible
        "cm_10": int(cm[1, 0]),  # ineligible predicted eligible
        "cm_11": int(cm[1, 1]),  # true ineligible predicted ineligible
    }

def main():
    rows = []
    for name, thr in SCENARIOS.items():
        res = evaluate_one(name, thr)
        if res:
            rows.append(res)

    if not rows:
        print("No results produced. Check your ./out/*.pkl files and thresholds.")
        return

    df_out = pd.DataFrame(rows).sort_values("scenario")
    os.makedirs("out", exist_ok=True)
    out_path = "out/results_summary.csv"
    df_out.to_csv(out_path, index=False)

    print("\n=== Summary ===")
    print(df_out.to_string(index=False))
    print(f"\nSaved CSV -> {os.path.abspath(out_path)}")

if __name__ == "__main__":
    main()

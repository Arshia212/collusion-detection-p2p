import pickle
import networkx as nx
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.tree import DecisionTreeClassifier
from collections import Counter

# -----------------------------
# Keep this in sync with main.py
# -----------------------------
VIEWS_THRESHOLD = 2500

# Load dissemination graph
with open(f"out/chain_of_trust_{VIEWS_THRESHOLD}.pkl", "rb") as f:
    G = pickle.load(f)
    print("Graph loaded.")
    print(f"Nodes: {G.number_of_nodes()}, Edges: {G.number_of_edges()}")

print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# Load labels
df = pd.read_csv("twitch/PTBR/musae_PTBR_target.csv")
df['new_id'] = df['new_id'].astype(int)
labels = {
    int(row['new_id']): 0 if int(row['views']) >= VIEWS_THRESHOLD else 1
    for _, row in df.iterrows()
}

# (Optional but recommended) extra relational features
print("Computing PageRank and clustering...")
pr = nx.pagerank(G, alpha=0.85)                  # fast on small graphs
cl = nx.clustering(G.to_undirected())

# Build features
X, y = [], []
for node in G.nodes():
    in_deg = G.in_degree(node)
    out_deg = G.out_degree(node)
    total_deg = in_deg + out_deg
    # Use either the simple 3 features...
    # X.append([in_deg, out_deg, total_deg])
    # ...or the extended 5 features (recommended):
    X.append([in_deg, out_deg, total_deg, pr.get(node, 0.0), cl.get(node, 0.0)])

    y.append(labels.get(node, 0))

X = np.array(X)
y = np.array(y)

print("Label distribution:", Counter(y))

# Train/test split (stratified if both classes are present)
stratify = y if len(np.unique(y)) > 1 else None
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=stratify
)

# Simple classifier (handles imbalance)
clf = DecisionTreeClassifier(class_weight='balanced', random_state=42)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)

# Evaluation
print("Confusion matrix:\n", confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred, digits=3))

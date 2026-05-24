import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

def build_dataset(G, F):
    data = []

    for node in F.nodes:
        if node not in G.nodes:
            continue

        node_data = G.nodes[node]
        # Only include if all required features are present
        if all(k in node_data for k in ["days", "mature", "views", "partner", "eligible"]):
            features = {
                "days": node_data["days"],
                "mature": int(node_data["mature"]),
                "views": node_data["views"],
                "partner": int(node_data["partner"]),
                "eligible": int(node_data["eligible"])
            }
            data.append(features)

    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("ERROR: Dataset is empty — no valid nodes found for training.")

    print("\nDataset sample:")
    print(df.head())
    print("Dataset columns:", df.columns.tolist())
    print("Dataset size:", len(df))

    return df

def train_model(G, F):
    df = build_dataset(G, F)

    # Confirm column exists before splitting
    if "eligible" not in df.columns:
        raise ValueError("ERROR: 'eligible' column not found in dataset. Check simulation logic.")

    X = df.drop(columns=["eligible"])
    y = df["eligible"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    clf = RandomForestClassifier(random_state=42)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print("\nModel Performance:")
    print(classification_report(y_test, y_pred))

    return clf, df
# main.py
import os
import json
import pickle
import random

import networkx as nx
import pandas as pd

from simulate_echo_chamber import simulate_echo_chamber
from simulate_ineligible_cluster import simulate_ineligible_cluster
from simulate_colluding_clique import simulate_colluding_clique
from simulate_chain_of_trust import simulate_chain_of_trust

# -----------------------------
# Tunable knobs (keep in sync with your model script)
# -----------------------------
VIEWS_THRESHOLD = 2500
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# Per-scenario run counts & parameters (adjust if you need bigger graphs)
ECHO_RUNS = 100
ECHO_PARAMS = dict(group_size=10, max_chain_length=10)

INEL_RUNS = 30
INEL_PARAMS = dict(cluster_size=200, honest_ratio=0.6, fake_honest_chance=0.3)

CLIQUE_RUNS = 40
CLIQUE_PARAMS = dict(clique_size=50, cover_prob=0.30, max_forwards=10)

CHAIN_RUNS = 20
CHAIN_PARAMS = dict(num_chains=50, borderline_min=1000, borderline_max=5000,
                    ineligible_days_max=800, downstream_prob=0.7)

# -----------------------------
# Data loading
# -----------------------------
def load_twitch_graph():
    G = nx.Graph()

    # Edges
    edges = pd.read_csv("twitch/PTBR/musae_PTBR_edges.csv")
    for _, row in edges.iterrows():
        G.add_edge(int(row["from"]), int(row["to"]))

    # Node features
    with open("twitch/PTBR/musae_PTBR_features.json", "r") as f:
        features = json.load(f)

    for node, attrs in features.items():
        node = int(node)
        G.nodes[node]["days"]    = attrs[0]
        G.nodes[node]["mature"]  = bool(attrs[1])
        G.nodes[node]["views"]   = attrs[2]
        G.nodes[node]["partner"] = bool(attrs[3])
        # Eligibility strictly from views (project rule)
        G.nodes[node]["eligible"] = attrs[2] >= VIEWS_THRESHOLD
        G.nodes[node]["honest"]   = True

    all_days = [G.nodes[n]['days'] for n in G.nodes if 'days' in G.nodes[n]]
    print(f"Days: min={min(all_days)}, max={max(all_days)}")
    return G

# -----------------------------
# Helper: run many times & union results
# -----------------------------
def union_runs(make_graph_fn, runs):
    F_total = nx.DiGraph()
    for i in range(1, runs + 1):
        F_i = make_graph_fn()
        if F_i.number_of_nodes() == 0:
            # likely not enough eligible nodes for this draw; skip
            continue
        F_total = nx.compose(F_total, F_i)
        if i % 10 == 0 or i == runs:
            print(f"  After {i:>3} runs -> nodes: {F_total.number_of_nodes():>5}, edges: {F_total.number_of_edges():>5}")
    return F_total

# -----------------------------
# Main
# -----------------------------
def main():
    print("Loading Twitch graph...")
    G = load_twitch_graph()
    print(f"Graph loaded with {len(G.nodes)} nodes and {len(G.edges)} edges\n")
    os.makedirs("out", exist_ok=True)

    # -------- Echo Chamber --------
    print("Running ECHO CHAMBER (union of runs)...")
    F_echo = union_runs(
        lambda: simulate_echo_chamber(
            G,
            views_threshold=VIEWS_THRESHOLD,
            **ECHO_PARAMS
        ),
        runs=ECHO_RUNS
    )
    print(f"Final ECHO: {F_echo.number_of_nodes()} nodes, {F_echo.number_of_edges()} edges\n")
    echo_path = f"out/echo_chamber_{VIEWS_THRESHOLD}.pkl"
    with open(echo_path, "wb") as f:
        pickle.dump(F_echo, f)
    print("Saved:", os.path.abspath(echo_path))

    # -------- Ineligible Cluster --------
    print("\nRunning INELIGIBLE CLUSTER (union of runs)...")
    F_inel = union_runs(
        lambda: simulate_ineligible_cluster(
            G,
            views_threshold=VIEWS_THRESHOLD,
            **INEL_PARAMS
        ),
        runs=INEL_RUNS
    )
    print(f"Final INELIGIBLE CLUSTER: {F_inel.number_of_nodes()} nodes, {F_inel.number_of_edges()} edges\n")
    inel_path = f"out/ineligible_cluster_{VIEWS_THRESHOLD}.pkl"
    with open(inel_path, "wb") as f:
        pickle.dump(F_inel, f)
    print("Saved:", os.path.abspath(inel_path))

    # -------- Colluding Clique --------
    print("\nRunning COLLUDING CLIQUE (union of runs)...")
    F_clique = union_runs(
        lambda: simulate_colluding_clique(
            G,
            views_threshold=VIEWS_THRESHOLD,
            **CLIQUE_PARAMS
        ),
        runs=CLIQUE_RUNS
    )
    print(f"Final CLIQUE: {F_clique.number_of_nodes()} nodes, {F_clique.number_of_edges()} edges\n")
    clique_path = f"out/colluding_clique_{VIEWS_THRESHOLD}.pkl"
    with open(clique_path, "wb") as f:
        pickle.dump(F_clique, f)
    print("Saved:", os.path.abspath(clique_path))

    # -------- Chain of Trust --------
    print("\nRunning CHAIN OF TRUST (union of runs)...")
    F_chain = union_runs(
        lambda: simulate_chain_of_trust(
            G,
            views_threshold=VIEWS_THRESHOLD,
            **CHAIN_PARAMS
        ),
        runs=CHAIN_RUNS
    )
    print(f"Final CHAIN: {F_chain.number_of_nodes()} nodes, {F_chain.number_of_edges()} edges\n")
    chain_path = f"out/chain_of_trust_{VIEWS_THRESHOLD}.pkl"
    with open(chain_path, "wb") as f:
        pickle.dump(F_chain, f)
    print("Saved:", os.path.abspath(chain_path))

    print("\nAll dissemination graphs saved in ./out/. Keep VIEWS_THRESHOLD consistent with your model script.")

if __name__ == "__main__":
    main()


















































































# import os
# import json
# import pickle
# import random

# import networkx as nx
# import pandas as pd

# from simulate_echo_chamber import simulate_echo_chamber
# # from simulate_ineligible_cluster import simulate_ineligible_cluster
# # from simulate_colluding_clique import simulate_colluding_clique
# # from simulate_chain_of_trust import simulate_chain_of_trust

# # --------------------------------------------------
# # Tunable knobs
# # --------------------------------------------------
# N_RUNS = 100          # how many echo chambers to generate/union
# GROUP_SIZE = 10       # size of each chamber (each run adds ~GROUP_SIZE nodes)
# VIEWS_THRESHOLD = 2500  # eligibility threshold (must match your ML script)
# RANDOM_SEED = 42      # set for reproducibility (optional)

# random.seed(RANDOM_SEED)

# # --------------------------------------------------
# # Load Twitch graph with metadata
# # --------------------------------------------------
# def load_twitch_graph():
#     G = nx.Graph()

#     # Load edges
#     edges = pd.read_csv("twitch/PTBR/musae_PTBR_edges.csv")
#     for _, row in edges.iterrows():
#         G.add_edge(int(row["from"]), int(row["to"]))

#     # Load node features
#     with open("twitch/PTBR/musae_PTBR_features.json", "r") as f:
#         features = json.load(f)

#     for node, attrs in features.items():
#         node = int(node)
#         G.nodes[node]["days"]    = attrs[0]
#         G.nodes[node]["mature"]  = bool(attrs[1])
#         G.nodes[node]["views"]   = attrs[2]
#         G.nodes[node]["partner"] = bool(attrs[3])
#         # eligibility is defined ONLY from views (per project rules)
#         G.nodes[node]["eligible"] = attrs[2] >= VIEWS_THRESHOLD
#         G.nodes[node]["honest"]   = True

#     all_days = [G.nodes[n]['days'] for n in G.nodes if 'days' in G.nodes[n]]
#     print(f"Days: min={min(all_days)}, max={max(all_days)}")

#     return G

# # --------------------------------------------------
# # Main: run simulation many times and union the results
# # --------------------------------------------------
# def main():
#     print("Loading Twitch graph...")
#     G = load_twitch_graph()
#     print(f"Graph loaded with {len(G.nodes)} nodes and {len(G.edges)} edges")

#     print("\nRunning Echo Chamber Simulation (union of many small runs)...")
#     F_total = nx.DiGraph()

#     for i in range(1, N_RUNS + 1):
#         F_i = simulate_echo_chamber(
#             G,
#             group_size=GROUP_SIZE,
#             views_threshold=VIEWS_THRESHOLD,
#             # optional: longer chain creates denser ring
#             max_chain_length=GROUP_SIZE
#         )

#         # If the run produced an empty graph (e.g., not enough eligible nodes), skip it
#         if F_i.number_of_nodes() == 0:
#             # You may see this if VIEWS_THRESHOLD is too high; consider lowering it.
#             continue

#         # Union the small dissemination graph into the running total
#         F_total = nx.compose(F_total, F_i)

#         # progress logs every 10 runs
#         if i % 10 == 0 or i == N_RUNS:
#             print(f"  After {i:>3} runs -> nodes: {F_total.number_of_nodes():>5}, edges: {F_total.number_of_edges():>5}")

#     print(f"\nFinal dissemination graph: {F_total.number_of_nodes()} nodes, {F_total.number_of_edges()} edges")

#     # Save the dissemination graph as a .pkl for Amr's model (and your simplified model)
#     os.makedirs("out", exist_ok=True)
#     out_path = f"out/echo_chamber_{VIEWS_THRESHOLD}.pkl"
#     with open(out_path, "wb") as f_out:
#         pickle.dump(F_total, f_out)

#     abs_path = os.path.abspath(out_path)
#     print("\nSaved dissemination graph to:")
#     print(abs_path)
#     print("\nPaste this absolute path into your model script (and keep VIEWS_THRESHOLD consistent).")

# if __name__ == "__main__":
#     main()  




























# import networkx as nx
# import pandas as pd
# import json
# import random
# import os
# import pickle

# N_RUNS = 100         # how many echo chambers to generate
# GROUP_SIZE = 10      # size of each chamber
# VIEWS_THRESHOLD = 2500


# from simulate_echo_chamber import simulate_echo_chamber
# # from simulate_ineligible_cluster import simulate_ineligible_cluster
# # from simulate_colluding_clique import simulate_colluding_clique
# # from simulate_chain_of_trust import simulate_chain_of_trust
# # from predict_eligibility import train_model


# def load_twitch_graph():
#     G = nx.Graph()
    
#     # Load edges
#     edges = pd.read_csv("twitch/PTBR/musae_PTBR_edges.csv")
#     for _, row in edges.iterrows():
#         G.add_edge(int(row["from"]), int(row["to"]))

#     # Load node features
#     with open("twitch/PTBR/musae_PTBR_features.json", "r") as f:
#         features = json.load(f)

#     for node, attrs in features.items():
#         G.nodes[int(node)]["days"] = attrs[0]
#         G.nodes[int(node)]["mature"] = bool(attrs[1])
#         G.nodes[int(node)]["views"] = attrs[2]
#         G.nodes[int(node)]["partner"] = bool(attrs[3])
#         G.nodes[int(node)]["eligible"] = attrs[2] >= VIEWS_THRESHOLD
#         G.nodes[int(node)]["honest"] = True
    
#     all_days = [G.nodes[n]['days'] for n in G.nodes if 'days' in G.nodes[n]]
#     print(f"Days: min={min(all_days)}, max={max(all_days)}")
    
#     return G

# def main():
#     print("Loading Twitch graph...")
#     G = load_twitch_graph()
#     print(f"Graph loaded with {len(G.nodes)} nodes and {len(G.edges)} edges")

#     # Run the desired simulation (Echo Chamber in this case)
#     print("Running Echo Chamber Simulation...")
#     F = simulate_echo_chamber(G, views_threshold=VIEWS_THRESHOLD)
#     print(f"Dissemination graph created: {F.number_of_nodes()} nodes, {F.number_of_edges()} edges")

#     # Save the dissemination graph as a .pkl for Amr's model
#     os.makedirs("out", exist_ok=True)
#     out_path = f"out/echo_chamber_{VIEWS_THRESHOLD}.pkl"
#     with open(out_path, "wb") as f_out:
#         pickle.dump(F, f_out)

#     abs_path = os.path.abspath(out_path)
#     print("\nSaved dissemination graph to:")
#     print(abs_path)
#     print("\nPaste this absolute path into Amr’s model script.")


# if __name__ == "__main__":
#     main()
# P2P Collusion Detection via Graph Simulation & ML

A graph-based research pipeline that simulates and detects collusion patterns in peer-to-peer networks, developed during an NSF REU (Research Experience for Undergraduates). Applied to the Twitch social graph (PTBR dataset) with four distinct collusion scenarios, then trained a classifier to identify colluding nodes using structural graph features.

---

## Overview

In decentralized systems, malicious actors can collude to game eligibility criteria — e.g., artificially inflating view counts to gain partner status. This project:

1. **Simulates** four real-world collusion patterns on a Twitch social network graph
2. **Extracts** structural graph features (degree, PageRank, clustering coefficient) from each simulated dissemination graph
3. **Trains** a Decision Tree classifier to detect ineligible or colluding nodes

---

## Collusion Scenarios

| Scenario | Description |
|----------|-------------|
| **Echo Chamber** | A tight ring of nodes that only forward ballots within their group, amplifying ineligible votes |
| **Ineligible Cluster** | A large cluster of ineligible nodes mixed with honest ones, using dishonest forwarding to pass the threshold |
| **Colluding Clique** | A fully-connected clique of colluders that coordinate to push each other over the eligibility line |
| **Chain of Trust** | A chain of borderline-eligible nodes that forward ballot units downstream to manipulate outcomes |

---

## Repository Structure

```
├── main.py                        # Orchestrator: runs all 4 simulations and saves dissemination graphs
├── simulate_echo_chamber.py       # Echo Chamber scenario
├── simulate_ineligible_cluster.py # Ineligible Cluster scenario
├── simulate_colluding_clique.py   # Colluding Clique scenario
├── simulate_chain_of_trust.py     # Chain of Trust scenario
├── arshia_python_model.py         # Classifier: loads graph, extracts features, trains Decision Tree
├── evaluate_all.py                # Cross-scenario evaluation pipeline
├── predict_eligibility.py         # Eligibility prediction utilities
├── funcs.py                       # Shared utility functions (root node selection, betweenness, etc.)
├── twitch/                        # Twitch PTBR social graph dataset (edges, features, targets)
├── *.edgelist                     # Reference edgelists for each scenario
├── *_graph.png                    # Visualizations of each simulated collusion graph
├── Scientific_Collusion_Report_FINAL.docx  # Full research report
├── Final_Research_Internship_Report.docx   # Final internship summary report
├── SCENARIOS WITH REFERENCES.pdf           # Scenario definitions and academic references
└── REU_Arshia_Final.pptx                  # Final research presentation
```

---

## Model

**Features extracted per node (from dissemination graph):**
- In-degree, out-degree, total degree
- PageRank (α = 0.85)
- Clustering coefficient

**Classifier:** Decision Tree with balanced class weights  
**Train/test split:** 80/20 stratified  
**Evaluated across:** all 4 collusion scenarios via `evaluate_all.py`

**Eligibility rule:** a node is labeled ineligible (class 1) if its view count is below the threshold of 2,500

---

## Dataset

**Twitch PTBR Social Graph** (MUSAE dataset)  
Node features: account age (days), mature content flag, view count, partner status  
Used to seed realistic graph topology for all simulations.

---

## How to Run

```bash
pip install networkx pandas numpy scikit-learn

# Step 1: Run all simulations and generate dissemination graphs
python main.py

# Step 2: Train and evaluate classifier on a specific scenario
python arshia_python_model.py

# Step 3: Evaluate across all 4 scenarios
python evaluate_all.py
```

---

## Tech Stack

- Python, NetworkX, pandas, NumPy
- scikit-learn (Decision Tree, classification metrics)
- Twitch MUSAE dataset

---

## Context

Developed during an **NSF REU** research internship. The project investigates how structural properties of dissemination graphs can expose collusion — with applications to decentralized voting, affiliate networks, and peer-to-peer eligibility systems.

import random
import networkx as nx

def simulate_chain_of_trust(G, num_chains=5, views_threshold=2500, borderline_min=1000, borderline_max=5000, ineligible_days_max=800, downstream_prob=0.6):
    # Create an empty directed graph to track ballot dissemination
    F = nx.DiGraph()

    # Step 1: Mark eligibility based on view count
    for n in G.nodes:
        G.nodes[n]['eligible'] = G.nodes[n].get('views', 0) >= views_threshold

    # Step 2: Compute centrality to select influential nodes as starting points
    centrality = nx.betweenness_centrality(G)
    sorted_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)

    # Step 3: Filter eligible nodes to select roots for dissemination chains
    eligible_nodes = [n for n, _ in sorted_nodes if G.nodes[n]['eligible']]
    print(f"Total eligible nodes (views >= {views_threshold}): {len(eligible_nodes)}")

    # Select the top-k eligible nodes as chain roots
    roots = eligible_nodes[:num_chains]

    # Step 4: Start dissemination from each root node
    for root in roots:
        G.nodes[root]['role'] = 'chain_root'  # Assign role for tracking
        F.add_node(root)  # Add to dissemination graph

        # Step 5: Identify borderline neighbors based on account age (days)
        borderline_neighbors = [
            n for n in G.neighbors(root)
            if borderline_min <= G.nodes[n].get('days', 0) <= borderline_max
        ]

        # Step 6: Forward from root to borderline nodes
        for borderline in borderline_neighbors:
            G.nodes[borderline]['role'] = 'borderline'
            F.add_edge(root, borderline)

            # Step 7: With some probability, forward further to ineligible nodes
            if random.random() < downstream_prob:
                ineligible_friends = [
                    n for n in G.neighbors(borderline)
                    if G.nodes[n].get('days', 0) < ineligible_days_max and not G.nodes[n].get('eligible', False)
                ]

                # Randomly select one ineligible friend to receive the ballot
                if ineligible_friends:
                    target = random.choice(ineligible_friends)
                    G.nodes[target]['role'] = 'ineligible_colluder'
                    F.add_edge(borderline, target)

    # Output summary of simulation results
    print(f"Chain of Trust Simulation created {F.number_of_nodes()} nodes and {F.number_of_edges()} edges.")
    return F


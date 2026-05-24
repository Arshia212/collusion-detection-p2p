import networkx as nx
import random

def simulate_colluding_clique(G, clique_size=5, cover_prob=0.15, max_forwards=5, views_threshold=2500):
    # Create a new directed graph to represent message forwarding
    F = nx.DiGraph()

    # Step 1: Set eligibility for each node based on the 'views' threshold
    for n in G.nodes:
        G.nodes[n]['eligible'] = G.nodes[n].get('views', 0) >= views_threshold

    # Step 2: Identify ineligible nodes and select a subset to form the colluding clique
    ineligible_nodes = [n for n in G.nodes if not G.nodes[n]['eligible']]
    if len(ineligible_nodes) < clique_size:
        print("Not enough ineligible nodes to form a clique.")
        return F  # Return an empty graph if we can't form a clique

    # Randomly sample a group of ineligible nodes to form the colluding clique
    clique = random.sample(ineligible_nodes, clique_size)
    for node in clique:
        G.nodes[node]['role'] = 'colluding_member'
        F.add_node(node)  # Add colluding node to the forwarding graph

    # Step 3: Simulate forwarding behavior for each colluding member
    for node in clique:
        for _ in range(max_forwards):
            if random.random() < cover_prob:
                # With some probability, forward to an eligible outsider to avoid detection
                outsiders = [n for n in G.neighbors(node) if n not in clique and G.nodes[n]['eligible']]
                if outsiders:
                    target = random.choice(outsiders)
                    F.add_node(target)
                    F.add_edge(node, target)
                    G.nodes[target]['role'] = 'cover_target'  # Mark as a cover forwarding target
            else:
                # Otherwise, forward the message to another colluding member
                peers = [n for n in clique if n != node]
                if peers:
                    target = random.choice(peers)
                    F.add_edge(node, target)

    # Output summary of simulation results
    print(f"Colluding Clique Simulation created {F.number_of_nodes()} nodes and {F.number_of_edges()} edges.")
    return F

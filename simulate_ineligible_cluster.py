import networkx as nx
import random

def simulate_ineligible_cluster(G, cluster_size=10, honest_ratio=0.6, fake_honest_chance=0.2, views_threshold=2500):
    # Assign eligibility to each node based on views from the dataset
    for n in G.nodes:
        G.nodes[n]['eligible'] = G.nodes[n].get('views', 0) >= views_threshold

    # Ensure enough nodes exist to form the cluster
    all_nodes = list(G.nodes)
    if len(all_nodes) < cluster_size:
        print("Not enough nodes to form an ineligible cluster.")
        return nx.DiGraph()

    # Randomly sample nodes for the cluster
    cluster_nodes = random.sample(all_nodes, cluster_size)

    # Split nodes into honest and dishonest based on given ratio
    num_honest = int(cluster_size * honest_ratio)
    honest_nodes = cluster_nodes[:num_honest]
    dishonest_nodes = cluster_nodes[num_honest:]

    # Initialize a directed graph to track dissemination
    F = nx.DiGraph()

    for node in cluster_nodes:
        # Label node as honest or dishonest
        G.nodes[node]['role'] = 'honest' if node in honest_nodes else 'dishonest'
        F.add_node(node)

        neighbors = list(G.neighbors(node))

        # Honest nodes forward only to eligible nodes
        if node in honest_nodes:
            targets = [n for n in neighbors if G.nodes[n]['eligible']]
        else:
            # Dishonest nodes may forward to eligible (pretending to be honest) or to ineligible
            if random.random() < fake_honest_chance:
                targets = [n for n in neighbors if G.nodes[n]['eligible']]
            else:
                targets = [n for n in neighbors if not G.nodes[n]['eligible']]

        # Forward ballot unit if any valid targets are found
        if targets:
            target = random.choice(targets)
            F.add_node(target)
            F.add_edge(node, target)

    print(f"Ineligible Cluster Simulation created {F.number_of_nodes()} nodes and {F.number_of_edges()} edges.")
    return F


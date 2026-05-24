import networkx as nx
import random

def simulate_echo_chamber(G, group_size=3, views_threshold=2500, max_chain_length=5):
    # Assign eligibility to nodes based on the number of views
    for n in G.nodes:
        G.nodes[n]['eligible'] = G.nodes[n].get('views', 0) >= views_threshold

    # Filter out eligible nodes to form the echo chamber group
    eligible_nodes = [n for n in G.nodes if G.nodes[n]['eligible']]
    if len(eligible_nodes) < group_size:
        print("Not enough eligible nodes to form an echo chamber.")
        return nx.DiGraph()  # Return an empty graph if not enough eligible nodes

    # Randomly select a group of eligible nodes to participate in the echo chamber
    chamber_nodes = random.sample(eligible_nodes, group_size)

    # Initialize a new directed graph to record the forwarding behavior
    F = nx.DiGraph()

    # Mark each node's role and add them to the forwarding graph
    for node in chamber_nodes:
        G.nodes[node]['role'] = 'echo_member'
        F.add_node(node)

    # Simulate circular message passing within the group
    for i in range(group_size):
        current = chamber_nodes[i]
        for step in range(max_chain_length):
            next_node = chamber_nodes[(i + step + 1) % group_size]
            F.add_edge(current, next_node)
            current = next_node

    # Output summary of simulation results
    print(f"Echo Chamber Simulation created {F.number_of_nodes()} nodes and {F.number_of_edges()} edges.")
    return F


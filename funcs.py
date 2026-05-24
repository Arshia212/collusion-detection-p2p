def get_root_nodes(G, honest_nodes, all_nodes):
    """
    Selects a subset of honest nodes to act as root nodes based on betweenness centrality.
    
    Args:
        G (networkx.Graph): The graph object.
        honest_nodes (list): List of nodes considered honest.
        all_nodes (list): List of all nodes in the graph.

    Returns:
        list: Selected root nodes.
    """

    global betweenness
    betweenness = get_betweenness(all_nodes)

    # Extract betweenness for honest nodes only
    honest_nodes_betweenness = {node: betweenness[node] for node in honest_nodes}
    print("len honest nodes betweenness:", len(honest_nodes_betweenness), "len honest nodes:", len(honest_nodes))

    # Sort honest nodes by betweenness centrality in descending order
    sorted_honest_nodes = sorted(honest_nodes_betweenness.items(), key=lambda x: x[1], reverse=True)

    # Determine how many root nodes to select
    top_5_percent = int(ROOT_NODES_PERCENTAGE * len(all_nodes) / 100) + 1
    root_nodes = set()

    for node, _ in sorted_honest_nodes:
        if is_eligible(G, node):
            root_nodes.add(node)
        if len(root_nodes) >= top_5_percent:
            print("WE WILL BREAK")
            break

    print("Count of root nodes:", len(root_nodes))
    return list(root_nodes)

import random


def get_honest_nodes(all_nodes_set: list) -> set:
    """
    Randomly selects a subset of nodes considered to be honest.

    Args:
        all_nodes_set (list): The complete list of nodes in the network.

    Returns:
        set: A randomly selected subset of honest nodes.
    """
    sample_size = int(len(all_nodes_set) * TRUTHFULLNESS_PROB) + 1
    return set(random.sample(all_nodes_set, sample_size))

def act_eligible(curr_node, eligible):
    """
    Chooses the next eligible node for the current node in a round-robin fashion.

    Args:
        curr_node: The node making the choice.
        eligible (list): List of eligible neighbor nodes.

    Returns:
        The selected eligible node, or -1 if none are available.
    """
    if not eligible:
        return -1

    next_idx = (last_eligible_chosen_idx[curr_node] + 1) % len(eligible)
    last_eligible_chosen_idx[curr_node] = next_idx

    return eligible[next_idx]


def act_ineligible(curr_node, ineligible, eligible):
    """
    Chooses the next node for the current node, prioritizing ineligible nodes
    but falling back to eligible nodes if none are ineligible.

    Args:
        curr_node: The node making the choice.
        ineligible (list): List of ineligible neighbor nodes.
        eligible (list): List of eligible neighbor nodes.

    Returns:
        The selected node from ineligible or eligible lists.
    """
    if len(ineligible) == 0:

        next_idx = (last_eligible_chosen_idx[curr_node] + 1) % len(eligible)
        last_eligible_chosen_idx[curr_node] = next_idx

        return eligible[next_idx]

    next_idx = (last_ineligible_chosen_idx[curr_node] + 1) % len(ineligible)
    last_ineligible_chosen_idx[curr_node] = next_idx

    return ineligible[next_idx]

def get_dissimination_count(neighbours):

    return simulator_utils.generate_exponential_sample(len(neighbours))


def pass_counters() -> None:
    threshold = int(math.log2(VOTING_BOX_CAPACITY)) + 1 # max votes to be casted in a ballot unit
    cnt_honest_ineligible = set()
    skipped_considering = 0

    queue = deque([
        (node, 0, idx * INIT_BALLOT_UNITS_COUNT + offset, offset)
        for idx, node in enumerate(root_nodes_set)
        for offset in range(INIT_BALLOT_UNITS_COUNT)
    ])
    
    
    while queue:
        current_node, current_box_votes, current_voting_box_index, timestamp = queue.popleft()
        
        if simulator_utils.should_consider(current_node) == False:
            skipped_considering += 1
            continue
        
        neighbors = list(G.neighbors(current_node))
        is_malleable = True if (current_node in malleables) else False
        eligible, ineligible = simulator_utils.filter_neighbours(G, neighbors, is_malleable)
        curr_node_age = int(G.nodes[current_node]['node_info'].age)

        if current_box_votes < threshold:
            if len(neighbors) > 0:
                simulator_utils.record_participation(current_node)

                next_node = -1
                diss_count = get_dissimination_count(neighbors)  # How many times will the current node forward the ballot unit to its neighbors

                should_vote = False if ((current_node in all_honest_nodes) and (simulator_utils.is_eligible(G, current_node))) else True

                while diss_count > 0:
                    if current_node in all_honest_nodes:
                        next_node = simulator_utils.act_eligible(current_node, eligible)
                        if curr_node_age < simulator_utils.ELIGIBILITY_CRITERIA:
                            cnt_honest_ineligible.add(current_node)
                    else:
                        next_node = handle_random_vote(current_node, eligible, ineligible)
                    
                    if next_node == -1:
                        should_vote = False
                    
                    diss_count -= 1

                    if next_node != -1:
                        queue.append((next_node, current_box_votes + 1, current_voting_box_index, timestamp + 1))
                        diss_g.add_edge(current_node, next_node)

                simulator_utils.record_node_voting(current_node, current_box_votes, current_voting_box_index, should_vote, timestamp)
                

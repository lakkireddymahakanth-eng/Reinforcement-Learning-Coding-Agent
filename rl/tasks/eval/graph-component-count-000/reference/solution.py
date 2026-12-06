def solve(graph):
    nodes = set(graph)
    for neighbors in graph.values():
        nodes.update(neighbors)
    unseen = set(nodes)
    components = 0
    while unseen:
        components += 1
        stack = [unseen.pop()]
        while stack:
            node = stack.pop()
            for neighbor in graph.get(node, []):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    stack.append(neighbor)
        
    return components

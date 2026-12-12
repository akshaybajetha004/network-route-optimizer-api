import heapq

# Dijkstra algo
def find_shortest_path(graph, start, end):
    distances = {start: 0}
    parent = {}
    visited = set()
    heap = [(0, start)]

    while heap:
        dist, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        if node == end:
            break

        for neighbour, latency in graph.get(node, []):
            new_dist = dist + latency
            if neighbour not in distances or new_dist < distances[neighbour]:
                distances[neighbour] = new_dist
                parent[neighbour] = node
                heapq.heappush(heap, (new_dist, neighbour))

    if end not in visited:
        return None

    path = []
    node = end
    while node != start:
        path.append(node)
        node = parent[node]
    path.append(start)
    path.reverse()

    return distances[end], path

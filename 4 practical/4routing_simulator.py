import json
import sys
import heapq

INFINITY = float('inf')

# --------------------------------------------------------
# Load topology from JSON file
# --------------------------------------------------------
def load_topology(path):
    with open(path, "r") as f:
        topo = json.load(f)
    nodes = topo["nodes"]
    edges = topo["links"]
    graph = {n: {} for n in nodes}
    for u, v, w in edges:
        graph[u][v] = w
        graph[v][u] = w  # undirected
    return nodes, graph

# --------------------------------------------------------
# LINK STATE ROUTING (DIJKSTRA)
# --------------------------------------------------------
def dijkstra(source, graph):
    dist = {n: INFINITY for n in graph}
    parent = {n: None for n in graph}
    dist[source] = 0
    pq = [(0, source)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph[u].items():
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, parent

# --------------------------------------------------------
# DISTANCE VECTOR ROUTING (BELLMAN-FORD)
# --------------------------------------------------------
def distance_vector(nodes, graph, max_rounds=100):
    dist = {u: {v: INFINITY for v in nodes} for u in nodes}
    next_hop = {u: {v: None for v in nodes} for u in nodes}

    for u in nodes:
        dist[u][u] = 0
        for v, w in graph[u].items():
            dist[u][v] = w
            next_hop[u][v] = v

    for _ in range(max_rounds):
        updated = False
        for u in nodes:
            for v in nodes:
                for n in graph[u]:
                    if dist[u][v] > graph[u][n] + dist[n][v]:
                        dist[u][v] = graph[u][n] + dist[n][v]
                        next_hop[u][v] = n
                        updated = True
        if not updated:
            break

    return dist, next_hop

# --------------------------------------------------------
# Helper functions
# --------------------------------------------------------
def reconstruct_path(parent, src, dst):
    if parent[dst] is None and src != dst:
        return None
    path = []
    cur = dst
    while cur is not None:
        path.append(cur)
        if cur == src:
            break
        cur = parent[cur]
    path.reverse()
    return path

def print_table_linkstate(node, dist, parent):
    print(f"\nRouting Table for {node} (Link State)")
    print(f"{'Destination':>12} {'Cost':>8} {'NextHop':>8}")
    for dest in sorted(dist):
        if dest == node:
            nh = "-"
        else:
            path = reconstruct_path(parent, node, dest)
            nh = path[1] if path and len(path) > 1 else "-"
        cost = "∞" if dist[dest] == INFINITY else str(dist[dest])
        print(f"{dest:>12} {cost:>8} {nh:>8}")

def print_table_distance_vector(nodes, dist, next_hop):
    for u in nodes:
        print(f"\nRouting Table for {u} (Distance Vector)")
        print(f"{'Destination':>12} {'Cost':>8} {'NextHop':>8}")
        for v in sorted(nodes):
            cost = "∞" if dist[u][v] == INFINITY else str(dist[u][v])
            nh = next_hop[u][v] if next_hop[u][v] is not None else "-"
            print(f"{v:>12} {cost:>8} {nh:>8}")

# --------------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------------
def main():
    if len(sys.argv) < 2:
        print("Usage: python routing_simulator.py Ftopology.json")
        return

    topo_file = sys.argv[1]
    nodes, graph = load_topology(topo_file)

    print("\nChoose Routing Algorithm:")
    print("1. Link State Routing (Dijkstra)")
    print("2. Distance Vector Routing (Bellman-Ford)")
    choice = input("Enter choice (1 or 2): ").strip()

    if choice == "1":
        print("\n=== LINK STATE ROUTING ===")
        for n in nodes:
            dist, parent = dijkstra(n, graph)
            print_table_linkstate(n, dist, parent)

        while True:
            q = input("\nEnter source,destination to find path (like A D) or 'quit': ").strip()
            if q.lower() in ("quit", "exit", "q", ""):
                break
            try:
                s, d = q.split()
                if s not in nodes or d not in nodes:
                    print("Unknown nodes.")
                    continue
                dist, parent = dijkstra(s, graph)
                path = reconstruct_path(parent, s, d)
                if path:
                    cost = dist[d]
                    print(f"Path {s} -> {d}: {' -> '.join(path)} (Cost = {cost})")
                else:
                    print("No path found.")
            except:
                print("Invalid input. Try again.")

    elif choice == "2":
        print("\n=== DISTANCE VECTOR ROUTING ===")
        dist, next_hop = distance_vector(nodes, graph)
        print_table_distance_vector(nodes, dist, next_hop)

        while True:
            q = input("\nEnter source,destination to find path (like A D) or 'quit': ").strip()
            if q.lower() in ("quit", "exit", "q", ""):
                break
            try:
                s, d = q.split()
                if s not in nodes or d not in nodes:
                    print("Unknown nodes.")
                    continue
                # Reconstruct path using next_hop
                path = [s]
                cur = s
                while cur != d:
                    cur = next_hop[cur][d]
                    if cur is None:
                        path = None
                        break
                    path.append(cur)
                if path:
                    print(f"Path {s} -> {d}: {' -> '.join(path)} (Cost = {dist[s][d]})")
                else:
                    print("No path found.")
            except:
                print("Invalid input. Try again.")

    else:
        print("Invalid choice. Please select 1 or 2.")


if __name__ == "__main__":
    main()

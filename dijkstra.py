"""Dijkstra two ways: with our own min-heap, and with a plain array scanned for the minimum."""
from heap import MinHeap

INF = float("inf")


def dijkstra_heap(g, src, target=None):
    """O((V+E) log V). Returns list of distances (INF = unreachable)."""
    dist = [INF] * g.n
    dist[src] = 0
    h = MinHeap()
    h.push((0, src))
    while len(h):
        d, u = h.pop()
        if d > dist[u]:                 # stale entry
            continue
        if u == target:
            break
        for v, w in g.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                h.push((nd, v))
    return dist


def dijkstra_array(g, src, target=None):
    """O(V^2): finds the minimum by scanning the whole array every time."""
    n = g.n
    dist = [INF] * n
    done = [False] * n
    dist[src] = 0
    for _ in range(n):
        u, best = -1, INF
        for i in range(n):
            if not done[i] and dist[i] < best:
                best, u = dist[i], i
        if u == -1:
            break
        done[u] = True
        if u == target:
            break
        for v, w in g.adj[u]:
            nd = best + w
            if nd < dist[v]:
                dist[v] = nd
    return dist

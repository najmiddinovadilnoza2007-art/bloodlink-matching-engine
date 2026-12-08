"""Weighted undirected graph with adjacency lists. Weights = travel time in minutes."""


class Graph:
    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.m = 0

    def add_edge(self, u, v, w):
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError("vertex out of range")
        if w < 0:
            raise ValueError("negative weight")
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))
        self.m += 1

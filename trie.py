"""Trie for prefix search on names (case-insensitive)."""


class _Node:
    __slots__ = ("children", "entries")

    def __init__(self):
        self.children = {}
        self.entries = []          # (original name, value) pairs ending here


class Trie:
    def __init__(self):
        self.root = _Node()

    def insert(self, name, value):             # O(len(name))
        node = self.root
        for ch in name.lower():
            nxt = node.children.get(ch)
            if nxt is None:
                nxt = node.children[ch] = _Node()
            node = nxt
        node.entries.append((name, value))

    def remove(self, name, value):
        node = self.root
        for ch in name.lower():
            node = node.children.get(ch)
            if node is None:
                return False
        try:
            node.entries.remove((name, value))
            return True
        except ValueError:
            return False

    def starts_with(self, prefix):             # O(p + k) (+ sorting children)
        node = self.root
        for ch in prefix.lower():
            node = node.children.get(ch)
            if node is None:
                return []
        out, stack = [], [node]
        while stack:
            cur = stack.pop()
            out.extend(cur.entries)
            for ch in sorted(cur.children, reverse=True):
                stack.append(cur.children[ch])
        return out

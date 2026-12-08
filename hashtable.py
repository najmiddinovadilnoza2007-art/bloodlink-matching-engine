"""Hash table with separate chaining, written from scratch (no dict inside)."""


class HashTable:
    def __init__(self, capacity=16):
        self._buckets = [[] for _ in range(capacity)]
        self._n = 0

    @staticmethod
    def _hash(key):
        if isinstance(key, int):
            return (key * 2654435761) & 0xFFFFFFFF
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h

    def _bucket(self, key):
        return self._buckets[self._hash(key) % len(self._buckets)]

    def __len__(self):
        return self._n

    def __contains__(self, key):
        return any(k == key for k, _ in self._bucket(key))

    def get(self, key, default=None):          # O(1) average
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def put(self, key, value):                 # O(1) average (amortised)
        b = self._bucket(key)
        for pair in b:
            if pair[0] == key:
                pair[1] = value
                return
        b.append([key, value])
        self._n += 1
        if self._n > 0.75 * len(self._buckets):
            self._resize()

    def delete(self, key):
        b = self._bucket(key)
        for i, (k, _) in enumerate(b):
            if k == key:
                b[i] = b[-1]
                b.pop()
                self._n -= 1
                return True
        return False

    def items(self):
        for b in self._buckets:
            for k, v in b:
                yield k, v

    def _resize(self):
        old = self._buckets
        self._buckets = [[] for _ in range(2 * len(old))]
        for b in old:
            for k, v in b:
                self._buckets[self._hash(k) % len(self._buckets)].append([k, v])

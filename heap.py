"""Min-heap (priority queue) written from scratch. Items are compared with <=, > (tuples work)."""


class MinHeap:
    def __init__(self):
        self._a = []

    def __len__(self):
        return len(self._a)

    def peek(self):
        if not self._a:
            raise IndexError("peek from empty heap")
        return self._a[0]

    def push(self, item):                      # O(log n)
        self._a.append(item)
        self._sift_up(len(self._a) - 1)

    def pop(self):                             # O(log n)
        a = self._a
        if not a:
            raise IndexError("pop from empty heap")
        top = a[0]
        last = a.pop()
        if a:
            a[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, i):
        a = self._a
        item = a[i]
        while i > 0:
            parent = (i - 1) // 2
            if a[parent] <= item:
                break
            a[i] = a[parent]
            i = parent
        a[i] = item

    def _sift_down(self, i):
        a = self._a
        n = len(a)
        item = a[i]
        while True:
            left = 2 * i + 1
            if left >= n:
                break
            right = left + 1
            child = right if right < n and a[right] < a[left] else left
            if a[child] >= item:
                break
            a[i] = a[child]
            i = child
        a[i] = item

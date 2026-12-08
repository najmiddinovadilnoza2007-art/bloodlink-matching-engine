import random
import unittest
from datetime import date, timedelta

from heap import MinHeap
from hashtable import HashTable
from trie import Trie
from sorting import merge_sort
from graph import Graph
from dijkstra import dijkstra_heap, dijkstra_array, INF
from engine import Engine, Donor, Hospital, COMPATIBLE_DONORS
from generator import random_graph, make_engine, FEMALE, MALE

TODAY = date(2026, 11, 25)


def ago(days):
    return TODAY - timedelta(days=days)


class TestHeap(unittest.TestCase):
    def test_against_sorted(self):
        rng = random.Random(1)
        h, ref = MinHeap(), []
        for _ in range(2000):
            if ref and rng.random() < 0.4:
                ref.sort()
                self.assertEqual(h.pop(), ref.pop(0))
            else:
                x = (rng.randint(1, 5), rng.randint(1, 50), rng.random())
                h.push(x); ref.append(x)
        out = [h.pop() for _ in range(len(h))]
        self.assertEqual(out, sorted(ref))

    def test_empty(self):
        with self.assertRaises(IndexError):
            MinHeap().pop()
        with self.assertRaises(IndexError):
            MinHeap().peek()


class TestHashTable(unittest.TestCase):
    def test_against_dict(self):
        rng = random.Random(2)
        h, ref = HashTable(), {}
        for _ in range(5000):
            key = rng.choice([rng.randint(0, 300), f"k{rng.randint(0, 300)}"])
            op = rng.random()
            if op < 0.5:
                h.put(key, op); ref[key] = op
            elif op < 0.75:
                self.assertEqual(h.delete(key), ref.pop(key, None) is not None)
            else:
                self.assertEqual(h.get(key), ref.get(key))
        self.assertEqual(len(h), len(ref))
        self.assertEqual(dict(h.items()), ref)


class TestTrie(unittest.TestCase):
    def test_against_scan(self):
        rng = random.Random(3)
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(300)]
        t = Trie()
        for i, w in enumerate(words):
            t.insert(w, i)
        for p in ["", "a", "ab", "abc", "ca", "bbb", "zzz"]:
            expected = sorted((w, i) for i, w in enumerate(words) if w.startswith(p))
            self.assertEqual(sorted(t.starts_with(p)), expected)

    def test_unknown_and_remove(self):
        t = Trie()
        t.insert("Dilnoza", 1)
        self.assertEqual(t.starts_with("xyz"), [])
        self.assertEqual(t.starts_with("DIL"), [("Dilnoza", 1)])   # case-insensitive
        self.assertTrue(t.remove("Dilnoza", 1))
        self.assertEqual(t.starts_with("dil"), [])


class TestMergeSort(unittest.TestCase):
    def test_against_sorted(self):
        rng = random.Random(4)
        for n in (0, 1, 2, 17, 500):
            a = [rng.randint(0, 50) for _ in range(n)]
            self.assertEqual(merge_sort(a), sorted(a))


class TestDijkstra(unittest.TestCase):
    def test_hand_example(self):
        g = Graph(4)
        g.add_edge(0, 1, 4); g.add_edge(0, 2, 1); g.add_edge(2, 1, 2); g.add_edge(1, 3, 5)
        self.assertEqual(dijkstra_heap(g, 0), [0, 3, 1, 8])

    def test_heap_equals_array_equals_floyd(self):
        rng = random.Random(5)
        for _ in range(5):
            g = random_graph(25, rng)
            fw = floyd(g)
            for s in range(g.n):
                self.assertEqual(dijkstra_heap(g, s), fw[s])
                self.assertEqual(dijkstra_array(g, s), fw[s])

    def test_unreachable(self):
        g = Graph(3)
        g.add_edge(0, 1, 5)
        self.assertEqual(dijkstra_heap(g, 0), [0, 5, INF])
        self.assertEqual(dijkstra_array(g, 0), [0, 5, INF])


def floyd(g):
    d = [[INF] * g.n for _ in range(g.n)]
    for i in range(g.n):
        d[i][i] = 0
        for j, w in g.adj[i]:
            d[i][j] = min(d[i][j], w)
    for k in range(g.n):
        for i in range(g.n):
            for j in range(g.n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def small_engine():
    """8 locations; hospital at 0. Distances from 0 worked out by hand:
    loc: 0  1  2  3  4  5  6  7
    min: 0  2  5  9  5  6  8  10"""
    g = Graph(8)
    for u, v, w in [(0, 1, 2), (1, 2, 3), (2, 3, 4), (0, 4, 5), (4, 5, 1), (5, 6, 2), (6, 7, 3), (3, 7, 1)]:
        g.add_edge(u, v, w)
    e = Engine(g)
    e.add_hospital(Hospital(1, "City Hospital", "+998711", 0))
    donors = [
        Donor(1, "D1", "p1", "A+", 1, None),       # eligible, 2 min
        Donor(2, "D2", "p2", "O-", 2, ago(100)),   # eligible, 5 min, 100 days
        Donor(3, "D3", "p3", "A-", 4, ago(70)),    # eligible, 5 min, 70 days (after D2: tie -> longer since donation first)
        Donor(4, "D4", "p4", "B+", 5, None),       # B+ cannot give to A+
        Donor(5, "D5", "p5", "O+", 5, ago(30)),    # donated 30 days ago -> not allowed
        Donor(6, "D6", "p6", "A+", 6, ago(60)),    # exactly 60 days -> allowed, 8 min
        Donor(7, "D7", "p7", "AB+", 3, None),      # AB+ cannot give to A+
        Donor(8, "D8", "p8", "O+", 7, ago(59)),    # 59 days -> not allowed
        Donor(9, "D9", "p9", "O+", 7, ago(200)),   # eligible, 10 min
    ]
    for d in donors:
        e.add_donor(d)
    return e


class TestMatching(unittest.TestCase):
    def test_hand_computed_query(self):
        e = small_engine()
        r = e.add_request(1, "A+", 1)
        result = [(t, d.id) for t, d in e.match(r, k=10, today=TODAY)]
        self.assertEqual(result, [(2, 1), (5, 2), (5, 3), (8, 6), (10, 9)])

    def test_k_limit(self):
        e = small_engine()
        r = e.add_request(1, "A+", 1)
        self.assertEqual([d.id for _, d in e.match(r, k=2, today=TODAY)], [1, 2])

    def test_no_compatible_donor(self):
        e = small_engine()
        r = e.add_request(1, "O-", 1)   # only O- donors; D2 is O- and eligible
        self.assertEqual([d.id for _, d in e.match(r, k=5, today=TODAY)], [2])
        e.delete_donor(2)
        self.assertEqual(e.match(r, today=TODAY), [])

    def test_all_donated_recently(self):
        e = small_engine()
        r = e.add_request(1, "A+", 1)
        for _, d in list(e.donors.items()):
            d.last_donation = ago(5)
        self.assertEqual(e.match(r, today=TODAY), [])

    def test_unreachable_location(self):
        g = Graph(3); g.add_edge(0, 1, 4)
        e = Engine(g)
        e.add_hospital(Hospital(1, "H", "1", 0))
        e.add_donor(Donor(1, "Far", "p", "O-", 2, None))
        e.add_donor(Donor(2, "Near", "q", "O-", 1, None))
        r = e.add_request(1, "A+", 1)
        self.assertEqual([d.id for _, d in e.match(r, today=TODAY)], [2])

    def test_against_bruteforce_random(self):
        rng = random.Random(6)
        e = make_engine(n_donors=300, n_hospitals=5, n_locations=30, n_requests=0, seed=7, today=TODAY)
        fw = floyd(e.graph)
        for _ in range(40):
            r = e.add_request(rng.randint(1, 5), rng.choice(list(COMPATIBLE_DONORS)), 3)
            h = e.hospitals.get(r.hospital_id)
            ref = []
            for _, d in e.donors.items():
                days = 10**9 if d.last_donation is None else (TODAY - d.last_donation).days
                if d.blood in COMPATIBLE_DONORS[r.blood] and days >= 60 and fw[h.location][d.location] < INF:
                    ref.append((fw[h.location][d.location], -days, d.id))
            ref.sort()
            got = [(t, d.id) for t, d in e.match(r, k=5, today=TODAY)]
            self.assertEqual(got, [(t, i) for t, _, i in ref[:5]])


class TestEngineMisc(unittest.TestCase):
    def test_name_gender_matches_surname(self):
        e = make_engine(n_donors=500, n_hospitals=5, n_locations=20, n_requests=0, seed=9, today=TODAY)
        for _, d in e.donors.items():
            first, last = d.name.split()[0], d.name.split()[-1]
            if first in FEMALE:
                self.assertTrue(last.endswith("a"), d.name)
            else:
                self.assertIn(first, MALE)
                self.assertFalse(last.endswith("a"), d.name)

    def test_duplicates_and_lookup(self):
        e = small_engine()
        with self.assertRaises(ValueError):
            e.add_donor(Donor(1, "X", "other", "A+", 0))        # duplicate ID
        with self.assertRaises(ValueError):
            e.add_donor(Donor(99, "X", "p1", "A+", 0))          # duplicate phone
        self.assertEqual(e.find_donor_by_phone("p3").id, 3)
        self.assertIsNone(e.find_donor(12345))
        self.assertTrue(e.delete_donor(3))
        self.assertFalse(e.delete_donor(3))
        self.assertIsNone(e.find_donor_by_phone("p3"))

    def test_request_order_and_ties(self):
        e = small_engine()
        a = e.add_request(1, "A+", 3)
        b = e.add_request(1, "A+", 1)
        c = e.add_request(1, "O-", 1)   # same urgency as b, created later
        d = e.add_request(1, "B+", 3)   # same urgency as a, created later
        order = [e.next_request().id for _ in range(4)]
        self.assertEqual(order, [b.id, c.id, a.id, d.id])
        self.assertIsNone(e.next_request())

    def test_empty_engine(self):
        e = Engine(Graph(0))
        self.assertIsNone(e.next_request())
        self.assertEqual(e.search_names("a"), ([], []))

    def test_prefix_search(self):
        e = make_engine(n_donors=200, n_hospitals=10, n_locations=20, n_requests=0, seed=8, today=TODAY)
        donors, hospitals = e.search_names("Sar")
        self.assertTrue(all(n.lower().startswith("sar") for n, _ in donors))
        self.assertEqual(len(donors), sum(1 for _, d in e.donors.items() if d.name.lower().startswith("sar")))
        self.assertEqual(e.search_names("Qqqq"), ([], []))


if __name__ == "__main__":
    unittest.main()

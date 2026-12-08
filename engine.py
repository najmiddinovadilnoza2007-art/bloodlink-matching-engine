"""BloodLink matching engine: donors, hospitals, requests, matching."""
from dataclasses import dataclass
from datetime import date
from graph import Graph
from heap import MinHeap
from hashtable import HashTable
from trie import Trie
from dijkstra import dijkstra_heap, INF
from sorting import merge_sort

MIN_DAYS = 60  # days required between donations

# recipient blood type -> donor types that can give to it
COMPATIBLE_DONORS = {
    "O-":  {"O-"},
    "O+":  {"O-", "O+"},
    "A-":  {"O-", "A-"},
    "A+":  {"O-", "O+", "A-", "A+"},
    "B-":  {"O-", "B-"},
    "B+":  {"O-", "O+", "B-", "B+"},
    "AB-": {"O-", "A-", "B-", "AB-"},
    "AB+": {"O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"},
}
BLOOD_TYPES = list(COMPATIBLE_DONORS)


@dataclass
class Donor:
    id: int
    name: str
    phone: str
    blood: str
    location: int
    last_donation: date = None


@dataclass
class Hospital:
    id: int
    name: str
    phone: str
    location: int


@dataclass
class Request:
    id: int
    hospital_id: int
    blood: str
    urgency: int          # 1 = most urgent ... 5 = routine
    created: int          # logical clock


class Engine:
    def __init__(self, graph: Graph):
        self.graph = graph
        self.donors = HashTable()        # id -> Donor
        self.phones = HashTable()        # phone -> donor id
        self.hospitals = HashTable()     # id -> Hospital
        self.donor_names = Trie()
        self.hospital_names = Trie()
        self.requests = MinHeap()        # (urgency, created, id, Request)
        self._clock = 0

    # ---- donors / hospitals ----
    def add_donor(self, d: Donor):
        if d.blood not in COMPATIBLE_DONORS:
            raise ValueError("unknown blood type")
        if not 0 <= d.location < self.graph.n:
            raise ValueError("unknown location")
        if d.id in self.donors:
            raise ValueError("duplicate donor ID")
        if d.phone in self.phones:
            raise ValueError("duplicate phone number")
        self.donors.put(d.id, d)
        self.phones.put(d.phone, d.id)
        self.donor_names.insert(d.name, d.id)

    def delete_donor(self, donor_id):
        d = self.donors.get(donor_id)
        if d is None:
            return False
        self.donors.delete(donor_id)
        self.phones.delete(d.phone)
        self.donor_names.remove(d.name, d.id)
        return True

    def find_donor(self, donor_id):
        return self.donors.get(donor_id)

    def find_donor_by_phone(self, phone):
        did = self.phones.get(phone)
        return None if did is None else self.donors.get(did)

    def add_hospital(self, h: Hospital):
        if h.id in self.hospitals:
            raise ValueError("duplicate hospital ID")
        if not 0 <= h.location < self.graph.n:
            raise ValueError("unknown location")
        self.hospitals.put(h.id, h)
        self.hospital_names.insert(h.name, h.id)

    def search_names(self, prefix):
        """Returns (donor matches, hospital matches) as lists of (name, id)."""
        return self.donor_names.starts_with(prefix), self.hospital_names.starts_with(prefix)

    # ---- requests ----
    def add_request(self, hospital_id, blood, urgency):
        if hospital_id not in self.hospitals:
            raise ValueError("unknown hospital")
        if blood not in COMPATIBLE_DONORS:
            raise ValueError("unknown blood type")
        if not 1 <= urgency <= 5:
            raise ValueError("urgency must be 1..5")
        self._clock += 1
        r = Request(self._clock, hospital_id, blood, urgency, self._clock)
        self.requests.push((r.urgency, r.created, r.id, r))
        return r

    def next_request(self):
        """Remove and return the most urgent request (None if there is none)."""
        return self.requests.pop()[3] if len(self.requests) else None

    def peek_request(self):
        return self.requests.peek()[3] if len(self.requests) else None

    # ---- matching ----
    def match(self, req: Request, k=5, today=None):
        """Eligible donors for req, closest first (ties: longest since last donation).
        Returns list of (travel_minutes, Donor)."""
        today = today or date.today()
        hospital = self.hospitals.get(req.hospital_id)
        dist = dijkstra_heap(self.graph, hospital.location)
        ok_types = COMPATIBLE_DONORS[req.blood]
        found = []
        for _, d in self.donors.items():
            if d.blood not in ok_types:
                continue
            days = 10**9 if d.last_donation is None else (today - d.last_donation).days
            if days < MIN_DAYS:
                continue
            t = dist[d.location]
            if t == INF:
                continue
            found.append((t, -days, d))
        ordered = merge_sort(found, key=lambda x: (x[0], x[1], x[2].id))
        return [(t, d) for t, _, d in ordered[:k]]

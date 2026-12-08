"""Timing experiments. Run:  python benchmark.py          (full, as in the proposal; a few minutes)
                            python benchmark.py --quick   (small check)"""
import csv
import math
import random
import sys
import time
from dijkstra import dijkstra_heap, dijkstra_array
from generator import random_graph, make_engine
from engine import Request

QUICK = "--quick" in sys.argv
REPS = 2 if QUICK else 5
PAIRS = 10 if QUICK else 100
MAPS = (200, 400, 800) if QUICK else (500, 1000, 2000)
DONORS = (1_000, 10_000) if QUICK else (1_000, 10_000, 100_000)


def timed(fn):
    t = time.perf_counter()
    fn()
    return time.perf_counter() - t


def dijkstra_experiment():
    rows = []
    for n in MAPS:
        rng = random.Random(n)
        g = random_graph(n, rng)
        pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(PAIRS)]
        res = {}
        for name, fn in (("heap", dijkstra_heap), ("array", dijkstra_array)):
            runs = [timed(lambda: [fn(g, s, t) for s, t in pairs]) for _ in range(REPS)]
            res[name] = sum(runs) / REPS
        rows.append((n, g.m, res["heap"], res["array"], (n + g.m) * math.log2(n), n * n))
        print(f"V={n:5d} E={g.m:5d}  heap {res['heap']:.3f}s  array {res['array']:.3f}s  ({PAIRS} pairs, avg of {REPS})")
    return rows


def matching_experiment():
    rows = []
    for nd in DONORS:
        for nl in MAPS:
            eng = make_engine(n_donors=nd, n_hospitals=50, n_locations=nl, n_requests=0, seed=nd + nl)
            req = Request(1, 1, "A+", 1, 1)
            runs = [timed(lambda: eng.match(req, k=5)) for _ in range(REPS)]
            avg = sum(runs) / REPS
            rows.append((nd, nl, avg))
            print(f"donors={nd:6d} map={nl:5d}  match query {avg * 1000:.1f} ms")
    return rows


def save(rows, name, header):
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


if __name__ == "__main__":
    d_rows = dijkstra_experiment()
    save(d_rows, "dijkstra_results.csv", ["V", "E", "heap_s", "array_s", "(V+E)logV", "V^2"])
    m_rows = matching_experiment()
    save(m_rows, "matching_results.csv", ["donors", "locations", "avg_query_s"])
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        V = [r[0] for r in d_rows]
        ax[0].plot(V, [r[2] for r in d_rows], "o-", label="heap")
        ax[0].plot(V, [r[3] for r in d_rows], "s-", label="array scan")
        ax[0].set_xlabel("V (locations)"); ax[0].set_ylabel("time (s)"); ax[0].legend(); ax[0].set_title("Dijkstra: measured")
        ax[1].plot([r[4] for r in d_rows], [r[2] for r in d_rows], "o-", label="heap vs (V+E) log V")
        ax[1].plot([r[5] for r in d_rows], [r[3] for r in d_rows], "s-", label="array vs V^2")
        ax[1].set_xlabel("expected cost"); ax[1].set_ylabel("time (s)"); ax[1].legend(); ax[1].set_title("Measured vs expected")
        plt.tight_layout(); plt.savefig("dijkstra_plot.png", dpi=130)
        fig, ax = plt.subplots(figsize=(6, 4))
        for nl in MAPS:
            pts = [(r[0], r[2] * 1000) for r in m_rows if r[1] == nl]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label=f"map {nl}")
        ax.set_xscale("log"); ax.set_xlabel("donors"); ax.set_ylabel("query time (ms)"); ax.legend(); ax.set_title("Matching query")
        plt.tight_layout(); plt.savefig("matching_plot.png", dpi=130)
        print("plots saved")
    except ImportError:
        print("matplotlib not installed: only CSV files written (pip install matplotlib)")

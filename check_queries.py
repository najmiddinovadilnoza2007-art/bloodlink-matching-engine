"""Check your hand-computed answers against the program.
Usage:  python check_queries.py O+        (one blood type)
        python check_queries.py O+ B+ AB+ (several)"""
import sys
from test_bloodlink import small_engine, TODAY

engine = small_engine()          # the same 8-location map and 9 donors as on paper
for blood in sys.argv[1:] or ["O+"]:
    request = engine.add_request(1, blood.upper(), 1)
    result = engine.match(request, k=5, today=TODAY)
    text = ", ".join(f"D{d.id} ({t} min)" for t, d in result) or "nobody"
    print(f"{blood.upper()}: {text}")

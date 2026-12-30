import sys
sys.path.append(".")

import pandas as pd
from app.database import ClaimRow, SessionLocal
from app.tools import compare_to_benchmark, find_duplicates

labels = pd.read_csv("data/labels.csv")
planted_dups = set(labels[labels["issue"] == "duplicate"]["claim_id"])
planted_over = set(labels[labels["issue"] == "overpriced"]["claim_id"])

with SessionLocal() as session:
    ids = [r.claim_id for r in session.query(ClaimRow).all()]

flagged_dups, flagged_over = set(), set()
for cid in ids:
    if find_duplicates(cid):
        flagged_dups.add(cid)
    price = compare_to_benchmark(cid)
    if price and price["benchmark_found"] and price["ratio"] > 2:
        flagged_over.add(cid)


def report(name, planted, flagged):
    caught = planted & flagged
    false_alarms = flagged - planted
    print(f"{name}: caught {len(caught)} of {len(planted)} planted, "
          f"{len(false_alarms)} other claims flagged")


print(f"Claims checked: {len(ids)}")
report("Duplicates", planted_dups, flagged_dups)
report("Overpriced", planted_over, flagged_over)
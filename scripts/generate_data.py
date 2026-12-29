import random
import pandas as pd
from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

# Real drug prices from the federal NADAC file
nadac = pd.read_csv("data/nadac.csv", dtype={"NDC": str})
nadac = nadac.drop_duplicates("NDC", keep="last")
nadac = nadac[nadac["NADAC Per Unit"] > 0.5]
drugs = nadac.sample(40, random_state=42)

benchmarks = []
for _, d in drugs.iterrows():
    benchmarks.append({
        "code": d["NDC"],
        "description": d["NDC Description"],
        "claim_type": "pharmacy",
        "benchmark_price": round(d["NADAC Per Unit"] * 30, 2),
    })

# Approximate typical prices for common procedures
procedures = [
    ("99213", "Office visit, established patient", 130),
    ("99214", "Office visit, detailed", 190),
    ("71046", "Chest X-ray", 70),
    ("80053", "Metabolic blood panel", 15),
    ("93000", "EKG", 25),
    ("85025", "Complete blood count", 12),
    ("97110", "Physical therapy session", 45),
    ("73721", "Knee MRI", 300),
]
for code, desc, price in procedures:
    benchmarks.append({"code": code, "description": desc,
                       "claim_type": "medical", "benchmark_price": price})

bench = pd.DataFrame(benchmarks)
bench.to_csv("data/benchmarks.csv", index=False)

# Members: names stay here, claims only use a hashed id
members = [{"member_id": f"M{1000 + i}", "name": fake.name()} for i in range(80)]
pd.DataFrame(members).to_csv("data/members.csv", index=False)

pharmacies = [fake.company() + " Pharmacy" for _ in range(15)]
clinics = [fake.company() + " Clinic" for _ in range(15)]

claims = []
for i in range(500):
    row = bench.sample(1).iloc[0]
    billed = round(row["benchmark_price"] * random.uniform(0.9, 1.2), 2)
    provider = random.choice(pharmacies if row["claim_type"] == "pharmacy" else clinics)
    claims.append({
        "claim_id": f"C{10000 + i}",
        "member_id": random.choice(members)["member_id"],
        "claim_type": row["claim_type"],
        "service_date": fake.date_between("-1y", "today").isoformat(),
        "provider": provider,
        "code": row["code"],
        "billed_amount": billed,
        "allowed_amount": round(billed * 0.9, 2),
        "status": random.choice(["paid", "paid", "paid", "pending", "denied"]),
    })

labels = []

# Plant 15 overpriced claims
for c in random.sample(claims, 15):
    c["billed_amount"] = round(c["billed_amount"] * random.uniform(4, 8), 2)
    c["allowed_amount"] = round(c["billed_amount"] * 0.9, 2)
    labels.append({"claim_id": c["claim_id"], "issue": "overpriced"})

# Plant 15 duplicates
originals = random.sample(claims, 15)
for n, c in enumerate(originals):
    dup = dict(c)
    dup["claim_id"] = f"C{20000 + n}"
    claims.append(dup)
    labels.append({"claim_id": dup["claim_id"], "issue": "duplicate"})

pd.DataFrame(claims).to_csv("data/claims.csv", index=False)
pd.DataFrame(labels).to_csv("data/labels.csv", index=False)
print(f"Made {len(claims)} claims and {len(labels)} planted problems")

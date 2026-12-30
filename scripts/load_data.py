import sys
sys.path.append(".")

import pandas as pd
from app.database import ClaimRow, SessionLocal, init_db
from app.schemas import Claim

init_db()
df = pd.read_csv("data/claims.csv", dtype={"code": str})

session = SessionLocal()
session.query(ClaimRow).delete()

for record in df.to_dict(orient="records"):
    claim = Claim(**record)
    session.add(ClaimRow(
        **{**claim.model_dump(), "claim_type": claim.claim_type.value,
           "service_date": claim.service_date.isoformat()}
    ))

session.commit()
print(f"Loaded {session.query(ClaimRow).count()} claims")

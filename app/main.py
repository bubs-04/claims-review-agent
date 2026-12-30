from datetime import datetime
from fastapi import FastAPI, HTTPException

from app.database import AuditRow, ClaimRow, SessionLocal, init_db
from app.explain import explain
from app.rag import search_plan_rules
from app.tools import compare_to_benchmark, find_duplicates, get_claim

app = FastAPI(title="Unified Claims Review Agent")
init_db()

@app.get("/claims")
def list_claims(limit: int = 20):
    with SessionLocal() as session:
        rows = session.query(ClaimRow).limit(limit).all()
        return [r.claim_id for r in rows]


@app.get("/claims/{claim_id}")
def read_claim(claim_id: str):
    claim = get_claim(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@app.post("/review/{claim_id}")
def review(claim_id: str):
    claim = get_claim(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")

    flags = []
    duplicates = find_duplicates(claim_id)
    if duplicates:
        flags.append("Possible duplicate of " + ", ".join(duplicates))

    price = compare_to_benchmark(claim_id)
    if price and price["benchmark_found"] and price["ratio"] > 2:
        flags.append(f"Billed {price['ratio']} times the benchmark price")

    rules = search_plan_rules(" ".join(flags)) if flags else []

    result = {
    "claim_id": claim_id,
    "risk": "high" if flags else "low",
    "flags": flags,
    "explanation": explain(claim, flags, price, rules),
    "citations": [r["title"] for r in rules],
    }

    with SessionLocal() as session:
        session.add(AuditRow(
            timestamp=datetime.now().isoformat(timespec="seconds"),
            claim_id=claim_id,
            risk=result["risk"],
            flags="; ".join(flags),
            explanation=result["explanation"],
        ))
        session.commit()

    return result

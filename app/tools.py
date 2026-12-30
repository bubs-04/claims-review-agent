from __future__ import annotations
import pandas as pd
from app.database import ClaimRow, SessionLocal

benchmarks = pd.read_csv("data/benchmarks.csv", dtype={"code": str})


def get_claim(claim_id: str) -> dict | None:
    """Look up one claim by its id."""
    with SessionLocal() as session:
        row = session.get(ClaimRow, claim_id)
        if row is None:
            return None
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}


def find_duplicates(claim_id: str) -> list[str]:
    """Find other claims with the same member, code, date and provider."""
    with SessionLocal() as session:
        row = session.get(ClaimRow, claim_id)
        if row is None:
            return []
        matches = (
            session.query(ClaimRow)
            .filter(
                ClaimRow.member_id == row.member_id,
                ClaimRow.code == row.code,
                ClaimRow.service_date == row.service_date,
                ClaimRow.provider == row.provider,
                ClaimRow.claim_id != claim_id,
            )
            .all()
        )
        return [m.claim_id for m in matches]


def compare_to_benchmark(claim_id: str) -> dict | None:
    """Compare a claim's billed amount to the benchmark price."""
    claim = get_claim(claim_id)
    if claim is None:
        return None
    match = benchmarks[benchmarks["code"] == claim["code"]]
    if match.empty:
        return {"claim_id": claim_id, "benchmark_found": False}
    price = float(match.iloc[0]["benchmark_price"])
    return {
        "claim_id": claim_id,
        "benchmark_found": True,
        "benchmark_price": price,
        "billed_amount": claim["billed_amount"],
        "ratio": round(claim["billed_amount"] / price, 2),
    }
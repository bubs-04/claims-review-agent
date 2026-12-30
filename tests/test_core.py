import pytest
from pydantic import ValidationError

from app.schemas import Claim
from app.tools import compare_to_benchmark, find_duplicates, get_claim


def test_negative_bill_is_rejected():
    with pytest.raises(ValidationError):
        Claim(
            claim_id="T1", member_id="M1", claim_type="medical",
            service_date="2026-01-05", provider="Test Clinic",
            code="99213", billed_amount=-50, allowed_amount=10, status="paid",
        )


def test_unknown_claim_returns_none():
    assert get_claim("DOES-NOT-EXIST") is None


def test_planted_duplicate_is_found():
    assert "C10399" in find_duplicates("C20000")


def test_normal_claim_is_near_benchmark():
    result = compare_to_benchmark("C20000")
    assert 0.8 < result["ratio"] < 1.3


def test_overpriced_claim_is_far_above_benchmark():
    result = compare_to_benchmark("C10102")
    assert result["ratio"] > 4
    
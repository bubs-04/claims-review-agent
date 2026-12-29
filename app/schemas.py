from datetime import date
from enum import Enum
from pydantic import BaseModel, Field


class ClaimType(str, Enum):
    pharmacy = "pharmacy"
    medical = "medical"


class Claim(BaseModel):
    claim_id: str
    member_id: str
    claim_type: ClaimType
    service_date: date
    provider: str
    code: str
    billed_amount: float = Field(gt=0)
    allowed_amount: float = Field(ge=0)
    status: str
    
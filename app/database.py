from sqlalchemy import Column, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine("sqlite:///data/claims.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class ClaimRow(Base):
    __tablename__ = "claims"

    claim_id = Column(String, primary_key=True)
    member_id = Column(String)
    claim_type = Column(String)
    service_date = Column(String)
    provider = Column(String)
    code = Column(String)
    billed_amount = Column(Float)
    allowed_amount = Column(Float)
    status = Column(String)

class AuditRow(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(String)
    claim_id = Column(String)
    risk = Column(String)
    flags = Column(Text)
    explanation = Column(Text)
    
def init_db():
    Base.metadata.create_all(engine)
    
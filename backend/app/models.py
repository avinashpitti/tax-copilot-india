from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime, timezone
from app.database import Base


class TaxRecord(Base):
    __tablename__ = "tax_records"

    id = Column(Integer, primary_key=True, index=True)
    profile_name = Column(String(100), default="Default Profile")
    financial_year = Column(String(20), default="2026-27")
    age_bracket = Column(String(20), default="below_60")
    is_salaried = Column(Boolean, default=True)

    # Income Inputs
    gross_salary = Column(Float, default=0.0)
    basic_salary = Column(Float, default=0.0)
    hra_received = Column(Float, default=0.0)
    rent_paid = Column(Float, default=0.0)
    is_metro_city = Column(Boolean, default=True)
    other_income = Column(Float, default=0.0)

    # Deduction Inputs
    sec_80c = Column(Float, default=0.0)
    sec_80ccd_1b = Column(Float, default=0.0)
    sec_80d_self = Column(Float, default=0.0)
    sec_80d_parents = Column(Float, default=0.0)
    sec_24b_home_loan = Column(Float, default=0.0)

    # Calculated Outputs
    old_regime_tax = Column(Float, default=0.0)
    new_regime_tax = Column(Float, default=0.0)
    recommended_regime = Column(String(50))
    tax_savings = Column(Float, default=0.0)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
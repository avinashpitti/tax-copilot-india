from pydantic import BaseModel, Field
from typing import Literal, List
from datetime import datetime


class TaxInput(BaseModel):
    profile_name: str = Field(default="My Tax Plan", description="Label for saving this scenario")
    financial_year: str = Field(default="2026-27", description="Financial Year")
    age_bracket: Literal["below_60", "60_to_80", "above_80"] = "below_60"
    is_salaried: bool = True

    # Income Details (Annual in INR)
    gross_salary: float = Field(default=0, ge=0)
    basic_salary: float = Field(default=0, ge=0, description="Used for HRA calculation")
    hra_received: float = Field(default=0, ge=0)
    rent_paid: float = Field(default=0, ge=0)
    is_metro_city: bool = Field(default=True, description="Mumbai, Delhi, Kolkata, Chennai")
    other_income: float = Field(default=0, ge=0, description="Interest, freelance, etc.")

    # Old Regime Deductions (Annual in INR)
    sec_80c: float = Field(default=0, ge=0, description="EPF, PPF, ELSS, LIC (capped at 1,50,000)")
    sec_80ccd_1b: float = Field(default=0, ge=0, description="Self NPS contribution (capped at 50,000)")
    sec_80d_self: float = Field(default=0, ge=0, description="Health insurance self/family (capped at 25k/50k)")
    sec_80d_parents: float = Field(default=0, ge=0, description="Health insurance parents (capped at 25k/50k)")
    sec_24b_home_loan: float = Field(default=0, ge=0, description="Home loan interest (capped at 2,00,000)")


class SlabBreakdownItem(BaseModel):
    slab_range: str
    rate_percent: float
    taxable_amount: float
    tax_amount: float


class RegimeResult(BaseModel):
    regime_name: str
    gross_total_income: float
    total_deductions: float
    net_taxable_income: float
    base_tax: float
    rebate_87a: float
    cess_4_percent: float
    total_tax_payable: float
    effective_tax_rate: float
    slab_breakdown: List[SlabBreakdownItem]


class TaxComparisonResponse(BaseModel):
    record_id: int | None = None
    old_regime: RegimeResult
    new_regime: RegimeResult
    recommended_regime: str
    tax_savings: float
    unused_old_deductions: dict


class SavedTaxRecordResponse(BaseModel):
    id: int
    profile_name: str
    financial_year: str
    gross_salary: float
    old_regime_tax: float
    new_regime_tax: float
    recommended_regime: str
    tax_savings: float
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, description="User's tax question")
    record_id: int | None = Field(default=None, description="Optional MySQL tax_records ID for personalized advice")


class ChatResponse(BaseModel):
    answer: str
    sources_used: List[str]
    personalized_with_record_id: int | None = None
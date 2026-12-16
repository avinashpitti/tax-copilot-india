from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from app.database import engine, Base, get_db
from app import models
from app.schemas import TaxInput, TaxComparisonResponse, SavedTaxRecordResponse
from app.services.tax_engine import compare_tax_regimes

# Create all MySQL tables automatically on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Personal Tax & Wealth Co-Pilot",
    description="Indian Income Tax Comparison Engine & RAG Advisory API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Tax Co-Pilot API with MySQL is running"}


@app.post("/api/tax/calculate", response_model=TaxComparisonResponse)
def calculate_and_save_tax(payload: TaxInput, db: Session = Depends(get_db)):
    result = compare_tax_regimes(payload)

    # Save calculation to MySQL
    db_record = models.TaxRecord(
        profile_name=payload.profile_name,
        financial_year=payload.financial_year,
        age_bracket=payload.age_bracket,
        is_salaried=payload.is_salaried,
        gross_salary=payload.gross_salary,
        basic_salary=payload.basic_salary,
        hra_received=payload.hra_received,
        rent_paid=payload.rent_paid,
        is_metro_city=payload.is_metro_city,
        other_income=payload.other_income,
        sec_80c=payload.sec_80c,
        sec_80ccd_1b=payload.sec_80ccd_1b,
        sec_80d_self=payload.sec_80d_self,
        sec_80d_parents=payload.sec_80d_parents,
        sec_24b_home_loan=payload.sec_24b_home_loan,
        old_regime_tax=result.old_regime.total_tax_payable,
        new_regime_tax=result.new_regime.total_tax_payable,
        recommended_regime=result.recommended_regime,
        tax_savings=result.tax_savings,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    result.record_id = db_record.id
    return result


@app.get("/api/tax/history", response_model=List[SavedTaxRecordResponse])
def get_tax_history(db: Session = Depends(get_db)):
    return db.query(models.TaxRecord).order_by(models.TaxRecord.created_at.desc()).all()


@app.delete("/api/tax/history/{record_id}")
def delete_tax_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(models.TaxRecord).filter(models.TaxRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
    return {"message": f"Record {record_id} deleted"}
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from app.schemas import TaxInput, TaxComparisonResponse, SavedTaxRecordResponse, ChatRequest, ChatResponse
from app.services.rag_service import ask_tax_copilot

from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from app.services.document_parser import parse_csv_statement, parse_form16_pdf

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
    allow_origins=[
        "http://localhost:5173",
        "https://avinashpitti.github.io",
    ],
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


@app.post("/api/parse-document")
async def parse_uploaded_document(file: UploadFile = File(...)):
    filename = file.filename or "upload"
    lower_name = filename.lower()
    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        if lower_name.endswith(".csv"):
            extracted = parse_csv_statement(content, filename)
        elif lower_name.endswith(".pdf"):
            extracted = parse_form16_pdf(content, filename)
        else:
            raise HTTPException(status_code=400, detail="Only .pdf (Form-16) and .csv files are supported.")
        return {"filename": filename, "extracted_data": extracted}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse document: {str(e)}")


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



@app.post("/api/chat", response_model=ChatResponse)
def chat_with_tax_copilot(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        user_context = None

        if payload.record_id is not None:
            record = db.query(models.TaxRecord).filter(models.TaxRecord.id == payload.record_id).first()
            if not record:
                raise HTTPException(status_code=404, detail=f"Tax record {payload.record_id} not found")

            unused_80c = max(0.0, 150000.0 - min(record.sec_80c, 150000.0))
            unused_nps = max(0.0, 50000.0 - min(record.sec_80ccd_1b, 50000.0))

            user_context = (
                f"- Profile: {record.profile_name} (FY {record.financial_year}, Age: {record.age_bracket})\n"
                f"- Gross Salary: ₹{record.gross_salary:,.0f} | Other Income: ₹{record.other_income:,.0f}\n"
                f"- Basic Salary: ₹{record.basic_salary:,.0f} | HRA Received: ₹{record.hra_received:,.0f} | Rent Paid: ₹{record.rent_paid:,.0f}\n"
                f"- Claimed 80C: ₹{record.sec_80c:,.0f} (Unused 80C headroom: ₹{unused_80c:,.0f})\n"
                f"- Claimed 80CCD(1B) NPS: ₹{record.sec_80ccd_1b:,.0f} (Unused NPS headroom: ₹{unused_nps:,.0f})\n"
                f"- Claimed 80D (Self + Parents): ₹{record.sec_80d_self + record.sec_80d_parents:,.0f}\n"
                f"- Claimed 24(b) Home Loan Interest: ₹{record.sec_24b_home_loan:,.0f}\n"
                f"- Old Regime Tax: ₹{record.old_regime_tax:,.0f} | New Regime Tax: ₹{record.new_regime_tax:,.0f}\n"
                f"- Recommended Regime: {record.recommended_regime} (Saves ₹{record.tax_savings:,.0f})"
            )

        rag_result = ask_tax_copilot(question=payload.question, user_tax_context=user_context)

        return ChatResponse(
            answer=rag_result["answer"],
            sources_used=rag_result["sources_used"],
            personalized_with_record_id=payload.record_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Chat error: {e}")  # stays in Render logs for you to debug
    error_text = str(e)
    if "503" in error_text or "UNAVAILABLE" in error_text or "429" in error_text:
        raise HTTPException(
            status_code=503,
            detail="The AI advisor is temporarily busy. Please try again in a few seconds."
        )
    raise HTTPException(status_code=500, detail="Something went wrong while generating advice.")
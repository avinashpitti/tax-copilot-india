import io
import json
import os
import pandas as pd
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

DEFAULT_EXTRACTED_FIELDS = {
    "scenario_name": "Uploaded Document Plan",
    "age_bracket": "below_60",
    "gross_salary": 0.0,
    "basic_salary": 0.0,
    "hra_received": 0.0,
    "annual_rent_paid": 0.0,
    "is_metro_city": True,
    "is_salaried": True,
    "other_income": 0.0,
    "deduction_80c": 0.0,
    "deduction_80ccd_1b": 0.0,
    "deduction_80d_self": 0.0,
    "deduction_80d_parents": 0.0,
    "deduction_24b_home_loan": 0.0,
}


def parse_csv_statement(file_bytes: bytes, filename: str) -> dict:
    """Parses a salary/tax summary CSV using pandas and maps standard columns to tax inputs."""
    df = pd.read_csv(io.BytesIO(file_bytes))
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    result = DEFAULT_EXTRACTED_FIELDS.copy()
    result["scenario_name"] = f"CSV Import ({filename})"

    if len(df) == 0:
        return result

    row = df.iloc[0]

    column_aliases = {
        "gross_salary": ["gross_salary", "salary", "ctc", "total_salary"],
        "basic_salary": ["basic_salary", "basic", "basic_pay"],
        "hra_received": ["hra_received", "hra", "house_rent_allowance"],
        "annual_rent_paid": ["annual_rent_paid", "rent_paid", "rent"],
        "other_income": ["other_income", "interest_income", "other"],
        "deduction_80c": ["deduction_80c", "80c", "sec_80c", "ppf_elss_epf"],
        "deduction_80ccd_1b": ["deduction_80ccd_1b", "80ccd_1b", "nps", "80ccd"],
        "deduction_80d_self": ["deduction_80d_self", "80d_self", "health_insurance"],
        "deduction_80d_parents": ["deduction_80d_parents", "80d_parents", "parents_health"],
        "deduction_24b_home_loan": ["deduction_24b_home_loan", "24b", "home_loan_interest"],
    }

    for target_field, aliases in column_aliases.items():
        for alias in aliases:
            if alias in df.columns and pd.notna(row[alias]):
                try:
                    result[target_field] = float(str(row[alias]).replace(",", "").replace("₹", "").strip())
                except ValueError:
                    pass
                break

    return result


def parse_form16_pdf(file_bytes: bytes, filename: str) -> dict:
    """Extracts text from a Form-16 / Payslip PDF via pypdf and extracts structured fields with Gemini."""
    reader = PdfReader(io.BytesIO(file_bytes))
    extracted_pages = []
    for page in reader.pages[:6]:
        text = page.extract_text()
        if text:
            extracted_pages.append(text)

    full_text = "\n".join(extracted_pages).strip()
    if not full_text:
        raise ValueError("No readable text found in PDF. Please upload a text-based Form-16 PDF or CSV.")

    prompt = f"""Extract Indian Income Tax details from the following Form-16 / Salary Certificate text.
Return ONLY a valid JSON object with these exact keys (use 0 if a value is not mentioned):
- scenario_name (string, e.g. "Form-16 Import ({filename})")
- age_bracket (one of: "below_60", "60_to_80", "above_80")
- gross_salary (number, annual gross salary in INR)
- basic_salary (number, annual basic salary in INR; if not explicitly split, estimate 40% of gross_salary)
- hra_received (number, annual House Rent Allowance received in INR)
- annual_rent_paid (number, annual rent paid if declared in Form-16, else 0)
- is_metro_city (boolean, default true)
- is_salaried (boolean, default true)
- other_income (number, income from other sources / savings interest in INR)
- deduction_80c (number, Section 80C total in INR)
- deduction_80ccd_1b (number, Section 80CCD(1B) NPS contribution in INR)
- deduction_80d_self (number, Section 80D self/family medical insurance in INR)
- deduction_80d_parents (number, Section 80D parents medical insurance in INR)
- deduction_24b_home_loan (number, Section 24(b) home loan interest in INR)

Document Text:
{full_text[:12000]}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.1,
        },
    )

    parsed_json = json.loads(response.text)
    result = DEFAULT_EXTRACTED_FIELDS.copy()
    result.update({k: v for k, v in parsed_json.items() if k in result and v is not None})
    return result
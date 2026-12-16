# AI Personal Tax & Wealth Co-Pilot (India)

A full-stack FinTech and GenAI application that compares Indian Income Tax liability under the **Old vs. New Tax Regimes (FY 2026-27)**, persists user tax scenarios in **MySQL**, and provides personalized, citation-backed tax optimization advice using **Retrieval-Augmented Generation (RAG)** powered by **Google Gemini**.

## Architecture & Tech Stack
* **Frontend:** React (Vite), Bootstrap 5, Axios
* **Backend:** Python, FastAPI, Pydantic, SQLAlchemy ORM
* **Database:** MySQL (`tax_records` persistence for scenarios & history)
* **GenAI / RAG Engine:** Google GenAI SDK (`gemini-3.5-flash-lite` + `gemini-embedding-001`), pure-Python/NumPy cosine-similarity vector store grounded in Indian Income Tax Act sections (`115BAC`, `80C`, `80CCD(1B)`, `80D`, `24(b)`, `10(13A)`, `87A`)

## Key Features
1. **Deterministic Tax Engine:** Computes exact slab-wise tax, HRA exemption (`min` of 3 statutory conditions), capped deductions, Section 87A rebate, and 4% Health & Education Cess across both regimes.
2. **MySQL Scenario Persistence:** Save, view, switch, and delete multiple salary/deduction scenarios.
3. **Context-Aware RAG Co-Pilot:** Combines vector-retrieved Income Tax rules with the user's active MySQL tax record (`unused 80C/NPS headroom`, `effective tax rate`, `regime savings`) to give personalized, grounded answers with source citations.

## Local Setup

### 1. Backend (FastAPI + MySQL + Gemini)
```bash
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt

1. Backend:

Create a .env file inside backend/ using backend/.env.example:
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/tax_copilot_db
GEMINI_API_KEY=your_gemini_api_key

Run the API server :
python -m uvicorn app.main:app --reload

2. Frontend (React + Vite)
cd frontend
npm install
npm run dev
import os
import json
from pathlib import Path
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_FILE = BASE_DIR / "knowledge_base" / "indian_income_tax_rules.md"
VECTOR_STORE_FILE = BASE_DIR / "vector_store.json"

CANDIDATE_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
]


def _get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
    )
    return response.embeddings[0].values


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def initialize_knowledge_base() -> list[dict]:
    """Loads cached vector embeddings from JSON, or builds them from the markdown knowledge base."""
    if VECTOR_STORE_FILE.exists():
        return json.loads(VECTOR_STORE_FILE.read_text(encoding="utf-8"))

    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(f"Knowledge base file missing at {KNOWLEDGE_FILE}")

    raw_text = KNOWLEDGE_FILE.read_text(encoding="utf-8")
    sections = [sec.strip() for sec in raw_text.split("\n## ") if sec.strip()]

    vector_records = []
    for idx, section in enumerate(sections):
        chunk_text = section if section.startswith("#") else f"## {section}"
        embedding = _get_embedding(chunk_text)
        vector_records.append(
            {
                "id": f"tax_rule_{idx}",
                "text": chunk_text,
                "embedding": embedding,
                "source": "indian_income_tax_rules.md",
            }
        )

    VECTOR_STORE_FILE.write_text(json.dumps(vector_records), encoding="utf-8")
    return vector_records


def ask_tax_copilot(question: str, user_tax_context: str | None = None) -> dict:
    vector_records = initialize_knowledge_base()

    # 1. Embed user question and rank chunks by cosine similarity
    query_embedding = _get_embedding(question)
    scored_chunks = [
        (_cosine_similarity(query_embedding, item["embedding"]), item["text"])
        for item in vector_records
    ]
    scored_chunks.sort(key=lambda x: x[0], reverse=True)

    # Pick top 3 most relevant chunks
    retrieved_docs = [text for _, text in scored_chunks[:3]]
    context_rules = "\n\n---\n\n".join(retrieved_docs)

    # 2. Generate grounded answer using Gemini with automatic 503/429 model fallback
    system_instruction = (
        "You are an AI Personal Tax & Wealth Co-Pilot for Indian taxpayers. "
        "Answer questions accurately using ONLY the provided Indian Income Tax Reference rules "
        "and the user's saved tax profile (if provided). Cite specific Income Tax sections "
        "(e.g., Section 80C, Section 115BAC, Section 87A) when relevant. "
        "Format currency in Indian Rupees (₹). Keep answers clear, structured, and practical. "
        "If a rule is not covered in the reference context, state that clearly instead of guessing."
    )

    prompt = f"""### Retrieved Indian Income Tax Rules:
{context_rules}

### User's Saved Tax Profile (from MySQL):
{user_tax_context if user_tax_context else "No specific user tax calculation selected yet. Give general guidance based on the rules above."}

### User Question:
{question}
"""

    response = None
    last_error = None

    for model_name in CANDIDATE_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "system_instruction": system_instruction,
                    "temperature": 0.2,
                },
            )
            break
        except Exception as e:
            last_error = e
            error_msg = str(e)
            if "503" in error_msg or "UNAVAILABLE" in error_msg or "429" in error_msg or "NOT_FOUND" in error_msg:
                continue
            raise

    if response is None:
        raise last_error

    return {
        "answer": response.text,
        "sources_used": [doc.splitlines()[0].replace("#", "").strip() for doc in retrieved_docs],
    }
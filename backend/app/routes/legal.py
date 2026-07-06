from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from ..ai_module.rag_agent import answer_query, generate_complaint_pdf_from_query

router = APIRouter(prefix="/legal", tags=["Legal Agent"])

class QueryInput(BaseModel):
    query: str

@router.post("/ask")
async def ask_legal_agent(input: QueryInput):
    q = (input.query or "").strip()
    if not q:
        raise HTTPException(status_code=400, detail="query is required")
    try:
        return answer_query(q)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"agent_error: {e}")

# ---- Complaint PDF (fills user details) ----
class ComplaintInput(BaseModel):
    query: str = Field(..., description="User's situation in natural language")
    full_name: Optional[str] = "<FULL_NAME>"
    address: Optional[str] = "<ADDRESS>"
    phone: Optional[str] = "<PHONE>"
    station_name: Optional[str] = "<STATION_NAME>"
    city: Optional[str] = "<CITY>"
    pin: Optional[str] = "<PIN>"
    date: Optional[str] = None          # e.g., 25-10-2025; if None, auto-fills today's date
    incident_date: Optional[str] = "<INCIDENT_DATE>"
    details: Optional[str] = "<DETAILS>"
    subject: Optional[str] = "Police Complaint regarding offence under applicable sections"

@router.post("/complaint")
async def generate_complaint_pdf(body: ComplaintInput):
    q = (body.query or "").strip()
    if not q:
        raise HTTPException(status_code=400, detail="query is required")

    try:
        user = body.model_dump()
        user.pop("query", None)
        return generate_complaint_pdf_from_query(q, user)  # {draft_text, draft_pdf}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"complaint_error: {e}")
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any
import os

from ..utils.doc_generator import generate_bail_application, generate_complaint_pdf_from_template

router = APIRouter(prefix="/documents", tags=["Documents"])

class BailDetails(BaseModel):
    client_name: str
    case_number: str
    lawyer_name: str
    court_name: str
    additional_info: str = ""

@router.post("/bail", summary="Generate a bail application document (DOCX)")
async def create_bail_doc(details: BailDetails):
    try:
        file_path = generate_bail_application(details.dict())
        return {"message": "Document generated successfully", "file": file_path}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate document: {str(e)}"
        )

class ComplaintGenerateRequest(BaseModel):
    template: str = "generic"
    fields: Dict[str, Any] = {}

@router.post("/complaint/generate", summary="Generate a complaint PDF (template copy)")
async def generate_complaint(req: ComplaintGenerateRequest):
    try:
        doc_id, pdf_path = generate_complaint_pdf_from_template(req.template, req.fields)
        return {
            "message": "Complaint PDF generated successfully",
            "doc_id": doc_id,
            "download_url": f"/documents/download/{doc_id}",
            "file": pdf_path
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate complaint PDF: {str(e)}"
        )

@router.get("/download/{doc_id}", summary="Download generated PDF by doc_id")
async def download_doc(doc_id: str):
    base_app_dir = os.path.dirname(os.path.dirname(__file__))  # .../app
    generated_dir = os.path.join(base_app_dir, "generated_docs")
    pdf_path = os.path.join(generated_dir, f"{doc_id}.pdf")

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="Document not found")

    return FileResponse(pdf_path, media_type="application/pdf", filename=f"{doc_id}.pdf")
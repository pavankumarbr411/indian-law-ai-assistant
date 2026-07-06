import os
import shutil
import secrets
from datetime import date, datetime
from typing import Tuple, Dict, Any

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Base app dir: backend/app
BASE_APP_DIR = os.path.dirname(os.path.dirname(__file__))
OUTPUT_DIR = os.path.join(BASE_APP_DIR, "generated_docs")
TEMPLATE_DIR = os.path.join(BASE_APP_DIR, "static", "template")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def _find_template_file(base_name: str) -> str:
    """
    Tries to find a template PDF in TEMPLATE_DIR by checking:
      - base_name
      - base_name + '.pdf'
    Returns full path if found, else raises FileNotFoundError.
    """
    candidates = [
        os.path.join(TEMPLATE_DIR, base_name),
        os.path.join(TEMPLATE_DIR, f"{base_name}.pdf"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(
        f"Template '{base_name}' not found in {TEMPLATE_DIR}. "
        f"Tried: {', '.join(candidates)}"
    )

# ------------------------
# Bail DOCX generator (matches BailDetails)
# ------------------------
def generate_bail_application(data: dict) -> str:
    doc = Document()

    court_name = data.get("court_name", "COURT OF ____________")
    client_name = data.get("client_name", "___")
    case_number = data.get("case_number", "___")
    lawyer_name = data.get("lawyer_name", "___")
    additional_info = data.get("additional_info", "")

    p = doc.add_paragraph(court_name)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.runs[0]
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)

    doc.add_paragraph(f"Bail Application (Draft) - {date.today().strftime('%d-%m-%Y')}")
    doc.add_paragraph(f"Case Number: {case_number}")
    doc.add_paragraph(f"Client/Applicant: {client_name}")
    doc.add_paragraph(f"Advocate: {lawyer_name}")

    doc.add_paragraph("APPLICATION FOR BAIL UNDER SECTION 439 Cr.P.C.", style="Heading 2")
    doc.add_paragraph("The applicant most respectfully submits as under:")
    doc.add_paragraph("1. That the applicant has been arrayed as an accused in the above case.")
    doc.add_paragraph("2. That the applicant undertakes to cooperate with the investigation/trial.")
    doc.add_paragraph("3. That the applicant is ready to furnish surety as directed by this Hon’ble Court.")

    if additional_info.strip():
        doc.add_paragraph("Additional Information:", style="Heading 3")
        doc.add_paragraph(additional_info.strip())

    filename = f"Bail_Application_{date.today().strftime('%Y%m%d')}.docx"
    filepath = os.path.join(OUTPUT_DIR, filename)
    doc.save(filepath)
    return filepath

# ------------------------
# Complaint PDF generator (MVP: copy existing template)
# ------------------------
def generate_complaint_pdf_from_template(template: str, fields: Dict[str, Any]) -> Tuple[str, str]:
    """
    MVP: copies an existing complaint template PDF to generated_docs/{doc_id}.pdf
    'fields' is accepted for future use but not required for template-copy MVP.
    """
    template_map = {
        "498": "complaint_498",
        "theft_378": "complaint_theft_378",
        "trespass_441": "complaint_trespass_441",
        "generic": "complaint_generic",
    }

    base_name = template_map.get(template, "complaint_generic")
    src_path = _find_template_file(base_name)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    doc_id = f"CMP_{ts}_{secrets.token_hex(2)}"
    out_path = os.path.join(OUTPUT_DIR, f"{doc_id}.pdf")

    shutil.copyfile(src_path, out_path)
    return doc_id, out_path
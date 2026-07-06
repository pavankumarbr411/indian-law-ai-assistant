import os, json, datetime
import numpy as np
from pathlib import Path
from typing import List, Tuple, Dict, Any
from openai import OpenAI

# PDF generation
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth

# ---------- Paths / Config ----------
BASE_DIR  = Path(__file__).resolve().parent
DATA_DIR  = BASE_DIR.parent / "data"
CACHE_DIR = BASE_DIR / "_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

LAWS_FILES  = [DATA_DIR / "ipc.json", DATA_DIR / "crpc.json"]
CASES_FILE  = DATA_DIR / "cases.json"
EMB_CACHE   = CACHE_DIR / "embeddings.npz"

EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL  = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ---------- Data loading / embeddings ----------
def _load_json(p: Path):
    return json.load(open(p, "r", encoding="utf-8")) if p.exists() else []

def _embed(client: OpenAI, texts: List[str]) -> np.ndarray:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = [d.embedding for d in resp.data]
    return np.array(vecs, dtype=np.float32)

def _cos_scores(mat: np.ndarray, q: np.ndarray) -> np.ndarray:
    denom = (np.linalg.norm(mat, axis=1) * (np.linalg.norm(q) + 1e-9)) + 1e-9
    return (mat @ q) / denom

def _ensure_store():
    laws = []
    for f in LAWS_FILES:
        laws.extend(_load_json(f))
    cases = _load_json(CASES_FILE)

    if EMB_CACHE.exists():
        data = np.load(EMB_CACHE, allow_pickle=True)
        return laws, cases, data["law_vecs"], data["case_vecs"]

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    client = OpenAI(api_key=api_key)

    law_texts  = [f"{x.get('code','')} {x.get('section','')} {x.get('title','')} - {(x.get('summary') or x.get('text',''))}" for x in laws]
    case_texts = [f"{x.get('name','')} {x.get('year','')} {x.get('court','')} - {x.get('summary','')}" for x in cases]

    law_vecs  = _embed(client, law_texts)  if law_texts  else np.zeros((0,1536), dtype=np.float32)
    case_vecs = _embed(client, case_texts) if case_texts else np.zeros((0,1536), dtype=np.float32)

    np.savez_compressed(EMB_CACHE, law_vecs=law_vecs, case_vecs=case_vecs)
    return laws, cases, law_vecs, case_vecs

def _search(vecs: np.ndarray, qvec: np.ndarray, k: int) -> List[Tuple[int,float]]:
    if vecs.shape[0] == 0:
        return []
    sims = _cos_scores(vecs, qvec)
    idxs = np.argsort(-sims)[:k]
    return [(int(i), float(sims[i])) for i in idxs]

# ---------- Complaint intent & templates ----------
def _wants_complaint(q: str) -> bool:
    ql = q.lower()
    triggers = ["complaint", "file fir", "lodge fir", "draft", "police report", "register case", "petition"]
    return any(t in ql for t in triggers)

SECTION_TEMPLATE_MAP = {
    ("IPC", "498A"): {
        "label": "Complaint – IPC 498A",
        "file": "complaint_498A.pdf",
        "steps": [
            "Prepare an incident timeline with dates and witnesses.",
            "File an FIR at the nearest police station; collect the FIR/CSR number.",
            "If refused, approach the SP or file a private complaint before the Magistrate.",
            "Preserve medical reports, call logs, messages."
        ]
    },
    ("IPC", "441"): {
        "label": "Complaint – Criminal Trespass (IPC 441)",
        "file": "complaint_trespass_441.pdf",
        "steps": [
            "Record date/time of entry and any damage/threats.",
            "File a written complaint at the jurisdictional police station.",
            "Attach possession/ownership proof and any CCTV/photos.",
            "Obtain acknowledgment copy and diarize follow-up."
        ]
    },
    ("IPC", "378"): {
        "label": "Complaint – Theft (IPC 378)",
        "file": "complaint_theft_378.pdf",
        "steps": [
            "List stolen items with values and identifiers (IMEI/serial).",
            "File FIR; obtain the FIR number.",
            "Provide CCTV/location clues; preserve chats/calls.",
            "Track investigation updates; request copy of final report."
        ]
    }
}

def _attach_complaint_bundle(selected_laws, base_url="/static/templates/"):
    steps, templates = [], []
    for law in selected_laws:
        key = (law.get("code"), str(law.get("section")))
        meta = SECTION_TEMPLATE_MAP.get(key)
        if meta:
            steps.extend(meta["steps"])
            templates.append({
                "label": meta["label"],
                "format": "pdf",
                "url": f"{base_url}{meta['file']}"
            })
    if not templates:
        templates.append({
            "label": "Generic Police Complaint Draft",
            "format": "pdf",
            "url": f"{base_url}complaint_generic.pdf"
        })
    return steps, templates

# ---------- Drafting and PDF helpers ----------
def _make_complaint_prompt(query: str, law_ctx):
    law_lines = []
    for it,_ in law_ctx[:2]:
        law_lines.append(f"{it.get('code')} {it.get('section')} - {it.get('title')}")
    law_bits = "; ".join(law_lines) or "relevant sections of law"

    return f"""Draft a concise, formal police complaint letter for India based on the user's situation.

Include:
- Date (<DATE>), To (Station House Officer), Station name (<STATION_NAME>), City (<CITY>) and PIN (<PIN>)
- Subject line using <SUBJECT>
- Complainant details: <FULL_NAME>, <ADDRESS>, <PHONE>
- Facts in brief: a clear chronology (<DETAILS>) with <INCIDENT_DATE> where relevant
- Applicable sections: {law_bits}
- Prayer: register FIR and take necessary action
- Enclosures: ID proof, evidence list (placeholders)
- Signature block with <FULL_NAME>

Use placeholders exactly as shown.

User’s description:
{query}

Output only the finalized complaint text, no explanations.
"""

def _is_placeholder_value(v: Any) -> bool:
    """Treat empty / None / '<...>' as placeholder values."""
    if v is None:
        return True
    if isinstance(v, str):
        s = v.strip()
        if s == "":
            return True
        if s.startswith("<") and s.endswith(">") and len(s) > 2:
            return True
    return False


def _fill_placeholders(text: str, user: dict) -> str:
    defaults = {
        "full_name": "<FULL_NAME>",
        "address": "<ADDRESS>",
        "phone": "<PHONE>",
        "station_name": "<STATION_NAME>",
        "city": "<CITY>",
        "pin": "<PIN>",
        "date": datetime.datetime.now().strftime("%d-%m-%Y"),
        "incident_date": "<INCIDENT_DATE>",
        "details": "<DETAILS>",
        "subject": "Police Complaint regarding offence under applicable sections",
    }

    user = user or {}

    # Subject: prefer user subject if meaningful
    if not _is_placeholder_value(user.get("subject")):
        defaults["subject"] = user.get("subject").strip()

    # Date: if user gives date, use it; else default to today
    if not _is_placeholder_value(user.get("date")):
        defaults["date"] = str(user.get("date")).strip()

    # Fill other fields if user provided real values
    for k in ["full_name", "address", "phone", "station_name", "city", "pin", "incident_date", "details"]:
        v = user.get(k)
        if not _is_placeholder_value(v):
            defaults[k] = str(v).strip()

    replacements = {
        "<FULL_NAME>": defaults["full_name"],
        "<ADDRESS>": defaults["address"],
        "<PHONE>": defaults["phone"],
        "<STATION_NAME>": defaults["station_name"],
        "<CITY>": defaults["city"],
        "<PIN>": defaults["pin"],
        "<DATE>": defaults["date"],
        "<INCIDENT_DATE>": defaults["incident_date"],
        "<DETAILS>": defaults["details"],
        "<SUBJECT>": defaults["subject"],
    }

    for k, v in replacements.items():
        text = text.replace(k, str(v))

    return text

def _draw_footer(canvas, doc):
    canvas.saveState()

    left = "Generated by AI Legal Assistant"
    right = f"Page {doc.page}"
    disclaimer = "Educational drafting assistance only — verify before submission."

    canvas.setFont("Helvetica", 8)

    y = 12 * mm  # distance from bottom

    canvas.drawString(doc.leftMargin, y, left)

    w = stringWidth(right, "Helvetica", 8)
    canvas.drawString(doc.pagesize[0] - doc.rightMargin - w, y, right)

    canvas.setFont("Helvetica-Oblique", 7)
    canvas.drawString(doc.leftMargin, y - 4 * mm, disclaimer)

    canvas.restoreState()


def _generate_complaint_pdf(draft_text: str) -> str:
    """Generate PDF and return URL path /generated_docs/<file>.pdf"""
    filename = f"complaint_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    out_dir = BASE_DIR.parent / "generated_docs"
    out_dir.mkdir(exist_ok=True, parents=True)
    filepath = out_dir / filename

    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    normal.fontName = "Times-Roman"
    normal.fontSize = 11
    normal.leading = 14

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=60,  # extra space for footer
    )

    story = []
    for line in draft_text.splitlines():
        clean = line.strip()
        story.append(Paragraph(clean if clean else "&nbsp;", normal))
        story.append(Spacer(1, 8))

    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    return f"/generated_docs/{filename}"


def generate_complaint_pdf_from_query(query: str, user: dict) -> dict:
    """Full flow: retrieve → draft (with placeholders) → fill → PDF."""
    laws, cases, law_vecs, case_vecs = _ensure_store()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    client = OpenAI(api_key=api_key)

    # retrieval for drafting
    qvec = _embed(client, [query])[0]
    top_laws  = _search(law_vecs,  qvec, 3)
    law_ctx   = [(laws[i], s) for i,s in top_laws]

    draft_prompt = _make_complaint_prompt(query, law_ctx)
    chat = client.chat.completions.create(
        model=CHAT_MODEL, temperature=0.2,
        messages=[
            {"role":"system","content":"You are a precise legal drafting assistant for Indian police complaints."},
            {"role":"user","content": draft_prompt}
        ]
    )
    raw_text = chat.choices[0].message.content.strip()
    filled_text = _fill_placeholders(raw_text, user)
    pdf_url = _generate_complaint_pdf(filled_text)
    return {"draft_text": filled_text, "draft_pdf": pdf_url}

# ---------- Main Q&A ----------
def answer_query(query: str) -> Dict[str, Any]:
    laws, cases, law_vecs, case_vecs = _ensure_store()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    client = OpenAI(api_key=api_key)

    qvec = _embed(client, [query])[0]

    top_laws  = _search(law_vecs,  qvec, 3)
    top_cases = _search(case_vecs, qvec, 2)

    law_ctx  = [(laws[i], s)  for i,s in top_laws]
    case_ctx = [(cases[i], s) for i,s in top_cases]

    ctx_lines = []
    for it,_ in law_ctx:
        ctx_lines.append(f"LAW [{it.get('code')} {it.get('section')} - {it.get('title')}]: {it.get('summary') or it.get('text','')}")
    for it,_ in case_ctx:
        ctx_lines.append(f"CASE [{it.get('name')} {it.get('year')} {it.get('court')}]: {it.get('summary','')}")
    context = "\n---\n".join(ctx_lines[:6])

    sys_msg = (
        "You are an Indian legal information assistant. "
        "Answer using ONLY the provided context. "
        "If insufficient, say so briefly. "
        "Always append: 'This is educational information, not legal advice.'"
    )
    usr_msg = f"Question: {query}\n\nContext:\n{context}"

    chat = client.chat.completions.create(
        model=CHAT_MODEL, temperature=0.2,
        messages=[{"role": "system", "content": sys_msg},
                  {"role": "user",   "content": usr_msg}]
    )
    answer = chat.choices[0].message.content

    selected_laws = [{"code": it.get("code"), "section": it.get("section"), "title": it.get("title")} for it,_ in law_ctx]

    base_steps = [
        "Preserve all evidence (photos, messages, bills, medical records).",
        "Keep a diary of events with dates and names."
    ]

    next_steps, templates = [], []
    if _wants_complaint(query):
        comp_steps, comp_templates = _attach_complaint_bundle(selected_laws)
        next_steps = comp_steps + base_steps
        templates  = comp_templates
    else:
        next_steps = base_steps
        templates  = []

    citations = (
        [{"type":"law","code":it.get("code"),"section":it.get("section"),"title":it.get("title")} for it,_ in law_ctx] +
        [{"type":"case","name":it.get("name"),"cite":(it.get('citations') or [''])[0] if it.get('citations') else ""} for it,_ in case_ctx]
    )

    conf = float(np.mean([s for _,s in top_laws + top_cases])) if (top_laws or top_cases) else 0.0

    return {
        "answer": answer,
        "citations": citations,
        "next_steps": next_steps,
        "templates": templates,
        "retrieval": {
            "chunks": (
                [{"source_id": f"law:{it.get('code')}:{it.get('section')}", "score": s} for it,s in law_ctx] +
                [{"source_id": f"case:{it.get('name')}", "score": s} for it,s in case_ctx]
            ),
            "confidence": round(conf, 3)
        },
        "disclaimer": "This is educational information, not legal advice."
    }
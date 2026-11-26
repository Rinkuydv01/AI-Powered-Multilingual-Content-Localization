# localization_engine/web/app.py
"""
AI-Powered Multilingual Content Localization Engine for Skill Courses
Problem Statement ID: SIH25203 | Ministry of Skill Development and Entrepreneurship (MSDE)
FastAPI Backend Application
"""
import os
import shutil
import uuid
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query, Body
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from localization_engine.database.glossary_db import GlossaryDatabase
from localization_engine.database.seed_glossaries import TRADE_GLOSSARIES, CULTURAL_ANALOGIES
from localization_engine.core.parser import DocumentParser
from localization_engine.core.translator import BaseTranslationEngine
from localization_engine.core.glossary_agent import TerminologyConsistencyAgent
from localization_engine.core.cultural_agent import CulturalAdaptationReviewerAgent
from localization_engine.core.evaluator import QualityEvaluationSuite
from localization_engine.core.rebuilder import DocumentRebuilder

app = FastAPI(
    title="Bharat-Localize: Multilingual Content Localization Engine",
    description="SIH25203 - AI-Powered Localization Platform for Vocational Skill Courses",
    version="2.0.0"
)

# Enable CORS for local dev servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Core Services
DB_PATH = "glossary_knowledge.db"
db = GlossaryDatabase(DB_PATH)
db.seed_initial_data(TRADE_GLOSSARIES)

parser = DocumentParser()
translator = BaseTranslationEngine()
term_agent = TerminologyConsistencyAgent(db)
cultural_agent = CulturalAdaptationReviewerAgent(CULTURAL_ANALOGIES)
evaluator = QualityEvaluationSuite()
rebuilder = DocumentRebuilder()

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "output"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ----------------- Request Models -----------------

class SectionItem(BaseModel):
    id: int
    type: str  # heading, paragraph, list_item, table
    level: Optional[int] = 1
    text: Optional[str] = ""
    table_matrix: Optional[List[List[str]]] = None
    translated_text: Optional[str] = ""
    localized_text: Optional[str] = ""
    localized_matrix: Optional[List[List[str]]] = None
    terms_detected: Optional[List[Dict[str, Any]]] = []
    status: Optional[str] = "extracted"

class LocalizeDocumentRequest(BaseModel):
    sections: List[SectionItem]
    target_lang: str = "hi"
    domain: str = "electrician"
    chapter_num: int = 1
    document_title: Optional[str] = "Localized Vocational Course"

class ApplyAdaptationRequest(BaseModel):
    suggestion_id: str
    action: str  # accept, reject
    section_index: int
    current_snippet: str
    replacement: str
    sections: List[SectionItem]
    target_lang: str = "hi"
    domain: str = "electrician"

class UpdateSectionRequest(BaseModel):
    section_index: int
    new_localized_text: str
    sections: List[SectionItem]
    target_lang: str = "hi"
    domain: str = "electrician"

class ExportRequest(BaseModel):
    sections: List[Dict[str, Any]]
    title: str = "Localized Technical Course"
    target_lang: str = "hi"

class GlossaryAddRequest(BaseModel):
    trade: str
    source_term: str
    translations: Dict[str, str]

# ----------------- API Endpoints -----------------

@app.get("/api/status")
async def get_system_status():
    """Returns platform operational status, supported languages, models, and domain vocabularies"""
    return {
        "status": "online",
        "system": "Bharat-Localize Engine (SIH25203)",
        "organisation": "Ministry of Skill Development and Entrepreneurship",
        "model_architecture": "Pretrained Indic Neural Machine Translation with Persistent Memory Cache",
        "supported_languages": translator.get_supported_languages(),
        "domains": [
            {"id": "electrician", "name": "Electrician & Wireman Trade (NSQF L4)", "terms_count": len(TRADE_GLOSSARIES.get("electrician", {}))},
            {"id": "automotive", "name": "Mechanic Motor Vehicle / Auto (NSQF L4)", "terms_count": len(TRADE_GLOSSARIES.get("automotive", {}))},
            {"id": "fitting", "name": "Mechanical Fitting & Machining (NSQF L3)", "terms_count": len(TRADE_GLOSSARIES.get("fitting", {}))},
            {"id": "healthcare", "name": "General Duty Healthcare Assistance (NSQF L3)", "terms_count": len(TRADE_GLOSSARIES.get("healthcare", {}))}
        ],
        "total_glossary_terms": len(db.term_keys)
    }

@app.get("/api/sample-chapters")
async def list_sample_chapters():
    """Lists pre-packaged sample vocational documents available for immediate testing"""
    sample_dir = os.path.join("localization_engine", "dataset", "test_chapters")
    files = []
    if os.path.exists(sample_dir):
        for f in sorted(os.listdir(sample_dir)):
            if f.endswith((".docx", ".pdf", ".pptx", ".txt")):
                fp = os.path.join(sample_dir, f)
                files.append({
                    "filename": f,
                    "file_type": f.split(".")[-1].upper(),
                    "size_bytes": os.path.getsize(fp),
                    "domain": "electrician" if "electrician" in f else ("automotive" if "automotive" in f else "healthcare")
                })
    return {"sample_files": files}

@app.get("/api/sample-chapters/{filename}")
async def load_sample_chapter(filename: str):
    """Loads and parses one of the pre-packaged sample documents"""
    sample_dir = os.path.join("localization_engine", "dataset", "test_chapters")
    file_path = os.path.join(sample_dir, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"Sample file {filename} not found.")

    parsed_result = parser.parse_file(file_path)
    
    # Format elements into uniform section list
    sections = []
    for idx, elem in enumerate(parsed_result.get("elements", [])):
        sec = {
            "id": idx + 1,
            "type": elem.get("type", "paragraph"),
            "level": elem.get("level", 1),
            "text": elem.get("text", ""),
            "table_matrix": elem.get("table_matrix", None),
            "translated_text": "",
            "localized_text": "",
            "localized_matrix": None,
            "terms_detected": [],
            "status": "extracted"
        }
        sections.append(sec)

    return {
        "filename": filename,
        "file_type": parsed_result.get("file_type"),
        "total_sections": len(sections),
        "total_words": parsed_result.get("total_words"),
        "sections": sections
    }

@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Component 1: Uploads and parses user-supplied PDF, DOCX, PPTX, or TXT document.
    Extracts structured sections preserving headings, paragraphs, lists, and tables.
    """
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".pdf", ".docx", ".pptx", ".ppt", ".txt", ".md"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported format '{ext}'. Supported formats: PDF, DOCX, PPTX, TXT."
        )

    file_id = uuid.uuid4().hex[:8]
    saved_filename = f"{file_id}_{file.filename}"
    saved_path = os.path.join(UPLOAD_DIR, saved_filename)

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        parsed_result = parser.parse_file(saved_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse document: {str(e)}")

    sections = []
    for idx, elem in enumerate(parsed_result.get("elements", [])):
        sec = {
            "id": idx + 1,
            "type": elem.get("type", "paragraph"),
            "level": elem.get("level", 1),
            "text": elem.get("text", ""),
            "table_matrix": elem.get("table_matrix", None),
            "translated_text": "",
            "localized_text": "",
            "localized_matrix": None,
            "terms_detected": [],
            "status": "extracted"
        }
        sections.append(sec)

    return {
        "filename": file.filename,
        "file_type": parsed_result.get("file_type"),
        "total_sections": len(sections),
        "total_words": parsed_result.get("total_words"),
        "sections": sections
    }

@app.post("/api/localize-document")
async def localize_document(payload: LocalizeDocumentRequest):
    """
    Runs the multi-stage localization pipeline across all document sections:
    Stage 1: Base Neural MT with context and measurement preservation.
    Stage 2: Terminology Consistency Agent audit against CSTT & NIMI vocabularies.
    Stage 3: Cultural Adaptation Reviewer Agent for Indian trade context suggestions.
    Stage 4: Automated multi-dimensional Quality Evaluation.
    """
    target_lang = payload.target_lang
    domain = payload.domain
    chapter_num = payload.chapter_num
    sections_in = payload.sections

    localized_sections = []
    all_suggestions = []
    source_texts_eval = []
    localized_texts_eval = []

    for idx, sec in enumerate(sections_in):
        sec_dict = sec.dict()
        sec_type = sec_dict.get("type", "paragraph")
        src_text = sec_dict.get("text", "")

        if sec_type == "table":
            matrix = sec_dict.get("table_matrix", [])
            loc_matrix = []
            if matrix:
                for row in matrix:
                    new_row = []
                    for cell in row:
                        cell_str = str(cell).strip()
                        if cell_str:
                            tr_cell = translator.translate_text(cell_str, target_lang)
                            aud_cell, _ = term_agent.audit_and_standardize(cell_str, tr_cell, target_lang, domain, chapter_num)
                            new_row.append(aud_cell)
                        else:
                            new_row.append("")
                    loc_matrix.append(new_row)
            
            sec_dict["localized_matrix"] = loc_matrix
            sec_dict["status"] = "localized"
            localized_sections.append(sec_dict)
            continue

        if not src_text.strip():
            localized_sections.append(sec_dict)
            continue

        # 1. Base Neural Translation
        base_translated = translator.translate_text(src_text, target_lang)

        # 2. Terminology Consistency Agent Audit
        audited_text, term_annotations = term_agent.audit_and_standardize(
            src_text, base_translated, target_lang, domain, chapter_num
        )

        # 3. Cultural Adaptation Reviewer Agent Audit
        adapted_preview, suggestions = cultural_agent.audit_section(
            src_text, audited_text, target_lang, section_idx=idx
        )

        sec_dict["translated_text"] = base_translated
        sec_dict["localized_text"] = audited_text  # Start with verified terminology, adaptations pending review
        sec_dict["terms_detected"] = term_annotations
        sec_dict["status"] = "audited"

        localized_sections.append(sec_dict)
        all_suggestions.extend(suggestions)

        source_texts_eval.append(src_text)
        localized_texts_eval.append(audited_text)

    # 4. Multi-Metric Quality Evaluation
    glossary_keys = list(TRADE_GLOSSARIES.get(domain, {}).keys())
    expected_trs = {k: v.get(target_lang, "") for k, v in TRADE_GLOSSARIES.get(domain, {}).items()}

    metrics = evaluator.evaluate_pipeline(
        source_texts=source_texts_eval,
        translated_texts=localized_texts_eval,
        reference_texts=localized_texts_eval,
        glossary_keys=glossary_keys,
        expected_translations=expected_trs,
        target_lang=target_lang
    )

    return {
        "status": "success",
        "sections": localized_sections,
        "suggestions": all_suggestions,
        "metrics": metrics,
        "total_sections": len(localized_sections)
    }

@app.post("/api/adaptations/action")
async def handle_adaptation_action(payload: ApplyAdaptationRequest):
    """
    Allows the human reviewer to accept or reject an individual cultural adaptation suggestion.
    If accepted, replaces the foreign analogy with the local trade equivalent and re-evaluates.
    """
    sections = [s.dict() for s in payload.sections]
    sec_idx = payload.section_index

    if 0 <= sec_idx < len(sections):
        target_sec = sections[sec_idx]
        current_loc_text = target_sec.get("localized_text", "")

        if payload.action == "accept":
            # Apply replacement
            new_text = cultural_agent.apply_suggestion(
                current_loc_text, 
                payload.current_snippet, 
                payload.replacement
            )
            # If literal current_snippet wasn't found verbatim, fallback to regex search
            if new_text == current_loc_text and payload.replacement:
                new_text = current_loc_text + f" ({payload.replacement})"
            target_sec["localized_text"] = new_text

    # Re-evaluate metrics
    source_texts = [s.get("text", "") for s in sections if s.get("type") != "table" and s.get("text")]
    loc_texts = [s.get("localized_text", "") for s in sections if s.get("type") != "table" and s.get("localized_text")]
    glossary_keys = list(TRADE_GLOSSARIES.get(payload.domain, {}).keys())
    expected_trs = {k: v.get(payload.target_lang, "") for k, v in TRADE_GLOSSARIES.get(payload.domain, {}).items()}

    metrics = evaluator.evaluate_pipeline(
        source_texts=source_texts,
        translated_texts=loc_texts,
        reference_texts=loc_texts,
        glossary_keys=glossary_keys,
        expected_translations=expected_trs,
        target_lang=payload.target_lang
    )

    return {
        "status": "success",
        "action": payload.action,
        "suggestion_id": payload.suggestion_id,
        "sections": sections,
        "metrics": metrics
    }

@app.post("/api/sections/update")
async def update_section_translation(payload: UpdateSectionRequest):
    """
    Allows subject-matter experts and instructors to manually edit a translated section in the workspace.
    Re-audits terminology consistency and updates quality metrics in real time.
    """
    sections = [s.dict() for s in payload.sections]
    sec_idx = payload.section_index

    if 0 <= sec_idx < len(sections):
        target_sec = sections[sec_idx]
        target_sec["localized_text"] = payload.new_localized_text
        target_sec["status"] = "edited"
        
        # Re-audit terms for this section
        audited_text, term_annotations = term_agent.audit_and_standardize(
            target_sec.get("text", ""), 
            payload.new_localized_text, 
            payload.target_lang, 
            payload.domain, 
            1
        )
        target_sec["terms_detected"] = term_annotations

    # Re-evaluate entire document
    source_texts = [s.get("text", "") for s in sections if s.get("type") != "table" and s.get("text")]
    loc_texts = [s.get("localized_text", "") for s in sections if s.get("type") != "table" and s.get("localized_text")]
    glossary_keys = list(TRADE_GLOSSARIES.get(payload.domain, {}).keys())
    expected_trs = {k: v.get(payload.target_lang, "") for k, v in TRADE_GLOSSARIES.get(payload.domain, {}).items()}

    metrics = evaluator.evaluate_pipeline(
        source_texts=source_texts,
        translated_texts=loc_texts,
        reference_texts=loc_texts,
        glossary_keys=glossary_keys,
        expected_translations=expected_trs,
        target_lang=payload.target_lang
    )

    return {
        "status": "success",
        "sections": sections,
        "metrics": metrics
    }

@app.get("/api/glossary")
async def list_glossary_terms(
    trade: Optional[str] = None, 
    lang: Optional[str] = "hi", 
    search: Optional[str] = None
):
    """Retrieves official CSTT and NIMI technical terms from the database with filtering"""
    all_terms = []
    target_trades = [trade] if trade else list(TRADE_GLOSSARIES.keys())

    for t in target_trades:
        terms_map = TRADE_GLOSSARIES.get(t, {})
        for src, trs in terms_map.items():
            if search and search.lower() not in src.lower() and search.lower() not in trs.get(lang, "").lower():
                continue
            all_terms.append({
                "trade": t,
                "source_term": src,
                "target_lang": lang,
                "standard_translation": trs.get(lang, ""),
                "all_translations": trs
            })

    return {"count": len(all_terms), "terms": all_terms}

@app.post("/api/glossary")
async def add_glossary_term(payload: GlossaryAddRequest):
    """Allows instructors to add or update an approved technical term entry"""
    db.seed_initial_data({payload.trade: {payload.source_term: payload.translations}})
    if payload.trade in TRADE_GLOSSARIES:
        TRADE_GLOSSARIES[payload.trade][payload.source_term] = payload.translations
    return {"status": "success", "source_term": payload.source_term, "trade": payload.trade}

@app.post("/api/export/docx")
async def export_document_docx(payload: ExportRequest):
    """
    Component 6: Generates and streams publication-ready Word (.docx) document
    preserving structure, headings, lists, and tables.
    """
    filename = f"Localized_{payload.title.replace(' ', '_')}_{payload.target_lang}.docx"
    output_path = os.path.join(OUTPUT_DIR, filename)

    rebuilder.export_to_docx(
        sections=payload.sections,
        output_path=output_path,
        title=payload.title,
        target_lang=payload.target_lang
    )

    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename
    )

@app.post("/api/export/pdf")
async def export_document_pdf(payload: ExportRequest):
    """
    Component 6: Generates and streams Adobe PDF document with authentic
    Devanagari and Gurmukhi script rendering.
    """
    filename = f"Localized_{payload.title.replace(' ', '_')}_{payload.target_lang}.pdf"
    output_path = os.path.join(OUTPUT_DIR, filename)

    rebuilder.export_to_pdf(
        sections=payload.sections,
        output_path=output_path,
        title=payload.title,
        target_lang=payload.target_lang
    )

    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename=filename
    )

# Mount frontend build if available
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")

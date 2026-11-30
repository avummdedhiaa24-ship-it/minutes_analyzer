import os
import shutil
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status, Response
from fastapi.responses import FileResponse, PlainTextResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.models import LegalDocument, LegalDocumentAnalysis, User
from app.schemas import (
    LegalDocumentResponse,
    LegalAnalysisResponse,
    LegalDocumentSummaryItem,
    LegalTranslateRequest
)
from app.services.legal_aid_service import rural_legal_aid_service, LEGAL_DISCLAIMER

router = APIRouter(prefix="/legal-aid", tags=["Rural Legal Aid Summarizer"])

LEGAL_UPLOAD_DIR = os.path.join(settings.UPLOAD_DIR, "legal_docs")
os.makedirs(LEGAL_UPLOAD_DIR, exist_ok=True)
LEGAL_AUDIO_DIR = os.path.join(settings.UPLOAD_DIR, "legal_audio")
os.makedirs(LEGAL_AUDIO_DIR, exist_ok=True)


@router.post("/upload", response_model=LegalDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_process_legal_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Ingest, OCR (if scanned), understand, classify, and evaluate legal urgency for a citizen legal document.
    Outputs plain language breakdown with DLSA legal aid guidance.
    """
    filename = file.filename or "uploaded_document.pdf"
    file_ext = os.path.splitext(filename)[1].lower()
    allowed_exts = [".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"]
    
    if file_ext not in allowed_exts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported format '{file_ext}'. Allowed formats: {allowed_exts}"
        )

    # Save to disk
    dest_path = os.path.join(LEGAL_UPLOAD_DIR, f"{int(os.times()[4] * 1000)}_{filename}")
    try:
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save uploaded file: {str(e)}"
        )

    # Process through pipeline
    try:
        pipeline_result = rural_legal_aid_service.process_document(
            file_path=dest_path,
            filename=filename,
            title=title or filename
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Legal document processing failed: {str(e)}"
        )

    doc_info = pipeline_result["document"]
    analysis_info = pipeline_result["analysis"]

    # Persist in DB
    db_doc = LegalDocument(
        title=doc_info["title"],
        filename=doc_info["filename"],
        file_path=doc_info["file_path"],
        file_size_bytes=doc_info["file_size_bytes"],
        file_hash_sha256=doc_info["file_hash_sha256"],
        mime_type=doc_info["mime_type"],
        page_count=doc_info["page_count"],
        is_scanned=doc_info["is_scanned"],
        ocr_applied=doc_info["ocr_applied"],
        raw_text=doc_info["raw_text"],
        page_level_text=doc_info["page_level_text"],
        status="completed"
    )
    db.add(db_doc)
    db.flush()

    db_analysis = LegalDocumentAnalysis(
        document_id=db_doc.id,
        document_category=analysis_info["document_category"],
        classification_confidence=analysis_info["classification_confidence"],
        case_number=analysis_info.get("case_number"),
        cnr_number=analysis_info.get("cnr_number"),
        court_name=analysis_info.get("court_name"),
        jurisdiction=analysis_info.get("jurisdiction"),
        parties=analysis_info.get("parties"),
        important_dates=analysis_info.get("important_dates"),
        hearing_date=analysis_info.get("hearing_date"),
        reply_deadline=analysis_info.get("reply_deadline"),
        days_remaining=analysis_info.get("days_remaining"),
        urgency_level=analysis_info["urgency_level"],
        urgency_score=analysis_info["urgency_score"],
        urgency_factors=analysis_info.get("urgency_factors"),
        urgency_explanation=analysis_info.get("urgency_explanation"),
        uncertainty_flags=analysis_info.get("uncertainty_flags"),
        key_obligations=analysis_info.get("key_obligations"),
        legal_terminology=analysis_info.get("legal_terminology"),
        relevant_acts_sections=analysis_info.get("relevant_acts_sections"),
        plain_language_summary=analysis_info.get("plain_language_summary"),
        simplified_key_points=analysis_info.get("simplified_key_points"),
        recommended_actions=analysis_info.get("recommended_actions"),
        dlsa_contact_info=analysis_info.get("dlsa_contact_info"),
        disclaimer=analysis_info.get("disclaimer", LEGAL_DISCLAIMER),
        processing_time_seconds=analysis_info.get("processing_time_seconds", 0.0)
    )
    db.add(db_analysis)
    db.commit()
    db.refresh(db_doc)

    return db_doc


@router.get("/documents", response_model=List[LegalDocumentSummaryItem])
def list_legal_documents(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """List all ingested and processed legal documents with high-level urgency indicators."""
    docs = db.query(LegalDocument).order_by(LegalDocument.created_at.desc()).offset(skip).limit(limit).all()
    
    summary_items = []
    for d in docs:
        cat = d.analysis.document_category if d.analysis else None
        urg = d.analysis.urgency_level if d.analysis else None
        score = d.analysis.urgency_score if d.analysis else None
        h_date = d.analysis.hearing_date if d.analysis else None
        days = d.analysis.days_remaining if d.analysis else None
        
        summary_items.append(LegalDocumentSummaryItem(
            id=d.id,
            title=d.title,
            filename=d.filename,
            mime_type=d.mime_type,
            page_count=d.page_count,
            is_scanned=d.is_scanned,
            status=d.status,
            created_at=d.created_at,
            document_category=cat,
            urgency_level=urg,
            urgency_score=score,
            hearing_date=h_date,
            days_remaining=days
        ))
    return summary_items


@router.get("/documents/{document_id}", response_model=LegalDocumentResponse)
def get_legal_document_detail(document_id: int, db: Session = Depends(get_db)):
    """Retrieve full document text, extracted metadata, glossary, plain-language summary, and next steps."""
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document not found")
    return doc


@router.post("/documents/{document_id}/translate")
def translate_document_analysis(
    document_id: int,
    req: LegalTranslateRequest,
    db: Session = Depends(get_db)
):
    """
    Translate plain-language summary, key points, and recommended actions into Hindi ('hi') or Marathi ('mr').
    """
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc or not doc.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document analysis not found")

    analysis_dict = {
        "plain_language_summary": doc.analysis.plain_language_summary,
        "recommended_actions": doc.analysis.recommended_actions,
        "simplified_key_points": doc.analysis.simplified_key_points
    }

    try:
        translation_res = rural_legal_aid_service.translate_analysis(analysis_dict, req.target_lang)
        # Store translation cache in analysis
        curr_trans = doc.analysis.translation_json or {}
        curr_trans[req.target_lang] = translation_res
        doc.analysis.translation_json = curr_trans
        db.commit()
        return translation_res
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/documents/{document_id}/narrate")
def narrate_document_summary(document_id: int, db: Session = Depends(get_db)):
    """
    Synthesize audio narration of the plain-language summary for low-literacy rural citizens.
    """
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc or not doc.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document analysis not found")

    text_to_speak = doc.analysis.plain_language_summary
    if not text_to_speak:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No summary text available to synthesize")

    # Add DLSA helpline in speech
    speech_content = f"{text_to_speak}. For free government legal assistance, call district legal services at 1 5 1 0 0."

    audio_filename = f"legal_narration_{doc.id}.mp3"
    audio_path = os.path.join(LEGAL_AUDIO_DIR, audio_filename)
    
    saved_path = rural_legal_aid_service.generate_narration(speech_content, audio_path)
    if not saved_path or not os.path.exists(saved_path):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Audio narration synthesis failed")

    doc.analysis.audio_narration_path = f"/api/v1/legal-aid/documents/{doc.id}/audio"
    db.commit()

    return {
        "status": "success",
        "audio_url": f"/api/v1/legal-aid/documents/{doc.id}/audio",
        "message": "Narration generated successfully"
    }


@router.get("/documents/{document_id}/audio")
def stream_document_audio(document_id: int, db: Session = Depends(get_db)):
    """Stream or download synthesized speech narration."""
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc or not doc.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document not found")

    audio_filename = f"legal_narration_{doc.id}.mp3"
    audio_path = os.path.join(LEGAL_AUDIO_DIR, audio_filename)
    if not os.path.exists(audio_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audio narration not yet generated")

    return FileResponse(audio_path, media_type="audio/mpeg", filename=audio_filename)


@router.get("/documents/{document_id}/export", response_class=PlainTextResponse)
def export_document_brief(document_id: int, db: Session = Depends(get_db)):
    """Export clean Markdown briefing card with legal breakdown, dates, and mandatory disclaimer."""
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc or not doc.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document not found")

    a = doc.analysis
    brief = f"""================================================================================
RURAL LEGAL AID SUMMARIZER — CITIZEN BRIEFING CARD
================================================================================
Document Title:     {doc.title}
Original Filename:  {doc.filename}
Document Category:  {a.document_category} (Confidence: {int(a.classification_confidence * 100)}%)
Urgency Level:      {a.urgency_level} (Score: {a.urgency_score}/100)
Case Number:        {a.case_number or 'Not identified in text'}
Court / Authority:  {a.court_name or 'Not identified in text'}
Hearing Date:       {a.hearing_date or 'None specified'}
Days Remaining:     {a.days_remaining if a.days_remaining is not None else 'N/A'}
SHA-256 Hash:       {doc.file_hash_sha256}

--------------------------------------------------------------------------------
1. PLAIN-LANGUAGE SUMMARY (5th-Grade Citizen Breakdown)
--------------------------------------------------------------------------------
{a.plain_language_summary}

--------------------------------------------------------------------------------
2. KEY POINTS TO UNDERSTAND
--------------------------------------------------------------------------------
"""
    for pt in (a.simplified_key_points or []):
        brief += f"• {pt}\n"

    brief += """
--------------------------------------------------------------------------------
3. RECOMMENDED NEXT STEPS (Action Checklist)
--------------------------------------------------------------------------------
"""
    for act in (a.recommended_actions or []):
        brief += f"[ ] {act}\n"

    if a.legal_terminology:
        brief += """
--------------------------------------------------------------------------------
4. LEGAL TERMS GLOSSARY
--------------------------------------------------------------------------------
"""
        for term, mean in a.legal_terminology.items():
            brief += f"• {term.upper()}: {mean}\n"

    dlsa = a.dlsa_contact_info or {}
    brief += f"""
--------------------------------------------------------------------------------
5. FREE GOVERNMENT LEGAL AID (NALSA / DLSA)
--------------------------------------------------------------------------------
National Legal Aid Helpline:  {dlsa.get('toll_free_helpline', '15100')} (Toll-Free, 24x7)
Organization:                 {dlsa.get('organization', 'District Legal Services Authority')}
Scheme Eligibility:           {dlsa.get('eligibility', 'Section 12 of Legal Services Authorities Act 1987')}
Website:                      {dlsa.get('website', 'https://nalsa.gov.in')}

--------------------------------------------------------------------------------
MANDATORY STATUTORY DISCLAIMER
--------------------------------------------------------------------------------
{a.disclaimer}
================================================================================
"""
    return Response(
        content=brief,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=legal_brief_{doc.id}.md"}
    )


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_legal_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a legal document and its associated analysis."""
    doc = db.query(LegalDocument).filter(LegalDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Legal document not found")

    # Clean up files
    if doc.file_path and os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except Exception:
            pass

    audio_path = os.path.join(LEGAL_AUDIO_DIR, f"legal_narration_{doc.id}.mp3")
    if os.path.exists(audio_path):
        try:
            os.remove(audio_path)
        except Exception:
            pass

    db.delete(doc)
    db.commit()
    return None

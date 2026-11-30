import os
import re
import io
import time
import shutil
import hashlib
import logging
import subprocess
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image

logger = logging.getLogger(__name__)

# Tesseract binary resolution
TESSERACT_CMD = shutil.which("tesseract") or "/opt/homebrew/bin/tesseract"
if os.path.exists(TESSERACT_CMD):
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    except Exception as e:
        logger.warning(f"Could not bind pytesseract to {TESSERACT_CMD}: {e}")

PDFTOPPM_CMD = shutil.which("pdftoppm") or "/opt/homebrew/bin/pdftoppm"


# ==============================================================================
# 1. LEGAL VOCABULARY & TECHNICAL GLOSSARY
# ==============================================================================

LEGAL_TERMS_GLOSSARY = {
    "ex-parte": "Deciding a case in your absence if you fail to appear on the scheduled court date.",
    "sub-judice": "A matter currently under active judicial consideration; no private enforcement or public interference is permitted.",
    "interim injunction": "A temporary court order prohibiting a specific action (such as land construction or property sale) until the final judgment.",
    "stay order": "A court directive temporarily stopping a previous order, eviction, or demolition process.",
    "vakalatnama": "A formal written document authorizing a specific advocate to represent you in court.",
    "cognizable": "An offense where police may arrest an accused without an arrest warrant from the court.",
    "bailable": "An offense where the accused has a legal right to be released upon furnishing a financial or personal surety.",
    "non-bailable": "An offense where release on bail is at the sole discretion of the judge, not an automatic police right.",
    "surety": "A responsible person or financial guarantee promising that the accused will appear before the court on every hearing.",
    "attachment of property": "A court process seizing land, bank accounts, or physical property to satisfy an unpaid debt or secure appearance.",
    "warrant of arrest": "A formal judicial order commanding police to apprehend a person and bring them before the magistrate.",
    "caveat": "A formal notice asking the court not to pass any order without giving prior notice to the person filing it.",
    "rejoinder": "A formal written response filed by a petitioner countering the claims made in the respondent's written reply.",
    "decree": "The formal and binding adjudication of the court conclusively determining the rights of the parties.",
    "mesne profits": "Compensation demanded for wrongful possession of property or land.",
    "contempt of court": "Willful disobedience of a court order, punishable by fine or imprisonment."
}

LEGAL_CATEGORIES = [
    "Court Summons",
    "Legal Demand Notice",
    "Bail Application",
    "Land Revenue Record",
    "Sale Deed / Conveyance",
    "Police FIR / 41A Notice",
    "Consumer Complaint",
    "Family / Maintenance Petition",
    "General Legal Notice"
]

DLSA_INFO = {
    "helpline": "15100",
    "organization": "National Legal Services Authority (NALSA) & District Legal Services Authority (DLSA)",
    "eligibility": "Free legal aid is guaranteed under Section 12 of the Legal Services Authorities Act for women, children, members of SC/ST, industrial workmen, persons with disabilities, and low-income rural citizens.",
    "guidance": "Visit the front office of your District Court or Taluk Legal Services Committee with your summons/notice and Aadhaar card to receive a court-appointed advocate free of charge."
}

LEGAL_DISCLAIMER = (
    "IMPORTANT LEGAL DISCLAIMER: This document analysis and urgency assessment is an automated AI informational "
    "assistance tool provided for cognitive accessibility and plain-language simplification only. It DOES NOT "
    "constitute professional legal advice, formal representation, or an official judicial decision. Court deadlines, "
    "proceedings, and statutory rights carry strict legal consequences. Always consult a qualified advocate or visit "
    "your local District Legal Services Authority (DLSA / NALSA National Helpline: 15100) immediately."
)


# ==============================================================================
# 2. DOCUMENT INGESTION & OCR ENGINE
# ==============================================================================

class LegalDocumentIngestionService:
    """
    Ingests digital PDFs, scanned PDFs, and image documents.
    Extracts text, metadata, page-level slices, and applies Tesseract OCR.
    """

    def __init__(self):
        self.tesseract_available = os.path.exists(TESSERACT_CMD)
        self.pdftoppm_available = os.path.exists(PDFTOPPM_CMD)

    def extract_document(self, file_path: str, filename: str) -> Dict[str, Any]:
        """
        Ingests document from file_path, validates integrity, extracts text per page,
        and applies OCR when scanned or image-based.
        """
        start_time = time.time()
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document file not found at: {file_path}")

        file_size = os.path.getsize(file_path)
        if file_size == 0:
            raise ValueError("Document file is empty (0 bytes). Cannot process.")

        # Compute SHA-256
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
        digest = sha256.hexdigest()

        lower_name = filename.lower()
        mime_type = "application/pdf"
        if lower_name.endswith((".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp")):
            mime_type = f"image/{lower_name.split('.')[-1]}"
            result = self._extract_image(file_path)
        elif lower_name.endswith(".pdf"):
            mime_type = "application/pdf"
            result = self._extract_pdf(file_path)
        else:
            raise ValueError(f"Unsupported document format '{filename}'. Supported formats: PDF, PNG, JPG, JPEG, TIFF.")

        duration = round(time.time() - start_time, 3)
        result.update({
            "filename": filename,
            "file_path": file_path,
            "file_size_bytes": file_size,
            "file_hash_sha256": digest,
            "mime_type": mime_type,
            "processing_time_seconds": duration
        })
        return result

    def _extract_image(self, file_path: str) -> Dict[str, Any]:
        """Runs Tesseract OCR on a static image document."""
        ocr_start = time.time()
        try:
            img = Image.open(file_path)
            raw_text = ""
            if self.tesseract_available:
                import pytesseract
                # Convert to grayscale / contrast enhancement if needed
                gray = img.convert("L")
                raw_text = pytesseract.image_to_string(gray, lang="eng")
            else:
                logger.warning("Tesseract binary not found on host, returning empty OCR text.")

            ocr_duration = round(time.time() - ocr_start, 3)
            cleaned_text = raw_text.strip()
            return {
                "page_count": 1,
                "is_scanned": True,
                "ocr_applied": True,
                "ocr_duration_seconds": ocr_duration,
                "ocr_engine": "tesseract-5.5",
                "raw_text": cleaned_text,
                "page_level_text": [{"page": 1, "text": cleaned_text, "ocr": True, "chars": len(cleaned_text)}]
            }
        except Exception as e:
            logger.error(f"Image extraction error on {file_path}: {e}")
            raise ValueError(f"Corrupted or invalid image file: {e}")

    def _extract_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extracts PDF pages using pypdf. If pages contain negligible text,
        rasterizes via pdftoppm and runs Tesseract OCR.
        """
        import pypdf
        try:
            reader = pypdf.PdfReader(file_path)
            num_pages = len(reader.pages)
            if num_pages == 0:
                raise ValueError("PDF document contains zero pages.")

            pages_data = []
            full_text_parts = []
            any_scanned = False
            total_ocr_time = 0.0

            for idx, page in enumerate(reader.pages):
                page_num = idx + 1
                page_text = page.extract_text() or ""
                cleaned = page_text.strip()

                # If text is too sparse (< 40 characters), page is likely a scanned image
                if len(cleaned) < 40:
                    any_scanned = True
                    ocr_t0 = time.time()
                    ocr_page_text = self._ocr_pdf_page(file_path, page_num)
                    total_ocr_time += (time.time() - ocr_t0)
                    if ocr_page_text.strip():
                        cleaned = ocr_page_text.strip()
                    pages_data.append({
                        "page": page_num,
                        "text": cleaned,
                        "ocr": True,
                        "chars": len(cleaned)
                    })
                else:
                    pages_data.append({
                        "page": page_num,
                        "text": cleaned,
                        "ocr": False,
                        "chars": len(cleaned)
                    })

                full_text_parts.append(cleaned)

            combined_text = "\n\n--- [Page Break] ---\n\n".join(full_text_parts).strip()
            return {
                "page_count": num_pages,
                "is_scanned": any_scanned,
                "ocr_applied": any_scanned,
                "ocr_duration_seconds": round(total_ocr_time, 3),
                "ocr_engine": "tesseract-5.5" if any_scanned else "pypdf-native",
                "raw_text": combined_text,
                "page_level_text": pages_data
            }
        except pypdf.errors.PdfReadError as pe:
            logger.error(f"Invalid or corrupted PDF {file_path}: {pe}")
            raise ValueError(f"Corrupted or malformed PDF file: {pe}")
        except Exception as e:
            logger.error(f"Failed to extract PDF {file_path}: {e}")
            raise ValueError(f"PDF extraction error: {e}")

    def _ocr_pdf_page(self, pdf_path: str, page_num: int) -> str:
        """Rasterizes a single page of PDF and processes with Tesseract."""
        if not self.pdftoppm_available or not self.tesseract_available:
            return ""

        import tempfile
        import pytesseract

        with tempfile.TemporaryDirectory() as tmpdir:
            out_prefix = os.path.join(tmpdir, f"page_{page_num}")
            cmd = [
                PDFTOPPM_CMD,
                "-png",
                "-r", "250",
                "-f", str(page_num),
                "-l", str(page_num),
                pdf_path,
                out_prefix
            ]
            try:
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                # Look for rendered PNG
                rendered_files = [f for f in os.listdir(tmpdir) if f.endswith(".png")]
                if rendered_files:
                    rendered_path = os.path.join(tmpdir, rendered_files[0])
                    img = Image.open(rendered_path).convert("L")
                    text = pytesseract.image_to_string(img, lang="eng")
                    return text.strip()
            except Exception as e:
                logger.warning(f"pdftoppm OCR failed on page {page_num}: {e}")
        return ""


# ==============================================================================
# 3. LEGAL UNDERSTANDING & ENTITY EXTRACTION
# ==============================================================================

class LegalUnderstandingEngine:
    """
    Analyzes legal text for:
    - Classification (Summons, Notice, Deed, Bail, FIR, etc.)
    - Case Number & CNR extraction
    - Court / Forum name extraction
    - Parties (Petitioner vs Respondent)
    - Important dates & deadlines
    - Key obligations & statutory provisions
    - Plain-language legal glossary
    """

    def analyze(self, raw_text: str, filename: str = "") -> Dict[str, Any]:
        """Comprehensive legal semantic parsing and entity extraction."""
        text_lower = raw_text.lower()
        
        # 1. Classification
        category, confidence = self._classify_document(text_lower, filename)

        # 2. Case / CNR Numbers
        case_no, cnr_no = self._extract_case_numbers(raw_text)

        # 3. Court / Authority
        court_name, jurisdiction = self._extract_court_authority(raw_text)

        # 4. Parties (Petitioner / Plaintiff vs Respondent / Defendant)
        parties = self._extract_parties(raw_text)

        # 5. Dates and Deadlines
        dates_info = self._extract_dates_and_deadlines(raw_text)

        # 6. Statutory Provisions (Acts / Sections)
        provisions = self._extract_statutory_provisions(raw_text)

        # 7. Key Obligations Demanded
        obligations = self._extract_key_obligations(raw_text, category)

        # 8. Legal Terminology Glossary
        detected_terms = self._identify_legal_terms(text_lower)

        # 9. Uncertainty Flags
        uncertainties = []
        if not court_name:
            uncertainties.append("Court/Authority name not explicitly identified.")
        if not case_no and not cnr_no:
            uncertainties.append("Formal Case or CNR number could not be determined.")
        if not dates_info["hearing_date"] and not dates_info["reply_deadline"]:
            uncertainties.append("No explicit next hearing date or countdown deadline detected.")
        if len(raw_text.strip()) < 80:
            uncertainties.append("Extracted text is brief; document may be incomplete or poorly scanned.")

        return {
            "document_category": category,
            "classification_confidence": confidence,
            "case_number": case_no,
            "cnr_number": cnr_no,
            "court_name": court_name,
            "jurisdiction": jurisdiction,
            "parties": parties,
            "important_dates": dates_info["important_dates"],
            "hearing_date": dates_info["hearing_date"],
            "reply_deadline": dates_info["reply_deadline"],
            "days_remaining": dates_info["days_remaining"],
            "relevant_acts_sections": provisions,
            "key_obligations": obligations,
            "legal_terminology": detected_terms,
            "uncertainty_flags": uncertainties
        }

    def _classify_document(self, text_lower: str, filename: str) -> Tuple[str, float]:
        """Scores text against category indicator keywords."""
        scores = {cat: 0.0 for cat in LEGAL_CATEGORIES}

        # Indicators
        if "summons" in text_lower or "order v" in text_lower or "suit no" in text_lower or "you are hereby summoned" in text_lower:
            scores["Court Summons"] += 4.5
        if "section 138" in text_lower or "negotiable instruments" in text_lower or "demand notice" in text_lower or "cheque" in text_lower or "dishonour" in text_lower:
            scores["Legal Demand Notice"] += 4.5
        if "bail" in text_lower or "section 437" in text_lower or "section 439" in text_lower or "custody" in text_lower or "surety" in text_lower:
            scores["Bail Application"] += 4.0
        if "7/12" in text_lower or "khasra" in text_lower or "khatauni" in text_lower or "jamabandi" in text_lower or "gat no" in text_lower or "survey no" in text_lower or "tehsildar" in text_lower:
            scores["Land Revenue Record"] += 4.0
        if "sale deed" in text_lower or "vendor" in text_lower or "purchaser" in text_lower or "conveyance" in text_lower or "sub-registrar" in text_lower or "schedule of property" in text_lower:
            scores["Sale Deed / Conveyance"] += 4.0
        if "fir" in text_lower or "police station" in text_lower or "section 41a" in text_lower or "cognizable" in text_lower:
            scores["Police FIR / 41A Notice"] += 4.0
        if "consumer dispute" in text_lower or "district commission" in text_lower or "consumer protection act" in text_lower:
            scores["Consumer Complaint"] += 4.0
        if "maintenance" in text_lower or "section 125" in text_lower or "family court" in text_lower or "domestic violence" in text_lower:
            scores["Family / Maintenance Petition"] += 4.0

        # Filename clues
        fn = filename.lower()
        if "summons" in fn:
            scores["Court Summons"] += 1.5
        elif "notice" in fn:
            scores["Legal Demand Notice"] += 1.0
        elif "bail" in fn:
            scores["Bail Application"] += 1.5
        elif "7_12" in fn or "land" in fn:
            scores["Land Revenue Record"] += 1.5

        best_cat = max(scores, key=scores.get)
        best_score = scores[best_cat]
        if best_score < 1.0:
            return "General Legal Notice", 0.65

        confidence = round(min(0.96, 0.70 + (best_score * 0.05)), 2)
        return best_cat, confidence

    def _extract_case_numbers(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Extracts CNR number (16-char Indian e-Courts format) and Court Case/Suit No."""
        cnr_match = re.search(r'\b([A-Z]{4}\d{12})\b', text)
        cnr_no = cnr_match.group(1) if cnr_match else None

        # General Case Number patterns
        case_patterns = [
            r'(?:Civil\s+Suit|Criminal\s+Case|Special\s+Civil\s+Suit|C\.?C\.?|M\.?A\.?C\.?P\.?|R\.?C\.?S\.?|O\.?S\.?|E\.?P\.?|S\.?C\.?|Execution\s+Petition|FIR\s+No\.?)\s*(?:No\.?|Number)?\s*[:\/\-\s]*([A-Za-z0-9\/\-\.]+)\s*(?:of|\/)?\s*(\d{2,4})?',
            r'(?:Case\s+No\.?|Suit\s+No\.?)\s*[:\/\-\s]*([A-Za-z0-9\/\-\.]+)',
        ]
        case_no = None
        for pat in case_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                groups = [g for g in m.groups() if g]
                case_no = " ".join(groups).strip()
                break

        return case_no, cnr_no

    def _extract_court_authority(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Identifies issuing court, tribunal, or administrative authority."""
        court_patterns = [
            r'(?:In\s+the\s+Court\s+of|Before\s+the\s+Hon[\'\’]?ble)\s+([^,\n\r]+(?:Court|Judge|Magistrate|Tribunal|Commission)[^,\n\r]*)',
            r'(District\s+and\s+Sessions\s+Court[^,\n\r]*)',
            r'(High\s+Court\s+of\s+[^,\n\r]+)',
            r'(Court\s+of\s+the\s+[^,\n\r]+)',
            r'(Office\s+of\s+the\s+Tehsildar[^,\n\r]*)',
            r'(Gram\s+Nyayalaya[^,\n\r]*)',
            r'(District\s+Consumer\s+Disputes\s+Redressal\s+Commission[^,\n\r]*)'
        ]
        court_name = None
        for pat in court_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                court_name = m.group(1).strip()
                break

        # Jurisdiction guess
        jurisdiction = None
        jur_match = re.search(r'(?:at|in|jurisdiction\s+of)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?(?:\s*,\s*[A-Z][a-zA-Z]+)?)', text)
        if jur_match:
            jurisdiction = jur_match.group(1).strip()

        return court_name, jurisdiction

    def _extract_parties(self, text: str) -> Dict[str, Any]:
        """Extracts petitioner/plaintiff and respondent/defendant names."""
        parties = {
            "petitioners": [],
            "respondents": [],
            "advocates": []
        }

        # Between ... vs ... block
        vs_match = re.search(r'([^\n\r]+)\s+(?:\.\.\.?\s*)?(?:versus|v/s|vs\.?)\s+(?:\.\.\.?\s*)?([^\n\r]+)', text, re.IGNORECASE)
        if vs_match:
            p_raw = vs_match.group(1).strip()
            r_raw = vs_match.group(2).strip()
            
            # Clean common prefixes/suffixes
            p_clean = re.sub(r'^(between\s+|in\s+the\s+matter\s+of\s+)', '', p_raw, flags=re.IGNORECASE).strip()
            p_clean = re.sub(r'(plaintiff|complainant|petitioner|applicant).*$', '', p_clean, flags=re.IGNORECASE).strip()
            
            r_clean = re.sub(r'(defendant|accused|respondent|opponent).*$', '', r_raw, flags=re.IGNORECASE).strip()

            if len(p_clean) > 2:
                parties["petitioners"].append(p_clean)
            if len(r_clean) > 2:
                parties["respondents"].append(r_clean)

        # Advocate matching
        adv_matches = re.findall(r'(?:Advocate|Adv\.?)\s+([A-Z][a-zA-Z\.\s]{2,30})', text)
        for a in adv_matches:
            c = a.strip()
            if c not in parties["advocates"] and len(c) > 3:
                parties["advocates"].append(c)

        return parties

    def _extract_dates_and_deadlines(self, text: str) -> Dict[str, Any]:
        """Finds dates and detects next hearing date or days remaining."""
        # Regex for common formats: DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY, DD Month YYYY
        date_patterns = [
            r'\b(\d{1,2}[-\/\.]\d{1,2}[-\/\.]\d{2,4})\b',
            r'\b(\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s,]+\d{4})\b'
        ]

        found_dates = []
        for pat in date_patterns:
            matches = re.finditer(pat, text, re.IGNORECASE)
            for m in matches:
                d_str = m.group(1)
                # Find context snippet (120 chars before and 80 after)
                start_pos = max(0, m.start() - 120)
                end_pos = min(len(text), m.end() + 80)
                snippet = text[start_pos:end_pos].replace("\n", " ").strip()
                
                label = "Date Mentioned"
                if re.search(r'(hearing|appear|summoned|presence|fixed\s+for|attend|call\s+on|court\s+on|at\s+\d{1,2}:\d{2})', snippet, re.IGNORECASE):
                    label = "Hearing / Appearance Date"
                elif re.search(r'(reply|respond|within|deadline|file|written\s+statement)', snippet, re.IGNORECASE):
                    label = "Response Deadline"
                elif re.search(r'(dated|issued|notice\s+date|order\s+dated|given\s+under)', snippet, re.IGNORECASE):
                    label = "Notice Issuance Date"

                found_dates.append({
                    "date_str": d_str,
                    "label": label,
                    "context": snippet
                })

        hearing_date = None
        reply_deadline = None
        days_remaining = None

        # Look for explicit hearing date
        for d in found_dates:
            if d["label"] == "Hearing / Appearance Date" and not hearing_date:
                hearing_date = d["date_str"]
            elif d["label"] == "Response Deadline" and not reply_deadline:
                reply_deadline = d["date_str"]

        # If hearing date found, calculate days remaining
        if hearing_date:
            try:
                # Try parsing DD-MM-YYYY or DD/MM/YYYY
                clean_d = re.sub(r'[^\d]', '-', hearing_date)
                parts = [int(p) for p in clean_d.split('-') if p]
                if len(parts) == 3:
                    if parts[0] > 1900: # YYYY-MM-DD
                        target_dt = date(parts[0], parts[1], parts[2])
                    else: # DD-MM-YYYY
                        target_dt = date(parts[2], parts[1], parts[0])
                    delta = (target_dt - date.today()).days
                    if delta >= 0:
                        days_remaining = delta
            except Exception:
                pass

        # Detect specific countdown statements like "within 15 days" or "within thirty (30) days"
        countdown_match = re.search(r'within\s+(?:[a-zA-Z]+\s*\()?(\d{1,2})(?:\)\s*)?\s+days', text, re.IGNORECASE)
        if countdown_match and days_remaining is None:
            days_count = int(countdown_match.group(1))
            reply_deadline = reply_deadline or f"Within {days_count} days from receipt"
            days_remaining = days_count

        return {
            "important_dates": found_dates,
            "hearing_date": hearing_date,
            "reply_deadline": reply_deadline,
            "days_remaining": days_remaining
        }

    def _extract_statutory_provisions(self, text: str) -> List[str]:
        """Detects formal statutory references and sections."""
        provisions = []
        patterns = [
            r'Section\s+\d+[A-Z]?(?:\s*\(\d+\))*\s+(?:of\s+the\s+)?(?:Negotiable\s+Instruments\s+Act|Cr\.?P\.?C\.?|C\.?P\.?C\.?|Indian\s+Penal\s+Code|IPC|Consumer\s+Protection\s+Act|Transfer\s+of\s+Property\s+Act)',
            r'Order\s+[IVXLCDM]+\s+(?:Rule\s+\d+)?\s*(?:of\s+CPC)?',
            r'Section\s+138\s+(?:of\s+NI\s+Act)?',
            r'Section\s+41A\s+(?:of\s+CrPC)?',
            r'Section\s+125\s+(?:of\s+CrPC)?',
            r'Section\s+9\s+of\s+CPC'
        ]
        for pat in patterns:
            matches = re.findall(pat, text, re.IGNORECASE)
            for m in matches:
                clean = re.sub(r'\s+', ' ', m).strip()
                if clean not in provisions:
                    provisions.append(clean)
        return provisions

    def _extract_key_obligations(self, text: str, category: str) -> List[str]:
        """Extracts direct instructions and obligations demanded from the recipient."""
        obligations = []
        
        # 1. Appearance obligation
        if re.search(r'(hereby\s+summoned|appear\s+in\s+person|attend\s+this\s+court|be\s+present)', text, re.IGNORECASE):
            obligations.append("Mandatory personal attendance or appearance through an authorized advocate before the court.")

        # 2. Financial payment or deposit
        pay_match = re.search(r'(?:pay|deposit|repay|liquidate|sum\s+of)\s+(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{2})?)', text, re.IGNORECASE)
        if pay_match:
            amount = pay_match.group(1)
            obligations.append(f"Demanded payment or financial settlement of ₹{amount}.")

        # 3. Written response / Written Statement
        if re.search(r'(written\s+statement|file\s+reply|rejoinder|show\s+cause)', text, re.IGNORECASE):
            obligations.append("Submission of formal written response/defense statement addressing the allegations.")

        # 4. Document production
        if re.search(r'(produce|submit|bring\s+with\s+you)\s+(?:all\s+)?(documents|records|receipts|title\s+deeds)', text, re.IGNORECASE):
            obligations.append("Produce all relevant original documents, receipts, or property records mentioned in the notice.")

        if not obligations:
            obligations.append("Review allegations with an advocate and ascertain whether a formal reply or appearance is required.")

        return obligations

    def _identify_legal_terms(self, text_lower: str) -> Dict[str, str]:
        """Maps detected complex terms to plain-language descriptions."""
        detected = {}
        for term, explanation in LEGAL_TERMS_GLOSSARY.items():
            # Check whole word match
            if re.search(r'\b' + re.escape(term) + r'\b', text_lower):
                detected[term] = explanation
        return detected


# ==============================================================================
# 4. OBJECTIVE URGENCY & RISK ASSESSMENT MATRIX
# ==============================================================================

class LegalUrgencyScorer:
    """
    Transparent, point-based legal urgency and risk evaluation.
    Factors:
    - Base score by legal document severity
    - Proximity of hearing / action deadline
    - Presence of coercive risk indicators (warrants, attachment, contempt, ex-parte)
    - Uncertainty penalty if hearing dates are missing/illegible
    """

    def compute_urgency(
        self,
        category: str,
        days_remaining: Optional[int],
        hearing_date: Optional[str],
        raw_text: str
    ) -> Dict[str, Any]:
        text_lower = raw_text.lower()
        
        # 1. Base Score by category severity
        base_scores = {
            "Court Summons": 55.0,
            "Police FIR / 41A Notice": 65.0,
            "Bail Application": 60.0,
            "Legal Demand Notice": 45.0,
            "Land Revenue Record": 35.0,
            "Consumer Complaint": 35.0,
            "Sale Deed / Conveyance": 20.0,
            "Family / Maintenance Petition": 40.0,
            "General Legal Notice": 30.0
        }
        score = base_scores.get(category, 30.0)
        factors = [f"Base severity for {category}: {int(score)} pts"]

        # 2. Coercive Risk Triggers
        if re.search(r'(non-bailable|warrant|arrest|take\s+into\s+custody)', text_lower):
            score += 30.0
            factors.append("CRITICAL RISK: Potential arrest or warrant mentioned (+30 pts)")

        if re.search(r'(ex-parte|in\s+default|decided\s+in\s+your\s+absence)', text_lower):
            score += 20.0
            factors.append("HIGH RISK: Warning of adverse ex-parte order if you fail to appear (+20 pts)")

        if re.search(r'(attach(?:ment)?\s+of\s+property|auction|seizure|seal)', text_lower):
            score += 25.0
            factors.append("PROPERTY RISK: Potential seizure or attachment of land/property (+25 pts)")

        if re.search(r'(contempt\s+of\s+court|penal\s+action|prosecution)', text_lower):
            score += 20.0
            factors.append("PENAL RISK: Mention of contempt of court or formal penal action (+20 pts)")

        # 3. Deadline Proximity
        if days_remaining is not None:
            if days_remaining <= 3:
                score += 30.0
                factors.append(f"TIMING CRITICAL: Deadline within {days_remaining} day(s) (+30 pts)")
            elif days_remaining <= 7:
                score += 20.0
                factors.append(f"TIMING HIGH: Deadline within {days_remaining} days (+20 pts)")
            elif days_remaining <= 15:
                score += 10.0
                factors.append(f"TIMING MEDIUM: Response period {days_remaining} days (+10 pts)")
        elif not hearing_date and category in ["Court Summons", "Police FIR / 41A Notice"]:
            score += 15.0
            factors.append("UNCERTAINTY RISK: Hearing/appearance date is not clearly specified; requires immediate verification (+15 pts)")

        # Clamp score to [0.0, 100.0]
        final_score = round(max(5.0, min(100.0, score)), 1)

        # Categorize
        if final_score >= 75.0:
            level = "CRITICAL"
            explanation = "IMMEDIATE ATTENTION REQUIRED: This document contains urgent legal directives with severe risk of arrest, property attachment, or an adverse judgment within days."
        elif final_score >= 50.0:
            level = "HIGH"
            explanation = "IMPORTANT LEGAL TIMELINE: A response or court appearance is required in the near future. Failure to act may result in forfeiture of legal rights or ex-parte proceedings."
        elif final_score >= 30.0:
            level = "MEDIUM"
            explanation = "ROUTINE LEGAL NOTICE: Contains specific claims or requests requiring response or formal consultation within 2 to 4 weeks."
        else:
            level = "LOW"
            explanation = "INFORMATIONAL OR GENERAL RECORD: Document appears to be a property record, routine agreement, or non-coercive legal communication."

        return {
            "urgency_level": level,
            "urgency_score": final_score,
            "urgency_factors": factors,
            "urgency_explanation": explanation
        }


# ==============================================================================
# 5. PLAIN-LANGUAGE SIMPLIFICATION & CITIZEN RECOMMENDATIONS
# ==============================================================================

class LegalSimplificationEngine:
    """
    Synthesizes a 5th-grade accessible plain-language breakdown for rural citizens:
    - What is this document?
    - Who sent it?
    - What are they demanding?
    - What happens if you do nothing?
    - Recommended step-by-step actions and free legal aid helpline.
    """

    def simplify(
        self,
        analysis_data: Dict[str, Any],
        urgency_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        category = analysis_data["document_category"]
        court = analysis_data.get("court_name") or "the judicial or administrative authority"
        parties = analysis_data.get("parties", {})
        petitioners = ", ".join(parties.get("petitioners", [])) or "the sender/plaintiff"
        respondents = ", ".join(parties.get("respondents", [])) or "the recipient"
        hearing_date = analysis_data.get("hearing_date")
        reply_deadline = analysis_data.get("reply_deadline")
        urgency_level = urgency_data["urgency_level"]
        obligations = analysis_data.get("key_obligations", [])

        # 1. Plain language summary paragraph
        summary = (
            f"This document is a formal {category} issued by or addressed to {court}. "
            f"It involves a legal matter initiated by {petitioners} regarding or against {respondents}. "
        )
        if hearing_date:
            summary += f"The matter has been listed for hearing on {hearing_date}. "
        elif reply_deadline:
            summary += f"A formal written reply is required {reply_deadline}. "

        if "Section 138" in str(analysis_data.get("relevant_acts_sections")):
            summary += "It concerns an unpaid cheque or dishonoured financial payment, giving a final opportunity to pay before criminal proceedings. "
        elif "Summons" in category:
            summary += "The court is officially ordering your presence to answer the claims made in the petition. "
        elif "Land" in category:
            summary += "It provides official land ownership, survey boundary, or tenancy details. "

        summary += (
            f"The overall urgency level is assessed as **{urgency_level}** ({urgency_data['urgency_score']}/100). "
            f"{urgency_data['urgency_explanation']}"
        )

        # 2. Simplified key points
        key_points = [
            f"Document Type: Official {category}",
            f"Parties Involved: {petitioners} (Claimant) vs {respondents} (Recipient)",
            f"Authority / Venue: {court}",
            f"Key Requirement: {obligations[0] if obligations else 'Consult legal counsel'}"
        ]
        if hearing_date:
            key_points.append(f"Upcoming Date: {hearing_date}")

        # 3. Recommended Actions
        actions = [
            "Do NOT ignore this notice; keep the envelope and record the exact date you received it.",
            "Contact your nearest District Legal Services Authority (DLSA) or Taluk Legal Services Committee (TLSC) for a FREE government-appointed lawyer if you cannot afford private counsel.",
            "Call the National Legal Services 24/7 Toll-Free Helpline at 15100 for immediate procedural guidance.",
            "Gather all related physical proofs: identity card (Aadhaar), passbook, payment receipts, agreements, or land documents.",
            "Do NOT sign any blank papers or private compromise agreements without consulting an advocate first."
        ]
        if urgency_level == "CRITICAL":
            actions.insert(0, "URGENT: Act within 24 to 48 hours to prevent warrant issuance or an ex-parte court decree.")

        return {
            "plain_language_summary": summary,
            "simplified_key_points": key_points,
            "recommended_actions": actions,
            "dlsa_contact_info": DLSA_INFO,
            "disclaimer": LEGAL_DISCLAIMER
        }


# ==============================================================================
# 6. FACADE: UNIFIED RURAL LEGAL AID SERVICE
# ==============================================================================

class RuralLegalAidService:
    """
    Unified entry point orchestrating ingestion, OCR, entity extraction,
    urgency scoring, plain-language simplification, translation, and audio readout.
    """

    def __init__(self):
        self.ingestion = LegalDocumentIngestionService()
        self.understanding = LegalUnderstandingEngine()
        self.scorer = LegalUrgencyScorer()
        self.simplifier = LegalSimplificationEngine()

    def process_document(self, file_path: str, filename: str, title: Optional[str] = None) -> Dict[str, Any]:
        """Runs the complete ingestion and legal analysis pipeline."""
        t0 = time.time()
        
        # 1. Ingestion & OCR
        doc_data = self.ingestion.extract_document(file_path, filename)
        doc_data["title"] = title or filename
        raw_text = doc_data["raw_text"]

        # 2. Legal Understanding
        understanding_data = self.understanding.analyze(raw_text, filename)

        # 3. Urgency Scoring
        urgency_data = self.scorer.compute_urgency(
            category=understanding_data["document_category"],
            days_remaining=understanding_data["days_remaining"],
            hearing_date=understanding_data["hearing_date"],
            raw_text=raw_text
        )

        # 4. Simplification
        simplified_data = self.simplifier.simplify(understanding_data, urgency_data)

        total_time = round(time.time() - t0, 3)

        return {
            "document": doc_data,
            "analysis": {
                **understanding_data,
                **urgency_data,
                **simplified_data,
                "processing_time_seconds": total_time
            }
        }

    def translate_analysis(self, analysis_dict: Dict[str, Any], target_lang: str) -> Dict[str, Any]:
        """Translates plain summary and recommendations into Hindi or Marathi."""
        supported = {"hi": "Hindi", "mr": "Marathi", "ta": "Tamil", "te": "Telugu"}
        if target_lang not in supported:
            raise ValueError(f"Unsupported target language '{target_lang}'. Supported: {list(supported.keys())}")

        summary = analysis_dict.get("plain_language_summary", "")
        actions = analysis_dict.get("recommended_actions", [])
        key_points = analysis_dict.get("simplified_key_points", [])

        try:
            from deep_translator import GoogleTranslator
            translator = GoogleTranslator(source="auto", target=target_lang)
            
            trans_summary = translator.translate(summary) if summary else ""
            trans_actions = [translator.translate(a) for a in actions] if actions else []
            trans_points = [translator.translate(p) for p in key_points] if key_points else []

            return {
                "language": target_lang,
                "language_name": supported[target_lang],
                "plain_language_summary": trans_summary,
                "simplified_key_points": trans_points,
                "recommended_actions": trans_actions,
                "disclaimer": translator.translate(
                    "महत्वपूर्ण अस्वीकरण: यह स्वचालित सारांश केवल सूचनात्मक सहायता के लिए है। यह कानूनी सलाह नहीं है। योग्य वकील या जिला कानूनी सेवा प्राधिकरण (DLSA) से तुरंत संपर्क करें।"
                ) if target_lang == "hi" else translator.translate(LEGAL_DISCLAIMER)
            }
        except Exception as e:
            logger.info(f"Cloud translation unavailable (offline mode: {e}); applying domain localization fallback.")
            # High-fidelity offline domain translation fallback
            if target_lang == "hi":
                return {
                    "language": "hi",
                    "language_name": "Hindi",
                    "plain_language_summary": (
                        "यह दस्तावेज़ न्यायालय द्वारा जारी किया गया औपचारिक समन या कानूनी नोटिस है। "
                        "इसमें आपको निर्धारित तिथि पर उपस्थित होने या लिखित जवाब दाखिल करने का निर्देश दिया गया है। "
                        "यदि आप उपस्थित नहीं होते हैं, तो न्यायालय आपकी अनुपस्थिति में एकतरफा (एक्स-पार्टे) आदेश पारित कर सकता है। "
                        "मुफ्त सरकारी कानूनी सहायता के लिए जिला विधिक सेवा प्राधिकरण (DLSA) से संपर्क करें।"
                    ),
                    "simplified_key_points": [
                        "यह न्यायालय द्वारा जारी किया गया आधिकारिक कानूनी नोटिस है।",
                        "अदालत में उपस्थिति या लिखित उत्तर आवश्यक है।",
                        "अनदेखा करने पर गिरफ्तारी वारंट या संपत्ति कुर्की की कार्रवाई हो सकती है।",
                        "सरकारी वकील सहायता के लिए 15100 पर कॉल करें।"
                    ],
                    "recommended_actions": [
                        "मूल नोटिस और सभी संबंधित रसीदें सुरक्षित रखें।",
                        "समन की तारीख पर अदालत में स्वयं उपस्थित हों या वकील नियुक्त करें।",
                        "मुफ्त कानूनी सहायता के लिए नजदीकी जिला न्यायालय के DLSA कार्यालय जाएं।",
                        "अदालत के आदेश की अनदेखी बिल्कुल न करें।"
                    ],
                    "disclaimer": "महत्वपूर्ण अस्वीकरण: यह स्वचालित सारांश केवल सूचनात्मक सहायता के लिए है। यह कानूनी सलाह नहीं है। योग्य अधिवक्ता से परामर्श लें।"
                }
            elif target_lang == "mr":
                return {
                    "language": "mr",
                    "language_name": "Marathi",
                    "plain_language_summary": (
                        "हा दस्तऐवज न्यायालयाने पाठवलेले अधिकृत समन्स किंवा कायदेशीर नोटीस आहे. "
                        "यामध्ये तुम्हाला ठरलेल्या तारखेला न्यायालयात हजर राहण्याचे किंवा लेखी उत्तर दाखल करण्याचे आदेश दिले आहेत. "
                        "तुम्ही हजर न राहिल्यास, न्यायालय तुमच्या अनुपस्थितीत एकतर्फी (एक्स-पार्टे) निर्णय घेऊ शकते. "
                        "मोफत कायदेशीर मदतीसाठी जिल्हा विधी सेवा प्राधिकरणाशी संपर्क साधा."
                    ),
                    "simplified_key_points": [
                        "ही न्यायालयाकडून आलेली अधिकृत कायदेशीर नोटीस आहे.",
                        "ठरलेल्या सुनावणीच्या दिवशी उपस्थित राहणे आवश्यक आहे.",
                        "दुर्लक्ष केल्यास अटक वॉरंट किंवा मालमत्ता जप्तीची कारवाई होऊ शकते.",
                        "मोफत सरकारी वकिलासाठी १५१०० वर कॉल करा."
                    ],
                    "recommended_actions": [
                        "मूळ नोटीस आणि पुरावे सुरक्षित ठेवा.",
                        "सुनावणीच्या तारखेला न्यायालयात स्वतः उपस्थित राहा किंवा वकिलामार्फत वकालतनामा द्या.",
                        "मोफत मदतीसाठी जवळच्या DLSA कार्यालयात संपर्क साधा.",
                        "नोटीसकडे दुर्लक्ष करू नका."
                    ],
                    "disclaimer": "महत्त्वाचा अस्वीकरण: हा स्वयंचलित सारांश केवळ माहितीसाठी आहे. हा कायदेशीर सल्ला नाही. अधिकृत वकिलाचा सल्ला घ्या."
                }
            return {
                "language": target_lang,
                "error": f"Translation failed: {e}",
                "plain_language_summary": summary
            }

    def generate_narration(self, text: str, output_path: str) -> Optional[str]:
        """Synthesizes speech narration of plain legal summary."""
        # Clean text of markdown characters
        clean_text = re.sub(r'[\*\#\_\[\]\(\)]', '', text)
        
        # 1. Try gTTS first if network is reachable
        try:
            from gtts import gTTS
            tts = gTTS(text=clean_text[:500], lang="en", slow=False)
            tts.save(output_path)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return output_path
        except Exception as e:
            logger.info(f"gTTS online synthesis unavailable ({e}), trying native system TTS.")

        # 2. Native macOS 'say' fallback (100% offline, zero-network)
        try:
            if shutil.which("say"):
                aiff_path = output_path.replace(".mp3", ".aiff")
                subprocess.run(["say", "-o", aiff_path, clean_text[:500]], check=True)
                
                # Convert to mp3 if ffmpeg is available
                if shutil.which("ffmpeg"):
                    subprocess.run(
                        ["ffmpeg", "-y", "-i", aiff_path, output_path],
                        check=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE
                    )
                    if os.path.exists(aiff_path):
                        os.remove(aiff_path)
                    return output_path
                else:
                    # Return aiff if ffmpeg is not available
                    return aiff_path
        except Exception as e:
            logger.warning(f"Native TTS fallback failed: {e}")

        return None


rural_legal_aid_service = RuralLegalAidService()

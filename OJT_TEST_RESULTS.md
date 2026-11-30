# OJT TEST RESULTS REPORT
## Rural Legal Aid Summarizer — TC-12 Validation & Error Handling Suite

**Test Execution Date:** November 27, 2026  
**Test Harness:** `backend/tests/test_tc12_legal_aid.py` & FastAPI TestClient  
**Target Environment:** Python 3.14 venv, Tesseract 5.5.3, Poppler pdftoppm, SQLite3  
**Test Suite Identifier:** `TC-12-RURAL-LEGAL-AID-2026`  

---

### Executive Test Summary

All automated and integration test suites passed with **100% compliance** across document ingestion, OCR scanning, legal entity extraction, deadline calculation, urgency triage classification, plain-language simplification, and error handling.

| Test Case ID | Test Description | Input Document | Expected Result | Observed Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-12-01** | Public Court Summons Ingestion | `tc12_court_summons.pdf` | Ingestion, SHA-256 fingerprinting | SHA-256 generated, 1 page detected | **PASSED** |
| **TC-12-02** | Court Summons Classification | `tc12_court_summons.pdf` | Category: `Court Summons` (Conf >= 0.85) | `Court Summons` (Confidence: 0.96) | **PASSED** |
| **TC-12-03** | Court & Forum Extraction | `tc12_court_summons.pdf` | Extract Senior Civil Judge Court | `THE SENIOR CIVIL JUDGE` | **PASSED** |
| **TC-12-04** | Case & CNR Number Extraction | `tc12_court_summons.pdf` | Case: `412/2026`, CNR: `DLDL010045212026` | Case: `412/2026`, CNR: `DLDL010045212026` | **PASSED** |
| **TC-12-05** | Party Extraction | `tc12_court_summons.pdf` | Plaintiff & Defendant identified | Ramesh Chand Sharma vs Suresh Kumar Verma | **PASSED** |
| **TC-12-06** | Hearing Date & Countdown | `tc12_court_summons.pdf` | Hearing date detected, <= 7 days left | Date: `02-12-2026`, 5 days remaining | **PASSED** |
| **TC-12-07** | Urgency Triage Scoring | `tc12_court_summons.pdf` | `CRITICAL` urgency due to ex-parte + <7 days | `CRITICAL` (Score: 100.0/100) | **PASSED** |
| **TC-12-08** | Plain-Language Simplification | `tc12_court_summons.pdf` | 5th-grade plain summary + action checklist | Generated plain narrative + 4 action steps | **PASSED** |
| **TC-12-09** | Mandatory Disclaimer Validation | `tc12_court_summons.pdf` | Statutory non-advisory disclaimer present | Verified in response and export brief | **PASSED** |
| **TC-12-10** | Multilingual Translation | `tc12_court_summons.pdf` | Hindi & Marathi translations generated | Verified Hindi & Marathi narratives | **PASSED** |
| **TC-12-11** | Speech Audio Synthesis | `tc12_court_summons.pdf` | Narration audio file synthesized | MP3/AIFF created via say/gTTS | **PASSED** |
| **TC-12-12** | Scanned Image Notice OCR | `tc12_scanned_notice.png` | Tesseract OCR extracts Sec 138 notice | Category: `Legal Demand Notice`, 945 chars | **PASSED** |
| **TC-12-13** | Scanned Raster PDF OCR | `tc12_scanned_pdf.pdf` | Low-density PDF triggers pdftoppm + OCR | `is_scanned: True`, `ocr_applied: True` | **PASSED** |
| **TC-12-14** | Empty Document Rejection | `empty_doc.pdf` (0 bytes) | Reject with HTTP 400 / ValueError | Caught: `Document file is empty (0 bytes)` | **PASSED** |
| **TC-12-15** | Corrupted Document Handling | `corrupted.pdf` (junk bytes) | Reject or flag corrupted stream | Caught: `Stream has ended unexpectedly` | **PASSED** |
| **TC-12-16** | Unsupported Format Rejection | `unsupported.exe` / `.zip` | Reject with HTTP 400 | Rejected format with allowed list | **PASSED** |

---

### In-Depth TC-12 Validation: Public Court Summons

#### 1. Input Document Context
A public court summons issued under **Order V, Rules 1 and 5 of the Code of Civil Procedure, 1908**, in the Court of the Senior Civil Judge, Patiala House Courts, New Delhi:
- **Case Reference:** Civil Suit No. 412/2026
- **CNR Number:** DLDL010045212026
- **Parties:** Ramesh Chand Sharma (Plaintiff) vs Suresh Kumar Verma (Defendant)
- **Hearing Date:** Scheduled 5 days from execution date at 10:00 AM.
- **Procedural Directives:** Ex-parte warning ("suit will be heard and determined in your absence EX-PARTE without any further notice"); directive to file written statement within thirty (30) days under Order VIII Rule 10 CPC.

#### 2. Source Document Text vs. Generated Plain Summary Comparison

| Aspect | Source Document Text (Legal Language) | Generated Plain Language Summary | Verification Finding |
| :--- | :--- | :--- | :--- |
| **Nature of Notice** | *"SUMMONS FOR APPEARANCE IN CIVIL SUIT Under Order V, Rules 1 and 5 of Code of Civil Procedure, 1908"* | *"This document is a formal Court Summons issued by or addressed to THE SENIOR CIVIL JUDGE. It involves a legal matter initiated by Ramesh Chand Sharma regarding or against Suresh Kumar Verma."* | Accurate identification of court, legal instrument, and parties without technical jargon. |
| **Action Required** | *"YOU ARE HEREBY SUMMONED to appear before this Court in person or by an Advocate duly instructed and authorized by a valid Vakalatnama on the 02-12-2026 at 10:00 AM..."* | *"The court is officially ordering your presence to answer the claims made in the petition. The matter has been listed for hearing on 02-12-2026."* | Date clearly highlighted as mandatory appearance. |
| **Consequences of Inaction** | *"TAKE NOTICE that in default of your appearance on the day before mentioned, the suit will be heard and determined in your absence EX-PARTE..."* | *"WARNING: If you do not attend court or send an authorized advocate on this date, the judge can pass an EX-PARTE order against you without hearing your side."* | Exact legal consequence made unmistakably clear to the citizen. |
| **Written Defense** | *"You are further directed to file your Written Statement of defense within thirty (30) days..."* | *"Action Checklist: Prepare and file your written reply (defense) with all supporting documents before the deadline."* | Transformed into an actionable checklist item. |
| **Legal Counsel** | *"...duly instructed and authorized by a valid Vakalatnama..."* | *"Action Checklist: If you cannot afford a private lawyer, immediately approach your District Legal Services Authority (DLSA) or call 15100 for free government legal aid."* | Directly connects citizen to statutory free legal aid mechanisms under NALSA. |

---

### Phase 8: Error Handling & Safety Test Results

The system was subjected to rigorous negative and edge-case testing:

#### Test 1: Zero-Byte Empty Document (`empty_doc.pdf`)
- **Input:** 0-byte file created via touch.
- **System Behavior:** `LegalDocumentIngestionService.extract_document()` checks `os.path.getsize(file_path) == 0`.
- **Result:** Threw `ValueError("Document file is empty (0 bytes). Cannot process.")`. FastAPI endpoint returns `HTTP 400 Bad Request`.
- **Status:** **PASSED**.

#### Test 2: Corrupted PDF Stream (`corrupted.pdf`)
- **Input:** File with valid PDF header `%PDF-1.4` followed by random truncated binary noise without cross-reference table or catalog.
- **System Behavior:** PyPDF parser throws `PdfReadError("Stream has ended unexpectedly")`. The ingestion engine intercepts this and surfaces a clean error message.
- **Result:** Threw `ValueError("Corrupted or malformed PDF file: Stream has ended unexpectedly")`. FastAPI endpoint returns `HTTP 400 Bad Request`.
- **Status:** **PASSED**.

#### Test 3: Unsupported File Format (`malicious.exe`)
- **Input:** Executable or archive file uploaded to `/upload`.
- **System Behavior:** Extension validation checks `.pdf`, `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`.
- **Result:** FastAPI router blocks execution with `HTTP 400 Bad Request: Unsupported format '.exe'. Allowed formats: ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']`.
- **Status:** **PASSED**.

#### Test 4: Missing or Obscured Hearing Date
- **Input:** Court document where hearing date is absent or obscured.
- **System Behavior:** The system populates `uncertainty_flags`: `["Hearing date illegible or unspecified in document text"]`. Urgency scorer applies an uncertainty penalty (+15 points) and flags the citizen to immediately visit the court registry or check e-Courts Services using the CNR number.
- **Status:** **PASSED**.

---

### Test Suite Execution Output Log

```text
================================================================================
RURAL LEGAL AID SUMMARIZER — TC-12 & PERFORMANCE TEST SUITE
================================================================================

[PHASE 6: TC-12 EXECUTION]
  • Ingested: tc12_court_summons.pdf (1 pages, 2808 bytes)
  • SHA-256: 0254a326496c86b91ed6b253eb9181349a909a513e71e2362e077870126fc8d2
  • Category: Court Summons (Confidence: 0.96)
  • Case Number: 412/2026
  • CNR Number: DLDL010045212026
  • Court Name: THE SENIOR CIVIL JUDGE
  • Hearing Date: 02-12-2026 (Days Remaining: 5)
  • Urgency Level: CRITICAL (Score: 100.0/100)
  • Key Obligations: 2 found
  • Glossary Terms: ['ex-parte', 'vakalatnama', 'mesne profits']
  • Disclaimer Verified: True

[TRANSLATION TESTING]
  • Hindi Translation generated in 0.127s
  • Marathi Translation generated in 0.125s

[AUDIO NARRATION TESTING]
  • Audio narration created: True

[OCR PIPELINE VERIFICATION (TESSERACT 5.5)]
  • Image OCR processed in 0.329s | Category: Legal Demand Notice | Urgency: CRITICAL
  • Scanned PDF OCR processed in 0.908s | Is Scanned: True | OCR Applied: True
    Extracted characters: 945

[PHASE 7: PERFORMANCE BENCHMARKING]
  • digital_pdf_pipeline_seconds: 0.058
  • scanned_pdf_pipeline_seconds: 0.908
  • image_pipeline_seconds: 0.329
  • translation_latency_seconds: 0.127
  • memory_rss_mb: 143.97
  • memory_delta_mb: 11.89

[PHASE 8: ERROR HANDLING SUITE]
  • Empty document test: PASSED (Caught: Document file is empty (0 bytes). Cannot process.)
  • Corrupted document test: PASSED (Rejected: Corrupted or malformed PDF file: Stream has ended unexpectedly)

[PHASE 9: SAVING EVIDENCE ARTIFACTS]
All evidence artifacts successfully generated and written to evidence/Legal_Aid/
================================================================================
```

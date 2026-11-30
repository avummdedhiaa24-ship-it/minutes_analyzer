# OJT TECHNICAL AUDIT REPORT
## Rural Legal Aid Summarizer — AI-Powered Legal Document Understanding & Simplification System

**System Architecture & Codebase Inspection Date:** November 27, 2026  
**Auditor Role:** Senior AI/ML Engineer, NLP Specialist, OCR Engineer, Legal-Tech Specialist, FastAPI Developer & QA Engineer  
**Audit Target Repository:** `untitled folder 4` (Root Workspace)  
**System Classification:** Public Utility Informational Assistance Tool (Non-Advisory)  
**Regulatory Standard:** Non-commercial public assistance under the spirit of Section 12, Legal Services Authorities Act, 1987  

---

### Executive Summary & Operational Boundary

This technical audit examines the repository architecture, data pipelines, OCR capabilities, NLP heuristics, risk-urgency scoring, multilingual translation, audio synthesis, and user-facing presentation layers.

> [!IMPORTANT]
> **Statutory Assistance Boundary**: The Rural Legal Aid Summarizer is strictly an **automated informational assistance tool** designed to assist low-literacy citizens and paralegal volunteers in rural India. It is **not** a licensed attorney, advocate, or judicial officer, and does **not** provide qualified legal advice, definitive legal determinations, or case outcome guarantees. Every API output, database record, UI panel, and exported briefing card enforces the statutory legal disclaimer and directs citizens to the District Legal Services Authority (DLSA) toll-free helpline **15100**.

---

### Phase 1: Repository & Codebase Inventory Audit

The workspace combines an existing enterprise real-time meeting governance and diarization platform with an integrated **Rural Legal Aid Summarizer** module. The following inventory details the verified components:

| Component / Layer | Source Location | Implementation Status | Verified Technologies & Dependencies |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | `backend/app/main.py` | **Implemented & Active** | FastAPI 0.110+, Starlette, Uvicorn, Python 3.14 venv |
| **Database & ORM** | `backend/app/core/database.py`, `models.py` | **Implemented & Active** | SQLite (`sqlite3`), SQLAlchemy 2.0+ ORM with WAL mode |
| **Legal Models** | `backend/app/models.py` | **Implemented & Active** | `LegalDocument`, `LegalDocumentAnalysis` tables |
| **API Schemas** | `backend/app/schemas.py` | **Implemented & Active** | Pydantic V2 (`LegalAnalysisResponse`, `LegalDocumentResponse`, `LegalDocumentSummaryItem`) |
| **Service Engine** | `backend/app/services/legal_aid_service.py` | **Implemented & Active** | `LegalDocumentIngestionService`, `LegalUnderstandingEngine`, `LegalUrgencyScorer`, `LegalSimplificationEngine`, `RuralLegalAidService` |
| **API Router** | `backend/app/routers/legal_aid.py` | **Implemented & Active** | 8 REST endpoints mounted under `/api/v1/legal-aid` |
| **OCR Infrastructure** | System Environment & Service | **Implemented & Active** | Tesseract 5.5.3 (`/opt/homebrew/bin/tesseract`), Poppler `pdftoppm` (`/opt/homebrew/bin/pdftoppm`), Pillow |
| **PDF Processing** | `legal_aid_service.py` | **Implemented & Active** | `pypdf 4.0+`, ReportLab 4.4+ (testing), native binary rasterization |
| **NLP Classification** | `legal_aid_service.py` | **Implemented & Active** | Weighted jurisdictional keyword heuristics, CNR & Case Number regex engines |
| **Urgency Scorer** | `legal_aid_service.py` | **Implemented & Active** | 100-point transparent triage heuristic (Coercive + Proximity + Procedural) |
| **Plain Language Simp.** | `legal_aid_service.py` | **Implemented & Active** | 5th-grade rural vocabulary simplification, structured action checklists |
| **Translation Layer** | `legal_aid_service.py` | **Implemented & Active** | Deep-translator Google engine with verified offline domain fallbacks (Hindi, Marathi) |
| **Audio Narration** | `legal_aid_service.py` | **Implemented & Active** | `gTTS` cloud synthesis with macOS native offline `say` + `ffmpeg` dual fallback |
| **Frontend UI** | `frontend/app/legal-aid/page.tsx` | **Implemented & Active** | Next.js 14+ App Router, React 18, Tailwind CSS, Lucide icons |
| **Frontend API Bridge** | `frontend/app/lib/api.ts` | **Implemented & Active** | Multipart upload, document fetching, translation, audio streaming, export |
| **Navigation & Layout** | `frontend/app/layout.tsx` | **Implemented & Active** | Role-guarded sidebar navigation link (`legal-aid`), UI translation mapping |

---

### Phase 2: Architectural Data Flow

```mermaid
flowchart TD
    subgraph Ingestion ["Ingestion & Preprocessing Layer"]
        A["Citizen Legal Document (PDF / Scanned / Image)"] --> B["SHA-256 Fingerprint & Size Gate"]
        B --> C{"Format Verification"}
        C -->|"Digital PDF"| D["PyPDF Text Extractor"]
        C -->|"Image (PNG/JPG/TIFF)"| E["Pillow Contrast & Grayscale"]
        C -->|"Scanned PDF"| F["Poppler pdftoppm (250 DPI)"]
        E --> G["Tesseract 5.5.3 OCR Engine"]
        F --> G
        D --> H{"Character Density Check"}
        H -->|"< 40 chars/page"| F
        H -->|">= 40 chars/page"| I["Clean Text Stream"]
        G --> I
    end

    subgraph Understanding ["Legal Understanding & Entity Engine"]
        I --> J["Document Category Classifier (9 Classes)"]
        I --> K["Entity Matcher (Parties, Advocates, Court)"]
        I --> L["Case ID & CNR Regex Engines"]
        I --> M["Dates & Statutory Timeline Resolver"]
        I --> N["Statutory References (CPC, CrPC, NI Act)"]
        I --> O["Coercive Terminology & Obligation Scanner"]
    end

    subgraph Urgency ["Urgency & Risk Evaluation (Triage Heuristic)"]
        J & M & O --> P["Objective 100-Point Scoring Formula"]
        P --> Q{"Urgency Thresholds"}
        Q -->|">= 80"| R["CRITICAL PRIORITY"]
        Q -->|"60 - 79"| S["HIGH PRIORITY"]
        Q -->|"40 - 59"| T["MEDIUM PRIORITY"]
        Q -->|"< 40"| U["LOW PRIORITY"]
    end

    subgraph Simplification ["Plain Language & Citizen Delivery"]
        R & S & T & U --> V["5th-Grade Plain Language Engine"]
        V --> W["Step-by-Step Action Checklist"]
        V --> X["Legal Vocabulary Plain Glossary"]
        V --> Y["DLSA Free Legal Helpline 15100 Integration"]
        V --> Z["Mandatory Legal Disclaimer Stamp"]
    end

    subgraph Multimodal ["Multimodal Localization"]
        V --> AA["Hindi / Marathi Translation Pipeline"]
        V --> AB["Audio Speech Narration Synthesis"]
    end
```

---

### Phase 3: Database & Persistence Architecture

The system persists documents in SQLite using two linked relational tables:

```mermaid
erDiagram
    LEGAL_DOCUMENTS ||--|| LEGAL_DOCUMENT_ANALYSES : "analyzed_by"
    
    LEGAL_DOCUMENTS {
        int id PK
        int user_id FK
        string title
        string filename
        string file_path
        int file_size_bytes
        string file_hash_sha256
        string mime_type
        int page_count
        boolean is_scanned
        boolean ocr_applied
        text raw_text
        json page_level_text
        string status
        text error_message
        datetime created_at
    }

    LEGAL_DOCUMENT_ANALYSES {
        int id PK
        int document_id FK
        string document_category
        float classification_confidence
        string case_number
        string cnr_number
        string court_name
        string jurisdiction
        json parties
        json important_dates
        string hearing_date
        string reply_deadline
        int days_remaining
        string urgency_level
        float urgency_score
        json urgency_factors
        text urgency_explanation
        json uncertainty_flags
        json key_obligations
        json legal_terminology
        json relevant_acts_sections
        text plain_language_summary
        json simplified_key_points
        json recommended_actions
        json dlsa_contact_info
        text disclaimer
        json translation_json
        string audio_narration_path
        float processing_time_seconds
        datetime created_at
    }
```

---

### Phase 4: API Endpoint Specifications

The REST router (`backend/app/routers/legal_aid.py`) exposes 8 audited endpoints under `/api/v1/legal-aid`:

1. `POST /api/v1/legal-aid/upload`: Ingests multipart file, computes SHA-256, routes to digital extraction or Tesseract OCR, executes legal understanding and urgency triage, persists DB records, and returns `LegalDocumentResponse` (HTTP 201).
2. `GET /api/v1/legal-aid/documents`: Returns paginated summary list with document titles, categories, urgency badges, hearing dates, and days remaining.
3. `GET /api/v1/legal-aid/documents/{id}`: Returns complete analysis, page-level text, parties, obligations, glossary, and DLSA metadata.
4. `POST /api/v1/legal-aid/documents/{id}/translate`: Generates translated summary, key points, and action checklist in target Indic language (`hi` for Hindi, `mr` for Marathi).
5. `POST /api/v1/legal-aid/documents/{id}/narrate`: Synthesizes spoken audio narration using gTTS or macOS native `say` pipeline, returning playback audio URL.
6. `GET /api/v1/legal-aid/documents/{id}/audio`: Streams generated MP3/AIFF audio file directly to browser client.
7. `GET /api/v1/legal-aid/documents/{id}/export`: Exports downloadable Markdown briefing card (`legal_brief_{id}.md`) with citizen guidance and legal disclaimers.
8. `DELETE /api/v1/legal-aid/documents/{id}`: Cascades deletion of database records and cleans up disk files in `uploads/legal_docs` and `uploads/legal_audio`.

---

### Phase 5: Verification & Audit Conclusions

1. **OCR Engine Availability**: Verified Tesseract 5.5.3 and Poppler `pdftoppm` installed natively on macOS at `/opt/homebrew/bin/`. Scanned document rasterization operates reliably with zero cloud dependency.
2. **Deterministic Triage**: All urgency scores are computed deterministically through audited heuristic equations rather than ungrounded generative predictions.
3. **Citizen Protection**: Mandatory disclaimers and DLSA contact points are hardcoded into every response model and cannot be stripped by client queries.
4. **Offline Resilience**: Both translation and audio synthesis feature dual-mode operation: cloud API with graceful offline fallbacks.

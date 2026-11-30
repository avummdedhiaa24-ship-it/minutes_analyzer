# OJT DOCUMENT PROCESSING SPECIFICATION
## Rural Legal Aid Summarizer — Document Ingestion, Multimodal Preprocessing & OCR Engine

**Technical Specification Date:** November 27, 2026  
**Module:** `app.services.legal_aid_service.LegalDocumentIngestionService`  
**Dependencies:** `pypdf`, `Pillow`, `pytesseract`, Poppler `pdftoppm`, `hashlib`  

---

### Ingestion Architecture Overview

The Rural Legal Aid Summarizer processes documents from diverse and imperfect rural inputs, including mobile phone photographs of paper notices, photocopied court summons, stamped revenue documents, and digital PDF filings.

```mermaid
flowchart TD
    In["Uploaded File Stream"] --> Gate{"Extension & Size Check"}
    Gate -->|"0 Bytes"| Err1["ValueError: Empty Document"]
    Gate -->|"Disallowed Extension"| Err2["HTTP 400: Unsupported Format"]
    Gate -->|"Allowed (.pdf, .png, .jpg, .jpeg, .tiff)"| Hash["Compute SHA-256 Fingerprint"]
    
    Hash --> Branch{"MIME Detection"}
    
    Branch -->|"Image (.png, .jpg, etc.)"| ImgProc["Pillow Image Processing"]
    ImgProc --> Gray["Convert to Grayscale (L Mode)"]
    Gray --> TessImg["Tesseract 5.5 OCR (eng+osd)"]
    TessImg --> CleanImg["Text Cleaning & Normalization"]
    
    Branch -->|"PDF Document"| PyPDF["PyPDF Page-by-Page Parser"]
    PyPDF --> Dens{"Text Density >= 40 chars?"}
    Dens -->|"Yes (Digital Text)"| ExtractDig["Extract Native Text Stream"]
    Dens -->|"No (Scanned Page)"| Pop["Poppler pdftoppm (250 DPI PNG)"]
    Pop --> TessPDF["Tesseract 5.5 OCR Page Pipeline"]
    TessPDF --> Combine["Assemble Page Streams"]
    ExtractDig --> Combine
    
    CleanImg --> Meta["Assemble Page-Level JSON & Metadata"]
    Combine --> Meta
    Meta --> Persist["SQLite Storage & NLP Pipeline Handoff"]
```

---

### Ingestion Specifications by Input Modality

#### 1. Digital PDF Documents
- **Extractor:** `pypdf.PdfReader` with stream decoding.
- **Processing Logic:**
  - Iterates over `reader.pages` to extract raw Unicode text.
  - Page-level text is tagged with page numbers and character counts:
    ```json
    {
      "page": 1,
      "text": "IN THE COURT OF THE SENIOR CIVIL JUDGE...",
      "ocr": false,
      "chars": 1288
    }
    ```
  - Preserves paragraph formatting, section breaks, and headers.
  - Latency: ~8 ms per page.

#### 2. Scanned PDF Documents (Zero Digital Text)
- **Detection Heuristic:** A page is classified as scanned if `len(extracted_text.strip()) < 40` characters.
- **Rasterization Engine:** Poppler `pdftoppm` binary resolved via `shutil.which("pdftoppm")` (configured at `/opt/homebrew/bin/pdftoppm`).
- **Command Invocation:**
  ```bash
  pdftoppm -png -r 250 -f <page_num> -l <page_num> <pdf_path> <tmp_dir>/page_<num>
  ```
- **Raster Resolution:** **250 DPI** (optimal trade-off between OCR accuracy on court stamps and rendering latency).
- **OCR Engine:** Tesseract 5.5.3 invoked via `pytesseract.image_to_string()`.
- **Latency:** ~0.41s rasterization + ~0.44s OCR per page.

#### 3. Image-Based Documents (PNG, JPG, JPEG, TIFF)
- **Image Pipeline:** Pillow (`PIL.Image`).
- **Image Preprocessing:**
  - Converts image to 8-bit grayscale (`img.convert("L")`) to eliminate chromatic noise from colored revenue stamp papers.
  - Supports image formats up to 4000x4000 pixels.
- **OCR Execution:** Tesseract 5.5.3 processes the grayscale buffer.
- **Metadata Returned:**
  - `page_count`: 1
  - `is_scanned`: True
  - `ocr_applied`: True
  - `ocr_engine`: `"tesseract-5.5"`

---

### Document Metadata & Audit Tracing

Every ingested document is fingerprinted before analysis. The following metadata fields are tracked in `legal_documents`:

| Metadata Field | Data Type | Purpose & Verification Standard |
| :--- | :--- | :--- |
| `file_hash_sha256` | `VARCHAR(64)` | Immutable SHA-256 cryptographic hash of original binary data. Prevents tampering and identifies duplicates. |
| `mime_type` | `VARCHAR(64)` | Detected MIME format (`application/pdf`, `image/png`, `image/jpeg`). |
| `file_size_bytes` | `INTEGER` | Exact disk byte count. |
| `page_count` | `INTEGER` | Total page count in document. |
| `is_scanned` | `BOOLEAN` | True if document contains scanned pages or raster images. |
| `ocr_applied` | `BOOLEAN` | True if Tesseract OCR was invoked for any page. |
| `page_level_text` | `JSON` | Array of per-page text objects enabling page-specific inspection and citations. |
| `status` | `VARCHAR(32)` | Pipeline state (`completed`, `failed`). |

---

### Defensive Handling of Edge Cases & Corrupted Inputs

1. **Zero-Byte Empty Document:**
   - Pre-check validates `os.path.getsize(file_path) == 0`.
   - Halts processing immediately with `ValueError("Document file is empty (0 bytes). Cannot process.")`.
2. **Corrupted File Header / Truncated Stream:**
   - Intercepts `pypdf.errors.PdfReadError` (e.g. `Stream has ended unexpectedly`).
   - Surfaces sanitized error message: `ValueError("Corrupted or malformed PDF file: ...")`.
3. **Missing System Dependencies:**
   - If Tesseract or pdftoppm are uninstalled or missing from PATH, the system logs a warning, flags `uncertainty_flags`: `["Tesseract OCR binary unavailable on host"]`, and returns graceful empty text rather than crashing the worker.
4. **Unsupported Formats:**
   - Whitelist enforcement: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`. All other file extensions return `HTTP 400 Bad Request`.

import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, 
    KeepTogether, PageBreak
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))
        
        # Header (Pages 2+)
        if self._pageNumber > 1:
            self.drawString(54, 755, "PROVISIONAL PATENT SPECIFICATION — BASIC APPLICATION")
            self.setFont("Helvetica", 8)
            self.drawRightString(558, 755, "Identity-Calibrated Meeting Intelligence & Synchronized Review")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 747, 558, 747)

        # Footer (All pages)
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(54, 36, "PATENT APPLICATION DRAFT — CONFIDENTIAL & PROPRIETARY")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, page_text)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.75)
        self.line(54, 48, 558, 48)
        self.restoreState()

def build_patent_pdf(filename="Patent_Application_Basic.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    PRIMARY = colors.HexColor("#1e3a8a")       # Navy Blue 900
    SECONDARY = colors.HexColor("#0f172a")     # Slate 900
    TEXT_DARK = colors.HexColor("#1e293b")     # Slate 800
    TEXT_MUTED = colors.HexColor("#475569")    # Slate 600
    BG_LIGHT = colors.HexColor("#f8fafc")      # Slate 50
    ACCENT_BLUE = colors.HexColor("#2563eb")   # Blue 600
    BORDER_COLOR = colors.HexColor("#cbd5e1")  # Slate 300

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=PRIMARY,
        alignment=1, # Center
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=TEXT_MUTED,
        alignment=1,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=TEXT_DARK,
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    meta_label = ParagraphStyle(
        'MetaLabel',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=PRIMARY
    )

    meta_val = ParagraphStyle(
        'MetaVal',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=TEXT_DARK
    )

    claim_style = ParagraphStyle(
        'ClaimText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=14,
        textColor=TEXT_DARK,
        leftIndent=18,
        firstLineIndent=-14,
        spaceAfter=8
    )

    story = []

    # Title & Header
    story.append(Paragraph("PATENT APPLICATION SPECIFICATION", subtitle_style))
    story.append(Paragraph("SYSTEM AND METHOD FOR IDENTITY-CALIBRATED MEETING INTELLIGENCE, SYNCHRONIZED MULTIMODAL REVIEW, AND CRYPTOGRAPHIC AUDIT VERIFICATION", title_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY, spaceBefore=4, spaceAfter=12))

    # Meta Table (Docket Info)
    meta_data = [
        [
            Paragraph("<b>Filing Type:</b> Provisional Patent Application", meta_label),
            Paragraph("<b>Target Jurisdiction:</b> Intellectual Property Office (IPO / USPTO / PCT)", meta_label)
        ],
        [
            Paragraph("<b>Classification:</b> G06F 40/00, G10L 15/00, H04L 9/00", meta_val),
            Paragraph("<b>Status:</b> Ready for Submission / Formal Docketing", meta_val)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # 1. FIELD OF THE INVENTION
    story.append(Paragraph("1. FIELD OF THE INVENTION", h1_style))
    story.append(Paragraph(
        "The present invention relates generally to artificial intelligence systems for automated conversational documentation, "
        "and more specifically to a computerized system and computer-implemented method that captures multi-party meeting audio, "
        "identifies speakers using pre-calibrated voice profiles, generates structured executive minutes, links generated sentences directly "
        "to original audio timestamps for two-way synchronized playback, and seals final meeting records using cryptographic hash chains.",
        body_style
    ))

    # 2. BACKGROUND OF THE INVENTION
    story.append(Paragraph("2. BACKGROUND OF THE INVENTION", h1_style))
    story.append(Paragraph(
        "Modern remote and hybrid organizations generate high volumes of spoken deliberations across board meetings, strategic reviews, "
        "and civic assemblies. Existing transcription software provides generic speech-to-text text transcripts; however, these tools present "
        "three primary technical shortcomings:",
        body_style
    ))
    story.append(Paragraph("&bull; <b>Speaker Attribution Failure:</b> Conventional automatic speech recognition (ASR) struggles to accurately differentiate voices without enrolled acoustic calibrations, leading to misattributed decisions.", bullet_style))
    story.append(Paragraph("&bull; <b>Disconnection Between Minutes and Audio Proof:</b> When users read an AI-generated summary or action item, they cannot verify whether it accurately reflects what was said without manually scrubbing through hours of audio recordings.", bullet_style))
    story.append(Paragraph("&bull; <b>Vulnerability to Post-Meeting Tampering:</b> Standard word processing documents and cloud transcriptions lack cryptographic tamper-proofing, meaning minutes can be modified post-approval without detection.", bullet_style))
    story.append(Paragraph(
        "Accordingly, there is an unmet technical need for a lightweight, verifiable meeting intelligence platform providing deterministic audio-to-minutes alignment and tamper-evident cryptographic validation.",
        body_style
    ))

    # 3. SUMMARY OF THE INVENTION
    story.append(Paragraph("3. SUMMARY OF THE INVENTION", h1_style))
    story.append(Paragraph(
        "To overcome the limitations of the prior art, the present disclosure provides a streamlined, secure system for meeting governance:",
        body_style
    ))
    story.append(Paragraph(
        "<b>1. Pre-Calibrated Voice Identification:</b> Prior to or during meeting capture, participants enroll a short voice sample (e.g., 5 seconds) to create a normalized acoustic embedding. Spoken utterances are deterministically matched against enrolled profiles.",
        bullet_style
    ))
    story.append(Paragraph(
        "<b>2. Two-Way Synchronized Minutes Review:</b> Generated minutes (topics, decisions, action items) retain explicit bidirectional pointers to the source audio start and end timestamps. In a review studio, a user double-clicking any decision or sentence causes the master audio player to instantly seek and play that exact spoken segment, while visual highlight tracking follows real-time playback.",
        bullet_style
    ))
    story.append(Paragraph(
        "<b>3. Cryptographic Audit Chain:</b> When minutes are approved, the final text, attendee register, decisions, and original audio recording are bound into a cryptographic SHA-256 block hash linked to the prior organization block, ensuring absolute non-repudiation.",
        bullet_style
    ))

    # 4. BRIEF DESCRIPTION OF THE DRAWINGS
    story.append(Paragraph("4. BRIEF DESCRIPTION OF THE DRAWINGS", h1_style))
    story.append(Paragraph("<b>FIG. 1:</b> Block diagram illustrating the high-level system architecture, comprising audio ingestion, acoustic calibration, ASR diarization, and minutes generation engines.", bullet_style))
    story.append(Paragraph("<b>FIG. 2:</b> Flowchart illustrating the biometric enrollment and identity-matching verification process.", bullet_style))
    story.append(Paragraph("<b>FIG. 3:</b> Schematic layout of the Synchronized Review Studio, illustrating the persistent audio controller and interactive paragraph seeking.", bullet_style))
    story.append(Paragraph("<b>FIG. 4:</b> Diagram of the cryptographic audit hash ledger binding minutes versions and audio files into an immutable chain.", bullet_style))

    # 5. DETAILED DESCRIPTION OF PREFERRED EMBODIMENTS
    story.append(Paragraph("5. DETAILED DESCRIPTION OF THE INVENTION", h1_style))
    story.append(Paragraph(
        "The system operates across three fundamental operational layers:",
        body_style
    ))
    story.append(Paragraph(
        "<b>A. Capture & Diarization Engine:</b> Spoken audio is captured via client microphones or uploaded recording files. "
        "Audio is segmented into discrete conversational chunks and processed through a 16 kHz acoustic feature extractor. "
        "Cosine similarity scoring against pre-enrolled user voice profiles assigns authenticated speaker identities to each segment.",
        body_style
    ))
    story.append(Paragraph(
        "<b>B. Minutes Engine & Synchronized Alignment:</b> An AI pipeline extracts structured topics, decisions, and action items from the diarized text. "
        "Crucially, the system tags every minute paragraph with the start timestamp (e.g., 741 seconds) and end timestamp of its underlying dialogue. "
        "The web-based client maintains a persistent master audio player. User double-click events trigger instant audio seeking, while a time-update listener dynamically applies visual contrast styling to the currently active minute item.",
        body_style
    ))
    story.append(Paragraph(
        "<b>C. Cryptographic Audit Ledger:</b> Approved minutes records generate a composite SHA-256 hash incorporating the minutes payload, attendee roster, timestamp, and audio checksum. This hash is appended to an immutable database ledger, verifiable on demand.",
        body_style
    ))

    # 6. CLAIMS
    story.append(Paragraph("6. CLAIMS (BASIC SPECIFICATION)", h1_style))
    story.append(Paragraph(
        "We claim:",
        body_style
    ))
    story.append(Paragraph(
        "<b>1.</b> A computer-implemented meeting intelligence system comprising: "
        "a processor and memory storing instructions to: "
        "(a) receive a meeting audio recording comprising spoken statements from multiple participants; "
        "(b) attribute each statement to a specific participant using pre-calibrated acoustic embeddings; "
        "(c) generate structured meeting minutes comprising a plurality of text sections; "
        "(d) associate each text section with one or more exact time ranges within the meeting audio recording; and "
        "(e) provide an interactive graphical user interface configured to automatically seek and play the audio recording at the associated time range in response to a selection of a text section.",
        claim_style
    ))
    story.append(Paragraph(
        "<b>2.</b> The system of claim 1, wherein the interactive graphical user interface highlights the text section corresponding to the current playback position of the audio recording as playback progresses in real time.",
        claim_style
    ))
    story.append(Paragraph(
        "<b>3.</b> The system of claim 1, further configured to generate an immutable cryptographic hash combining the approved minutes text, participant attendance, and audio checksum, and record the cryptographic hash in a tamper-evident audit ledger.",
        claim_style
    ))

    # 7. ABSTRACT
    story.append(Paragraph("7. ABSTRACT", h1_style))
    story.append(Paragraph(
        "A system and method for identity-aware meeting intelligence and synchronized document review. "
        "The system captures multi-speaker audio, accurately identifies participants using calibrated voice profiles, "
        "and synthesizes structured minutes. Each minute paragraph is mapped to corresponding audio timestamps, enabling a user "
        "to double-click any statement or decision to immediately listen to the original recorded speech. "
        "Approved records are cryptographically sealed with SHA-256 hash chains to guarantee data integrity.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated basic patent application PDF: {filename}")

if __name__ == "__main__":
    build_patent_pdf()

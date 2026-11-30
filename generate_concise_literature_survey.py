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
            self.drawString(54, 755, "CONCISE LITERATURE SURVEY & PLATFORM COMPARISON MATRIX")
            self.setFont("Helvetica", 8)
            self.drawRightString(558, 755, "Competitive Analysis: Meetly, Otter, Fireflies, Fathom vs. Our Platform")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 747, 558, 747)

        # Footer (All pages)
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(54, 36, "EXECUTIVE BENCHMARK & LITERATURE REVIEW — CONCISE EDITION")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, page_text)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.75)
        self.line(54, 48, 558, 48)
        self.restoreState()

def build_literature_survey_pdf(filename="Literature_Survey_Concise.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()
    
    PRIMARY = colors.HexColor("#1e3a8a")       # Navy Blue 900
    TEXT_DARK = colors.HexColor("#1e293b")     # Slate 800
    TEXT_MUTED = colors.HexColor("#475569")    # Slate 600
    BG_LIGHT = colors.HexColor("#f8fafc")      # Slate 50
    BORDER_COLOR = colors.HexColor("#cbd5e1")  # Slate 300
    
    # Platform badge colors
    COLOR_HEADER_BG = colors.HexColor("#0f172a")
    COLOR_OURS_BG = colors.HexColor("#eff6ff")
    COLOR_ACCENT = colors.HexColor("#2563eb")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=PRIMARY,
        alignment=1,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=TEXT_MUTED,
        alignment=1,
        spaceAfter=10
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=PRIMARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=TEXT_DARK,
        spaceAfter=6
    )

    th_style = ParagraphStyle(
        'TH',
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white,
        alignment=1
    )

    td_style = ParagraphStyle(
        'TD',
        fontName='Helvetica',
        fontSize=7,
        leading=9,
        textColor=TEXT_DARK
    )

    td_center = ParagraphStyle(
        'TDCenter',
        parent=td_style,
        alignment=1
    )

    td_ours = ParagraphStyle(
        'TDOurs',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=PRIMARY,
        alignment=1
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("LITERATURE SURVEY & PLATFORM COMPARISON", title_style))
    story.append(Paragraph("A Concise Comparative Evaluation of Modern Meeting Intelligence Platforms and Architectural Governance Systems", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.2, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    # Executive Overview
    story.append(Paragraph("1. EXECUTIVE OVERVIEW", h1_style))
    story.append(Paragraph(
        "Automated conversational AI platforms have evolved from simple transcription bots into multifaceted meeting assistants. "
        "This concise survey compares leading commercial meeting intelligence platforms—specifically evaluating <b>Meetly</b>, <b>Otter.ai</b>, "
        "<b>Fireflies.ai</b>, <b>Fathom</b>, and <b>Microsoft Teams Copilot</b>—against <b>Our Platform</b> (Identity-Aware Meeting Intelligence & Governance System). "
        "While commercial platforms excel at cloud-based call summaries, they lack speaker biometric calibration, two-way synchronized audio-to-minutes verification, "
        "and cryptographic tamper-evident audit logging required for enterprise and institutional governance.",
        body_style
    ))

    # Profiles of Compared Platforms
    story.append(Paragraph("2. SURVEYED PLATFORMS", h1_style))
    platforms_text = (
        "<b>1. Meetly (meetly.ai):</b> Remote meeting assistant providing bot-based automated transcription, AI note-taking, action item detection, and chat Q&A over recorded meetings.<br/>"
        "<b>2. Otter.ai:</b> Cloud-based transcription service offering automated meeting recaps, live slide capture, and collaborative team workspace channels.<br/>"
        "<b>3. Fireflies.ai:</b> Conversational AI bot that integrates with calendar invites to record, transcribe, search conversations, and generate CRM soundbites.<br/>"
        "<b>4. Fathom:</b> Free/freemium Zoom, Meet, and Teams AI notetaker focusing on personal productivity and automated CRM sync.<br/>"
        "<b>5. Microsoft Teams Copilot:</b> In-ecosystem LLM summarization tool generating meeting bullet points and sentiment for enterprise tenants.<br/>"
        "<b>6. Our Platform:</b> Governance-first meeting intelligence engine featuring 5-second acoustic voice calibration, YouTube-style two-way synchronized audio seeking, and SHA-256 tamper-evident blockchain-style hash sealing."
    )
    story.append(Paragraph(platforms_text, body_style))
    story.append(Spacer(1, 4))

    # TABLE 1: Core Feature & Capability Matrix
    story.append(Paragraph("3. TABLE 1: CORE FEATURE & CAPABILITY COMPARISON MATRIX", h1_style))
    
    t1_headers = [
        Paragraph("<b>Capability / Feature</b>", th_style),
        Paragraph("<b>Meetly</b>", th_style),
        Paragraph("<b>Otter.ai</b>", th_style),
        Paragraph("<b>Fireflies.ai</b>", th_style),
        Paragraph("<b>Fathom</b>", th_style),
        Paragraph("<b>MS Copilot</b>", th_style),
        Paragraph("<b>Our Platform</b>", th_style),
    ]

    t1_rows = [
        t1_headers,
        [
            Paragraph("Automated ASR Transcription", td_style),
            Paragraph("Yes (Cloud)", td_center),
            Paragraph("Yes (Cloud)", td_center),
            Paragraph("Yes (Cloud)", td_center),
            Paragraph("Yes (Cloud)", td_center),
            Paragraph("Yes (Cloud)", td_center),
            Paragraph("<b>Yes (Local/Cloud)</b>", td_ours)
        ],
        [
            Paragraph("AI Meeting Summaries & Tasks", td_style),
            Paragraph("Yes", td_center),
            Paragraph("Yes", td_center),
            Paragraph("Yes", td_center),
            Paragraph("Yes", td_center),
            Paragraph("Yes", td_center),
            Paragraph("<b>Yes (Structured)</b>", td_ours)
        ],
        [
            Paragraph("Acoustic Voice Calibration (5s)", td_style),
            Paragraph("No", td_center),
            Paragraph("Partial (Voiceprint)", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No (SSO Only)", td_center),
            Paragraph("<b>Yes (Calibrated)</b>", td_ours)
        ],
        [
            Paragraph("Two-Way Minutes-to-Audio Sync", td_style),
            Paragraph("No", td_center),
            Paragraph("Partial (Transcript)", td_center),
            Paragraph("Partial (Transcript)", td_center),
            Paragraph("Partial (Transcript)", td_center),
            Paragraph("No", td_center),
            Paragraph("<b>Yes (Double-Click)</b>", td_ours)
        ],
        [
            Paragraph("Interactive Minute Audio Seeking", td_style),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("<b>Yes (YouTube-Style)</b>", td_ours)
        ],
        [
            Paragraph("Cryptographic Hash Chain Seal", td_style),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("<b>Yes (SHA-256)</b>", td_ours)
        ],
        [
            Paragraph("Air-Gapped / Offline Local Vault", td_style),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("No", td_center),
            Paragraph("<b>Yes (Full Support)</b>", td_ours)
        ],
        [
            Paragraph("Multi-Format Export (PDF, DOCX)", td_style),
            Paragraph("PDF / Text", td_center),
            Paragraph("PDF / DOCX", td_center),
            Paragraph("PDF / DOCX", td_center),
            Paragraph("Text Only", td_center),
            Paragraph("Word / OneNote", td_center),
            Paragraph("<b>PDF, DOCX, Ledger</b>", td_ours)
        ]
    ]

    col_widths_1 = [130, 65, 68, 68, 65, 68, 76]
    table1 = Table(t1_rows, colWidths=col_widths_1)
    table1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_HEADER_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('BACKGROUND', (-1,1), (-1,-1), COLOR_OURS_BG),
        ('ROWBACKGROUNDS', (0,1), (-2,-1), [colors.white, BG_LIGHT]),
    ]))
    story.append(table1)
    story.append(Spacer(1, 8))

    # TABLE 2: Security, Sovereignty & Synchronization Matrix
    story.append(Paragraph("4. TABLE 2: DATA SOVEREIGNTY, SECURITY & VERIFICATION MATRIX", h1_style))

    t2_headers = [
        Paragraph("<b>Dimension</b>", th_style),
        Paragraph("<b>Meetly</b>", th_style),
        Paragraph("<b>Otter.ai</b>", th_style),
        Paragraph("<b>Fireflies.ai</b>", th_style),
        Paragraph("<b>Our Platform</b>", th_style),
    ]

    t2_rows = [
        t2_headers,
        [
            Paragraph("<b>Data Hosting Model</b>", td_style),
            Paragraph("Multi-tenant public cloud (US)", td_style),
            Paragraph("Multi-tenant AWS / Cloud", td_style),
            Paragraph("Multi-tenant cloud (GCP/AWS)", td_style),
            Paragraph("<b>Self-Hosted / Hybrid / Local Edge</b>", td_ours)
        ],
        [
            Paragraph("<b>Audio Tamper Verification</b>", td_style),
            Paragraph("None (Stored as plain media)", td_style),
            Paragraph("None (Static S3 bucket)", td_style),
            Paragraph("None (Static storage)", td_style),
            Paragraph("<b>SHA-256 Bit-level Hash Validation</b>", td_ours)
        ],
        [
            Paragraph("<b>Minutes-to-Audio Mapping</b>", td_style),
            Paragraph("None (Separate summary text)", td_style),
            Paragraph("Linear text only; no minute sync", td_style),
            Paragraph("Keyword search jumps audio", td_style),
            Paragraph("<b>Deterministic Minute-Segment Range</b>", td_ours)
        ],
        [
            Paragraph("<b>Speaker Identity Guarantee</b>", td_style),
            Paragraph("Zoom/Google Meet display name", td_style),
            Paragraph("Heuristic voiceprint match", td_style),
            Paragraph("Calendar attendee email match", td_style),
            Paragraph("<b>Biometric Cosine Vector Matching</b>", td_ours)
        ],
        [
            Paragraph("<b>Compliance & Non-Repudiation</b>", td_style),
            Paragraph("Commercial SaaS terms", td_style),
            Paragraph("SOC 2 Type II", td_style),
            Paragraph("SOC 2 Type II", td_style),
            Paragraph("<b>Cryptographic Ledger Audit Trail</b>", td_ours)
        ]
    ]

    col_widths_2 = [140, 130, 130, 140]
    table2 = Table(t2_rows, colWidths=[130, 130, 135, 145])
    table2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_HEADER_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('BACKGROUND', (-1,1), (-1,-1), COLOR_OURS_BG),
        ('ROWBACKGROUNDS', (0,1), (-2,-1), [colors.white, BG_LIGHT]),
    ]))
    story.append(table2)
    story.append(Spacer(1, 8))

    # Key Differentiation Summary
    story.append(Paragraph("5. KEY TECHNICAL DIFFERENTIATORS & GAP ANALYSIS", h1_style))
    gap_summary = (
        "<b>1. Real-Time Audio-to-Minutes Alignment (The YouTube Experience):</b> Whereas tools like Meetly and Fireflies present an AI summary completely detached from the original audio file, Our Platform links every minute item to exact source timestamps. Double-clicking any paragraph seeks and plays the discussion instantly.<br/>"
        "<b>2. Acoustic Calibration vs. Name Tagging:</b> Conventional tools rely on meeting bot metadata (e.g., user screen names) which fails in physical or mixed rooms. Our Platform matches utterances against 5-second calibrated acoustic profiles.<br/>"
        "<b>3. Cryptographic Non-Repudiation:</b> Unlike commercial SaaS tools where notes can be modified after the call without detection, Our Platform seals the minutes text, attendance register, and audio checksum into an immutable SHA-256 ledger chain."
    )
    story.append(Paragraph(gap_summary, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated concise literature survey PDF: {filename}")

if __name__ == "__main__":
    build_literature_survey_pdf()

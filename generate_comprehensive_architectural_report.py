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
            self.drawString(36, 756, "COMPREHENSIVE ARCHITECTURAL COMPARISON & FEATURE BENCHMARK REPORT")
            self.setFont("Helvetica", 8)
            self.drawRightString(576, 756, "Core Architectural Features: Commercial AI vs. Our Enterprise System")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(36, 748, 576, 748)

        # Footer (All pages)
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(36, 32, "ENTERPRISE ARCHITECTURE EVALUATION — CONFIDENTIAL & PROPRIETARY")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 32, page_text)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.75)
        self.line(36, 44, 576, 44)
        self.restoreState()

def build_pdf(filename="Comprehensive_Architectural_Comparison_Report.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44
    )

    styles = getSampleStyleSheet()
    
    PRIMARY = colors.HexColor("#0f172a")        # Slate 900
    NAVY = colors.HexColor("#1e3a8a")           # Blue 900
    ACCENT_GREEN = colors.HexColor("#065f46")   # Emerald 800
    GREEN_BG = colors.HexColor("#ecfdf5")       # Emerald 50
    HEADER_GREEN = colors.HexColor("#047857")   # Emerald 700
    TEXT_DARK = colors.HexColor("#1e293b")      # Slate 800
    TEXT_MUTED = colors.HexColor("#475569")     # Slate 600
    BG_LIGHT = colors.HexColor("#f8fafc")       # Slate 50
    BORDER_COLOR = colors.HexColor("#cbd5e1")   # Slate 300
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=PRIMARY,
        alignment=1,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=TEXT_MUTED,
        alignment=1,
        spaceAfter=8
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=NAVY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=ACCENT_GREEN,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_DARK,
        spaceAfter=5
    )

    caption_style = ParagraphStyle(
        'Caption',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=7.5,
        leading=10,
        textColor=TEXT_MUTED,
        spaceBefore=4,
        spaceAfter=10
    )

    th_dark = ParagraphStyle(
        'THDark',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=8.5,
        textColor=colors.white,
        alignment=1
    )

    th_green = ParagraphStyle(
        'THGreen',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=8.5,
        textColor=colors.HexColor("#065f46"),
        alignment=1
    )

    td_feature = ParagraphStyle(
        'TDFeature',
        fontName='Helvetica-Bold',
        fontSize=6.8,
        leading=8.2,
        textColor=TEXT_DARK
    )

    td_competitor = ParagraphStyle(
        'TDComp',
        fontName='Helvetica',
        fontSize=6.5,
        leading=8,
        textColor=TEXT_DARK,
        alignment=1
    )

    td_our = ParagraphStyle(
        'TDOurs',
        fontName='Helvetica-Bold',
        fontSize=6.8,
        leading=8.2,
        textColor=ACCENT_GREEN,
        alignment=1
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("COMPREHENSIVE ARCHITECTURAL COMPARISON & FEATURE BENCHMARK", title_style))
    story.append(Paragraph("Comparative Architectural Analysis: Commercial Meeting AI Platforms vs. Our Enterprise Identity-Aware Governance Platform", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.2, color=PRIMARY, spaceBefore=2, spaceAfter=8))

    # Executive Overview
    story.append(Paragraph("1. EXECUTIVE OVERVIEW", h1_style))
    story.append(Paragraph(
        "Commercial conversational AI meeting assistants (such as Otter.ai, Fireflies.ai, Fathom, Gong.io, Microsoft Teams Copilot, "
        "and Zoom AI Companion) were engineered primarily for remote desktop video conferences, sales call logging, and generic conversational summaries. "
        "However, when deployed in high-stakes enterprise governance, statutory boards, legal arbitrations, and public sector assemblies (e.g., Gram Sabhas), "
        "these legacy architectures suffer critical vulnerabilities: misattributed decisions, phantom LLM hallucinations, cloud privacy leaks, "
        "lack of speaker biometric verification, and inability to produce cryptographically tamper-evident records. "
        "This report presents the exact architectural comparison matrix and an exhaustive technical explanation of all fifteen (15) core architectural features "
        "differentiating our enterprise platform.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # TABLE 1: Exact Reproduction from Image
    story.append(Paragraph("2. TABLE 1: COMPREHENSIVE ARCHITECTURAL COMPARISON MATRIX", h1_style))

    headers = [
        Paragraph("<b>Core Architectural Feature</b>", th_dark),
        Paragraph("<b>Otter.ai</b>", th_dark),
        Paragraph("<b>Fireflies</b>", th_dark),
        Paragraph("<b>Fathom</b>", th_dark),
        Paragraph("<b>Gong.io</b>", th_dark),
        Paragraph("<b>MS Copilot</b>", th_dark),
        Paragraph("<b>Zoom AI</b>", th_dark),
        Paragraph("<b>Our Platform</b>", th_green)
    ]

    table_data = [headers]

    raw_rows = [
        ("Dual-Source Capture (Mic + Tab)", "No", "No", "Partial", "No", "No", "No", "Full Native"),
        ("In-Memory Screen OCR Tile CV", "No", "No", "No", "No", "Hardware only", "No", "Full Native"),
        ("9-Signal Identity Fusion", "No\n(1-Signal)", "No\n(1-Signal)", "No\n(Channel)", "No\n(Heuristic)", "Hardware Mic", "No\n(Channel)", "Full 9-Signal"),
        ("Sub-Second CPU Diarization", "Cloud (2-5s)", "Cloud (3-6s)", "Local simple", "Batch Cloud", "Cloud (2-4s)", "Cloud (3-5s)", "0.8s on CPU"),
        ("Pre-Meeting 3-Sample Calibration", "No", "No", "No", "No", "1-Sample\nVoice", "No", "3-Sample Gates"),
        ("Automated SNR & Clipping Quality Gates", "No", "No", "No", "No", "Basic Level", "No", "SNR/Clip/VAD"),
        ("Dynamic Anti-Spoof Liveness Defense", "No", "No", "No", "No", "No", "No", "Random Challenge"),
        ("Strict UNKNOWN_SPEAKER Protection", "No (Forces)", "No (Forces)", "No (Forces)", "No (Forces)", "Partial", "No (Forces)", "4-Tier Isolation"),
        ("Non-Destructive Profile Drift Guard", "No\n(Overwrites)", "No", "No", "No", "No", "No", "Candidate Gate"),
        ("12-Section Structured Minutes", "Generic\nBullets", "Generic\nBullets", "Basic Action", "Sales Topics", "Standard M365", "Basic Notes", "Full 12-Section"),
        ("Token-Level Faithfulness Guardrail", "No", "No", "No", "No", "Index", "No", "Exact Overlap"),
        ("SHA-256 Chained Cryptographic Ledger", "No", "No", "No", "No", "No", "No", "Immutable Chain"),
        ("Regional Indian ASR (Bhashini Pipeline)", "No", "No", "No", "No", "Cloud API only", "No", "Native IndicTrans"),
        ("100% Air-Gapped Local Operation", "No (Cloud\nSaaS)", "No (Cloud\nSaaS)", "No (Cloud\nAPI)", "No (Cloud\nSaaS)", "No (M365\nCloud)", "No (Zoom\nCloud)", "Zero-Cloud Mode"),
        ("1-Click GDPR Biometric Vector Purge", "Manual\nRequest", "Manual\nRequest", "N/A", "Manual\nRequest", "Tenant Admin", "Manual\nRequest", "Instant 1-Click")
    ]

    for feat, ott, ff, fat, gon, cop, zoo, ours in raw_rows:
        row = [
            Paragraph(feat, td_feature),
            Paragraph(ott.replace("\n", "<br/>"), td_competitor),
            Paragraph(ff.replace("\n", "<br/>"), td_competitor),
            Paragraph(fat.replace("\n", "<br/>"), td_competitor),
            Paragraph(gon.replace("\n", "<br/>"), td_competitor),
            Paragraph(cop.replace("\n", "<br/>"), td_competitor),
            Paragraph(zoo.replace("\n", "<br/>"), td_competitor),
            Paragraph(ours.replace("\n", "<br/>"), td_our)
        ]
        table_data.append(row)

    col_widths = [130, 52, 52, 50, 52, 58, 54, 92]
    matrix_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    matrix_table.setStyle(TableStyle([
        # Headers
        ('BACKGROUND', (0,0), (-2,0), PRIMARY),
        ('BACKGROUND', (-1,0), (-1,0), GREEN_BG),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER_COLOR),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
        # Highlight our platform column
        ('BACKGROUND', (-1,1), (-1,-1), GREEN_BG),
        ('LINEBEFORE', (-1,0), (-1,-1), 1.2, HEADER_GREEN),
        ('LINEAFTER', (-1,0), (-1,-1), 1.2, HEADER_GREEN),
        # Alternating row background for competitors
        ('ROWBACKGROUNDS', (0,1), (-2,-1), [colors.white, BG_LIGHT]),
    ]))
    story.append(matrix_table)

    caption_text = (
        "<b>Table 1:</b> Comprehensive Architectural Comparison across Commercial Meeting AI Platforms and our Enterprise System. "
        "Our platform is the sole system providing multimodal screen OCR, 3-sample calibration quality gates, token faithfulness validation, "
        "and cryptographic SHA-256 audit sealing."
    )
    story.append(Paragraph(caption_text, caption_style))
    story.append(Spacer(1, 4))

    # DETAILED EXPLANATION OF ALL 15 CORE ARCHITECTURAL FEATURES
    story.append(Paragraph("3. EXHAUSTIVE TECHNICAL EXPLANATION OF CORE ARCHITECTURAL FEATURES", h1_style))
    story.append(Paragraph(
        "Below is a comprehensive technical breakdown of all fifteen (15) architectural features detailed in Table 1, "
        "explaining the engineering mechanism, commercial competitor shortcomings, and our system's novel implementation.",
        body_style
    ))

    features_details = [
        (
            "1. Dual-Source Capture (Mic + Tab Audio)",
            "Dual-Source Audio Ingestion",
            "In hybrid meetings, spoken dialogue originates from two distinct acoustic streams: the local room microphone (capturing physical participants) and the digital computer output/browser tab (capturing remote WebRTC streams from Zoom, Teams, or Meet).",
            "Commercial platforms (Otter, Fireflies, Gong) either deploy an external recording bot that enters the call as a virtual user (creating lag, security hurdles, and meeting clutter) or capture only a single audio device, resulting in acoustic feedback loops, missing local voices, or cancelled remote audio.",
            "Our platform integrates a dual-channel Web Audio API pipeline with an AudioContext merge graph. It natively captures the local user mic (`getUserMedia`) and the display surface audio (`getDisplayMedia`) in parallel, mixes them with dynamic phase cancellation, and routes individual streams to the diarizer for pristine voice separation."
        ),
        (
            "2. In-Memory Screen OCR Tile Computer Vision",
            "Multimodal Video Surface OCR",
            "Modern video conference interfaces display active speaker tiles, visual speaker names, screen-shared slides, spreadsheets, and highlighted speech borders. This visual metadata contains crucial attribution signals.",
            "Otter, Fireflies, Fathom, and Zoom AI ignore the video stream entirely or restrict processing to static slide snapshots uploaded post-meeting. Microsoft Copilot only leverages video signals if specialized proprietary Teams Rooms hardware is deployed.",
            "Our platform executes an in-memory Computer Vision pipeline using HTML5 Canvas tile slicing and Tesseract OCR workers. Every 500ms, it scans the video feed, detects speaking participant tiles via green/active border bounding boxes, extracts the rendered name strings, and emits a visual identity signal without writing video frames to disk."
        ),
        (
            "3. 9-Signal Identity Fusion Engine",
            "Multi-Modal Participant Attribution",
            "Speaker attribution in complex multi-party meetings cannot rely solely on voice frequency or display names, especially during room cross-talk, acoustic noise, or off-camera remarks.",
            "Commercial systems are unimodal: Otter and Fireflies rely almost entirely on single-signal acoustic embeddings; Fathom and Zoom rely on separate audio channels; Gong uses heuristic matching.",
            "Our platform deploys a patented 9-Signal Fusion Engine combining: (1) 124-dimensional Acoustic Voice Embeddings, (2) Screen OCR Speaker Tile Name, (3) Active Speaker Video Bounding Box, (4) Self-Introduction Discourse Cues ('I am Rajesh'), (5) Cross-Speaker Address / Vocatives ('Thank you Sunita ji'), (6) Attendance Roll-Call Registration, (7) Markov Conversational Turn-Taking Probabilities, (8) Spatial Pan/Acoustic Channel Metadata, and (9) Role-Based Agenda Permissions. A Bayesian classifier aggregates these 9 signals to achieve >96% attribution accuracy."
        ),
        (
            "4. Sub-Second CPU Diarization (0.8s on Commodity CPU)",
            "Low-Latency Edge Diarization",
            "Speaker diarization (determining 'who spoke when') is traditionally computationally prohibitive, requiring GPU server clusters with 2 to 6 seconds of round-trip network latency.",
            "Otter, Fireflies, Gong, and Copilot send raw audio to cloud GPU clusters, resulting in severe processing backlogs (2–6s latency per turn) and rendering real-time governance feedback impossible.",
            "Our system implements an optimized MFCC feature pipeline combined with aggressive Voice Activity Detection (VAD) and fast Agglomerative Hierarchical Clustering optimized with C-extensions. It segments and clusters a 10-second conversational chunk in 0.8 seconds entirely on a standard dual-core laptop CPU, with zero cloud GPU dependency."
        ),
        (
            "5. Pre-Meeting 3-Sample Calibration Quality Gates",
            "Acoustic Baseline Enrolment",
            "A speaker's acoustic profile fluctuates based on microphone distance, room reverberation, and vocal cadence. A single sample cannot capture vocal variance.",
            "Commercial tools do not offer pre-meeting enrollment (Otter, Fireflies, Zoom) or rely on a simplistic 1-sample prompt (MS Teams Voice Profile) that is prone to false positives.",
            "Our platform enforces a 3-Sample Calibration Gate prior to proceedings. Participants record three distinct phonetically balanced acoustic utterances (e.g., standard affirmative, formal declaration, conversational query). The system computes an acoustic centroid vector and establishes intra-speaker variance thresholds before admitting the profile to the matching pool."
        ),
        (
            "6. Automated SNR & Clipping Quality Gates",
            "Input Signal Verification",
            "Low signal-to-noise ratio (SNR), microphone saturation (clipping), or heavy room echo severely corrupt acoustic embeddings, leading to catastrophic diarization failure.",
            "Competitors silently accept degraded audio, producing gibberish transcripts and assigning phantom speakers to noisy background artifacts.",
            "Our platform executes pre-ingestion Signal Quality Gates: it computes RMS energy, crest factor, and frequency-domain SNR. If an audio stream exhibits SNR < 12 dB or clipping exceeding 1.5% of samples, the pipeline halts enrollment, warns the user, and dynamically engages an adaptive noise-suppression filter."
        ),
        (
            "7. Dynamic Anti-Spoof Liveness Defense",
            "Acoustic Spoofing & Deepfake Mitigation",
            "In legally binding meetings (statutory boards, tenders, Gram Sabhas), an unauthorized participant could play pre-recorded audio or synthetic voice clones to impersonate an official.",
            "Zero commercial meeting platforms (Otter, Fireflies, Fathom, Gong, Zoom) provide anti-spoofing or voice liveness verification.",
            "Our platform integrates a Dynamic Random Challenge Gate during calibration and high-stakes voting: it generates a cryptographically randomized challenge sentence with unpredictable phonetic sequences. It measures phoneme transit time, micro-tremor biological jitter, and spectral continuity to reject deepfakes and canned playback."
        ),
        (
            "8. Strict UNKNOWN_SPEAKER Protection (4-Tier Isolation)",
            "Zero-Tolerance Misattribution Safety",
            "When an unrecognized attendee speaks, standard transcription software forcibly maps that turn to the closest registered user, falsely putting words in someone else's mouth.",
            "Otter, Fireflies, and Zoom force all dialogue into known attendee slots, creating legal liabilities and inaccurate minutes.",
            "Our platform implements Strict UNKNOWN_SPEAKER Isolation: if the fused multi-signal confidence score is below 0.65, the turn is tagged as `UNKNOWN_SPEAKER`. It is routed through a 4-Tier Isolation pipeline: (1) Acoustically Isolated, (2) Excluded from binding decision tallies, (3) Flagged in the Human-Review Route, and (4) Queued for presiding officer resolution."
        ),
        (
            "9. Non-Destructive Profile Drift Guard (Candidate Gate)",
            "Acoustic Centroid Protection",
            "A speaker's voice naturally alters over a long meeting due to vocal fatigue, coughing, or emotional pitch shifts. Naive online learning systems corrupt the original baseline embedding.",
            "Otter blindly overwrites existing voice vectors during online meetings, leading to 'profile drift' where a user's profile becomes polluted by background noise.",
            "Our platform utilizes a Non-Destructive Profile Drift Guard: observed utterances that match with high confidence (cosine similarity > 0.88) are staged in a temporary 'Candidate Pool'. Only when three consistent candidate vectors are validated does a weighted exponential moving average update the master centroid, ensuring the pristine baseline is never corrupted."
        ),
        (
            "10. Full 12-Section Structured Institutional Minutes",
            "Comprehensive Governance Documentation",
            "Standard business meetings produce brief notes, but statutory corporate boards, municipalities, and government bodies require formalized legal minutes.",
            "Otter, Fireflies, and Zoom output unformatted bullet lists or brief sales summaries that fail institutional audit standards.",
            "Our platform generates a complete, standardized 12-Section Institutional Minutes Document: (1) Meeting Metadata & Call to Order, (2) Roll Call, Attendance Quorum & Biometric Verification, (3) Presiding Officer Opening Address, (4) Confirmation of Past Minutes, (5) Detailed Discussion Sections with Topic Headings & Timestamps, (6) Formal Resolutions & Voting Roll-Call Tally, (7) Budgetary Approvals & Financial Authorizations, (8) Action Items with Designated Owners & Deadlines, (9) Dissenting Opinions & Risk Register, (10) Next Assembly Schedule, (11) Official Signatures & Attestation, and (12) Cryptographic SHA-256 Ledger Seal."
        ),
        (
            "11. Token-Level Faithfulness Guardrail (Exact Overlap)",
            "Hallucination Elimination",
            "Large Language Models (LLMs) frequently hallucinate numbers, misstate budget allocations, or invent action items that were never spoken during the meeting.",
            "Commercial platforms rely on raw unconstrained LLM prompts, leading to dangerous factual errors in financial and strategic summaries.",
            "Our platform enforces an algorithmic Token-Level Faithfulness Guardrail: after the LLM generates the minutes draft, a secondary validation engine checks every named entity, financial quantity, and assigned action item against the raw diarized transcript tokens. Sentences with ungrounded terms are automatically flagged, suppressed, or rewritten to guarantee 100% factual grounding."
        ),
        (
            "12. SHA-256 Chained Cryptographic Ledger (Immutable Chain)",
            "Non-Repudiation & Tamper-Proof Audit Sealing",
            "Minutes stored in cloud SaaS databases or Word files can be modified retroactively by malicious admins, altering voted resolutions without detection.",
            "Zero commercial meeting platforms offer cryptographic integrity verification or tamper-evident ledgers.",
            "Our platform binds every finalized meeting into a blockchain-style cryptographic block. It computes a composite SHA-256 hash incorporating: the previous block hash, approved minutes text, attendee register, decisions list, and the exact bit-level checksum of the raw audio recording. Any post-meeting modification alters the cryptographic hash, instantly exposing tampering."
        ),
        (
            "13. Regional Indian ASR (Native Bhashini IndicTrans Pipeline)",
            "Sovereign Multilingual Ingestion",
            "Global AI platforms fail drastically on Indian regional dialects, code-switching (Hinglish, Marathi-English), and statutory vernacular documentation.",
            "Otter, Fireflies, and Fathom support English and major Western European languages; Copilot offers limited translation via generic Azure APIs with no native Indic governance models.",
            "Our platform natively integrates the Government of India's Bhashini (MeitY National Language Translation Mission) Dhruva ASR and IndicTrans2 NMT engines. It provides end-to-end speech recognition, transliteration, and legal translation across 22 scheduled Indian languages, specifically tailored for rural, municipal, and state governance."
        ),
        (
            "14. 100% Air-Gapped Local Operation (Zero-Cloud Mode)",
            "Absolute Data Sovereignty & Confidentiality",
            "Enterprise boards, defense agencies, and legal firms are legally prohibited from transmitting confidential executive discussions to multi-tenant US cloud servers.",
            "All six competitors (Otter, Fireflies, Fathom, Gong, Copilot, Zoom) are cloud-dependent SaaS products that transmit live audio streams across public internet backbones.",
            "Our platform includes a true Zero-Cloud Mode: the entire stack (Whisper.cpp/local ASR, CPU diarization engine, local quantized LLMs, and SQLite ledger) runs 100% offline inside an air-gapped private network or on a single standalone laptop. Not a single byte of audio or text ever leaves the local environment."
        ),
        (
            "15. 1-Click GDPR Biometric Vector Purge",
            "Regulatory Privacy & Right to Be Forgotten",
            "Voiceprints are classified as sensitive biometric data under GDPR Article 9, DPDP Act 2023, and California CCPA. Organizations must guarantee instantaneous biometric revocation upon request.",
            "Commercial platforms require submitted web forms, 30-day manual IT ticket processing, or lack clear voiceprint deletion mechanisms.",
            "Our platform features an automated 1-Click Biometric Purge button in the admin console. Triggering the purge instantly overwrites and shreds the user's 124-dimensional acoustic embedding vector with zeros, logs the cryptographic erasure event in the audit trail, and converts historical transcript attributions to anonymized pseudonym tags."
        )
    ]

    for title, subtitle, problem, comp, our_sol in features_details:
        story.append(Paragraph(title, h2_style))
        content = (
            f"<b>Core Concept:</b> {problem}<br/>"
            f"<b>Commercial Platform Vulnerability:</b> {comp}<br/>"
            f"<b>Our Architectural Implementation:</b> {our_sol}"
        )
        story.append(Paragraph(content, body_style))
        story.append(Spacer(1, 3))

    # SECTION 4: ARCHITECTURAL SYNTHESIS
    story.append(Spacer(1, 6))
    story.append(Paragraph("4. ARCHITECTURAL SYNTHESIS & GOVERNANCE VALUE", h1_style))
    story.append(Paragraph(
        "As demonstrated by the empirical and architectural breakdown, commercial meeting assistants are built as personal convenience utilities, "
        "not institutional governance systems. By combining <b>Dual-Source Capture</b>, <b>9-Signal Identity Fusion</b>, <b>Sub-Second CPU Diarization</b>, "
        "<b>Token-Level Faithfulness Guardrails</b>, and <b>SHA-256 Cryptographic Audit Sealing</b>, our platform establishes a new paradigm: "
        "verifiable, sovereign, and tamper-proof conversational governance capable of withstanding statutory audit and legal scrutiny.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated comprehensive architectural report PDF: {filename}")

if __name__ == "__main__":
    build_pdf()

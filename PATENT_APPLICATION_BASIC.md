# PROVISIONAL PATENT APPLICATION SPECIFICATION

**TITLE OF THE INVENTION:**  
**SYSTEM AND METHOD FOR IDENTITY-CALIBRATED MEETING INTELLIGENCE, SYNCHRONIZED MULTIMODAL REVIEW, AND CRYPTOGRAPHIC AUDIT VERIFICATION**

---

### DOCKET & CLASSIFICATION SUMMARY
- **Filing Type:** Provisional Patent Application (Basic Specification)
- **International Patent Classification (IPC):** G06F 40/00 (Text Processing), G10L 15/00 (Speech Recognition), H04L 9/00 (Cryptographic Governance)
- **Status:** Initial Basic Application

---

## 1. FIELD OF THE INVENTION
The present invention relates generally to artificial intelligence systems for automated conversational documentation and governance. More specifically, the present invention relates to a computerized system and computer-implemented method that captures multi-party meeting audio, identifies speakers using pre-calibrated voice profiles, generates structured executive minutes, links generated sentences directly to original audio timestamps for two-way synchronized playback, and seals final meeting records using cryptographic hash chains.

---

## 2. BACKGROUND OF THE INVENTION
Modern remote and hybrid organizations generate high volumes of spoken deliberations across executive boards, engineering teams, and governance assemblies. Existing meeting transcription tools (e.g., Otter.ai, Fireflies.ai, Meetly, and generic AI summarizers) present three fundamental technical deficiencies:

1. **Speaker Attribution Failure:** Conventional automated speech recognition (ASR) struggles to differentiate acoustic overlaps and distinct speakers without pre-enrolled acoustic profiles, resulting in frequent misattribution of critical statements.
2. **Disconnection Between Minutes and Audio Proof:** When stakeholders review an AI-generated summary, decision, or action item, they cannot verify whether it accurately reflects what was actually said without manually scrubbing through hours of audio recordings.
3. **Vulnerability to Post-Meeting Tampering:** Standard word-processing minutes and plain-text cloud records lack tamper-evident integrity mechanisms, meaning sensitive resolutions can be altered post-approval without an auditable signature trail.

Accordingly, there is an unmet technical need for a lightweight, verifiable meeting intelligence platform providing deterministic audio-to-minutes alignment and tamper-evident cryptographic validation.

---

## 3. SUMMARY OF THE INVENTION
To overcome the limitations of the prior art, the present disclosure provides a streamlined, secure system for meeting governance:

1. **Pre-Calibrated Voice Identification:** Prior to or during meeting capture, participants enroll a brief voice calibration sample (e.g., 5 seconds) to create a normalized acoustic embedding. Spoken utterances are deterministically matched against enrolled profiles.
2. **Two-Way Synchronized Minutes Review:** Generated minutes (topics, decisions, action items) retain explicit bidirectional pointers to the source audio start and end timestamps. In an interactive review studio, a user double-clicking any decision or sentence causes the master audio player to instantly seek and play that exact spoken segment, while visual highlight tracking follows real-time playback.
3. **Cryptographic Audit Chain:** When minutes are approved, the final text, attendee register, decisions, and original audio recording are bound into a cryptographic SHA-256 block hash linked to the prior organizational block, ensuring absolute non-repudiation and data sovereignty.

---

## 4. BRIEF DESCRIPTION OF THE DRAWINGS
- **FIG. 1:** High-level block diagram illustrating the system architecture, comprising audio ingestion, acoustic calibration, ASR diarization, and minutes generation engines.
- **FIG. 2:** Flowchart of the voice enrollment and acoustic identity verification process.
- **FIG. 3:** Schematic layout of the Synchronized Review Studio, illustrating the persistent audio controller and interactive paragraph seeking.
- **FIG. 4:** Diagram of the cryptographic audit hash ledger binding minutes versions and audio files into an immutable chain.

---

## 5. DETAILED DESCRIPTION OF THE INVENTION
The system operates across three core functional modules:

### Module A: Capture & Diarization Engine
Spoken audio is captured via client microphones or uploaded recording files. Audio is segmented into discrete conversational chunks and processed through a 16 kHz acoustic feature extractor. Cosine similarity scoring against pre-enrolled user voice profiles assigns authenticated speaker identities to each segment.

### Module B: Minutes Engine & Synchronized Alignment
An AI pipeline extracts structured topics, decisions, and action items from the diarized text. Crucially, the system tags every minute paragraph with the start timestamp (e.g., 741 seconds) and end timestamp of its underlying dialogue. The web-based client maintains a persistent master audio player. User double-click events trigger instant audio seeking, while a time-update listener dynamically applies visual contrast styling to the currently active minute item.

### Module C: Cryptographic Audit Ledger
Approved minutes records generate a composite SHA-256 hash incorporating the minutes payload, attendee roster, timestamp, and audio checksum. This hash is appended to an immutable database ledger, verifiable on demand.

---

## 6. CLAIMS (BASIC SPECIFICATION)
We claim:

1. **A computer-implemented meeting intelligence system comprising:**  
   a processor and memory storing instructions to:  
   (a) receive a meeting audio recording comprising spoken statements from multiple participants;  
   (b) attribute each statement to a specific participant using pre-calibrated acoustic embeddings;  
   (c) generate structured meeting minutes comprising a plurality of text sections;  
   (d) associate each text section with one or more exact time ranges within the meeting audio recording; and  
   (e) provide an interactive graphical user interface configured to automatically seek and play the audio recording at the associated time range in response to a selection of a text section.

2. **The system of claim 1,** wherein the interactive graphical user interface highlights the text section corresponding to the current playback position of the audio recording as playback progresses in real time.

3. **The system of claim 1,** further configured to generate an immutable cryptographic hash combining the approved minutes text, participant attendance, and audio checksum, and record the cryptographic hash in a tamper-evident audit ledger.

---

## 7. ABSTRACT
A system and method for identity-aware meeting intelligence and synchronized document review. The system captures multi-speaker audio, accurately identifies participants using calibrated voice profiles, and synthesizes structured minutes. Each minute paragraph is mapped to corresponding audio timestamps, enabling a user to double-click any statement or decision to immediately listen to the original recorded speech. Approved records are cryptographically sealed with SHA-256 hash chains to guarantee data integrity.

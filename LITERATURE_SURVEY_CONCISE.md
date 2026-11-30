# LITERATURE SURVEY & PLATFORM COMPARISON (CONCISE EDITION)

**A Comparative Evaluation of Enterprise Meeting Intelligence Platforms and Governance Systems**

---

## 1. Executive Summary
Automated conversational AI platforms have evolved from simple transcription bots into meeting assistants. This concise survey evaluates leading commercial meeting intelligence platforms—specifically evaluating **Meetly (meetly.ai)**, **Otter.ai**, **Fireflies.ai**, **Fathom**, and **Microsoft Teams Copilot**—against **Our Platform** (Identity-Aware Meeting Intelligence & Governance System).

While commercial SaaS tools excel at generating quick summaries for video calls, they lack:
1. **Acoustic Speaker Calibration:** Real speaker identification in physical or mixed rooms without relying on screen names.
2. **Two-Way Synchronized Audio-to-Minutes Seeking:** The ability to double-click a finalized minutes paragraph and instantly listen to the original audio discussion.
3. **Cryptographic Tamper-Proof Audit Logging:** Non-repudiable SHA-256 sealing of approved minutes and audio checksums.

---

## 2. Surveyed Platforms

| Platform | Core Architecture | Primary Use Case | Target Audience |
| :--- | :--- | :--- | :--- |
| **Meetly (meetly.ai)** | Bot-based Zoom/Meet/Teams recording & cloud LLM summaries | Automated AI note-taking & post-meeting chat | Remote teams & individuals |
| **Otter.ai** | Proprietary cloud ASR with team collaboration channels | Meeting transcription & collaborative notes | Agile teams & students |
| **Fireflies.ai** | Calendar-integrated bot with CRM sync (Salesforce, HubSpot) | Meeting recording & conversation intelligence | Sales & recruitment teams |
| **Fathom** | Free/freemium desktop/cloud meeting recorder | Instant AI summary & CRM sync | Knowledge workers & freelancers |
| **Microsoft Teams Copilot** | Tenant-locked Azure OpenAI integration | In-call bullet points & action items | Enterprise M365 organizations |
| **Our Platform** | Self-hosted / hybrid governance engine with acoustic calibration | Verifiable meeting minutes, audio sync & cryptographic audit | Executive boards, legal & public governance |

---

## 3. Core Feature Comparison Matrix

| Feature / Capability | Meetly | Otter.ai | Fireflies.ai | Fathom | MS Copilot | Our Platform |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Automated Speech Transcription (ASR)** | Yes (Cloud) | Yes (Cloud) | Yes (Cloud) | Yes (Cloud) | Yes (Cloud) | **Yes (Local / Cloud)** |
| **Automated Executive Minutes** | Yes | Yes | Yes | Yes | Yes | **Yes (Structured & Formatted)** |
| **Speaker Biometric Calibration (5-Sec Profile)** | ❌ No | ⚠️ Partial | ❌ No | ❌ No | ❌ No | **✅ Yes (Cosine Match)** |
| **Two-Way Audio-to-Minutes Sync** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | **✅ Yes (Bidirectional)** |
| **Double-Click Minute Audio Seeking** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | **✅ Yes (YouTube-Style)** |
| **Persistent Synchronized Master Audio Player** | ❌ No | ⚠️ Partial | ⚠️ Partial | ⚠️ Partial | ❌ No | **✅ Yes (With Speed/Skip)** |
| **Cryptographic Hash Chain Audit Ledger** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | **✅ Yes (SHA-256 Chain)** |
| **Offline Local Vault / Air-Gapped Mode** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | **✅ Yes (Full Offline Support)** |
| **Multi-Format Export (PDF, DOCX, Ledger)** | PDF/Text | PDF/DOCX | PDF/DOCX | Text Only | Word/Notes | **✅ PDF, DOCX, Hash Seal** |

---

## 4. Security, Data Sovereignty & Verification Comparison

| Security & Governance Dimension | Meetly | Otter.ai | Fireflies.ai | Our Platform |
| :--- | :--- | :--- | :--- | :--- |
| **Hosting Model** | Public Cloud (US Multi-Tenant) | AWS Cloud Multi-Tenant | GCP / AWS Multi-Tenant | **Self-Hosted, Hybrid or Local Edge** |
| **Audio File Integrity** | Unsigned media storage | Static S3 bucket | Static Cloud Storage | **SHA-256 Bit-Level Hash Validation** |
| **Minutes-to-Audio Connection** | Separated summary text | Linear transcript only | Keyword search to audio | **Deterministic Minute Timestamp Ranges** |
| **Speaker Identification Source** | Video call screen name | Heuristic voiceprint | Calendar email invite | **Acoustic Embedding Vector Matching** |
| **Tamper Detection** | None | None | None | **Cryptographic Block Hash Chain** |

---

## 5. Key Technical Differentiators & Gap Analysis

1. **The "YouTube-Style" Synchronized Experience:**
   - In tools like **Meetly**, **Otter.ai**, and **Fireflies.ai**, the AI summary is a completely separate block of text from the audio recording. Users cannot verify whether a decision was actually agreed upon without scrubbing through the full recording.
   - **Our Platform** attaches exact start and end timestamps directly to every minute paragraph, action item, and resolution. Double-clicking any sentence immediately jumps the audio player to that exact moment and highlights the text in sync as audio progresses.

2. **Acoustic Identity Calibration vs. Screen Name Guessing:**
   - Conventional tools like **Meetly** rely solely on video call API display names (which fail in physical meetings, room microphones, or phone dial-ins).
   - **Our Platform** utilizes a 5-second acoustic enrollment profile to deterministically attribute statements to verified attendees.

3. **Tamper-Evident Governance (Non-Repudiation):**
   - In standard tools, meeting notes can be edited post-approval without any cryptographic proof.
   - **Our Platform** binds the approved minutes, attendee register, and audio recording into an immutable SHA-256 hash block, enabling instant verification of authenticity.

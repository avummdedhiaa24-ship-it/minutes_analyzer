from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True, index=True, nullable=False)
    domain = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    departments = relationship("Department", back_populates="organization")
    users = relationship("User", back_populates="organization")
    meetings = relationship("Meeting", back_populates="organization")

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    code = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization", back_populates="departments")
    users = relationship("User", back_populates="department")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Employee")  # System Admin, CEO, Manager, Employee, SUPER_ADMIN, ORG_ADMIN, HOST, REVIEWER, PARTICIPANT, AUDITOR
    full_name = Column(String)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    age = Column(Integer)
    gender = Column(String)  # Male, Female, Other
    social_category = Column(String)  # General, OBC, SC, ST
    village = Column(String)
    block = Column(String)
    district = Column(String)
    state = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization", back_populates="users")
    department = relationship("Department", back_populates="users")
    meetings = relationship("Meeting", back_populates="secretary", foreign_keys="Meeting.secretary_id")
    attendance = relationship("Attendance", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(Text)
    meeting_type = Column(String, default="General")  # General, Executive, Product, Engineering, Client, Sales, HR/Ops, Board, Legal, Data Science, Strategy, Other
    department = Column(String, default="General")    # Engineering, Product, Executive, Client Services, Sales, Operations, Finance, HR, Legal, Data Science, Strategy, Other
    date = Column(DateTime, nullable=False)
    location = Column(String)
    venue_lat = Column(Float, nullable=True)
    venue_lng = Column(Float, nullable=True)
    venue_radius_km = Column(Float, default=3.0)
    meeting_link = Column(String)
    scheduled_start = Column(DateTime)
    actual_start = Column(DateTime)
    actual_end = Column(DateTime)
    status = Column(String, default="scheduled")  # scheduled, in_progress, processing, transcript_ready, minutes_ready, under_review, approved, finalized
    recording_status = Column(String, default="not_started")  # not_started, awaiting_permission, recording, paused, stopped, uploading, completed, failed
    processing_status = Column(String, default="idle")  # idle, processing_audio, transcribing, diarizing, generating_minutes, completed, failed, transcription_failed, diarization_failed, minutes_generation_failed
    agenda = Column(Text)
    agenda_pdf_url = Column(String)
    qr_code_data = Column(String)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    secretary_id = Column(Integer, ForeignKey("users.id"))
    chairperson_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    audio_url = Column(String)
    video_url = Column(String)
    current_revision = Column(Integer, default=1)
    finalized_at = Column(DateTime, nullable=True)
    finalized_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization", back_populates="meetings")
    secretary = relationship("User", back_populates="meetings", foreign_keys=[secretary_id])
    chairperson = relationship("User", foreign_keys=[chairperson_id])
    finalized_by = relationship("User", foreign_keys=[finalized_by_id])
    attendance = relationship("Attendance", back_populates="meeting")
    transcripts = relationship("Transcript", back_populates="meeting", uselist=False)
    minutes = relationship("Minutes", back_populates="meeting", uselist=False)
    minutes_versions = relationship("MinutesVersion", back_populates="meeting")
    action_items = relationship("ActionItem", back_populates="meeting")
    decisions = relationship("Decision", back_populates="meeting")
    votes = relationship("Vote", back_populates="meeting")
    audit_logs = relationship("AuditLog", back_populates="meeting")
    translations = relationship("Translation", back_populates="meeting")
    recording = relationship("MeetingRecording", back_populates="meeting", uselist=False)
    markers = relationship("MeetingMarker", back_populates="meeting")
    speaker_profiles = relationship("SpeakerProfile", back_populates="meeting")
    speaker_segments = relationship("SpeakerSegment", back_populates="meeting")
    speaker_change_events = relationship("SpeakerChangeEvent", back_populates="meeting")
    diarization_runs = relationship("DiarizationRun", back_populates="meeting")
    diarization_corrections = relationship("DiarizationCorrection", back_populates="meeting")
    calibrated_voice_profiles = relationship("CalibratedVoiceProfile", foreign_keys="CalibratedVoiceProfile.meeting_id")
    participants = relationship("MeetingParticipant", back_populates="meeting", cascade="all, delete-orphan")
    observations = relationship("AttendanceObservation", back_populates="meeting", cascade="all, delete-orphan")

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    checkin_time = Column(DateTime(timezone=True), server_default=func.now())
    method = Column(String, default="manual")  # qr, manual, biometric, gps
    gps_lat = Column(Float)
    gps_lng = Column(Float)
    verified = Column(Boolean, default=True)

    meeting = relationship("Meeting", back_populates="attendance")
    user = relationship("User", back_populates="attendance")

class MeetingParticipant(Base):
    __tablename__ = "meeting_participants"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    display_name = Column(String, nullable=False)
    normalized_name = Column(String, nullable=False, index=True)
    role = Column(String, default="Participant", nullable=True)

    ocr_name = Column(String, nullable=True)
    ocr_confidence = Column(Float, default=0.0)

    attendance_status = Column(String, default="DETECTED")  # DETECTED, PRESENT, JOINED, LEFT, UNKNOWN
    first_seen_at = Column(DateTime(timezone=True), nullable=True)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    joined_at = Column(DateTime(timezone=True), nullable=True)
    left_at = Column(DateTime(timezone=True), nullable=True)

    voice_profile_id = Column(Integer, ForeignKey("calibrated_voice_profiles.id"), nullable=True)

    identity_status = Column(String, default="UNAVAILABLE")  # MATCHED, AMBIGUOUS, UNKNOWN, UNAVAILABLE
    identity_confidence = Column(Float, default=0.0)
    evidence_json = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    meeting = relationship("Meeting", back_populates="participants")
    observations = relationship("AttendanceObservation", back_populates="participant", cascade="all, delete-orphan")
    voice_profile = relationship("CalibratedVoiceProfile", foreign_keys=[voice_profile_id])
    user = relationship("User", foreign_keys=[user_id])

class AttendanceObservation(Base):
    __tablename__ = "attendance_observations"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    participant_id = Column(Integer, ForeignKey("meeting_participants.id"), nullable=True)
    raw_ocr_text = Column(Text, nullable=True)
    normalized_name = Column(String, nullable=True)
    confidence = Column(Float, default=0.85)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())
    screen_region = Column(String, nullable=True)
    source = Column(String, default="screen_ocr")

    meeting = relationship("Meeting", back_populates="observations")
    participant = relationship("MeetingParticipant", back_populates="observations")

class Transcript(Base):
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    raw_text = Column(Text)
    diarized_json = Column(JSON)  # [{speaker: string, start: float, end: float, text: string}]
    language = Column(String)
    confidence = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="transcripts")

class Minutes(Base):
    __tablename__ = "minutes"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    summary = Column(Text)
    topics = Column(JSON)             # List of key topic objects [{topic, discussion, source_segments}]
    decisions = Column(JSON)          # List of decision objects [{decision, context, source_segments}]
    issues_and_risks = Column(JSON)   # List of issue/risk objects [{issue, impact, source_segments}]
    follow_ups = Column(JSON)         # List of follow-up objects [{item, owner, date, source_segments}]
    financial_information = Column(JSON) # List of financial objects (optional)
    detailed_discussion = Column(JSON, nullable=True)     # [{topic_section, discussion, paragraphs, source_segments}]
    questions_and_concerns = Column(JSON, nullable=True)  # [{question, speaker, timestamp, source_segments, evidence}]
    unresolved_issues = Column(JSON, nullable=True)       # [{issue, status, source_segments, evidence}]
    attendance_snapshot = Column(JSON, nullable=True)     # [{name, role, joined, left, duration, identity_status}]
    closing_summary = Column(Text, nullable=True)
    additional_notes = Column(Text)
    version_number = Column(Integer, default=1)
    status = Column(String, default="DRAFT")  # DRAFT, UNDER_REVIEW, APPROVED, FINALIZED, SHA_256_SEALED
    digital_hash = Column(String)
    audio_narration_url = Column(String, nullable=True)
    approved_by_id = Column(Integer, ForeignKey("users.id"))
    approved_at = Column(DateTime)
    doc_url = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="minutes")
    versions = relationship("MinutesVersion", back_populates="minutes")

class MinutesVersion(Base):
    __tablename__ = "minutes_versions"

    id = Column(Integer, primary_key=True, index=True)
    minutes_id = Column(Integer, ForeignKey("minutes.id"), nullable=False)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    status = Column(String, default="DRAFT")
    summary = Column(Text)
    topics = Column(JSON)
    decisions = Column(JSON)
    action_items = Column(JSON)
    changes_summary = Column(Text)
    edited_by_id = Column(Integer, ForeignKey("users.id"))
    digital_hash = Column(String)
    audio_narration_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    minutes = relationship("Minutes", back_populates="versions")
    meeting = relationship("Meeting", back_populates="minutes_versions")
    edited_by = relationship("User", foreign_keys=[edited_by_id])

class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    decision_text = Column(Text, nullable=False)
    rationale = Column(Text, nullable=True)
    impact_level = Column(String, default="MEDIUM")       # HIGH, MEDIUM, LOW
    category = Column(String, default="Architecture")      # Architecture, Financial, Policy, Operations, Strategy, HR
    status = Column(String, default="APPROVED")            # DRAFT, REVIEW, APPROVED, FINALIZED, SEALED
    source_segment_id = Column(Integer, nullable=True)
    source_timestamp = Column(Float, default=0.0)
    source_speaker = Column(String, nullable=True)
    evidence_text = Column(Text, nullable=True)
    confidence = Column(Float, default=0.92)
    participants = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="decisions")
    action_items = relationship("ActionItem", back_populates="decision")

class ActionItem(Base):
    __tablename__ = "action_items"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    decision_id = Column(Integer, ForeignKey("decisions.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    owner_user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Linked app user (optional)
    responsible_person = Column(String)                                  # Plain text owner fallback
    department = Column(String)
    deadline = Column(DateTime)
    priority = Column(String, default="MEDIUM")                          # HIGH, MEDIUM, LOW
    status = Column(String, default="TO_DO")                             # TO_DO, IN_PROGRESS, COMPLETED, OVERDUE
    source_segment_id = Column(Integer, nullable=True)
    source_timestamp = Column(Float, default=0.0)
    source_speaker = Column(String, nullable=True)
    evidence_text = Column(Text, nullable=True)
    confidence = Column(Float, default=0.94)
    source_segments = Column(JSON)                                       # List of segment IDs

    meeting = relationship("Meeting", back_populates="action_items")
    decision = relationship("Decision", back_populates="action_items")
    owner_user = relationship("User", foreign_keys=[owner_user_id])

class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    proposal_title = Column(String, nullable=False)
    votes_for = Column(Integer, default=0)
    votes_against = Column(Integer, default=0)
    votes_abstain = Column(Integer, default=0)
    objections_summary = Column(Text)

    meeting = relationship("Meeting", back_populates="votes")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    action = Column(String, nullable=False)  # edit_transcript, edit_minutes, finalize_minutes, revision_created
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    modified_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    previous_state = Column(JSON)
    current_state = Column(JSON)
    state_hash = Column(String)
    previous_hash = Column(String, nullable=True)
    digital_hash = Column(String, nullable=True)

    meeting = relationship("Meeting", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")

class Translation(Base):
    __tablename__ = "translations"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    language = Column(String, nullable=False)  # hi, mr, gu, ta, te, kn, ml, pa, bn
    minutes_summary = Column(Text)
    agenda = Column(Text)
    transcript_translated_json = Column(JSON)

    meeting = relationship("Meeting", back_populates="translations")

class MeetingRecording(Base):
    __tablename__ = "meeting_recordings"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False, unique=True)
    storage_reference = Column(String)
    mime_type = Column(String, default="audio/webm")
    duration = Column(Float, default=0.0)
    file_size = Column(Integer, default=0)
    recording_status = Column(String, default="not_started")
    authorization_confirmed = Column(Boolean, default=False)
    authorization_timestamp = Column(DateTime)
    started_at = Column(DateTime)
    ended_at = Column(DateTime)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    meeting = relationship("Meeting", back_populates="recording")
    created_by = relationship("User", foreign_keys=[created_by_id])
    chunks = relationship("RecordingChunk", back_populates="recording", order_by="RecordingChunk.sequence_number")

class RecordingChunk(Base):
    __tablename__ = "recording_chunks"

    id = Column(Integer, primary_key=True, index=True)
    recording_id = Column(Integer, ForeignKey("meeting_recordings.id"), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    storage_reference = Column(String)
    mime_type = Column(String)
    size_bytes = Column(Integer, default=0)
    checksum = Column(String)
    received_at = Column(DateTime(timezone=True), server_default=func.now())
    upload_status = Column(String, default="received")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    recording = relationship("MeetingRecording", back_populates="chunks")

class MeetingMarker(Base):
    __tablename__ = "meeting_markers"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    recording_id = Column(Integer, ForeignKey("meeting_recordings.id"), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp_seconds = Column(Float, nullable=False)
    label = Column(String, nullable=False)  # Decision, Action Item, Important Discussion, Question, Follow-Up
    note = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="markers")
    created_by = relationship("User", foreign_keys=[created_by_id])


class SpeakerProfile(Base):
    __tablename__ = "speaker_profiles"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    cluster_id = Column(String, nullable=False)        # e.g., SPEAKER_01
    display_name = Column(String, nullable=False)      # e.g., Rahul Sharma (Host)
    embedding_reference = Column(JSON, nullable=True)  # Centroid vector / features list
    confidence = Column(Float, default=1.0)
    total_duration = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="speaker_profiles")


class SpeakerSegment(Base):
    __tablename__ = "speaker_segments"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    speaker_id = Column(String, nullable=False)        # e.g., SPEAKER_01
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, default=0.0)
    transcript_text = Column(Text, default="")
    confidence = Column(Float, default=0.95)
    overlapping = Column(Boolean, default=False)
    primary_speaker = Column(String, nullable=True)
    secondary_speaker = Column(String, nullable=True)
    audio_quality = Column(Float, default=1.0)
    diarization_run_id = Column(Integer, ForeignKey("diarization_runs.id"), nullable=True)

    meeting = relationship("Meeting", back_populates="speaker_segments")
    diarization_run = relationship("DiarizationRun", back_populates="segments")


class SpeakerChangeEvent(Base):
    __tablename__ = "speaker_change_events"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    diarization_run_id = Column(Integer, ForeignKey("diarization_runs.id"), nullable=True)
    timestamp = Column(Float, nullable=False)
    from_speaker = Column(String, nullable=False)
    to_speaker = Column(String, nullable=False)
    confidence = Column(Float, default=0.9)
    change_score = Column(Float, default=0.85)
    embedding_score = Column(Float, default=0.85)
    acoustic_score = Column(Float, default=0.80)
    vad_score = Column(Float, default=0.90)
    energy_score = Column(Float, default=0.75)
    cluster_score = Column(Float, default=0.88)
    confirmation_status = Column(String, default="CONFIRMED")  # CONFIRMED, PROBABLE, UNCERTAIN, REJECTED
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="speaker_change_events")
    diarization_run = relationship("DiarizationRun", back_populates="change_events")


class DiarizationRun(Base):
    __tablename__ = "diarization_runs"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    model = Column(String, default="pyannote/speaker-diarization-3.1")
    model_version = Column(String, default="3.1")
    parameters = Column(JSON, nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default="completed")       # running, completed, failed
    number_of_speakers = Column(Integer, default=0)
    number_of_segments = Column(Integer, default=0)
    number_of_changes = Column(Integer, default=0)
    overlap_count = Column(Integer, default=0)
    average_confidence = Column(Float, default=0.92)
    der = Column(Float, nullable=True)
    jer = Column(Float, nullable=True)
    change_precision = Column(Float, nullable=True)
    change_recall = Column(Float, nullable=True)
    change_f1 = Column(Float, nullable=True)
    false_change_rate = Column(Float, nullable=True)
    missed_change_rate = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="diarization_runs")
    segments = relationship("SpeakerSegment", back_populates="diarization_run")
    change_events = relationship("SpeakerChangeEvent", back_populates="diarization_run")


class DiarizationCorrection(Base):
    __tablename__ = "diarization_corrections"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    segment_id = Column(Integer, nullable=True)
    original_speaker = Column(String, nullable=False)
    corrected_speaker = Column(String, nullable=False)
    action_type = Column(String, default="rename")     # rename, merge, split, change_assignment, mark_overlap
    reason = Column(String, default="human_correction")
    corrected_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="diarization_corrections")
    corrected_by = relationship("User", foreign_keys=[corrected_by_id])


class CalibratedVoiceProfile(Base):
    __tablename__ = "calibrated_voice_profiles"

    id = Column(Integer, primary_key=True, index=True)
    participant_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    display_name = Column(String, nullable=False)
    role = Column(String, default="Participant")
    department = Column(String, default="General")
    
    consent_status = Column(String, default="CONSENT_GRANTED")  # CONSENT_GRANTED, CONSENT_DECLINED, REVOKED
    consent_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    retention_days = Column(Integer, default=90)
    
    embedding_model = Column(String, default="whisper-librosa-124dim")
    embedding_dimension = Column(Integer, default=124)
    embedding_vector = Column(JSON, nullable=True)  # Biometric vector (Sanitized in API responses)
    
    pitch_statistics = Column(JSON, nullable=True)       # f0_mean, f0_std, f0_min, f0_max
    spectral_features = Column(JSON, nullable=True)      # centroid, bandwidth, rolloff, mfcc_stats
    energy_statistics = Column(JSON, nullable=True)        # rms_mean, rms_std, energy_range
    zero_crossing_statistics = Column(JSON, nullable=True) # voiced_ratio, zcr_mean
    
    sample_count = Column(Integer, default=0)
    total_sample_duration_seconds = Column(Float, default=0.0)
    overall_quality_score = Column(Float, default=0.90)   # 0.0 - 1.0
    calibration_confidence = Column(Float, default=0.92)  # 0.0 - 1.0
    version = Column(Integer, default=1)
    drift_risk = Column(String, default="LOW")            # LOW, MEDIUM, HIGH
    
    is_active = Column(Boolean, default=True)
    is_org_reusable = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    samples = relationship("VoiceCalibrationSample", back_populates="profile", cascade="all, delete-orphan")
    versions = relationship("VoiceProfileVersion", back_populates="profile", cascade="all, delete-orphan")
    drift_candidates = relationship("ProfileDriftCandidate", back_populates="profile", cascade="all, delete-orphan")


class VoiceCalibrationSample(Base):
    __tablename__ = "voice_calibration_samples"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("calibrated_voice_profiles.id"), nullable=False)
    sample_index = Column(Integer, default=1)  # 1, 2, 3
    environment_label = Column(String, default="laptop_mic") # laptop_mic, headset, conference_room, browser_mic
    dynamic_phrase = Column(String, nullable=True)
    anti_spoof_passed = Column(Boolean, default=True)
    storage_reference = Column(String, nullable=True)
    duration_seconds = Column(Float, default=5.0)
    quality_score = Column(Float, default=0.90)
    snr_db = Column(Float, default=20.0)
    clipping_percentage = Column(Float, default=0.0)
    vad_ratio = Column(Float, default=0.85)
    embedding_stability = Column(Float, default=0.92)
    sample_embedding = Column(JSON, nullable=True)
    status = Column(String, default="accepted")  # accepted, rejected_noise, rejected_clipping, rejected_short
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("CalibratedVoiceProfile", back_populates="samples")


class VoiceProfileVersion(Base):
    __tablename__ = "voice_profile_versions"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("calibrated_voice_profiles.id"), nullable=False)
    version = Column(Integer, nullable=False)
    previous_profile_id = Column(Integer, nullable=True)
    source_meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    embedding_vector = Column(JSON, nullable=True)
    calibration_quality = Column(Float, default=0.90)
    change_reason = Column(String, default="Initial Enrollment")  # Initial Enrollment, Adaptive Meeting Update, Host Recalibration
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("CalibratedVoiceProfile", back_populates="versions")


class ProfileDriftCandidate(Base):
    __tablename__ = "profile_drift_candidates"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("calibrated_voice_profiles.id"), nullable=False)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    drift_score = Column(Float, default=0.45)
    candidate_embedding = Column(JSON, nullable=True)
    status = Column(String, default="PENDING")  # PENDING, ACCEPTED, REJECTED
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("CalibratedVoiceProfile", back_populates="drift_candidates")


# ==============================================================================
# RURAL LEGAL AID SUMMARIZER MODELS
# ==============================================================================

class LegalDocument(Base):
    __tablename__ = "legal_documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String, nullable=False, default="Untitled Legal Document")
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, default=0)
    file_hash_sha256 = Column(String, nullable=True, index=True)
    mime_type = Column(String, default="application/pdf")
    page_count = Column(Integer, default=1)
    is_scanned = Column(Boolean, default=False)
    ocr_applied = Column(Boolean, default=False)
    raw_text = Column(Text, nullable=True)
    page_level_text = Column(JSON, nullable=True)
    status = Column(String, default="completed")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    analysis = relationship("LegalDocumentAnalysis", back_populates="document", uselist=False, cascade="all, delete-orphan")


class LegalDocumentAnalysis(Base):
    __tablename__ = "legal_document_analyses"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("legal_documents.id"), nullable=False, unique=True)
    
    # Classification & Identification
    document_category = Column(String, nullable=False, default="GENERAL_LEGAL_NOTICE")
    classification_confidence = Column(Float, default=0.85)
    case_number = Column(String, nullable=True)
    cnr_number = Column(String, nullable=True)
    court_name = Column(String, nullable=True)
    jurisdiction = Column(String, nullable=True)
    
    # Entities
    parties = Column(JSON, nullable=True)           # {petitioners: [], respondents: [], advocates: []}
    important_dates = Column(JSON, nullable=True)   # [{date_str, normalized_date, label, description}]
    hearing_date = Column(String, nullable=True)
    reply_deadline = Column(String, nullable=True)
    days_remaining = Column(Integer, nullable=True)
    
    # Urgency & Risk Assessment
    urgency_level = Column(String, default="MEDIUM") # CRITICAL, HIGH, MEDIUM, LOW
    urgency_score = Column(Float, default=50.0)      # 0.0 - 100.0
    urgency_factors = Column(JSON, nullable=True)   # ["Risk of Ex-Parte Order", "Deadline < 7 Days"]
    urgency_explanation = Column(Text, nullable=True)
    uncertainty_flags = Column(JSON, nullable=True) # ["Hearing date illegible/unspecified"]
    
    # Substantive Understanding
    key_obligations = Column(JSON, nullable=True)   # Specific commands/demands on citizen
    legal_terminology = Column(JSON, nullable=True) # Dict of {term: plain_meaning}
    relevant_acts_sections = Column(JSON, nullable=True) # ["Sec 138 NI Act", "Order V CPC"]
    
    # Plain Language Simplification & User Guidance
    plain_language_summary = Column(Text, nullable=True)
    simplified_key_points = Column(JSON, nullable=True)
    recommended_actions = Column(JSON, nullable=True)
    dlsa_contact_info = Column(JSON, nullable=True)
    disclaimer = Column(Text, nullable=False)
    
    # Multimodal & Localization
    translation_json = Column(JSON, nullable=True)
    audio_narration_path = Column(String, nullable=True)
    processing_time_seconds = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    document = relationship("LegalDocument", back_populates="analysis")






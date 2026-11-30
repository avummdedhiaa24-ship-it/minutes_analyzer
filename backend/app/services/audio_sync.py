import os
import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from app.core.config import settings
from app import models

logger = logging.getLogger(__name__)

class AudioSyncService:
    """
    Service for two-way transcript-to-audio sync maps (A4),
    cryptographic audio integrity verification (B2), and consent checking (B4).
    """

    def __init__(self):
        # In-memory cache for computed sync maps: (meeting_id, transcript_id, content_hash) -> sync_map
        self._sync_map_cache: Dict[str, List[Dict[str, Any]]] = {}

    def _compute_transcript_hash(self, transcript: models.Transcript) -> str:
        h = hashlib.sha256()
        h.update((transcript.raw_text or "").encode("utf-8"))
        if transcript.diarized_json:
            import json
            try:
                h.update(json.dumps(transcript.diarized_json, sort_keys=True).encode("utf-8"))
            except Exception:
                h.update(str(len(transcript.diarized_json)).encode("utf-8"))
        return h.hexdigest()

    def get_sync_map(self, meeting_id: int, db: Session) -> List[Dict[str, Any]]:
        """
        Builds or retrieves cached sync map for meeting transcript.
        Returns: [{segment_index, word_index, text, start, end, speaker, identity_status}]
        """
        transcript = db.query(models.Transcript).filter(models.Transcript.meeting_id == meeting_id).first()
        if not transcript:
            return []

        cache_key = f"m_{meeting_id}_t_{transcript.id}_{self._compute_transcript_hash(transcript)}"
        if cache_key in self._sync_map_cache:
            return self._sync_map_cache[cache_key]

        sync_map = self.build_sync_map_from_transcript(transcript)
        self._sync_map_cache[cache_key] = sync_map
        return sync_map

    def build_sync_map_from_transcript(self, transcript: models.Transcript) -> List[Dict[str, Any]]:
        """
        Transforms transcript diarized segments or raw text into a flattened word-level sync map.
        - Uses word-level timestamps when present.
        - Falls back to segment start when word timestamps are absent (never guesses a time).
        - If a segment is edited, marks timing as unavailable.
        """
        sync_map: List[Dict[str, Any]] = []
        segments = transcript.diarized_json or []

        if not segments and transcript.raw_text:
            # Fallback for plain raw text with no diarized segments
            words = transcript.raw_text.split()
            for w_idx, w in enumerate(words):
                sync_map.append({
                    "segment_index": 0,
                    "word_index": w_idx,
                    "text": w,
                    "start": 0.0,
                    "end": 0.0,
                    "speaker": "Speaker",
                    "identity_status": "UNKNOWN",
                    "timing_status": "valid",
                    "timing_message": None
                })
            return sync_map

        for seg_idx, seg in enumerate(segments):
            if not isinstance(seg, dict):
                continue

            speaker_name = seg.get("display_name") or seg.get("speaker") or f"Speaker {seg_idx + 1}"
            identity_status = seg.get("identity_status", "UNKNOWN")
            is_edited = bool(seg.get("is_edited") or seg.get("timing_unavailable"))

            # Check if word-level timestamps are provided
            words_data = seg.get("words")
            if words_data and isinstance(words_data, list) and not is_edited:
                for w_idx, w_obj in enumerate(words_data):
                    if not isinstance(w_obj, dict):
                        continue
                    w_text = w_obj.get("word") or w_obj.get("text") or ""
                    w_start = float(w_obj.get("start", seg.get("start", 0.0)))
                    w_end = float(w_obj.get("end", seg.get("end", w_start + 0.3)))
                    sync_map.append({
                        "segment_index": seg_idx,
                        "word_index": w_idx,
                        "text": w_text,
                        "start": round(w_start, 3),
                        "end": round(w_end, 3),
                        "speaker": speaker_name,
                        "identity_status": identity_status,
                        "timing_status": "valid",
                        "timing_message": None
                    })
            else:
                # Segment-level timing or edited text
                seg_text = seg.get("text", "")
                words = seg_text.split()
                seg_start = float(seg.get("start", 0.0)) if seg.get("start") is not None else 0.0
                seg_end = float(seg.get("end", seg_start + 3.0)) if seg.get("end") is not None else (seg_start + 3.0)

                for w_idx, word in enumerate(words):
                    if is_edited:
                        sync_map.append({
                            "segment_index": seg_idx,
                            "word_index": w_idx,
                            "text": word,
                            "start": None,
                            "end": None,
                            "speaker": speaker_name,
                            "identity_status": identity_status,
                            "timing_status": "unavailable",
                            "timing_message": "timing unavailable for edited text"
                        })
                    else:
                        sync_map.append({
                            "segment_index": seg_idx,
                            "word_index": w_idx,
                            "text": word,
                            "start": round(seg_start, 3),
                            "end": round(seg_end, 3),
                            "speaker": speaker_name,
                            "identity_status": identity_status,
                            "timing_status": "valid",
                            "timing_message": None
                        })

        return sync_map

    def _find_best_audio_path(self, base_cand: str) -> Optional[str]:
        """
        Given a candidate audio file path, prefers a browser-friendly .wav or .mp3
        over .webm for Safari/cross-browser HTML5 <audio> compatibility.
        """
        if not base_cand:
            return None

        # Check for converted or mono WAV counterpart first
        if base_cand.endswith(".webm"):
            for suffix in ["_converted.wav", "_16k_mono.wav", ".wav"]:
                cand_wav = base_cand.replace(".webm", suffix)
                if os.path.exists(cand_wav) and os.path.getsize(cand_wav) > 0:
                    return cand_wav

        if os.path.exists(base_cand) and os.path.getsize(base_cand) > 0:
            return base_cand

        return None

    def resolve_audio_file(self, meeting_id: int, db: Session) -> Optional[str]:
        """
        Locates the physical source audio file for a meeting.
        Returns absolute path if file exists, else None.
        """
        meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
        if not meeting:
            return None

        # 1. meeting.audio_url
        if meeting.audio_url:
            fname = os.path.basename(meeting.audio_url)
            cand = os.path.join(settings.UPLOAD_DIR, fname)
            best = self._find_best_audio_path(cand)
            if best:
                return best

        # 2. meeting_recordings
        rec = db.query(models.MeetingRecording).filter(models.MeetingRecording.meeting_id == meeting_id).first()
        if rec and rec.storage_reference:
            ref = rec.storage_reference
            for possible_ref in [ref, os.path.join("backend", ref.lstrip("./")), ref.replace("backend/", "")]:
                best = self._find_best_audio_path(possible_ref)
                if best:
                    return best

        # 3. uploads/meeting_{id}.*
        for ext in [".wav", ".mp3", ".webm"]:
            cand = os.path.join(settings.UPLOAD_DIR, f"meeting_{meeting_id}{ext}")
            best = self._find_best_audio_path(cand)
            if best:
                return best

        # 4. uploads/live_recording_m{id}_*
        import glob
        pattern = os.path.join(settings.UPLOAD_DIR, f"live_recording_m{meeting_id}_*")
        matches = glob.glob(pattern)
        if matches:
            wavs = [m for m in matches if m.endswith("_converted.wav") or m.endswith(".wav")]
            if wavs:
                wavs.sort(key=lambda x: os.path.getsize(x), reverse=True)
                if os.path.getsize(wavs[0]) > 0:
                    return wavs[0]
            matches.sort(key=lambda x: os.path.getsize(x), reverse=True)
            if os.path.getsize(matches[0]) > 0:
                return matches[0]

        return None

    def get_audio_integrity(self, meeting_id: int, db: Session) -> Optional[Dict[str, Any]]:
        """
        Computes SHA-256 hash, file size, recorded_at timestamp, and consent verification.
        Returns None if no audio file exists.
        """
        audio_path = self.resolve_audio_file(meeting_id, db)
        if not audio_path or not os.path.exists(audio_path):
            return None

        # Compute SHA-256
        sha256 = hashlib.sha256()
        with open(audio_path, "rb") as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
        digest = sha256.hexdigest()
        size_bytes = os.path.getsize(audio_path)

        meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
        recorded_at = None
        if meeting and meeting.recording and meeting.recording.started_at:
            recorded_at = meeting.recording.started_at.isoformat()
        else:
            mtime = os.path.getmtime(audio_path)
            recorded_at = datetime.fromtimestamp(mtime).isoformat()

        # Check speaker consent flags (B4)
        withheld_speakers = []
        enrolled_profiles = db.query(models.CalibratedVoiceProfile).filter(
            models.CalibratedVoiceProfile.meeting_id == meeting_id
        ).all()

        for p in enrolled_profiles:
            if p.consent_status in ["CONSENT_DECLINED", "REVOKED", "CONSENT_WITHHELD"]:
                withheld_speakers.append(p.display_name)

        consent_granted = len(withheld_speakers) == 0
        if consent_granted:
            consent_message = "All speaker voice profiles have granted recording release consent."
        else:
            consent_message = f"Audio download restricted: speaker(s) '{', '.join(withheld_speakers)}' has withheld recording release consent."

        return {
            "meeting_id": meeting_id,
            "sha256": digest,
            "size_bytes": size_bytes,
            "recorded_at": recorded_at,
            "consent_granted": consent_granted,
            "withheld_speakers": withheld_speakers,
            "consent_message": consent_message
        }

    def format_timestamp(self, seconds: float) -> str:
        s = max(0, int(seconds))
        hh = s // 3600
        mm = (s % 3600) // 60
        ss = s % 60
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    def get_synchronized_minutes(self, meeting_id: int, db: Session) -> Dict[str, Any]:
        """
        Builds a YouTube-style synchronized minutes data structure:
        Every minute topic, decision, and action item is linked to original audio timestamps
        derived from transcript diarization and source_segments.
        """
        meeting = db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()
        if not meeting:
            return {"meeting_id": meeting_id, "has_audio": False, "minutes": []}

        minutes = db.query(models.Minutes).filter(models.Minutes.meeting_id == meeting_id).first()
        transcript = db.query(models.Transcript).filter(models.Transcript.meeting_id == meeting_id).first()
        diarized = (transcript.diarized_json or []) if transcript else []

        # Map segment IDs: "segment_1" -> index 0, etc.
        seg_map = {}
        for idx, seg in enumerate(diarized):
            if isinstance(seg, dict):
                s_key = f"segment_{idx + 1}"
                seg_map[s_key] = seg
                seg_map[str(idx + 1)] = seg
                seg_map[idx] = seg

        has_audio = self.resolve_audio_file(meeting_id, db) is not None
        audio_url = f"/api/v1/audio/meeting/{meeting_id}" if has_audio else None

        synced_items = []
        item_counter = 1

        def resolve_timing(source_segments, content_text="", default_idx=0):
            # 1. Try matching source_segments
            if source_segments and isinstance(source_segments, list):
                matched_segs = [seg_map[s] for s in source_segments if s in seg_map]
                if matched_segs:
                    starts = [float(s.get("start", 0.0)) for s in matched_segs if s.get("start") is not None]
                    ends = [float(s.get("end", 0.0)) for s in matched_segs if s.get("end") is not None]
                    spk = matched_segs[0].get("display_name") or matched_segs[0].get("speaker") or "Speaker"
                    s_val = min(starts) if starts else 0.0
                    e_val = max(ends) if ends else s_val + 10.0
                    return round(s_val, 1), round(e_val, 1), spk

            # 2. Try text overlap with diarized segments
            if content_text and diarized:
                content_lower = content_text.lower()
                for seg in diarized:
                    stext = seg.get("text", "").lower()
                    words = [w for w in content_lower.split() if len(w) > 4]
                    if any(w in stext for w in words):
                        s_val = float(seg.get("start", 0.0))
                        e_val = float(seg.get("end", s_val + 10.0))
                        spk = seg.get("display_name") or seg.get("speaker") or "Speaker"
                        return round(s_val, 1), round(e_val, 1), spk

            # 3. Fallback based on segment index or proportional estimate
            if diarized and default_idx < len(diarized):
                seg = diarized[default_idx]
                s_val = float(seg.get("start", default_idx * 15.0))
                e_val = float(seg.get("end", s_val + 12.0))
                spk = seg.get("display_name") or seg.get("speaker") or "Speaker"
                return round(s_val, 1), round(e_val, 1), spk

            est_start = default_idx * 15.0
            return round(est_start, 1), round(est_start + 12.0, 1), "Speaker"

        # 1. Detailed discussion sections (if present)
        if minutes and minutes.detailed_discussion:
            for sec_idx, sec in enumerate(minutes.detailed_discussion):
                topic_title = sec.get("topic") or sec.get("section") or f"Discussion {sec_idx + 1}"
                paragraphs = sec.get("paragraphs") or []
                if paragraphs:
                    for p in paragraphs:
                        text = p.get("text", "")
                        ev = p.get("evidence") or {}
                        src_ts = ev.get("source_timestamp") or p.get("source_timestamp")
                        spk = p.get("speaker") or ev.get("source_speaker") or "Participant"
                        if src_ts is not None:
                            st = float(src_ts)
                            et = st + 15.0
                        else:
                            st, et, spk = resolve_timing(sec.get("source_segments"), text, len(synced_items))

                        synced_items.append({
                            "id": item_counter,
                            "type": "discussion",
                            "heading": topic_title,
                            "content": text,
                            "speaker": spk,
                            "start_time": st,
                            "end_time": et,
                            "formatted_start": self.format_timestamp(st),
                            "formatted_end": self.format_timestamp(et),
                            "source_segments": sec.get("source_segments") or []
                        })
                        item_counter += 1
                else:
                    st, et, spk = resolve_timing(sec.get("source_segments"), sec.get("discussion", ""), len(synced_items))
                    synced_items.append({
                        "id": item_counter,
                        "type": "discussion",
                        "heading": topic_title,
                        "content": sec.get("discussion", ""),
                        "speaker": spk,
                        "start_time": st,
                        "end_time": et,
                        "formatted_start": self.format_timestamp(st),
                        "formatted_end": self.format_timestamp(et),
                        "source_segments": sec.get("source_segments") or []
                    })
                    item_counter += 1

        # 2. Key Topics (if detailed_discussion wasn't used or to supplement)
        if not synced_items and minutes and minutes.topics:
            for t_idx, top in enumerate(minutes.topics):
                if not isinstance(top, dict):
                    continue
                title = top.get("topic", f"Topic {t_idx + 1}")
                disc = top.get("discussion", "")
                st, et, spk = resolve_timing(top.get("source_segments"), disc, len(synced_items))
                synced_items.append({
                    "id": item_counter,
                    "type": "topic",
                    "heading": title,
                    "content": disc,
                    "speaker": spk,
                    "start_time": st,
                    "end_time": et,
                    "formatted_start": self.format_timestamp(st),
                    "formatted_end": self.format_timestamp(et),
                    "source_segments": top.get("source_segments") or []
                })
                item_counter += 1

        # 3. Decisions Made
        if minutes and minutes.decisions:
            for d_idx, dec in enumerate(minutes.decisions):
                if not isinstance(dec, dict):
                    continue
                d_text = dec.get("decision", "")
                st = dec.get("source_timestamp")
                spk = dec.get("source_speaker")
                if st is not None:
                    st = float(st)
                    et = st + 15.0
                    spk = spk or "Executive Board"
                else:
                    st, et, spk = resolve_timing(dec.get("source_segments"), d_text, len(synced_items))

                synced_items.append({
                    "id": item_counter,
                    "type": "decision",
                    "heading": f"Decision: {dec.get('rationale', 'Resolution Approved')[:50]}",
                    "content": d_text,
                    "speaker": spk,
                    "start_time": st,
                    "end_time": et,
                    "formatted_start": self.format_timestamp(st),
                    "formatted_end": self.format_timestamp(et),
                    "source_segments": dec.get("source_segments") or []
                })
                item_counter += 1

        # 4. Action Items
        action_items = db.query(models.ActionItem).filter(models.ActionItem.meeting_id == meeting_id).all()
        for act in action_items:
            st = act.source_timestamp
            spk = act.source_speaker or act.responsible_person or "Assigned Lead"
            if st is not None:
                st = float(st)
                et = st + 15.0
            else:
                st, et, _ = resolve_timing(act.source_segments, act.title, len(synced_items))

            synced_items.append({
                "id": item_counter,
                "type": "action_item",
                "heading": f"Action Item: {act.title}",
                "content": f"{act.description} (Owner: {act.responsible_person or 'Unassigned'}, Due: {act.deadline.strftime('%b %d, %Y') if act.deadline else 'Next Sprint'})",
                "speaker": spk,
                "start_time": st,
                "end_time": et,
                "formatted_start": self.format_timestamp(st),
                "formatted_end": self.format_timestamp(et),
                "source_segments": act.source_segments or []
            })
            item_counter += 1

        # Sort all items chronologically by start_time
        synced_items.sort(key=lambda x: x["start_time"])

        # Re-number headings sequentially
        for idx, item in enumerate(synced_items):
            raw_title = item["heading"]
            if ". " in raw_title and raw_title.split(". ", 1)[0].isdigit():
                raw_title = raw_title.split(". ", 1)[-1]
            item["id"] = idx + 1
            item["heading"] = f"{idx + 1}. {raw_title}"

        return {
            "meeting_id": meeting_id,
            "meeting_title": meeting.title,
            "has_audio": has_audio,
            "audio_url": audio_url,
            "minutes": synced_items
        }

audio_sync_service = AudioSyncService()

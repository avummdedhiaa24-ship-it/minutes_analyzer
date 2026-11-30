"use client";

import React, { useState, useEffect, useRef } from "react";
import { 
  FileText, UploadCloud, AlertCircle, AlertTriangle, CheckCircle2, 
  Clock, ShieldAlert, Sparkles, Volume2, Globe, Download, 
  HelpCircle, ChevronRight, PhoneCall, RefreshCw, FileCode, CheckSquare,
  BookOpen, Scale, ArrowRight, Eye, Calendar, User, Building, Trash2
} from "lucide-react";
import { legalAidApi } from "../lib/api";

interface LegalDocumentItem {
  id: number;
  title: string;
  filename: string;
  mime_type: string;
  page_count: number;
  is_scanned: boolean;
  status: string;
  created_at: string;
  document_category?: string;
  urgency_level?: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  urgency_score?: number;
  hearing_date?: string;
  days_remaining?: number;
}

interface LegalAnalysisDetail {
  id: number;
  title: string;
  filename: string;
  file_hash_sha256: string;
  mime_type: string;
  page_count: number;
  is_scanned: boolean;
  ocr_applied: boolean;
  raw_text?: string;
  page_level_text?: Record<string, string>;
  status: string;
  analysis?: {
    document_category: string;
    classification_confidence: number;
    case_number?: string;
    cnr_number?: string;
    court_name?: string;
    jurisdiction?: string;
    parties?: {
      petitioners?: string[];
      respondents?: string[];
      advocates?: string[];
    };
    important_dates?: Array<{
      date_str: string;
      normalized_date: string;
      label: string;
      description: string;
    }>;
    hearing_date?: string;
    reply_deadline?: string;
    days_remaining?: number;
    urgency_level: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
    urgency_score: number;
    urgency_factors?: string[];
    urgency_explanation?: string;
    uncertainty_flags?: string[];
    key_obligations?: string[];
    legal_terminology?: Record<string, string>;
    relevant_acts_sections?: string[];
    plain_language_summary: string;
    simplified_key_points?: string[];
    recommended_actions?: string[];
    dlsa_contact_info?: {
      toll_free_helpline: string;
      organization: string;
      eligibility: string;
      website: string;
    };
    disclaimer: string;
    translation_json?: Record<string, any>;
    processing_time_seconds: number;
  };
}

export default function RuralLegalAidPage() {
  const [documents, setDocuments] = useState<LegalDocumentItem[]>([]);
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null);
  const [selectedDoc, setSelectedDoc] = useState<LegalAnalysisDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [uploading, setUploading] = useState<boolean>(false);
  const [uploadProgress, setUploadProgress] = useState<string>("");
  const [activeTab, setActiveTab] = useState<"summary" | "text" | "glossary">("summary");
  const [currentLang, setCurrentLang] = useState<"en" | "hi" | "mr">("en");
  const [translatedData, setTranslatedData] = useState<any | null>(null);
  const [isTranslating, setIsTranslating] = useState<boolean>(false);
  const [isPlayingAudio, setIsPlayingAudio] = useState<boolean>(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [audioError, setAudioError] = useState<string | null>(null);
  const [isGeneratingAudio, setIsGeneratingAudio] = useState<boolean>(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    loadDocumentList();
  }, []);

  useEffect(() => {
    if (selectedDocId) {
      loadDocumentDetail(selectedDocId);
    }
  }, [selectedDocId]);

  const loadDocumentList = async () => {
    setLoading(true);
    try {
      const data = await legalAidApi.list();
      setDocuments(data);
      if (data && data.length > 0 && !selectedDocId) {
        setSelectedDocId(data[0].id);
      }
    } catch (err) {
      console.error("Failed to load legal documents:", err);
    } finally {
      setLoading(false);
    }
  };

  const loadDocumentDetail = async (id: number) => {
    try {
      const data = await legalAidApi.get(id);
      setSelectedDoc(data);
      setCurrentLang("en");
      setTranslatedData(null);
      setAudioUrl(null);
      setAudioError(null);
    } catch (err) {
      console.error("Failed to load document detail:", err);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadProgress("Ingesting document and computing SHA-256 fingerprint...");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("title", file.name.replace(/\.[^/.]+$/, ""));

    try {
      setUploadProgress("Analyzing text layer and executing Tesseract OCR if scanned...");
      const newDoc = await legalAidApi.upload(formData);
      
      setUploadProgress("Classifying document, extracting hearing dates, and computing urgency score...");
      await loadDocumentList();
      setSelectedDocId(newDoc.id);
      setUploadProgress("Analysis complete!");
    } catch (err: any) {
      console.error("Upload failed:", err);
      alert(`Upload or analysis error: ${err.message || err}`);
    } finally {
      setUploading(false);
      setUploadProgress("");
      if (e.target) e.target.value = "";
    }
  };

  const handleTranslate = async (lang: "hi" | "mr") => {
    if (!selectedDocId) return;
    if (lang === currentLang) return;

    setIsTranslating(true);
    try {
      const res = await legalAidApi.translate(selectedDocId, lang);
      setTranslatedData(res);
      setCurrentLang(lang);
    } catch (err: any) {
      alert(`Translation failed: ${err.message || err}`);
    } finally {
      setIsTranslating(false);
    }
  };

  const handleAudioNarration = async () => {
    if (!selectedDocId) return;
    setIsGeneratingAudio(true);
    setAudioError(null);
    try {
      const res = await legalAidApi.narrate(selectedDocId);
      const url = legalAidApi.getAudioUrl(selectedDocId);
      setAudioUrl(url);
      setIsPlayingAudio(true);
    } catch (err: any) {
      setAudioError("Speech narration synthesis is currently unavailable.");
    } finally {
      setIsGeneratingAudio(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Are you sure you want to delete this document from the legal aid vault?")) return;
    try {
      await legalAidApi.delete(id);
      setSelectedDoc(null);
      setSelectedDocId(null);
      await loadDocumentList();
    } catch (err: any) {
      alert(`Delete failed: ${err.message || err}`);
    }
  };

  const getUrgencyBadge = (level?: string, score?: number) => {
    switch (level) {
      case "CRITICAL":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-200 border border-rose-300 dark:border-rose-800 animate-pulse">
            <AlertCircle className="w-3.5 h-3.5 mr-1" />
            CRITICAL ({score || 85}/100)
          </span>
        );
      case "HIGH":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200 border border-amber-300 dark:border-amber-800">
            <AlertTriangle className="w-3.5 h-3.5 mr-1" />
            HIGH PRIORITY ({score || 65}/100)
          </span>
        );
      case "MEDIUM":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200 border border-blue-300 dark:border-blue-800">
            <Clock className="w-3.5 h-3.5 mr-1" />
            MEDIUM PRIORITY ({score || 45}/100)
          </span>
        );
      case "LOW":
      default:
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200 border border-emerald-300 dark:border-emerald-800">
            <CheckCircle2 className="w-3.5 h-3.5 mr-1" />
            LOW URGENCY ({score || 25}/100)
          </span>
        );
    }
  };

  const a = selectedDoc?.analysis;
  const currentSummary = currentLang !== "en" && translatedData ? translatedData.plain_language_summary : a?.plain_language_summary;
  const currentPoints = currentLang !== "en" && translatedData ? translatedData.simplified_key_points : a?.simplified_key_points;
  const currentActions = currentLang !== "en" && translatedData ? translatedData.recommended_actions : a?.recommended_actions;

  return (
    <div className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
      {/* Title & Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between pb-6 border-b border-slate-200 dark:border-slate-800 gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-indigo-100 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-200">
              Citizen Public Utility
            </span>
            <span className="text-xs text-slate-500 dark:text-slate-400">
              NALSA / DLSA Allied Support System
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900 dark:text-white mt-1 flex items-center gap-2">
            <Scale className="h-7 w-7 text-indigo-600 dark:text-indigo-400" />
            Rural Legal Aid Summarizer
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1 max-w-3xl">
            AI-powered legal document understanding and plain-language simplification for rural and low-literacy citizens. Simplifies summons, notices, and revenue documents into clear local action steps.
          </p>
        </div>

        {/* Upload Button */}
        <div className="flex items-center gap-3">
          <label className={`cursor-pointer inline-flex items-center px-4 py-2.5 rounded-lg text-sm font-semibold text-white shadow-sm transition-all duration-150 ${
            uploading ? "bg-indigo-400 cursor-not-allowed" : "bg-indigo-600 hover:bg-indigo-700 active:scale-95"
          }`}>
            <UploadCloud className="w-4 h-4 mr-2" />
            {uploading ? "Analyzing Document..." : "Upload Legal Document"}
            <input 
              type="file" 
              accept=".pdf,.png,.jpg,.jpeg,.tiff" 
              className="hidden" 
              onChange={handleFileUpload}
              disabled={uploading}
            />
          </label>
        </div>
      </div>

      {/* Uploading progress notification */}
      {uploading && (
        <div className="mt-4 p-4 rounded-lg bg-indigo-50 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-800 flex items-center space-x-3 text-indigo-900 dark:text-indigo-200">
          <RefreshCw className="w-5 h-5 animate-spin text-indigo-600 dark:text-indigo-400 shrink-0" />
          <div className="text-sm font-medium">
            {uploadProgress}
          </div>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 mt-6">
        
        {/* Left Col: Document List & Vault (4 Cols) */}
        <div className="lg:col-span-4 flex flex-col gap-4">
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-sm p-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <FileText className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
                Case & Notice Vault ({documents.length})
              </h2>
              <button 
                onClick={loadDocumentList} 
                className="text-xs text-indigo-600 dark:text-indigo-400 hover:underline flex items-center gap-1"
                title="Refresh list"
              >
                <RefreshCw className="w-3 h-3" />
                Refresh
              </button>
            </div>

            {loading ? (
              <div className="py-12 text-center text-sm text-slate-500 dark:text-slate-400">
                <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-600" />
                Loading documents...
              </div>
            ) : documents.length === 0 ? (
              <div className="py-10 text-center text-sm text-slate-500 dark:text-slate-400">
                <FileText className="w-8 h-8 mx-auto mb-2 text-slate-400 stroke-1" />
                No legal documents in vault.<br/>
                Upload a court notice or summons to begin.
              </div>
            ) : (
              <div className="mt-3 space-y-2 max-h-[620px] overflow-y-auto pr-1">
                {documents.map((doc) => {
                  const isSelected = doc.id === selectedDocId;
                  return (
                    <div
                      key={doc.id}
                      onClick={() => setSelectedDocId(doc.id)}
                      className={`p-3 rounded-lg border transition-all cursor-pointer text-left ${
                        isSelected
                          ? "border-indigo-600 bg-indigo-50/70 dark:bg-indigo-950/40 dark:border-indigo-500 shadow-sm"
                          : "border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="font-semibold text-sm text-slate-900 dark:text-white line-clamp-1">
                          {doc.title}
                        </div>
                        {getUrgencyBadge(doc.urgency_level, doc.urgency_score)}
                      </div>

                      <div className="text-xs text-slate-500 dark:text-slate-400 mt-1 flex items-center gap-2">
                        <span>{doc.document_category || "Legal Notice"}</span>
                        <span>•</span>
                        <span>{doc.page_count} {doc.page_count === 1 ? "page" : "pages"}</span>
                        {doc.is_scanned && (
                          <span className="px-1.5 py-0.2 rounded bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200 text-[10px]">
                            OCR Scanned
                          </span>
                        )}
                      </div>

                      {doc.hearing_date && (
                        <div className="mt-2 text-xs font-medium text-rose-600 dark:text-rose-400 flex items-center gap-1">
                          <Calendar className="w-3.5 h-3.5" />
                          Hearing: {doc.hearing_date}
                          {doc.days_remaining !== undefined && doc.days_remaining !== null && (
                            <span className="text-[11px] text-slate-500 ml-1">
                              ({doc.days_remaining} {doc.days_remaining === 1 ? "day" : "days"} left)
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* District Legal Services Authority (DLSA) Help Card */}
          <div className="bg-gradient-to-br from-indigo-900 to-slate-900 text-white rounded-xl p-4 shadow-sm">
            <div className="flex items-center space-x-2 text-amber-400 text-xs font-bold uppercase tracking-wider">
              <PhoneCall className="w-4 h-4" />
              Free Government Legal Aid (DLSA)
            </div>
            <p className="text-xs text-slate-300 mt-2 leading-relaxed">
              Under Section 12 of the Legal Services Authorities Act 1987, marginalized citizens, women, farmers, and undertrials are entitled to <strong>free legal counsel</strong>.
            </p>
            <div className="mt-3 pt-3 border-t border-indigo-800 flex items-center justify-between">
              <div>
                <div className="text-[11px] text-slate-400">National 24x7 Helpline:</div>
                <div className="text-lg font-bold text-emerald-400 tracking-wider">15100</div>
              </div>
              <a 
                href="https://nalsa.gov.in" 
                target="_blank" 
                rel="noreferrer" 
                className="text-xs px-2.5 py-1 bg-white/10 hover:bg-white/20 rounded font-medium text-white transition-colors"
              >
                Visit NALSA →
              </a>
            </div>
          </div>
        </div>

        {/* Right Col: Deep Document Analysis & Citizen Guidance (8 Cols) */}
        <div className="lg:col-span-8 flex flex-col gap-4">
          {!selectedDoc ? (
            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-12 text-center text-slate-500">
              <Scale className="w-12 h-12 mx-auto mb-3 text-slate-400 stroke-1" />
              <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200">No Document Selected</h3>
              <p className="text-sm mt-1 max-w-sm mx-auto">
                Select an existing legal document from the vault or upload a new court summons/notice.
              </p>
            </div>
          ) : (
            <>
              {/* Document Header Card */}
              <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 shadow-sm">
                <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                        {selectedDoc.title}
                      </h2>
                      {getUrgencyBadge(a?.urgency_level, a?.urgency_score)}
                    </div>
                    <div className="text-xs text-slate-500 dark:text-slate-400 mt-1 flex flex-wrap items-center gap-x-3 gap-y-1">
                      <span><strong>Category:</strong> {a?.document_category}</span>
                      <span>•</span>
                      <span><strong>File:</strong> {selectedDoc.filename}</span>
                      <span>•</span>
                      <span><strong>SHA-256:</strong> <code className="text-[11px]">{selectedDoc.file_hash_sha256.substring(0, 12)}...</code></span>
                      <span>•</span>
                      <span><strong>Processing Time:</strong> {a?.processing_time_seconds}s</span>
                    </div>
                  </div>

                  {/* Actions: Export / Audio / Delete */}
                  <div className="flex items-center gap-2 shrink-0">
                    <a
                      href={legalAidApi.getExportUrl(selectedDoc.id)}
                      download={`legal_brief_${selectedDoc.id}.md`}
                      className="inline-flex items-center px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
                      title="Download Briefing Card"
                    >
                      <Download className="w-3.5 h-3.5 mr-1" />
                      Export Brief
                    </a>
                    <button
                      onClick={() => handleDelete(selectedDoc.id)}
                      className="p-1.5 text-slate-400 hover:text-rose-600 rounded hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                      title="Delete document"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Substantive Identification Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 mt-4 pt-4 border-t border-slate-100 dark:border-slate-800 text-xs">
                  <div className="p-2.5 rounded bg-slate-50 dark:bg-slate-800/50">
                    <div className="text-slate-500 dark:text-slate-400 font-medium flex items-center gap-1">
                      <Building className="w-3.5 h-3.5" /> Court / Forum
                    </div>
                    <div className="font-semibold text-slate-900 dark:text-white mt-0.5 truncate" title={a?.court_name || "Unspecified"}>
                      {a?.court_name || "Not Identified"}
                    </div>
                  </div>

                  <div className="p-2.5 rounded bg-slate-50 dark:bg-slate-800/50">
                    <div className="text-slate-500 dark:text-slate-400 font-medium flex items-center gap-1">
                      <FileCode className="w-3.5 h-3.5" /> Case / CNR No.
                    </div>
                    <div className="font-semibold text-slate-900 dark:text-white mt-0.5 truncate" title={a?.case_number || a?.cnr_number || "None"}>
                      {a?.case_number || a?.cnr_number || "Not Specified"}
                    </div>
                  </div>

                  <div className="p-2.5 rounded bg-slate-50 dark:bg-slate-800/50">
                    <div className="text-slate-500 dark:text-slate-400 font-medium flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5" /> Critical Hearing
                    </div>
                    <div className="font-semibold text-rose-600 dark:text-rose-400 mt-0.5 truncate">
                      {a?.hearing_date ? `${a.hearing_date} (${a.days_remaining ?? "?"} days)` : "None Specified"}
                    </div>
                  </div>

                  <div className="p-2.5 rounded bg-slate-50 dark:bg-slate-800/50">
                    <div className="text-slate-500 dark:text-slate-400 font-medium flex items-center gap-1">
                      <User className="w-3.5 h-3.5" /> Parties Identified
                    </div>
                    <div className="font-semibold text-slate-900 dark:text-white mt-0.5 truncate">
                      {(a?.parties?.petitioners?.length || 0) + (a?.parties?.respondents?.length || 0)} Parties
                    </div>
                  </div>
                </div>

                {/* Urgency Explanation Banner */}
                {a?.urgency_explanation && (
                  <div className={`mt-3 p-3 rounded-lg text-xs leading-relaxed flex items-start gap-2.5 ${
                    a.urgency_level === "CRITICAL"
                      ? "bg-rose-50 text-rose-900 dark:bg-rose-950/40 dark:text-rose-200 border border-rose-200 dark:border-rose-900"
                      : a.urgency_level === "HIGH"
                      ? "bg-amber-50 text-amber-900 dark:bg-amber-950/40 dark:text-amber-200 border border-amber-200 dark:border-amber-900"
                      : "bg-blue-50 text-blue-900 dark:bg-blue-950/40 dark:text-blue-200 border border-blue-200 dark:border-blue-900"
                  }`}>
                    <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5" />
                    <div>
                      <span className="font-bold">Urgency Assessment Rationale: </span>
                      {a.urgency_explanation}
                      {a.urgency_factors && a.urgency_factors.length > 0 && (
                        <div className="mt-1 flex flex-wrap gap-1">
                          {a.urgency_factors.map((f, i) => (
                            <span key={i} className="px-1.5 py-0.5 rounded bg-white/70 dark:bg-black/30 font-medium">
                              • {f}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>

              {/* View Switcher Tabs & Multilingual Selector */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-200 dark:border-slate-800 pb-2">
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => setActiveTab("summary")}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors flex items-center gap-1.5 ${
                      activeTab === "summary"
                        ? "bg-indigo-600 text-white shadow-sm"
                        : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                    }`}
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    Citizen Summary & Actions
                  </button>
                  <button
                    onClick={() => setActiveTab("text")}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors flex items-center gap-1.5 ${
                      activeTab === "text"
                        ? "bg-indigo-600 text-white shadow-sm"
                        : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                    }`}
                  >
                    <FileText className="w-3.5 h-3.5" />
                    Raw Extracted Text
                  </button>
                  <button
                    onClick={() => setActiveTab("glossary")}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors flex items-center gap-1.5 ${
                      activeTab === "glossary"
                        ? "bg-indigo-600 text-white shadow-sm"
                        : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                    }`}
                  >
                    <BookOpen className="w-3.5 h-3.5" />
                    Legal Glossary ({Object.keys(a?.legal_terminology || {}).length})
                  </button>
                </div>

                {/* Multilingual Localization Controls */}
                <div className="flex items-center space-x-1.5">
                  <span className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1 mr-1">
                    <Globe className="w-3.5 h-3.5" /> Language:
                  </span>
                  <button
                    onClick={() => { setCurrentLang("en"); setTranslatedData(null); }}
                    className={`px-2 py-1 text-xs rounded font-medium ${
                      currentLang === "en" ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900" : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                    }`}
                  >
                    English
                  </button>
                  <button
                    onClick={() => handleTranslate("hi")}
                    disabled={isTranslating}
                    className={`px-2 py-1 text-xs rounded font-medium ${
                      currentLang === "hi" ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900" : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                    }`}
                  >
                    {isTranslating && currentLang === "hi" ? "अनुवाद..." : "हिन्दी"}
                  </button>
                  <button
                    onClick={() => handleTranslate("mr")}
                    disabled={isTranslating}
                    className={`px-2 py-1 text-xs rounded font-medium ${
                      currentLang === "mr" ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900" : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                    }`}
                  >
                    {isTranslating && currentLang === "mr" ? "भाषांतर..." : "मराठी"}
                  </button>
                </div>
              </div>

              {/* TAB 1: CITIZEN PLAIN LANGUAGE SUMMARY & ACTIONS */}
              {activeTab === "summary" && (
                <div className="flex flex-col gap-5">
                  {/* Audio Readout Pill */}
                  <div className="bg-gradient-to-r from-emerald-50 to-teal-50 dark:from-emerald-950/30 dark:to-teal-950/30 border border-emerald-200 dark:border-emerald-800/50 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-emerald-600 text-white rounded-lg">
                        <Volume2 className="w-5 h-5" />
                      </div>
                      <div>
                        <div className="text-xs font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-300">
                          Rural Audio Assistant (Listen in Plain Words)
                        </div>
                        <div className="text-xs text-slate-600 dark:text-slate-400">
                          Synthesizes the legal notice breakdown into clear spoken words for low-literacy citizens.
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        onClick={handleAudioNarration}
                        disabled={isGeneratingAudio}
                        className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold rounded-lg shadow-sm transition-all flex items-center gap-1.5"
                      >
                        {isGeneratingAudio ? (
                          <>
                            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                            Synthesizing...
                          </>
                        ) : (
                          <>
                            <Volume2 className="w-3.5 h-3.5" />
                            Play Spoken Summary
                          </>
                        )}
                      </button>
                    </div>
                  </div>

                  {/* Audio player if generated */}
                  {audioUrl && (
                    <div className="p-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg">
                      <audio ref={audioRef} controls autoPlay className="w-full h-8" src={audioUrl}>
                        Your browser does not support audio playback.
                      </audio>
                    </div>
                  )}

                  {/* Plain Language Summary Card */}
                  <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm">
                    <div className="flex items-center space-x-2 text-indigo-600 dark:text-indigo-400 font-bold text-sm uppercase tracking-wider">
                      <Sparkles className="w-4 h-4" />
                      What This Notice Means (5th-Grade Explanation)
                    </div>
                    <p className="mt-3 text-base text-slate-800 dark:text-slate-200 leading-relaxed font-normal whitespace-pre-line">
                      {currentSummary || "Analysis in progress or document text empty."}
                    </p>

                    {/* Simplified Key Points */}
                    {currentPoints && currentPoints.length > 0 && (
                      <div className="mt-5 pt-4 border-t border-slate-100 dark:border-slate-800">
                        <div className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2">
                          Key Facts to Know:
                        </div>
                        <ul className="space-y-1.5 text-sm text-slate-700 dark:text-slate-300">
                          {currentPoints.map((pt: string, idx: number) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-indigo-600 dark:text-indigo-400 font-bold">•</span>
                              <span>{pt}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>

                  {/* Citizen Recommended Next Steps */}
                  <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm">
                    <div className="flex items-center space-x-2 text-indigo-600 dark:text-indigo-400 font-bold text-sm uppercase tracking-wider">
                      <CheckSquare className="w-4 h-4" />
                      What You Should Do Next (Action Checklist)
                    </div>
                    <div className="mt-4 space-y-2.5">
                      {currentActions && currentActions.length > 0 ? (
                        currentActions.map((action: string, idx: number) => (
                          <div 
                            key={idx} 
                            className="p-3 rounded-lg border border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/40 flex items-start gap-3"
                          >
                            <span className="w-5 h-5 rounded-full bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 text-xs font-bold flex items-center justify-center shrink-0 mt-0.5">
                              {idx + 1}
                            </span>
                            <div className="text-sm font-medium text-slate-800 dark:text-slate-200 leading-snug">
                              {action}
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="text-sm text-slate-500">No specific actions identified.</div>
                      )}
                    </div>
                  </div>

                  {/* Key Legal Obligations Found in Document */}
                  {a?.key_obligations && a.key_obligations.length > 0 && (
                    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 shadow-sm">
                      <div className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2 flex items-center gap-1.5">
                        <Scale className="w-4 h-4 text-amber-500" />
                        Specific Commands / Demands Stated in Document
                      </div>
                      <ul className="space-y-1.5 text-xs text-slate-700 dark:text-slate-300">
                        {a.key_obligations.map((ob: string, i: number) => (
                          <li key={i} className="flex items-start gap-2">
                            <span className="text-amber-500 font-bold">›</span>
                            <span>{ob}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Mandatory Statutory Disclaimer */}
                  <div className="p-4 rounded-xl bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                    <div className="font-bold text-slate-900 dark:text-white flex items-center gap-1.5 mb-1">
                      <AlertCircle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                      Mandatory Informational Assistance Disclaimer
                    </div>
                    {a?.disclaimer}
                  </div>
                </div>
              )}

              {/* TAB 2: RAW EXTRACTED TEXT & OCR METRICS */}
              {activeTab === "text" && (
                <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm">
                  <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
                    <div className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                      Extracted Text Stream ({selectedDoc.page_count} Pages)
                    </div>
                    <div className="text-xs text-slate-500">
                      OCR Engine: {selectedDoc.ocr_applied ? "Tesseract 5.5 (250 DPI)" : "Direct Digital PyPDF"}
                    </div>
                  </div>

                  <div className="mt-4 p-4 rounded-lg bg-slate-50 dark:bg-slate-950 font-mono text-xs text-slate-800 dark:text-slate-200 leading-relaxed max-h-[500px] overflow-y-auto whitespace-pre-wrap border border-slate-200 dark:border-slate-800">
                    {selectedDoc.raw_text || "No text could be extracted from this document."}
                  </div>
                </div>
              )}

              {/* TAB 3: LEGAL GLOSSARY */}
              {activeTab === "glossary" && (
                <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm">
                  <div className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-4">
                    Difficult Legal Terms Explained Simply
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {Object.entries(a?.legal_terminology || {}).length > 0 ? (
                      Object.entries(a?.legal_terminology || {}).map(([term, explanation]) => (
                        <div key={term} className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30">
                          <div className="font-bold text-xs uppercase tracking-wide text-indigo-700 dark:text-indigo-300">
                            {term}
                          </div>
                          <div className="text-xs text-slate-600 dark:text-slate-300 mt-1 leading-relaxed">
                            {explanation}
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className="text-xs text-slate-500 py-4">No complex legal terminology identified in document.</div>
                    )}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

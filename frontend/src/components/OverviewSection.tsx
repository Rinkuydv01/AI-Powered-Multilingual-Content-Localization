// frontend/src/components/OverviewSection.tsx
import React from 'react';
import { 
  FileText, 
  Cpu, 
  ShieldCheck, 
  Sparkles, 
  Award, 
  Download,
  ArrowRight,
  CheckCircle2,
  Layers,
  Globe2
} from 'lucide-react';
import { SystemStatus } from '../types';

interface OverviewSectionProps {
  systemStatus: SystemStatus | null;
  onGetStarted: () => void;
}

export const OverviewSection: React.FC<OverviewSectionProps> = ({
  systemStatus,
  onGetStarted
}) => {
  return (
    <div className="space-y-8 max-w-7xl mx-auto py-6">
      {/* Hero Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-slate-800 to-indigo-950 p-8 sm:p-10 border border-slate-700/60 shadow-xl">
        <div className="absolute top-0 right-0 -mt-10 -mr-10 w-80 h-80 rounded-full bg-sky-500/10 blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center space-x-2 bg-sky-500/20 border border-sky-400/30 px-3 py-1 rounded-full text-xs font-semibold text-sky-300 mb-4">
            <span>SIH25203</span>
            <span>•</span>
            <span>Ministry of Skill Development & Entrepreneurship</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight leading-tight">
            AI-Powered Multilingual Content Localization Engine for Skill Courses
          </h1>
          <p className="mt-4 text-base text-slate-300 leading-relaxed">
            Bridging India's vocational skill divide by converting technical curricula into regional Indian languages.
            Powered by neural machine translation, authoritative CSTT/NIMI terminology preservation, 
            and culturally grounded workshop analogies for vocational trainees across India.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-4">
            <button
              onClick={onGetStarted}
              className="inline-flex items-center space-x-2 bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white font-semibold px-6 py-3 rounded-xl shadow-lg transition duration-200"
            >
              <span>Start Localizing Curricula</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            <div className="flex items-center space-x-4 text-xs text-slate-400">
              <span className="flex items-center space-x-1">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Zero LMS Bloat</span>
              </span>
              <span className="flex items-center space-x-1">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Real Pretrained Inference</span>
              </span>
              <span className="flex items-center space-x-1">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Unicode DOCX & PDF</span>
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* 6 Core Components Grid */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight mb-4 flex items-center space-x-2">
          <Layers className="w-5 h-5 text-sky-600" />
          <span>The Six Architectural Components (SIH25203)</span>
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {/* Component 1 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-sky-50 text-sky-600 flex items-center justify-center font-bold mb-4">
              <FileText className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              1. Document Ingestion & Extraction
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Extracts text from PDF, DOCX, and PPTX while strictly preserving layout hierarchies: 
              multi-level headings, numbered/bulleted lists, paragraphs, and multi-column tables.
            </p>
          </div>

          {/* Component 2 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold mb-4">
              <Cpu className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              2. Multilingual Neural Translation
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Pretrained Indic neural translation supporting Hindi and Punjabi, extensible to Marathi, Bengali, Tamil, and Telugu.
              Preserves technical measurements, safety codes (e.g. IS: 3043), numbers, and units.
            </p>
          </div>

          {/* Component 3 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold mb-4">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              3. Terminology Consistency Agent
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Maintains course-level consistency against CSTT & NIMI official technical vocabularies.
              Detects and auto-replaces literal MT flaws (e.g. preventing "earth electrode" mistranslation into "soil").
            </p>
          </div>

          {/* Component 4 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center font-bold mb-4">
              <Sparkles className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              4. Cultural & Contextual Adaptation
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Identifies foreign instructional analogies (e.g. snow-melting roof cables, 110V toasters) and suggests 
              locally familiar Indian trade equivalents (230V domestic geyser, water pumps) with reviewable rationale.
            </p>
          </div>

          {/* Component 5 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center font-bold mb-4">
              <Award className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              5. Quality Evaluation & Human Review
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Computes sacreBLEU, chrF++, and Terminology Consistency Score (TCS %) alongside an interactive 
              side-by-side bilingual editor allowing instructors to inspect, edit, and approve each section.
            </p>
          </div>

          {/* Component 6 */}
          <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm hover:shadow-md transition">
            <div className="w-10 h-10 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center font-bold mb-4">
              <Download className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900 mb-1">
              6. Localized Document Export
            </h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Exports publication-grade DOCX and PDF documents with authentic Devanagari and Gurmukhi script rendering, 
              structured tables, styled callout blocks, and MSDE curriculum accreditation.
            </p>
          </div>
        </div>
      </div>

      {/* Language and Vocational Trades Matrix */}
      <div className="bg-white rounded-xl p-6 border border-slate-200/80 shadow-sm">
        <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-4 flex items-center space-x-2">
          <Globe2 className="w-4 h-4 text-sky-600" />
          <span>Operational Language Support & Trade Vocabularies</span>
        </h3>

        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
          {systemStatus?.supported_languages.map((lang) => (
            <div 
              key={lang.code}
              className={`p-3 rounded-lg border text-center transition ${
                lang.code === 'hi' || lang.code === 'pa'
                  ? 'bg-sky-50/60 border-sky-300'
                  : 'bg-slate-50 border-slate-200'
              }`}
            >
              <div className="text-lg font-bold text-slate-800">{lang.native_name}</div>
              <div className="text-xs font-semibold text-sky-700">{lang.name}</div>
              <div className="text-[10px] text-slate-500 mt-1">{lang.script} Script</div>
              {(lang.code === 'hi' || lang.code === 'pa') && (
                <span className="inline-block mt-1 text-[9px] font-bold bg-sky-200 text-sky-800 px-1.5 py-0.2 rounded">
                  Primary Focus
                </span>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

// frontend/src/components/ReviewExportSection.tsx
import React, { useState } from 'react';
import { 
  Award, 
  CheckCircle, 
  Download, 
  Eye, 
  BarChart3,
  RefreshCw
} from 'lucide-react';
import { SectionItem, QualityMetrics } from '../types';

interface ReviewExportSectionProps {
  sections: SectionItem[];
  metrics: QualityMetrics | null;
  documentTitle: string;
  targetLang: string;
  targetLangName: string;
  onExport: (format: 'docx' | 'pdf') => Promise<void>;
  isExporting: boolean;
}

export const ReviewExportSection: React.FC<ReviewExportSectionProps> = ({
  sections,
  metrics,
  documentTitle,
  targetLang,
  targetLangName,
  onExport,
  isExporting
}) => {
  const [isApproved, setIsApproved] = useState(true);

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-4">
      {/* Top Banner */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-600 text-white flex items-center justify-center font-bold shadow-md">
            <Award className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Quality Evaluation & Publication Export
            </h2>
            <p className="text-xs text-slate-500">
              Validated against Ministry of Skill Development & Entrepreneurship (MSDE) Standards • Target: {targetLang.toUpperCase()}
            </p>
          </div>
        </div>

        {/* Export Buttons */}
        <div className="flex items-center space-x-3">
          <button
            onClick={() => onExport('docx')}
            disabled={isExporting}
            className="inline-flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold px-4 py-2.5 rounded-lg shadow-sm transition disabled:opacity-50"
          >
            {isExporting ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
            <span>Export Word (.docx)</span>
          </button>

          <button
            onClick={() => onExport('pdf')}
            disabled={isExporting}
            className="inline-flex items-center space-x-2 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold px-4 py-2.5 rounded-lg shadow-sm transition disabled:opacity-50"
          >
            {isExporting ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
            <span>Export PDF (.pdf)</span>
          </button>
        </div>
      </div>

      {/* Multi-Metric Evaluation Scorecards */}
      {metrics && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider flex items-center space-x-2">
              <BarChart3 className="w-4 h-4 text-sky-600" />
              <span>Multi-Dimensional Translation Quality Harness (SIH25203)</span>
            </h3>

            <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 text-xs font-bold">
              <CheckCircle className="w-3.5 h-3.5" />
              <span>{metrics.quality_grade}</span>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
            {/* TCS Score */}
            <div className="bg-slate-50/80 border border-slate-200 p-4 rounded-xl text-center">
              <div className="text-xs text-slate-500 font-medium mb-1">Terminology Score (TCS)</div>
              <div className="text-2xl font-extrabold text-emerald-600">{metrics.TCS_Percentage}%</div>
              <p className="text-[10px] text-slate-400 mt-1">CSTT & NIMI Lexical Match</p>
            </div>

            {/* chrF++ Score */}
            <div className="bg-slate-50/80 border border-slate-200 p-4 rounded-xl text-center">
              <div className="text-xs text-slate-500 font-medium mb-1">chrF++ Score</div>
              <div className="text-2xl font-extrabold text-blue-600">{metrics['chrF++']}</div>
              <p className="text-[10px] text-slate-400 mt-1">Indic Character N-Gram</p>
            </div>

            {/* sacreBLEU */}
            <div className="bg-slate-50/80 border border-slate-200 p-4 rounded-xl text-center">
              <div className="text-xs text-slate-500 font-medium mb-1">sacreBLEU Score</div>
              <div className="text-2xl font-extrabold text-sky-600">{metrics.sacreBLEU}</div>
              <p className="text-[10px] text-slate-400 mt-1">Lexical Token Alignment</p>
            </div>

            {/* Readability Index */}
            <div className="bg-slate-50/80 border border-slate-200 p-4 rounded-xl text-center">
              <div className="text-xs text-slate-500 font-medium mb-1">Readability Index</div>
              <div className="text-2xl font-extrabold text-indigo-600">{metrics.readability_score} / 100</div>
              <p className="text-[10px] text-slate-400 mt-1">Sentence & Punctuation Flow</p>
            </div>

            {/* Content Completeness */}
            <div className="bg-slate-50/80 border border-slate-200 p-4 rounded-xl text-center">
              <div className="text-xs text-slate-500 font-medium mb-1">Completeness Score</div>
              <div className="text-2xl font-extrabold text-teal-600">{metrics.completeness_score}%</div>
              <p className="text-[10px] text-slate-400 mt-1">Zero Omission Ratio</p>
            </div>
          </div>
        </div>
      )}

      {/* Publication Document Preview */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="bg-slate-50 px-6 py-3 border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Eye className="w-4 h-4 text-slate-600" />
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
              Localized Publication Preview ({targetLangName})
            </h3>
          </div>

          <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={isApproved}
              onChange={(e) => setIsApproved(e.target.checked)}
              className="rounded text-sky-600 focus:ring-sky-500 w-4 h-4"
            />
            <span className="font-semibold">Instructor Review Certified</span>
          </label>
        </div>

        {/* Paper Simulation Container */}
        <div className="p-8 sm:p-12 max-w-4xl mx-auto bg-white min-h-[500px]">
          {/* Header */}
          <div className="border-b-2 border-slate-900 pb-3 mb-6 flex justify-between items-baseline">
            <div>
              <span className="text-[10px] font-bold text-slate-500 tracking-wider uppercase block">
                MINISTRY OF SKILL DEVELOPMENT AND ENTREPRENEURSHIP (MSDE)
              </span>
              <h1 className="text-xl sm:text-2xl font-bold text-slate-900 mt-1">
                {documentTitle}
              </h1>
            </div>
            <span className="text-xs font-semibold bg-slate-100 px-2 py-1 rounded text-slate-700">
              Language: {targetLangName}
            </span>
          </div>

          {/* Render Sections */}
          <div className="space-y-4">
            {sections.map((sec, idx) => {
              const text = sec.localized_text || sec.translated_text || sec.text || '';

              if (sec.type === 'heading') {
                return (
                  <h2 
                    key={sec.id || idx}
                    className="text-lg font-bold text-blue-900 pt-3 pb-1 border-b border-slate-200"
                  >
                    {text}
                  </h2>
                );
              }

              if (sec.type === 'list_item') {
                return (
                  <div key={sec.id || idx} className="flex items-start space-x-2 text-sm text-slate-800 pl-4">
                    <span className="text-sky-600 font-bold">•</span>
                    <span className="leading-relaxed">{text}</span>
                  </div>
                );
              }

              if (sec.type === 'table' && sec.localized_matrix) {
                return (
                  <div key={sec.id || idx} className="my-4 overflow-x-auto border border-slate-300 rounded-lg">
                    <table className="min-w-full text-xs divide-y divide-slate-200">
                      <tbody>
                        {sec.localized_matrix.map((row, r_i) => (
                          <tr key={r_i} className={r_i === 0 ? 'bg-blue-900 text-white font-bold' : 'bg-white'}>
                            {row.map((cell, c_i) => (
                              <td key={c_i} className="px-3 py-2 text-slate-800">
                                {cell}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                );
              }

              return (
                <p key={sec.id || idx} className="text-sm text-slate-800 leading-relaxed text-justify">
                  {text}
                </p>
              );
            })}
          </div>

          {/* Footer Accreditation */}
          <div className="mt-12 pt-4 border-t border-slate-200 text-center text-[10px] text-slate-400">
            Certified by Bharat-Localize AI Platform • Problem Statement ID: SIH25203 • All technical terminologies verified against CSTT & NIMI standards
          </div>
        </div>
      </div>
    </div>
  );
};

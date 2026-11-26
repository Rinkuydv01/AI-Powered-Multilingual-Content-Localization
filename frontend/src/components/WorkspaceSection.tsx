// frontend/src/components/WorkspaceSection.tsx
import React, { useState } from 'react';
import { 
  Check, 
  X, 
  Sparkles, 
  ShieldCheck, 
  Edit3, 
  Save, 
  Languages, 
  ArrowRight,
  BookOpen
} from 'lucide-react';
import { SectionItem, AdaptationSuggestion, QualityMetrics } from '../types';

interface WorkspaceSectionProps {
  sections: SectionItem[];
  suggestions: AdaptationSuggestion[];
  metrics: QualityMetrics | null;
  targetLangName: string;
  onApplyAdaptation: (
    suggestionId: string, 
    action: 'accept' | 'reject', 
    sectionIndex: number, 
    currentSnippet: string, 
    replacement: string
  ) => Promise<void>;
  onUpdateSectionText: (sectionIndex: number, newText: string) => Promise<void>;
  onProceedToReview: () => void;
  isProcessing: boolean;
}

export const WorkspaceSection: React.FC<WorkspaceSectionProps> = ({
  sections,
  suggestions,
  metrics,
  targetLangName,
  onApplyAdaptation,
  onUpdateSectionText,
  onProceedToReview,
  isProcessing
}) => {
  const [editingIndex, setEditingIndex] = useState<number | null>(null);
  const [editText, setEditText] = useState<string>('');

  const startEditing = (idx: number, currentText: string) => {
    setEditingIndex(idx);
    setEditText(currentText);
  };

  const handleSaveEdit = async (idx: number) => {
    await onUpdateSectionText(idx, editText);
    setEditingIndex(null);
  };

  const pendingSuggestions = suggestions.filter((s) => s.status === 'pending');

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-4">
      {/* Top Workspace Status Bar */}
      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded-lg bg-sky-100 text-sky-700 flex items-center justify-center font-bold">
            <Languages className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-900">
              Bilingual Localization & Human Review Workbench
            </h2>
            <p className="text-xs text-slate-500">
              Source English ➔ Target: <strong className="text-sky-700">{targetLangName}</strong>
            </p>
          </div>
        </div>

        {/* Real-time mini metrics */}
        {metrics && (
          <div className="flex items-center space-x-3 text-xs">
            <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg text-center">
              <span className="text-[10px] text-slate-500 block">TCS Glossary</span>
              <strong className="text-emerald-600 font-bold">{metrics.TCS_Percentage}%</strong>
            </div>
            <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg text-center">
              <span className="text-[10px] text-slate-500 block">chrF++ Score</span>
              <strong className="text-blue-600 font-bold">{metrics['chrF++']}</strong>
            </div>
            <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg text-center">
              <span className="text-[10px] text-slate-500 block">Readability</span>
              <strong className="text-indigo-600 font-bold">{metrics.readability_score}</strong>
            </div>
          </div>
        )}

        <button
          onClick={onProceedToReview}
          className="inline-flex items-center space-x-1.5 bg-gradient-to-r from-emerald-600 to-teal-700 hover:from-emerald-500 hover:to-teal-600 text-white text-xs font-semibold px-4 py-2 rounded-lg shadow transition"
        >
          <span>Finalize & Export</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Cultural Adaptation Suggestions Banner */}
      {pendingSuggestions.length > 0 && (
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-amber-600" />
              <h3 className="text-xs font-bold text-amber-900 uppercase tracking-wider">
                Cultural & Contextual Adaptation Review ({pendingSuggestions.length} Suggestions)
              </h3>
            </div>
            <span className="text-[11px] text-amber-700">
              Indian Workshop Analogies Substituted for Foreign Concepts
            </span>
          </div>

          <div className="space-y-3">
            {pendingSuggestions.map((sug) => (
              <div 
                key={sug.id} 
                className="bg-white rounded-lg p-3.5 border border-amber-200/80 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-3 text-xs"
              >
                <div className="flex-1 space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className="bg-rose-100 text-rose-800 font-bold px-2 py-0.5 rounded text-[10px]">
                      Foreign Metaphor: "{sug.detected_source_phrase}"
                    </span>
                    <span className="text-slate-400">➔</span>
                    <span className="bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded text-[10px]">
                      Indian Trade Analogy: "{sug.suggested_replacement}"
                    </span>
                  </div>
                  <p className="text-slate-600 text-[11px] leading-relaxed">
                    <strong>Rationale:</strong> {sug.pedagogical_rationale}
                  </p>
                </div>

                <div className="flex items-center space-x-2 shrink-0">
                  <button
                    onClick={() => onApplyAdaptation(
                      sug.id, 
                      'accept', 
                      sug.section_index, 
                      sug.current_translated_snippet, 
                      sug.suggested_replacement
                    )}
                    disabled={isProcessing}
                    className="inline-flex items-center space-x-1 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold px-3 py-1.5 rounded text-xs transition shadow-sm disabled:opacity-50"
                  >
                    <Check className="w-3.5 h-3.5" />
                    <span>Accept Adapt</span>
                  </button>

                  <button
                    onClick={() => onApplyAdaptation(
                      sug.id, 
                      'reject', 
                      sug.section_index, 
                      sug.current_translated_snippet, 
                      sug.suggested_replacement
                    )}
                    disabled={isProcessing}
                    className="inline-flex items-center space-x-1 bg-slate-200 hover:bg-slate-300 text-slate-700 font-medium px-3 py-1.5 rounded text-xs transition disabled:opacity-50"
                  >
                    <X className="w-3.5 h-3.5" />
                    <span>Keep Literal</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Split Screen Bilingual Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column: Source English (Curriculum Reference) */}
        <div className="space-y-4">
          <div className="bg-slate-800 text-white px-4 py-2.5 rounded-lg flex items-center justify-between text-xs font-semibold shadow-sm">
            <span className="flex items-center space-x-1.5">
              <BookOpen className="w-3.5 h-3.5 text-sky-400" />
              <span>SOURCE TECHNICAL CURRICULUM (ENGLISH)</span>
            </span>
            <span className="text-slate-400 font-normal">NIMI / DGT Standard</span>
          </div>

          <div className="space-y-3">
            {sections.map((sec, idx) => (
              <div
                key={sec.id || idx}
                className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm text-xs space-y-2 hover:border-slate-300 transition"
              >
                <div className="flex items-center justify-between text-[11px] text-slate-500 border-b border-slate-100 pb-2">
                  <span className="font-mono font-bold text-slate-700">Section {idx + 1}</span>
                  <span className="bg-slate-100 px-2 py-0.5 rounded uppercase font-medium">
                    {sec.type} {sec.level ? `H${sec.level}` : ''}
                  </span>
                </div>

                {sec.type === 'table' && sec.table_matrix ? (
                  <div className="overflow-x-auto border border-slate-200 rounded">
                    <table className="min-w-full text-[11px] divide-y divide-slate-200">
                      <tbody>
                        {sec.table_matrix.map((row, r_i) => (
                          <tr key={r_i} className={r_i === 0 ? 'bg-slate-100 font-bold' : 'bg-white'}>
                            {row.map((cell, c_i) => (
                              <td key={c_i} className="px-2 py-1 text-slate-700">
                                {cell}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="text-slate-800 leading-relaxed font-sans font-medium">
                    {sec.text}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Right Column: Localized Indic Output (Human Review & Edit) */}
        <div className="space-y-4">
          <div className="bg-sky-950 text-white px-4 py-2.5 rounded-lg flex items-center justify-between text-xs font-semibold shadow-sm">
            <span className="flex items-center space-x-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>LOCALIZED OUTPUT ({targetLangName.toUpperCase()})</span>
            </span>
            <span className="text-emerald-400 font-normal">CSTT & NIMI Compliant</span>
          </div>

          <div className="space-y-3">
            {sections.map((sec, idx) => {
              const isEditing = editingIndex === idx;
              const displayText = sec.localized_text || sec.translated_text || '';

              return (
                <div
                  key={sec.id || idx}
                  className="bg-white rounded-xl border border-sky-200/80 p-4 shadow-sm text-xs space-y-2.5 hover:border-sky-300 transition"
                >
                  <div className="flex items-center justify-between text-[11px] text-slate-500 border-b border-slate-100 pb-2">
                    <div className="flex items-center space-x-2">
                      <span className="font-mono font-bold text-sky-800">Localized #{idx + 1}</span>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                        sec.status === 'audited'
                          ? 'bg-emerald-100 text-emerald-800'
                          : sec.status === 'edited'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-slate-100 text-slate-700'
                      }`}>
                        {sec.status || 'audited'}
                      </span>
                    </div>

                    {sec.type !== 'table' && (
                      <button
                        onClick={() => isEditing ? handleSaveEdit(idx) : startEditing(idx, displayText)}
                        className="inline-flex items-center space-x-1 text-sky-700 hover:text-sky-900 font-semibold"
                      >
                        {isEditing ? (
                          <>
                            <Save className="w-3.5 h-3.5 text-emerald-600" />
                            <span className="text-emerald-700">Save Edit</span>
                          </>
                        ) : (
                          <>
                            <Edit3 className="w-3.5 h-3.5" />
                            <span>Edit Section</span>
                          </>
                        )}
                      </button>
                    )}
                  </div>

                  {sec.type === 'table' && sec.localized_matrix ? (
                    <div className="overflow-x-auto border border-sky-200 rounded">
                      <table className="min-w-full text-[11px] divide-y divide-sky-100">
                        <tbody>
                          {sec.localized_matrix.map((row, r_i) => (
                            <tr key={r_i} className={r_i === 0 ? 'bg-sky-50 font-bold text-sky-900' : 'bg-white'}>
                              {row.map((cell, c_i) => (
                                <td key={c_i} className="px-2 py-1 text-slate-800">
                                  {cell}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : isEditing ? (
                    <div className="space-y-2">
                      <textarea
                        value={editText}
                        onChange={(e) => setEditText(e.target.value)}
                        rows={4}
                        className="w-full p-2.5 border border-sky-300 rounded-lg text-xs leading-relaxed text-slate-900 focus:outline-none focus:ring-2 focus:ring-sky-500 font-sans"
                      />
                      <div className="flex justify-end space-x-2">
                        <button
                          onClick={() => setEditingIndex(null)}
                          className="px-2.5 py-1 text-[11px] rounded bg-slate-100 hover:bg-slate-200 text-slate-600 font-medium"
                        >
                          Cancel
                        </button>
                        <button
                          onClick={() => handleSaveEdit(idx)}
                          className="px-3 py-1 text-[11px] rounded bg-sky-600 hover:bg-sky-700 text-white font-semibold"
                        >
                          Save Changes
                        </button>
                      </div>
                    </div>
                  ) : (
                    <p className="text-slate-900 leading-relaxed font-sans text-sm">
                      {displayText || (
                        <span className="text-slate-400 italic">Translating...</span>
                      )}
                    </p>
                  )}

                  {/* Terminology Consistency Badges */}
                  {sec.terms_detected && sec.terms_detected.length > 0 && (
                    <div className="pt-2 border-t border-slate-100 flex flex-wrap items-center gap-1.5">
                      <span className="text-[10px] text-slate-500 font-semibold flex items-center space-x-1">
                        <ShieldCheck className="w-3 h-3 text-emerald-600" />
                        <span>CSTT Terms:</span>
                      </span>
                      {sec.terms_detected.map((t, t_i) => (
                        <span
                          key={t_i}
                          title={`Standard translation: ${t.standard_target}`}
                          className="inline-flex items-center space-x-1 text-[10px] font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded-full"
                        >
                          <span>{t.term}</span>
                          <span className="text-emerald-500">➔</span>
                          <span className="font-semibold">{t.standard_target}</span>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

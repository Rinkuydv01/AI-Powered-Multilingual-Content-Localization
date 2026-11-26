// frontend/src/components/UploadSection.tsx
import React, { useState, useRef } from 'react';
import { 
  UploadCloud, 
  FileCheck, 
  Layers, 
  ArrowRight, 
  RefreshCw, 
  Table as TableIcon,
  ListOrdered,
  Heading,
  AlignLeft,
  Sparkles
} from 'lucide-react';
import { SectionItem, SampleChapter, LanguageOption, TradeDomain } from '../types';

interface UploadSectionProps {
  onUploadFile: (file: File) => Promise<void>;
  onLoadSample: (filename: string) => Promise<void>;
  onStartLocalization: () => Promise<void>;
  sampleChapters: SampleChapter[];
  sections: SectionItem[];
  documentMetadata: {
    filename: string;
    file_type: string;
    total_sections: number;
    total_words: number;
  } | null;
  selectedLang: string;
  setSelectedLang: (lang: string) => void;
  selectedDomain: string;
  setSelectedDomain: (domain: string) => void;
  languages: LanguageOption[];
  domains: TradeDomain[];
  isUploading: boolean;
  isLocalizing: boolean;
}

export const UploadSection: React.FC<UploadSectionProps> = ({
  onUploadFile,
  onLoadSample,
  onStartLocalization,
  sampleChapters,
  sections,
  documentMetadata,
  selectedLang,
  setSelectedLang,
  selectedDomain,
  setSelectedDomain,
  languages,
  domains,
  isUploading,
  isLocalizing
}) => {
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      await onUploadFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInputChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      await onUploadFile(e.target.files[0]);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-4">
      {/* Configuration Header Card */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h2 className="text-sm font-bold text-slate-800 uppercase tracking-wider mb-4 flex items-center space-x-2">
          <Sparkles className="w-4 h-4 text-sky-600" />
          <span>Localization Target Settings</span>
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              TARGET INDIAN LANGUAGE
            </label>
            <select
              value={selectedLang}
              onChange={(e) => setSelectedLang(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-sky-500"
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.native_name} - {l.name} ({l.script} Script)
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              VOCATIONAL TRADE CURRICULUM
            </label>
            <select
              value={selectedDomain}
              onChange={(e) => setSelectedDomain(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-sky-500"
            >
              {domains.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name} ({d.terms_count} official CSTT terms)
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Upload & Sample Selector Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Zone (2 cols) */}
        <div className="lg:col-span-2">
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition flex flex-col items-center justify-center min-h-[220px] ${
              dragActive 
                ? 'border-sky-500 bg-sky-50/70' 
                : 'border-slate-300 hover:border-sky-400 bg-white'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.pptx,.txt"
              onChange={handleFileInputChange}
              className="hidden"
            />
            {isUploading ? (
              <div className="flex flex-col items-center space-y-3">
                <RefreshCw className="w-8 h-8 text-sky-600 animate-spin" />
                <p className="text-sm font-semibold text-slate-700">
                  Extracting document structure & tables...
                </p>
              </div>
            ) : (
              <>
                <div className="w-12 h-12 rounded-full bg-sky-50 text-sky-600 flex items-center justify-center mb-3">
                  <UploadCloud className="w-6 h-6" />
                </div>
                <h3 className="text-sm font-bold text-slate-800">
                  Drop your vocational course material here, or <span className="text-sky-600">Browse</span>
                </h3>
                <p className="text-xs text-slate-500 mt-1">
                  Supports PDF (.pdf), Word (.docx), PowerPoint (.pptx), and Text (.txt)
                </p>
                <div className="flex items-center space-x-2 mt-4 text-[11px] font-medium text-slate-500">
                  <span className="bg-slate-100 px-2 py-0.5 rounded">PyMuPDF</span>
                  <span className="bg-slate-100 px-2 py-0.5 rounded">python-docx</span>
                  <span className="bg-slate-100 px-2 py-0.5 rounded">python-pptx</span>
                </div>
              </>
            )}
          </div>
        </div>

        {/* Quick Sample Selector (1 col) */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              OR TEST WITH PRE-LOADED CURRICULA
            </h3>
            <p className="text-xs text-slate-500 mb-3">
              Pre-built standard test chapters matching SIH25203 specifications:
            </p>

            <div className="space-y-2 max-h-[170px] overflow-y-auto pr-1">
              {sampleChapters.map((sc) => (
                <button
                  key={sc.filename}
                  onClick={() => onLoadSample(sc.filename)}
                  className="w-full text-left p-2 rounded-lg border border-slate-200 hover:border-sky-400 hover:bg-sky-50/50 transition flex items-center justify-between text-xs"
                >
                  <div className="truncate mr-2">
                    <div className="font-semibold text-slate-800 truncate">{sc.filename}</div>
                    <div className="text-[10px] text-slate-500 uppercase">{sc.domain} Trade</div>
                  </div>
                  <span className="bg-slate-100 text-slate-600 text-[10px] font-bold px-1.5 py-0.5 rounded">
                    {sc.file_type}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Extracted Document Hierarchy & Preview */}
      {documentMetadata && sections.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          {/* Metadata Top Bar */}
          <div className="bg-slate-50 px-6 py-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold">
                <FileCheck className="w-4 h-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  {documentMetadata.filename}
                </h3>
                <div className="flex items-center space-x-3 text-xs text-slate-500">
                  <span>Format: <strong className="text-slate-700">{documentMetadata.file_type}</strong></span>
                  <span>•</span>
                  <span>Sections Extracted: <strong className="text-slate-700">{documentMetadata.total_sections}</strong></span>
                  <span>•</span>
                  <span>Word Count: <strong className="text-slate-700">{documentMetadata.total_words}</strong></span>
                </div>
              </div>
            </div>

            <button
              onClick={onStartLocalization}
              disabled={isLocalizing}
              className="inline-flex items-center space-x-2 bg-gradient-to-r from-sky-600 to-blue-700 hover:from-sky-500 hover:to-blue-600 text-white text-xs font-semibold px-5 py-2.5 rounded-lg shadow transition disabled:opacity-50"
            >
              {isLocalizing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Translating & Auditing...</span>
                </>
              ) : (
                <>
                  <span>Execute Multilingual Localization</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>

          {/* Section Elements Inspector */}
          <div className="p-6">
            <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-3 flex items-center space-x-1.5">
              <Layers className="w-3.5 h-3.5" />
              <span>Extracted Structural Hierarchy (Ready for Localization)</span>
            </h4>

            <div className="space-y-2.5 max-h-[380px] overflow-y-auto pr-2">
              {sections.map((sec, idx) => (
                <div 
                  key={sec.id || idx}
                  className="p-3 rounded-lg border border-slate-200 bg-slate-50/50 text-xs flex items-start space-x-3"
                >
                  <span className="w-6 h-6 rounded bg-slate-200 text-slate-700 font-mono font-bold flex items-center justify-center shrink-0 text-[11px]">
                    {idx + 1}
                  </span>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className={`inline-flex items-center space-x-1 text-[10px] font-bold px-1.5 py-0.5 rounded uppercase ${
                        sec.type === 'heading' 
                          ? 'bg-purple-100 text-purple-800' 
                          : sec.type === 'table' 
                          ? 'bg-blue-100 text-blue-800'
                          : sec.type === 'list_item'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-slate-200 text-slate-800'
                      }`}>
                        {sec.type === 'heading' && <Heading className="w-3 h-3" />}
                        {sec.type === 'table' && <TableIcon className="w-3 h-3" />}
                        {sec.type === 'list_item' && <ListOrdered className="w-3 h-3" />}
                        {sec.type === 'paragraph' && <AlignLeft className="w-3 h-3" />}
                        <span>{sec.type} {sec.level ? `(H${sec.level})` : ''}</span>
                      </span>
                    </div>

                    {sec.type === 'table' && sec.table_matrix ? (
                      <div className="mt-2 overflow-x-auto border border-slate-200 rounded">
                        <table className="min-w-full text-[11px] divide-y divide-slate-200">
                          <tbody className="divide-y divide-slate-100">
                            {sec.table_matrix.map((row, r_i) => (
                              <tr key={r_i} className={r_i === 0 ? 'bg-slate-100 font-bold' : 'bg-white'}>
                                {row.map((cell, c_i) => (
                                  <td key={c_i} className="px-2.5 py-1.5 text-slate-700">
                                    {cell}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    ) : (
                      <p className="text-slate-800 leading-relaxed font-sans line-clamp-3">
                        {sec.text}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

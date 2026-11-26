// frontend/src/components/Navbar.tsx
import React from 'react';
import { 
  Languages, 
  BookOpen, 
  Upload, 
  SplitSquareVertical, 
  Award, 
  BookCheck,
  Cpu
} from 'lucide-react';
import { LanguageOption, TradeDomain } from '../types';

interface NavbarProps {
  activeTab: 'overview' | 'upload' | 'workspace' | 'review' | 'glossary';
  setActiveTab: (tab: 'overview' | 'upload' | 'workspace' | 'review' | 'glossary') => void;
  selectedLang: string;
  setSelectedLang: (lang: string) => void;
  selectedDomain: string;
  setSelectedDomain: (domain: string) => void;
  languages: LanguageOption[];
  domains: TradeDomain[];
  isProcessing: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  selectedLang,
  setSelectedLang,
  selectedDomain,
  setSelectedDomain,
  languages,
  domains,
  isProcessing
}) => {
  return (
    <header className="sticky top-0 z-50 bg-slate-900 border-b border-slate-800 text-white shadow-md">
      {/* Top Banner */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Problem Statement ID */}
          <div className="flex items-center space-x-3">
            <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-sky-500 to-indigo-600 flex items-center justify-center shadow-inner">
              <Languages className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-extrabold text-lg tracking-wider text-sky-400">
                  BHARAT-LOCALIZE
                </span>
                <span className="bg-amber-500/20 text-amber-300 border border-amber-500/30 text-[11px] font-bold px-2 py-0.5 rounded-full">
                  SIH25203
                </span>
              </div>
              <p className="text-[11px] text-slate-400 tracking-tight">
                Ministry of Skill Development and Entrepreneurship (MSDE)
              </p>
            </div>
          </div>

          {/* Quick Selectors & Status */}
          <div className="flex items-center space-x-4">
            {/* Domain Selector */}
            <div className="hidden md:flex items-center space-x-2 bg-slate-800/80 px-2.5 py-1.5 rounded-lg border border-slate-700">
              <BookOpen className="w-3.5 h-3.5 text-slate-400" />
              <select 
                value={selectedDomain}
                onChange={(e) => setSelectedDomain(e.target.value)}
                className="bg-transparent text-xs text-slate-200 font-medium focus:outline-none cursor-pointer"
              >
                {domains.map((d) => (
                  <option key={d.id} value={d.id} className="bg-slate-800 text-white">
                    {d.name.split(' (')[0]}
                  </option>
                ))}
              </select>
            </div>

            {/* Target Language Selector */}
            <div className="flex items-center space-x-2 bg-slate-800/80 px-2.5 py-1.5 rounded-lg border border-slate-700">
              <Languages className="w-3.5 h-3.5 text-sky-400" />
              <select 
                value={selectedLang}
                onChange={(e) => setSelectedLang(e.target.value)}
                className="bg-transparent text-xs text-slate-200 font-semibold focus:outline-none cursor-pointer"
              >
                {languages.map((l) => (
                  <option key={l.code} value={l.code} className="bg-slate-800 text-white">
                    {l.native_name} ({l.name})
                  </option>
                ))}
              </select>
            </div>

            {/* Pipeline Indicator */}
            <div className="hidden lg:flex items-center space-x-2 px-2.5 py-1.5 rounded-lg bg-emerald-950/60 border border-emerald-800/40 text-emerald-400 text-xs font-medium">
              <Cpu className="w-3.5 h-3.5 text-emerald-400 animate-pulse" />
              <span>Indic NMT + CSTT RAG</span>
            </div>
          </div>
        </div>

        {/* Nav Tabs */}
        <div className="flex space-x-1 border-t border-slate-800/80 overflow-x-auto py-1">
          <button
            onClick={() => setActiveTab('overview')}
            className={`flex items-center space-x-1.5 px-3 py-2 text-xs font-medium rounded-md transition-all ${
              activeTab === 'overview'
                ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span>Overview & Mission</span>
          </button>

          <button
            onClick={() => setActiveTab('upload')}
            className={`flex items-center space-x-1.5 px-3 py-2 text-xs font-medium rounded-md transition-all ${
              activeTab === 'upload'
                ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <Upload className="w-3.5 h-3.5" />
            <span>Document Upload & Extract</span>
          </button>

          <button
            onClick={() => setActiveTab('workspace')}
            className={`flex items-center space-x-1.5 px-3 py-2 text-xs font-medium rounded-md transition-all ${
              activeTab === 'workspace'
                ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <SplitSquareVertical className="w-3.5 h-3.5" />
            <span>Bilingual Workspace</span>
            {isProcessing && (
              <span className="w-2 h-2 rounded-full bg-amber-400 animate-ping ml-1" />
            )}
          </button>

          <button
            onClick={() => setActiveTab('review')}
            className={`flex items-center space-x-1.5 px-3 py-2 text-xs font-medium rounded-md transition-all ${
              activeTab === 'review'
                ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <Award className="w-3.5 h-3.5" />
            <span>Quality & Export</span>
          </button>

          <button
            onClick={() => setActiveTab('glossary')}
            className={`flex items-center space-x-1.5 px-3 py-2 text-xs font-medium rounded-md transition-all ${
              activeTab === 'glossary'
                ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
            }`}
          >
            <BookCheck className="w-3.5 h-3.5" />
            <span>CSTT / NIMI Glossaries</span>
          </button>
        </div>
      </div>
    </header>
  );
};

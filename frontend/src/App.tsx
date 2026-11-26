// frontend/src/App.tsx
import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { OverviewSection } from './components/OverviewSection';
import { UploadSection } from './components/UploadSection';
import { WorkspaceSection } from './components/WorkspaceSection';
import { ReviewExportSection } from './components/ReviewExportSection';
import { GlossaryModal } from './components/GlossaryModal';

import {
  SystemStatus,
  LanguageOption,
  TradeDomain,
  SectionItem,
  AdaptationSuggestion,
  QualityMetrics,
  SampleChapter
} from './types';

import {
  fetchSystemStatus,
  fetchSampleChapters,
  loadSampleChapter,
  uploadDocumentFile,
  localizeDocument,
  applyAdaptationAction,
  updateSectionText,
  exportDocument
} from './api';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'overview' | 'upload' | 'workspace' | 'review' | 'glossary'>('overview');
  const [isGlossaryModalOpen, setIsGlossaryModalOpen] = useState(false);

  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [languages, setLanguages] = useState<LanguageOption[]>([]);
  const [domains, setDomains] = useState<TradeDomain[]>([]);
  const [sampleChapters, setSampleChapters] = useState<SampleChapter[]>([]);

  const [selectedLang, setSelectedLang] = useState<string>('hi');
  const [selectedDomain, setSelectedDomain] = useState<string>('electrician');

  const [sections, setSections] = useState<SectionItem[]>([]);
  const [suggestions, setSuggestions] = useState<AdaptationSuggestion[]>([]);
  const [metrics, setMetrics] = useState<QualityMetrics | null>(null);

  const [documentMetadata, setDocumentMetadata] = useState<{
    filename: string;
    file_type: string;
    total_sections: number;
    total_words: number;
  } | null>(null);

  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [isLocalizing, setIsLocalizing] = useState<boolean>(false);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Initialize System Data
  useEffect(() => {
    const initApp = async () => {
      try {
        const [statusData, samplesData] = await Promise.all([
          fetchSystemStatus(),
          fetchSampleChapters()
        ]);
        setSystemStatus(statusData);
        setLanguages(statusData.supported_languages || []);
        setDomains(statusData.domains || []);
        setSampleChapters(samplesData || []);

        // Pre-load default sample chapter (Electrician Ch. 3 Earthing DOCX)
        const defaultSample = samplesData.find(s => s.filename.includes('electrician') && s.filename.endsWith('.docx')) || samplesData[0];
        if (defaultSample) {
          const parsed = await loadSampleChapter(defaultSample.filename);
          setSections(parsed.sections);
          setDocumentMetadata({
            filename: parsed.filename,
            file_type: parsed.file_type,
            total_sections: parsed.total_sections,
            total_words: parsed.total_words
          });
        }
      } catch (err: any) {
        console.error('System initialization error:', err);
        setErrorMessage('Failed to connect to localization backend services.');
      }
    };
    initApp();
  }, []);

  const handleTabChange = (tab: 'overview' | 'upload' | 'workspace' | 'review' | 'glossary') => {
    if (tab === 'glossary') {
      setIsGlossaryModalOpen(true);
    } else {
      setActiveTab(tab);
    }
  };

  const handleUploadFile = async (file: File) => {
    setIsUploading(true);
    setErrorMessage(null);
    try {
      const parsed = await uploadDocumentFile(file);
      setSections(parsed.sections);
      setDocumentMetadata({
        filename: parsed.filename,
        file_type: parsed.file_type,
        total_sections: parsed.total_sections,
        total_words: parsed.total_words
      });
      // Detect domain from filename if matching
      const fnLower = file.name.toLowerCase();
      if (fnLower.includes('auto')) setSelectedDomain('automotive');
      else if (fnLower.includes('health')) setSelectedDomain('healthcare');
      else if (fnLower.includes('fit')) setSelectedDomain('fitting');
      else setSelectedDomain('electrician');

      setActiveTab('upload');
    } catch (err: any) {
      setErrorMessage(err.message || 'File upload failed');
    } finally {
      setIsUploading(false);
    }
  };

  const handleLoadSample = async (filename: string) => {
    setIsUploading(true);
    setErrorMessage(null);
    try {
      const parsed = await loadSampleChapter(filename);
      setSections(parsed.sections);
      setDocumentMetadata({
        filename: parsed.filename,
        file_type: parsed.file_type,
        total_sections: parsed.total_sections,
        total_words: parsed.total_words
      });

      const fnLower = filename.toLowerCase();
      if (fnLower.includes('auto')) setSelectedDomain('automotive');
      else if (fnLower.includes('health')) setSelectedDomain('healthcare');
      else if (fnLower.includes('fit')) setSelectedDomain('fitting');
      else setSelectedDomain('electrician');

      setActiveTab('upload');
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to load sample chapter');
    } finally {
      setIsUploading(false);
    }
  };

  const handleStartLocalization = async () => {
    if (sections.length === 0) return;
    setIsLocalizing(true);
    setErrorMessage(null);
    try {
      const title = documentMetadata?.filename.replace(/\.[^/.]+$/, '') || 'Vocational Technical Module';
      const result = await localizeDocument(sections, selectedLang, selectedDomain, title);
      setSections(result.sections);
      setSuggestions(result.suggestions);
      setMetrics(result.metrics);
      setActiveTab('workspace');
    } catch (err: any) {
      setErrorMessage(err.message || 'Localization pipeline encountered an error');
    } finally {
      setIsLocalizing(false);
    }
  };

  const handleApplyAdaptation = async (
    suggestionId: string,
    action: 'accept' | 'reject',
    sectionIndex: number,
    currentSnippet: string,
    replacement: string
  ) => {
    try {
      const result = await applyAdaptationAction(
        suggestionId,
        action,
        sectionIndex,
        currentSnippet,
        replacement,
        sections,
        selectedLang,
        selectedDomain
      );
      setSections(result.sections);
      setMetrics(result.metrics);
      // Mark suggestion in local state
      setSuggestions(prev => prev.map(s => s.id === suggestionId ? { ...s, status: action === 'accept' ? 'accepted' : 'rejected' } : s));
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to apply adaptation');
    }
  };

  const handleUpdateSectionText = async (sectionIndex: number, newText: string) => {
    try {
      const result = await updateSectionText(
        sectionIndex,
        newText,
        sections,
        selectedLang,
        selectedDomain
      );
      setSections(result.sections);
      setMetrics(result.metrics);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to update section text');
    }
  };

  const handleExport = async (format: 'docx' | 'pdf') => {
    if (sections.length === 0) return;
    setIsExporting(true);
    setErrorMessage(null);
    try {
      const title = documentMetadata?.filename.replace(/\.[^/.]+$/, '') || 'Localized Course';
      await exportDocument(sections, title, selectedLang, format);
    } catch (err: any) {
      setErrorMessage(err.message || 'Document export failed');
    } finally {
      setIsExporting(false);
    }
  };

  const currentLangObj = languages.find(l => l.code === selectedLang) || {
    code: 'hi',
    name: 'Hindi',
    native_name: 'हिन्दी',
    script: 'Devanagari'
  };

  return (
    <div className="min-h-screen bg-slate-100 flex flex-col font-sans">
      {/* Navigation Bar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={handleTabChange}
        selectedLang={selectedLang}
        setSelectedLang={setSelectedLang}
        selectedDomain={selectedDomain}
        setSelectedDomain={setSelectedDomain}
        languages={languages}
        domains={domains}
        isProcessing={isLocalizing || isUploading}
      />

      {/* Error Alert */}
      {errorMessage && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-4">
          <div className="bg-rose-50 border border-rose-300 text-rose-800 px-4 py-3 rounded-lg text-xs flex justify-between items-center shadow-sm">
            <span>{errorMessage}</span>
            <button
              onClick={() => setErrorMessage(null)}
              className="text-rose-600 hover:text-rose-900 font-bold ml-4"
            >
              ✕
            </button>
          </div>
        </div>
      )}

      {/* Main Body Content based on Active Tab */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pb-12">
        {activeTab === 'overview' && (
          <OverviewSection
            systemStatus={systemStatus}
            onGetStarted={() => setActiveTab('upload')}
          />
        )}

        {activeTab === 'upload' && (
          <UploadSection
            onUploadFile={handleUploadFile}
            onLoadSample={handleLoadSample}
            onStartLocalization={handleStartLocalization}
            sampleChapters={sampleChapters}
            sections={sections}
            documentMetadata={documentMetadata}
            selectedLang={selectedLang}
            setSelectedLang={setSelectedLang}
            selectedDomain={selectedDomain}
            setSelectedDomain={setSelectedDomain}
            languages={languages}
            domains={domains}
            isUploading={isUploading}
            isLocalizing={isLocalizing}
          />
        )}

        {activeTab === 'workspace' && (
          <WorkspaceSection
            sections={sections}
            suggestions={suggestions}
            metrics={metrics}
            targetLangName={`${currentLangObj.native_name} (${currentLangObj.name})`}
            onApplyAdaptation={handleApplyAdaptation}
            onUpdateSectionText={handleUpdateSectionText}
            onProceedToReview={() => setActiveTab('review')}
            isProcessing={isLocalizing}
          />
        )}

        {activeTab === 'review' && (
          <ReviewExportSection
            sections={sections}
            metrics={metrics}
            documentTitle={documentMetadata?.filename.replace(/\.[^/.]+$/, '') || 'Localized Vocational Course'}
            targetLang={selectedLang}
            targetLangName={`${currentLangObj.native_name} (${currentLangObj.name})`}
            onExport={handleExport}
            isExporting={isExporting}
          />
        )}
      </main>

      {/* Terminology Glossaries Modal */}
      <GlossaryModal
        isOpen={isGlossaryModalOpen}
        onClose={() => setIsGlossaryModalOpen(false)}
        domains={domains}
        languages={languages}
        currentLang={selectedLang}
      />
    </div>
  );
};

export default App;

// frontend/src/components/GlossaryModal.tsx
import React, { useState, useEffect } from 'react';
import { 
  BookCheck, 
  Search, 
  Plus, 
  X
} from 'lucide-react';
import { GlossaryTerm, TradeDomain } from '../types';
import { fetchGlossaryTerms, addGlossaryTerm } from '../api';

interface GlossaryModalProps {
  isOpen: boolean;
  onClose: () => void;
  domains: TradeDomain[];
  languages?: any[];
  currentLang: string;
}

export const GlossaryModal: React.FC<GlossaryModalProps> = ({
  isOpen,
  onClose,
  domains,
  currentLang
}) => {
  const [selectedDomain, setSelectedDomain] = useState<string>('electrician');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [terms, setTerms] = useState<GlossaryTerm[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  // New term state
  const [showAddForm, setShowAddForm] = useState<boolean>(false);
  const [newSourceTerm, setNewSourceTerm] = useState<string>('');
  const [newHindi, setNewHindi] = useState<string>('');
  const [newPunjabi, setNewPunjabi] = useState<string>('');

  const loadTerms = async () => {
    setIsLoading(true);
    try {
      const data = await fetchGlossaryTerms(selectedDomain, currentLang, searchQuery);
      setTerms(data);
    } catch (err) {
      console.error('Failed to fetch glossary terms:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      loadTerms();
    }
  }, [isOpen, selectedDomain, currentLang, searchQuery]);

  const handleAddNewTerm = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSourceTerm.trim()) return;

    try {
      await addGlossaryTerm(selectedDomain, newSourceTerm.trim().toLowerCase(), {
        hi: newHindi.trim() || newSourceTerm,
        pa: newPunjabi.trim() || newSourceTerm,
      });
      setNewSourceTerm('');
      setNewHindi('');
      setNewPunjabi('');
      setShowAddForm(false);
      await loadTerms();
    } catch (err) {
      console.error('Failed to add term:', err);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[85vh] flex flex-col shadow-2xl border border-slate-200 overflow-hidden">
        {/* Modal Header */}
        <div className="bg-slate-900 text-white px-6 py-4 flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-lg bg-sky-500/20 border border-sky-400/30 flex items-center justify-center">
              <BookCheck className="w-4 h-4 text-sky-400" />
            </div>
            <div>
              <h2 className="text-sm font-bold tracking-wide">
                CSTT & NIMI Official Technical Glossaries
              </h2>
              <p className="text-[11px] text-slate-400">
                Commission for Scientific & Technical Terminology & NIMI National Repositories
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition p-1 rounded-lg hover:bg-slate-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Filters & Search Toolbar */}
        <div className="p-4 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center space-x-3 flex-1 min-w-[280px]">
            {/* Domain Selector */}
            <div className="relative">
              <select
                value={selectedDomain}
                onChange={(e) => setSelectedDomain(e.target.value)}
                className="bg-white border border-slate-300 rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-800 focus:outline-none focus:ring-2 focus:ring-sky-500"
              >
                {domains.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name.split(' (')[0]}
                  </option>
                ))}
              </select>
            </div>

            {/* Search Input */}
            <div className="relative flex-1">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search English or Indic technical terms..."
                className="w-full bg-white border border-slate-300 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-sky-500"
              />
            </div>
          </div>

          <button
            onClick={() => setShowAddForm(!showAddForm)}
            className="inline-flex items-center space-x-1.5 bg-sky-600 hover:bg-sky-700 text-white text-xs font-semibold px-3 py-1.5 rounded-lg shadow-sm transition"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Add Trade Term</span>
          </button>
        </div>

        {/* Add Term Form Collapse */}
        {showAddForm && (
          <form onSubmit={handleAddNewTerm} className="p-4 bg-sky-50/60 border-b border-sky-200 text-xs">
            <h4 className="font-bold text-sky-950 mb-2">Register Approved Technical Term</h4>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-3">
              <div>
                <label className="block text-slate-600 font-medium mb-1">Source English Term</label>
                <input
                  type="text"
                  required
                  placeholder="e.g., flux density"
                  value={newSourceTerm}
                  onChange={(e) => setNewSourceTerm(e.target.value)}
                  className="w-full p-1.5 bg-white border border-slate-300 rounded text-xs"
                />
              </div>
              <div>
                <label className="block text-slate-600 font-medium mb-1">Hindi Translation</label>
                <input
                  type="text"
                  required
                  placeholder="e.g., फ्लक्स घनत्व"
                  value={newHindi}
                  onChange={(e) => setNewHindi(e.target.value)}
                  className="w-full p-1.5 bg-white border border-slate-300 rounded text-xs"
                />
              </div>
              <div>
                <label className="block text-slate-600 font-medium mb-1">Punjabi Translation</label>
                <input
                  type="text"
                  placeholder="e.g., ਫਲੈਕਸ ਘਣਤਾ"
                  value={newPunjabi}
                  onChange={(e) => setNewPunjabi(e.target.value)}
                  className="w-full p-1.5 bg-white border border-slate-300 rounded text-xs"
                />
              </div>
            </div>
            <div className="flex justify-end space-x-2">
              <button
                type="button"
                onClick={() => setShowAddForm(false)}
                className="px-3 py-1 bg-slate-200 text-slate-700 rounded text-xs font-medium"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-3 py-1 bg-sky-600 hover:bg-sky-700 text-white rounded text-xs font-semibold"
              >
                Save Term
              </button>
            </div>
          </form>
        )}

        {/* Terms Table Body */}
        <div className="flex-1 overflow-y-auto p-4">
          {isLoading ? (
            <div className="text-center py-12 text-slate-400 text-xs">
              Loading glossary entries...
            </div>
          ) : terms.length === 0 ? (
            <div className="text-center py-12 text-slate-400 text-xs">
              No technical terms matching your search criteria.
            </div>
          ) : (
            <table className="min-w-full divide-y divide-slate-200 text-xs">
              <thead>
                <tr className="bg-slate-100 text-slate-700 font-bold text-left">
                  <th className="px-4 py-2">Source English Term</th>
                  <th className="px-4 py-2">Standard Translation ({currentLang.toUpperCase()})</th>
                  <th className="px-4 py-2">Trade Domain</th>
                  <th className="px-4 py-2">Multi-Script Equivalents</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {terms.map((t, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 transition">
                    <td className="px-4 py-2.5 font-bold text-slate-900 capitalize">
                      {t.source_term}
                    </td>
                    <td className="px-4 py-2.5 text-sky-800 font-semibold font-sans">
                      {t.standard_translation || t.all_translations?.hi || '—'}
                    </td>
                    <td className="px-4 py-2.5">
                      <span className="bg-slate-100 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded capitalize">
                        {t.trade}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-slate-500 text-[11px]">
                      {Object.entries(t.all_translations || {})
                        .filter(([k]) => k !== currentLang)
                        .slice(0, 3)
                        .map(([k, v]) => `${k}: ${v}`)
                        .join(' • ')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Modal Footer */}
        <div className="bg-slate-50 px-6 py-3 border-t border-slate-200 flex justify-between items-center text-xs text-slate-500">
          <span>Total Verified Technical Terms: <strong>{terms.length}</strong></span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 rounded-lg font-semibold"
          >
            Close Glossary
          </button>
        </div>
      </div>
    </div>
  );
};

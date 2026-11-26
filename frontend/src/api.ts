// frontend/src/api.ts
import { 
  SystemStatus, 
  ParsedDocumentResponse, 
  LocalizeResponse, 
  QualityMetrics, 
  SectionItem, 
  GlossaryTerm,
  SampleChapter
} from './types';

const API_BASE = '/api';

export async function fetchSystemStatus(): Promise<SystemStatus> {
  const res = await fetch(`${API_BASE}/status`);
  if (!res.ok) throw new Error('Failed to fetch system status');
  return res.json();
}

export async function fetchSampleChapters(): Promise<SampleChapter[]> {
  const res = await fetch(`${API_BASE}/sample-chapters`);
  if (!res.ok) throw new Error('Failed to fetch sample chapters');
  const data = await res.json();
  return data.sample_files;
}

export async function loadSampleChapter(filename: string): Promise<ParsedDocumentResponse> {
  const res = await fetch(`${API_BASE}/sample-chapters/${encodeURIComponent(filename)}`);
  if (!res.ok) throw new Error(`Failed to load sample chapter: ${filename}`);
  return res.json();
}

export async function uploadDocumentFile(file: File): Promise<ParsedDocumentResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Document upload and parsing failed');
  }
  return res.json();
}

export async function localizeDocument(
  sections: SectionItem[],
  target_lang: string,
  domain: string,
  document_title: string = 'Localized Vocational Course'
): Promise<LocalizeResponse> {
  const res = await fetch(`${API_BASE}/localize-document`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      sections,
      target_lang,
      domain,
      chapter_num: 1,
      document_title,
    }),
  });
  if (!res.ok) throw new Error('Localization pipeline execution failed');
  return res.json();
}

export async function applyAdaptationAction(
  suggestion_id: string,
  action: 'accept' | 'reject',
  section_index: number,
  current_snippet: string,
  replacement: string,
  sections: SectionItem[],
  target_lang: string,
  domain: string
): Promise<{ sections: SectionItem[]; metrics: QualityMetrics }> {
  const res = await fetch(`${API_BASE}/adaptations/action`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      suggestion_id,
      action,
      section_index,
      current_snippet,
      replacement,
      sections,
      target_lang,
      domain,
    }),
  });
  if (!res.ok) throw new Error('Failed to apply adaptation action');
  return res.json();
}

export async function updateSectionText(
  section_index: number,
  new_localized_text: string,
  sections: SectionItem[],
  target_lang: string,
  domain: string
): Promise<{ sections: SectionItem[]; metrics: QualityMetrics }> {
  const res = await fetch(`${API_BASE}/sections/update`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      section_index,
      new_localized_text,
      sections,
      target_lang,
      domain,
    }),
  });
  if (!res.ok) throw new Error('Failed to update section text');
  return res.json();
}

export async function fetchGlossaryTerms(
  trade?: string,
  lang: string = 'hi',
  search?: string
): Promise<GlossaryTerm[]> {
  const params = new URLSearchParams();
  if (trade) params.append('trade', trade);
  if (lang) params.append('lang', lang);
  if (search) params.append('search', search);

  const res = await fetch(`${API_BASE}/glossary?${params.toString()}`);
  if (!res.ok) throw new Error('Failed to fetch glossary terms');
  const data = await res.json();
  return data.terms;
}

export async function addGlossaryTerm(
  trade: string,
  source_term: string,
  translations: Record<string, string>
): Promise<any> {
  const res = await fetch(`${API_BASE}/glossary`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      trade,
      source_term,
      translations,
    }),
  });
  if (!res.ok) throw new Error('Failed to add glossary term');
  return res.json();
}

export async function exportDocument(
  sections: SectionItem[],
  title: string,
  target_lang: string,
  format: 'docx' | 'pdf'
): Promise<void> {
  const res = await fetch(`${API_BASE}/export/${format}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      sections,
      title,
      target_lang,
    }),
  });
  if (!res.ok) throw new Error(`Failed to generate ${format.toUpperCase()} export`);

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `Localized_${title.replace(/\s+/g, '_')}_${target_lang}.${format}`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
}

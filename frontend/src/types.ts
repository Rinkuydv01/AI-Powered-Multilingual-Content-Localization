// frontend/src/types.ts

export interface LanguageOption {
  code: string;
  name: string;
  native_name: string;
  script: string;
}

export interface TradeDomain {
  id: string;
  name: string;
  terms_count: number;
}

export interface SystemStatus {
  status: string;
  system: string;
  organisation: string;
  model_architecture: string;
  supported_languages: LanguageOption[];
  domains: TradeDomain[];
  total_glossary_terms: number;
}

export interface TermAnnotation {
  term: string;
  standard_target: string;
  status: string;
  category: string;
}

export interface SectionItem {
  id: number;
  type: 'heading' | 'paragraph' | 'list_item' | 'table';
  level?: number;
  text?: string;
  table_matrix?: string[][];
  translated_text?: string;
  localized_text?: string;
  localized_matrix?: string[][];
  terms_detected?: TermAnnotation[];
  status?: 'extracted' | 'translating' | 'audited' | 'edited' | 'approved';
}

export interface AdaptationSuggestion {
  id: string;
  section_index: number;
  foreign_concept: string;
  detected_source_phrase: string;
  current_translated_snippet: string;
  suggested_replacement: string;
  pedagogical_rationale: string;
  target_lang: string;
  status: 'pending' | 'accepted' | 'rejected';
}

export interface QualityMetrics {
  'chrF++': number;
  sacreBLEU: number;
  TCS_Percentage: number;
  completeness_score: number;
  readability_score: number;
  composite_score: number;
  quality_grade: string;
  grade_color: string;
  sections_evaluated: number;
}

export interface SampleChapter {
  filename: string;
  file_type: string;
  size_bytes: number;
  domain: string;
}

export interface ParsedDocumentResponse {
  filename: string;
  file_type: string;
  total_sections: number;
  total_words: number;
  sections: SectionItem[];
}

export interface LocalizeResponse {
  status: string;
  sections: SectionItem[];
  suggestions: AdaptationSuggestion[];
  metrics: QualityMetrics;
  total_sections: number;
}

export interface GlossaryTerm {
  trade: string;
  source_term: string;
  target_lang: string;
  standard_translation: string;
  all_translations: Record<string, string>;
}

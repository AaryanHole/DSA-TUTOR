export interface TopicSummary {
  doc_id: string;
  section_id: string;
  section_title: string;
  module_id: string;
  module_title: string;
  topic_number: number;
  slug: string;
  title: string;
  syllabus_exact: string;
  topic_type: 'theory' | 'algorithm' | 'data_structure' | 'comparison' | 'application';
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  estimated_minutes: number;
  visualizer_id: string | null;
  has_code: boolean;
  file_path: string;
  content_status: string;
  implementation_status: string;
  validation_status: string;
  snippet?: string;
}

export interface ModuleData {
  module_id: string;
  module_title: string;
  total_topics: number;
  complete_topics: number;
  verified_implementations: number;
  verified_validations: number;
  topics: TopicSummary[];
}

export interface SectionData {
  section_id: string;
  section_title: string;
  modules: ModuleData[];
}

export interface ManifestSummary {
  total_sections: number;
  total_modules: number;
  total_topics: number;
  verified_content_count: number;
  verified_implementation_count: number;
  verified_validation_count: number;
  content_completion_pct: number;
  validation_completion_pct: number;
  topics_with_visualizer: number;
}

export interface CurriculumResponse {
  summary: ManifestSummary;
  sections: SectionData[];
}

export interface TopicDetail {
  doc_id: string;
  section_id: string;
  section_title: string;
  module_id: string;
  module_title: string;
  topic_number: number;
  slug: string;
  title: string;
  syllabus_exact: string;
  topic_type: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  estimated_minutes: number;
  learning_objectives: string[];
  tags: string[];
  prerequisites: string[];
  visualizer_id: string | null;
  content: {
    introduction: string;
    definition: string;
    detailed_explanation: string;
    intuitive_explanation: string;
    working_principle: string;
    terminology: { term: string; meaning: string }[];
    pseudocode?: string | null;
    examples: { title: string; description: string }[];
    dry_run: string[];
    code_implementations: Record<string, string>;
    complexity: {
      time_best: string;
      time_average: string;
      time_worst: string;
      space: string;
      explanation: string;
    };
    advantages: string[];
    disadvantages: string[];
    applications: string[];
    common_mistakes: string[];
    faqs: { q: string; a: string }[];
    revision_summary: string[];
  };
  enrichment?: {
    note: string;
    extra_insights: string[];
  };
  references: { title: string; author?: string; source: string; license: string }[];
  chunk_boundaries: string[];
  status: {
    content_status: string;
    implementation_status: string;
    validation_status: string;
  };
  navigation: {
    prev: { doc_id: string; title: string } | null;
    next: { doc_id: string; title: string } | null;
    index: number;
    total: number;
  };
}

export interface ProgressState {
  total_topics: number;
  completed_count: number;
  completion_pct: number;
  bookmarked_ids: string[];
  items: Record<string, { completed: boolean; bookmarked: boolean; updated_at: string }>;
}

export interface ComplexityTables {
  searching: Record<string, string>[];
  sorting: Record<string, string>[];
  data_structures: Record<string, string>[];
  graph_representations: Record<string, string>[];
}

export interface ChatSource {
  doc_id: string;
  title: string;
  module_title: string;
  section_id: string;
  score: number;
}

export interface ResponseBlock {
  block_type:
    | 'intro'
    | 'definition'
    | 'intuition'
    | 'explanation'
    | 'components'
    | 'steps'
    | 'example'
    | 'code'
    | 'comparison_table'
    | 'complexity_table'
    | 'takeaway'
    | 'note'
    | 'diagram'
    | 'flowchart'
    | 'practice';
  ordering: number;
  title: string;
  content: string;
  code_language?: string;
  visual_data?: Record<string, unknown>;
  table_data?: { headers: string[]; rows: string[][] };
  steps_data?: string[];
  source_references?: ChatSource[];
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant';
  content: string;
  sources: ChatSource[];
  blocks?: ResponseBlock[];
  response_mode?: string;
  provider: string;
  is_out_of_scope: boolean;
  created_at: string;
}

export interface ChatConversation {
  id: string;
  title: string;
  context_doc_id: string | null;
  difficulty_level: 'beginner' | 'intermediate' | 'advanced';
  preferred_language: 'python' | 'cpp' | 'java' | 'c';
  message_count?: number;
  created_at: string;
  updated_at: string;
}

export interface ChatStatus {
  ai_provider: { provider: string; model: string; live_llm: boolean };
  rag_index: {
    index_version: string;
    retrieval_engine: string;
    total_documents: number;
    total_chunks: number;
    vocabulary_size: number;
    fingerprint: string;
    indexed_at: string;
  };
  rate_limit_per_min: number;
  context_window_messages: number;
}

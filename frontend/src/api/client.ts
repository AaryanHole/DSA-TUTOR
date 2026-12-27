import type {
  ChatConversation,
  ChatMessage,
  ChatStatus,
  ComplexityTables,
  CurriculumResponse,
  ProgressState,
  TopicDetail,
  TopicSummary,
} from '../types/curriculum';

const BASE = '/api';

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`API error ${res.status}: ${url}`);
  return res.json() as Promise<T>;
}

export const api = {
  getCurriculum: () => getJson<CurriculumResponse>(`${BASE}/curriculum`),
  getTopic: (docId: string) => getJson<TopicDetail>(`${BASE}/topics/${encodeURIComponent(docId)}`),
  search: (q: string, difficulty?: string, moduleId?: string) => {
    const params = new URLSearchParams({ q });
    if (difficulty) params.set('difficulty', difficulty);
    if (moduleId) params.set('module_id', moduleId);
    return getJson<{ query: string; count: number; results: TopicSummary[] }>(`${BASE}/search?${params}`);
  },
  getComplexityTables: () => getJson<ComplexityTables>(`${BASE}/complexity-tables`),
  getProgress: () => getJson<ProgressState>(`${BASE}/progress`),
  updateProgress: async (docId: string, payload: { completed?: boolean; bookmarked?: boolean }) => {
    const res = await fetch(`${BASE}/progress/${encodeURIComponent(docId)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(`Failed to update progress (${res.status})`);
    return res.json() as Promise<{ doc_id: string; completed: boolean; bookmarked: boolean; updated_at: string }>;
  },
  getRagStats: () =>
    getJson<{ ready_for_indexing: boolean; total_documents: number; total_chunks: number; vector_store_target: string }>(
      `${BASE}/rag/stats`
    ),
  getChatStatus: () => getJson<ChatStatus>(`${BASE}/chat/status`),
  reindexRag: async () => {
    const res = await fetch(`${BASE}/chat/reindex`, { method: 'POST' });
    if (!res.ok) throw new Error(`Reindex failed (${res.status})`);
    return res.json();
  },
  listConversations: () => getJson<{ conversations: ChatConversation[] }>(`${BASE}/chat/conversations`),
  getConversation: (id: string) =>
    getJson<{ conversation: ChatConversation; messages: ChatMessage[] }>(`${BASE}/chat/conversations/${id}`),
  createConversation: async (payload: {
    title?: string;
    context_doc_id?: string | null;
    difficulty_level?: string;
    preferred_language?: string;
  }) => {
    const res = await fetch(`${BASE}/chat/conversations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(`Create chat failed (${res.status})`);
    return res.json() as Promise<ChatConversation>;
  },
  deleteConversation: async (id: string) => {
    await fetch(`${BASE}/chat/conversations/${id}`, { method: 'DELETE' });
  },
  clearConversation: async (id: string) => {
    await fetch(`${BASE}/chat/conversations/${id}/clear`, { method: 'POST' });
  },
  askTutor: async (payload: {
    message: string;
    conversation_id?: string | null;
    context_doc_id?: string | null;
    difficulty_level: string;
    preferred_language: string;
  }) => {
    const res = await fetch(`${BASE}/chat/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
      const msg = typeof err.detail === 'object' && err.detail?.message
        ? `${err.detail.error_category || 'error'}: ${err.detail.message}`
        : (err.detail || `Chat error (${res.status})`);
      throw new Error(msg);
    }
    return res.json() as Promise<{
      conversation_id: string;
      user_message: ChatMessage;
      assistant_message: ChatMessage;
      out_of_scope: boolean;
      model?: string;
      generation_mode?: string;
      request_id?: string;
      latency_ms?: number;
      input_tokens?: number | null;
      output_tokens?: number | null;
      fallback_reason?: string | null;
    }>;
  },
  regenerateLast: async (convId: string) => {
    const res = await fetch(`${BASE}/chat/conversations/${convId}/regenerate`, { method: 'POST' });
    if (!res.ok) throw new Error(`Regenerate failed (${res.status})`);
    return res.json() as Promise<{
      conversation_id: string;
      user_message: ChatMessage;
      assistant_message: ChatMessage;
      out_of_scope: boolean;
    }>;
  },
};

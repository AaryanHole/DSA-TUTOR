import type { ComplexityTables, CurriculumResponse, ProgressState, TopicDetail, TopicSummary } from '../types/curriculum';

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
};

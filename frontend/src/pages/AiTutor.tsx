import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  Bot,
  Send,
  Plus,
  Trash2,
  Copy,
  Check,
  RotateCcw,
  Eraser,
  BookOpen,
  Sparkles,
  AlertCircle,
  MessageSquare,
} from 'lucide-react';
import { api } from '../api/client';
import type { ChatConversation, ChatMessage, ChatStatus, SectionData } from '../types/curriculum';

const SUGGESTED_PROMPTS = [
  'Explain Binary Search with a dry run',
  'Compare Merge Sort vs Quick Sort',
  'Write Python code for BFS traversal',
  'What is an AVL rotation? Give an example',
  'Compare Chaining vs Open Addressing',
  'Give me an MCQ on Circular Queues',
];

export function AiTutor({ sections }: { sections: SectionData[] }) {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTopicId = searchParams.get('topic');

  const [status, setStatus] = useState<ChatStatus | null>(null);
  const [conversations, setConversations] = useState<ChatConversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [contextDocId, setContextDocId] = useState<string | null>(initialTopicId);
  const [difficulty, setDifficulty] = useState<'beginner' | 'intermediate' | 'advanced'>('intermediate');
  const [language, setLanguage] = useState<'python' | 'cpp' | 'java' | 'c'>('python');
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  const allTopics = sections.flatMap((s) => s.modules.flatMap((m) => m.topics));
  const activeTopic = contextDocId ? allTopics.find((t) => t.doc_id === contextDocId) : null;

  const refreshConversations = useCallback(() => {
    api.listConversations().then((r) => setConversations(r.conversations)).catch(() => {});
  }, []);

  useEffect(() => {
    api.getChatStatus().then(setStatus).catch(() => {});
    refreshConversations();
  }, [refreshConversations]);

  useEffect(() => {
    if (initialTopicId) {
      setContextDocId(initialTopicId);
    }
  }, [initialTopicId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const openConversation = async (id: string) => {
    setError(null);
    try {
      const data = await api.getConversation(id);
      setActiveConvId(id);
      setMessages(data.messages);
      setContextDocId(data.conversation.context_doc_id);
      setDifficulty(data.conversation.difficulty_level);
      setLanguage(data.conversation.preferred_language);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load conversation');
    }
  };

  const startNewChat = (topicId?: string | null) => {
    setActiveConvId(null);
    setMessages([]);
    setError(null);
    if (topicId !== undefined) {
      setContextDocId(topicId);
      if (topicId) setSearchParams({ topic: topicId });
      else setSearchParams({});
    }
  };

  const sendMessage = async (textOverride?: string) => {
    const text = (textOverride ?? input).trim();
    if (!text || loading) return;
    setError(null);
    setInput('');
    setLoading(true);
    try {
      const res = await api.askTutor({
        message: text,
        conversation_id: activeConvId,
        context_doc_id: contextDocId,
        difficulty_level: difficulty,
        preferred_language: language,
      });
      setActiveConvId(res.conversation_id);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      refreshConversations();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to reach AI Tutor');
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = async () => {
    if (!activeConvId || loading) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.regenerateLast(activeConvId);
      setMessages((prev) => [...prev, res.assistant_message]);
      refreshConversations();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to regenerate answer');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = async () => {
    if (!activeConvId) {
      setMessages([]);
      return;
    }
    await api.clearConversation(activeConvId);
    setMessages([]);
    refreshConversations();
  };

  const handleDeleteConv = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await api.deleteConversation(id);
    if (activeConvId === id) startNewChat(null);
    refreshConversations();
  };

  const copyText = async (id: string, text: string) => {
    await navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 1500);
  };

  return (
    <div className="flex flex-col lg:flex-row gap-4 h-[calc(100vh-4.5rem)] pb-2">
      {/* Left Tutor Sidebar */}
      <aside className="lg:w-64 shrink-0 rounded-2xl border border-slate-800 bg-slate-900/70 flex flex-col overflow-hidden max-h-56 lg:max-h-full">
        <div className="p-3 border-b border-slate-800 space-y-2">
          <button
            onClick={() => startNewChat(null)}
            className="w-full inline-flex items-center justify-center gap-2 px-3 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition"
          >
            <Plus className="w-4 h-4" /> New Chat
          </button>
          <select
            value={contextDocId ?? ''}
            onChange={(e) => startNewChat(e.target.value || null)}
            className="w-full px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-[11px] text-slate-200 focus:outline-none focus:border-indigo-500"
          >
            <option value="">All Phase 1 Topics</option>
            {sections.map((sec) =>
              sec.modules.map((mod) => (
                <optgroup key={mod.module_id} label={mod.module_title}>
                  {mod.topics.map((t) => (
                    <option key={t.doc_id} value={t.doc_id}>
                      {t.topic_number}. {t.title}
                    </option>
                  ))}
                </optgroup>
              ))
            )}
          </select>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">
            Recent Conversations
          </div>
          {conversations.length === 0 ? (
            <div className="px-2 py-3 text-[11px] text-slate-500">No conversations yet.</div>
          ) : (
            conversations.map((c) => (
              <div
                key={c.id}
                onClick={() => openConversation(c.id)}
                className={`group flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-xs cursor-pointer transition ${
                  activeConvId === c.id
                    ? 'bg-indigo-500/20 text-indigo-100 border border-indigo-500/30'
                    : 'text-slate-300 hover:bg-slate-800/70'
                }`}
              >
                <div className="flex items-center gap-2 min-w-0">
                  <MessageSquare className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                  <span className="truncate">{c.title}</span>
                </div>
                <button
                  onClick={(e) => handleDeleteConv(c.id, e)}
                  className="opacity-0 group-hover:opacity-100 p-1 text-slate-500 hover:text-rose-400"
                  title="Delete chat"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            ))
          )}
        </div>
      </aside>

      {/* Main Chat Panel */}
      <section className="flex-1 flex flex-col min-w-0 rounded-2xl border border-slate-800 bg-slate-900/60 overflow-hidden">
        {/* Top Bar */}
        <header className="px-4 py-3 border-b border-slate-800 bg-slate-950/70 flex flex-wrap items-center justify-between gap-2">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <Bot className="w-5 h-5 text-indigo-400 shrink-0" />
              <h1 className="font-bold text-white text-sm sm:text-base">DSA Mentor AI Tutor</h1>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-indigo-300 font-mono">
                {status?.ai_provider.provider ?? 'loading'}
              </span>
            </div>
            {activeTopic ? (
              <div className="text-[11px] text-emerald-300 mt-0.5 truncate">
                Context: {activeTopic.module_title} → <strong>{activeTopic.title}</strong>
              </div>
            ) : (
              <div className="text-[11px] text-slate-400 mt-0.5">
                Grounded in {status?.rag_index.total_documents ?? 110} Phase 1 topics ({status?.rag_index.total_chunks ?? 0} indexed chunks)
              </div>
            )}
          </div>

          <div className="flex items-center gap-1.5">
            {messages.length > 0 && (
              <>
                <button
                  onClick={handleRegenerate}
                  disabled={loading}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                  title="Regenerate last answer"
                >
                  <RotateCcw className="w-3 h-3" /> Regenerate
                </button>
                <button
                  onClick={handleClear}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                  title="Clear chat"
                >
                  <Eraser className="w-3 h-3" /> Clear
                </button>
              </>
            )}
          </div>
        </header>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-5">
          {messages.length === 0 ? (
            <div className="max-w-2xl mx-auto text-center space-y-5 py-6">
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center mx-auto shadow-lg shadow-indigo-500/20">
                <Sparkles className="w-6 h-6 text-slate-950" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-white">Ask anything from Section 1 &amp; Section 2</h2>
                <p className="text-xs sm:text-sm text-slate-400 mt-1.5">
                  Concepts, algorithm dry runs, C/C++/Java/Python code, complexity proofs, comparisons, or MCQs — strictly grounded in your verified Phase 1 syllabus.
                </p>
              </div>
              <div className="grid sm:grid-cols-2 gap-2.5 text-left">
                {SUGGESTED_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    onClick={() => sendMessage(prompt)}
                    className="p-3 rounded-xl border border-slate-800 bg-slate-950/80 hover:border-indigo-500/50 hover:bg-indigo-500/10 text-xs text-slate-200 transition"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m) => (
              <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div
                  className={`max-w-[92%] sm:max-w-[85%] rounded-2xl px-4 py-3 text-sm ${
                    m.role === 'user'
                      ? 'bg-indigo-600 text-white'
                      : m.is_out_of_scope
                      ? 'bg-amber-500/10 border border-amber-500/40 text-amber-100'
                      : 'bg-slate-950 border border-slate-800 text-slate-200'
                  }`}
                >
                  {m.role === 'assistant' ? (
                    <div className="space-y-3">
                      <div className="prose prose-invert prose-sm max-w-none prose-pre:bg-[#0b1120] prose-pre:border prose-pre:border-slate-800 prose-pre:rounded-xl prose-table:text-xs prose-th:text-indigo-200 prose-td:border-slate-800">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
                      </div>

                      {m.sources.length > 0 && (
                        <div className="pt-2 border-t border-slate-800/80 flex flex-wrap gap-1.5 items-center">
                          <span className="text-[10px] uppercase tracking-wider text-slate-500 flex items-center gap-1 mr-1">
                            <BookOpen className="w-3 h-3" /> Sources:
                          </span>
                          {m.sources.map((s) => (
                            <Link
                              key={s.doc_id}
                              to={`/topic/${s.doc_id}`}
                              className="text-[11px] px-2 py-0.5 rounded-lg bg-slate-900 border border-slate-700 text-indigo-300 hover:border-indigo-400 transition"
                            >
                              {s.title}
                            </Link>
                          ))}
                        </div>
                      )}

                      <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1">
                        <span>via {m.provider}</span>
                        <button
                          onClick={() => copyText(m.id, m.content)}
                          className="inline-flex items-center gap-1 text-slate-400 hover:text-white"
                        >
                          {copiedId === m.id ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                          {copiedId === m.id ? 'Copied' : 'Copy'}
                        </button>
                      </div>
                    </div>
                  ) : (
                    <p className="whitespace-pre-wrap">{m.content}</p>
                  )}
                </div>
              </div>
            ))
          )}

          {loading && (
            <div className="flex justify-start">
              <div className="rounded-2xl bg-slate-950 border border-slate-800 px-4 py-3 text-xs text-indigo-300 animate-pulse">
                Retrieving curriculum context &amp; composing answer...
              </div>
            </div>
          )}

          {error && (
            <div className="rounded-xl bg-rose-500/10 border border-rose-500/40 px-4 py-2.5 text-xs text-rose-200 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" /> {error}
            </div>
          )}

          <div ref={endRef} />
        </div>

        {/* Input Composer */}
        <footer className="p-3 border-t border-slate-800 bg-slate-950/90 space-y-2">
          <div className="flex flex-wrap gap-2 text-[11px]">
            <label className="flex items-center gap-1.5 text-slate-400">
              Level:
              <select
                value={difficulty}
                onChange={(e) => setDifficulty(e.target.value as 'beginner' | 'intermediate' | 'advanced')}
                className="px-2 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-200"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </label>
            <label className="flex items-center gap-1.5 text-slate-400">
              Code Lang:
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value as 'python' | 'cpp' | 'java' | 'c')}
                className="px-2 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-200"
              >
                <option value="python">Python</option>
                <option value="cpp">C++</option>
                <option value="java">Java</option>
                <option value="c">C</option>
              </select>
            </label>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex gap-2"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={activeTopic ? `Ask about ${activeTopic.title}...` : 'Ask a DSA question from Section 1 or 2...'}
              className="flex-1 px-4 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-semibold transition"
            >
              <Send className="w-4 h-4" /> Send
            </button>
          </form>
        </footer>
      </section>
    </div>
  );
}

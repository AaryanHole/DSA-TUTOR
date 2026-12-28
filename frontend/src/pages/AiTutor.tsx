import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  CornerDownLeft,
  Square,
  Plus,
  Trash2,
  Copy,
  Check,
  RotateCcw,
  Eraser,
  AlertCircle,
  PanelLeftClose,
  PanelLeftOpen,
  X,
  Search,
  Settings,
  User,
  Sun,
  Moon,
  Monitor,
  ArrowUpRight,
} from 'lucide-react';
import { api } from '../api/client';
import type { ChatConversation, ChatMessage, ChatStatus, SectionData } from '../types/curriculum';
import { StructuredResponseRenderer } from '../components/tutor/StructuredResponseRenderer';
import { useTheme, type ThemePreference } from '../theme/ThemeProvider';

const EXAMPLE_QUERIES = [
  { index: '01', category: 'Algorithm', text: 'Explain binary search with a step-by-step example.' },
  { index: '02', category: 'C++ Code', text: 'Write a C++ implementation of merge sort.' },
  { index: '03', category: 'Comparison', text: 'Compare BFS and DFS in a table.' },
  { index: '04', category: 'Trees', text: 'Demonstrate AVL tree rotations with diagrams.' },
];

const SPECIALIZATIONS = [
  'Data structures',
  'Algorithms',
  'C / C++ / Java / Python',
  'Complexity analysis',
  'Step-by-step traces',
];

// Internal API defaults — never rendered as visible composer dropdowns
const DEFAULT_DIFFICULTY = 'intermediate' as const;
const DEFAULT_LANGUAGE = 'python' as const;

export function AiTutor({ sections }: { sections: SectionData[] }) {
  const { preference, setPreference } = useTheme();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTopicId = searchParams.get('topic');

  const [status, setStatus] = useState<ChatStatus | null>(null);
  const [conversations, setConversations] = useState<ChatConversation[]>([]);
  const [historyFilter, setHistoryFilter] = useState('');
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [contextDocId, setContextDocId] = useState<string | null>(initialTopicId);
  const [input, setInput] = useState('');
  const [streaming, setStreaming] = useState(false);
  const [streamingText, setStreamingText] = useState('');
  const [streamMeta, setStreamMeta] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastFailedPrompt, setLastFailedPrompt] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);

  const abortRef = useRef<AbortController | null>(null);
  const scrollRef = useRef<HTMLElement>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const shouldAutoScrollRef = useRef(true);

  const allTopics = useMemo(() => sections.flatMap((s) => s.modules.flatMap((m) => m.topics)), [sections]);
  const activeTopic = contextDocId ? allTopics.find((t) => t.doc_id === contextDocId) : null;

  const filteredConversations = useMemo(() => {
    const q = historyFilter.trim().toLowerCase();
    if (!q) return conversations;
    return conversations.filter((c) => c.title.toLowerCase().includes(q));
  }, [conversations, historyFilter]);

  const refreshConversations = useCallback(() => {
    api.listConversations().then((r) => setConversations(r.conversations)).catch(() => {});
  }, []);

  useEffect(() => {
    api.getChatStatus().then(setStatus).catch(() => {});
    refreshConversations();
  }, [refreshConversations]);

  useEffect(() => {
    if (initialTopicId) setContextDocId(initialTopicId);
  }, [initialTopicId]);

  const handleScroll = () => {
    const el = scrollRef.current;
    if (!el) return;
    shouldAutoScrollRef.current = el.scrollHeight - el.scrollTop - el.clientHeight < 120;
  };

  useEffect(() => {
    if (shouldAutoScrollRef.current) {
      endRef.current?.scrollIntoView({ behavior: streaming ? 'auto' : 'smooth' });
    }
  }, [messages, streamingText, streaming]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 150)}px`;
  }, [input]);

  const stopGeneration = () => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStreaming(false);
    setStreamingText('');
    setStreamMeta('Stopped.');
  };

  const openConversation = async (id: string) => {
    if (streaming) stopGeneration();
    setError(null);
    setLastFailedPrompt(null);
    setStreamMeta(null);
    setMobileDrawerOpen(false);
    try {
      const data = await api.getConversation(id);
      setActiveConvId(id);
      setMessages(data.messages);
      setContextDocId(data.conversation.context_doc_id);
      shouldAutoScrollRef.current = true;
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load session');
    }
  };

  const startNewChat = (topicId?: string | null) => {
    if (streaming) stopGeneration();
    setActiveConvId(null);
    setMessages([]);
    setError(null);
    setLastFailedPrompt(null);
    setStreamMeta(null);
    setMobileDrawerOpen(false);
    if (topicId !== undefined) {
      setContextDocId(topicId);
      if (topicId) setSearchParams({ topic: topicId });
      else setSearchParams({});
    }
    textareaRef.current?.focus();
  };

  const sendMessage = async (textOverride?: string, skipOptimisticUser = false) => {
    const text = (textOverride ?? input).trim();
    if (!text || streaming) return;

    setError(null);
    setLastFailedPrompt(null);
    setStreamMeta(null);
    if (!textOverride) setInput('');
    setStreaming(true);
    setStreamingText('');
    shouldAutoScrollRef.current = true;

    const controller = new AbortController();
    abortRef.current = controller;

    let tempId = '';
    if (!skipOptimisticUser) {
      tempId = `temp-user-${Date.now()}`;
      setMessages((prev) => [
        ...prev,
        {
          id: tempId,
          conversation_id: activeConvId ?? 'pending',
          role: 'user',
          content: text,
          sources: [],
          provider: 'user',
          is_out_of_scope: false,
          created_at: new Date().toISOString(),
        },
      ]);
    }

    try {
      await api.streamTutor(
        {
          message: text,
          conversation_id: activeConvId,
          context_doc_id: contextDocId,
          difficulty_level: DEFAULT_DIFFICULTY,
          preferred_language: DEFAULT_LANGUAGE,
        },
        {
          onStart: (data) => {
            setActiveConvId(data.conversation_id);
            if (tempId) {
              setMessages((prev) => prev.map((m) => (m.id === tempId ? data.user_message : m)));
            }
          },
          onToken: (data) => setStreamingText((prev) => prev + data.delta),
          onComplete: (data) => {
            setActiveConvId(data.conversation_id);
            setStreamingText('');
            setMessages((prev) => [...prev, data.assistant_message]);
            if (data.first_chunk_ms != null && data.chunk_count != null) {
              setStreamMeta(
                `${data.model ?? 'gemini'} · first chunk ${Math.round(data.first_chunk_ms)}ms · ${data.chunk_count} chunks · ${Math.round(data.latency_ms ?? 0)}ms`
              );
            }
            refreshConversations();
          },
          onError: (data) => {
            setStreamingText('');
            setError(`${data.error_category ? `${data.error_category}: ` : ''}${data.message}`);
            setLastFailedPrompt(text);
          },
          onCancelled: (data) => {
            setStreamingText('');
            setStreamMeta(data.message);
          },
        },
        controller.signal
      );
    } catch (e) {
      if ((e as Error)?.name === 'AbortError') {
        setStreamMeta('Generation stopped.');
      } else {
        setStreamingText('');
        setError(e instanceof Error ? e.message : 'Streaming connection failed');
        setLastFailedPrompt(text);
      }
    } finally {
      setStreaming(false);
      abortRef.current = null;
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleRegenerate = async () => {
    if (streaming) return;
    const lastUser = [...messages].reverse().find((m) => m.role === 'user');
    if (lastUser) await sendMessage(lastUser.content, true);
  };

  const handleRetry = async () => {
    if (lastFailedPrompt && !streaming) await sendMessage(lastFailedPrompt, true);
  };

  const handleClear = async () => {
    if (streaming) stopGeneration();
    if (!activeConvId) return setMessages([]);
    await api.clearConversation(activeConvId);
    setMessages([]);
    setStreamMeta(null);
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

  const themeOptions: { id: ThemePreference; label: string; icon: typeof Sun }[] = [
    { id: 'light', label: 'Light', icon: Sun },
    { id: 'dark', label: 'Dark', icon: Moon },
    { id: 'system', label: 'System', icon: Monitor },
  ];

  const sidebarContent = (
    <div
      className="flex flex-col h-full w-64 border-r"
      style={{ backgroundColor: 'var(--bg-sidebar)', borderColor: 'var(--border)' }}
    >
      {/* Distinctive Bracket Wordmark */}
      <div className="px-3.5 py-3 pt-safe border-b space-y-3" style={{ borderColor: 'var(--border)' }}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 font-mono">
            <span className="text-sm font-semibold" style={{ color: 'var(--accent)' }}>
              [dt]
            </span>
            <span className="text-xs font-semibold tracking-widest uppercase" style={{ color: 'var(--text)' }}>
              DSA-TUTOR
            </span>
          </div>
          <button
            onClick={() => setMobileDrawerOpen(false)}
            className="lg:hidden p-1 rounded cursor-pointer"
            style={{ color: 'var(--text-muted)' }}
            aria-label="Close rail"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <button
          onClick={() => startNewChat(null)}
          className="w-full h-8 px-2.5 rounded-md border text-[11px] font-mono uppercase tracking-wider inline-flex items-center justify-between transition-colors cursor-pointer"
          style={{
            backgroundColor: 'var(--bg-elevated)',
            borderColor: 'var(--border-strong)',
            color: 'var(--text)',
          }}
        >
          <span>New session</span>
          <Plus className="w-3.5 h-3.5" />
        </button>

        <div
          className="flex items-center gap-2 h-8 px-2 rounded-md border"
          style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border)' }}
        >
          <Search className="w-3 h-3 shrink-0" style={{ color: 'var(--text-muted)' }} />
          <input
            value={historyFilter}
            onChange={(e) => setHistoryFilter(e.target.value)}
            placeholder="Filter sessions..."
            aria-label="Search conversations"
            className="w-full bg-transparent text-xs focus:outline-none"
            style={{ color: 'var(--text)' }}
          />
        </div>
      </div>

      {/* Session Index */}
      <div className="flex-1 overflow-y-auto px-2 py-2.5 space-y-0.5">
        <div className="px-2 pb-1.5 text-[10px] font-mono uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
          Sessions ({filteredConversations.length})
        </div>
        {filteredConversations.length === 0 ? (
          <div className="px-2 py-3 text-xs" style={{ color: 'var(--text-muted)' }}>
            {historyFilter ? 'No matches.' : 'Empty notebook.'}
          </div>
        ) : (
          filteredConversations.map((c) => {
            const isActive = activeConvId === c.id;
            return (
              <div
                key={c.id}
                onClick={() => openConversation(c.id)}
                className="group flex items-center justify-between gap-2 pl-2.5 pr-1.5 py-2 rounded-md text-xs cursor-pointer transition-colors border-l-2"
                style={{
                  borderColor: isActive ? 'var(--accent)' : 'transparent',
                  backgroundColor: isActive ? 'var(--bg-hover)' : 'transparent',
                  color: isActive ? 'var(--text)' : 'var(--text-secondary)',
                  fontWeight: isActive ? 500 : 400,
                }}
              >
                <span className="truncate">{c.title}</span>
                <button
                  onClick={(e) => handleDeleteConv(c.id, e)}
                  className="opacity-0 group-hover:opacity-100 focus:opacity-100 p-1 rounded cursor-pointer shrink-0"
                  style={{ color: 'var(--text-muted)' }}
                  title="Delete session"
                  aria-label={`Delete ${c.title}`}
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            );
          })
        )}
      </div>

      {/* Bottom Utility Rail */}
      <div className="p-2.5 pb-safe border-t space-y-1" style={{ borderColor: 'var(--border)' }}>
        <div className="flex items-center justify-between px-2 py-1">
          <span className="text-[11px] font-mono uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
            Theme
          </span>
          <div
            className="inline-flex rounded-md border p-0.5"
            style={{ borderColor: 'var(--border)', backgroundColor: 'var(--bg)' }}
          >
            {themeOptions.map(({ id, icon: Icon, label }) => (
              <button
                key={id}
                type="button"
                onClick={() => setPreference(id)}
                title={label}
                aria-label={`${label} theme`}
                className="p-1 rounded cursor-pointer"
                style={{
                  backgroundColor: preference === id ? 'var(--bg-hover)' : 'transparent',
                  color: preference === id ? 'var(--accent)' : 'var(--text-muted)',
                }}
              >
                <Icon className="w-3.5 h-3.5" />
              </button>
            ))}
          </div>
        </div>

        <button
          onClick={() => setSettingsOpen(true)}
          className="w-full flex items-center gap-2 px-2 py-1.5 rounded-md text-xs cursor-pointer"
          style={{ color: 'var(--text-secondary)' }}
        >
          <Settings className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> Settings
        </button>

        <Link
          to="/login"
          className="w-full flex items-center gap-2 px-2 py-1.5 rounded-md text-xs"
          style={{ color: 'var(--text-secondary)' }}
        >
          <User className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> Account
        </Link>
      </div>
    </div>
  );

  return (
    <div
      className="flex h-[100dvh] w-full overflow-hidden"
      style={{ backgroundColor: 'var(--bg)', color: 'var(--text)' }}
    >
      {sidebarOpen && <aside className="hidden lg:flex h-full shrink-0">{sidebarContent}</aside>}

      {mobileDrawerOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <aside className="relative z-50 h-full">{sidebarContent}</aside>
          <div className="flex-1 bg-black/40" onClick={() => setMobileDrawerOpen(false)} />
        </div>
      )}

      {/* Main Technical Notebook Canvas */}
      <div className="flex-1 flex flex-col min-w-0 h-full">
        <header
          className="pt-safe shrink-0 h-12 px-3 sm:px-6 border-b flex items-center justify-between gap-3"
          style={{ borderColor: 'var(--border)', backgroundColor: 'var(--bg)' }}
        >
          <div className="flex items-center gap-2.5 min-w-0">
            <button
              onClick={() => setMobileDrawerOpen(true)}
              className="lg:hidden p-1.5 rounded-md cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label="Open sessions"
            >
              <PanelLeftOpen className="w-4 h-4" />
            </button>
            <button
              onClick={() => setSidebarOpen((v) => !v)}
              className="hidden lg:inline-flex p-1.5 rounded-md cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label={sidebarOpen ? 'Collapse rail' : 'Expand rail'}
            >
              {sidebarOpen ? <PanelLeftClose className="w-4 h-4" /> : <PanelLeftOpen className="w-4 h-4" />}
            </button>
            <span className="text-[11px] font-mono uppercase tracking-wider truncate" style={{ color: 'var(--text-muted)' }}>
              {activeTopic ? `Focus / ${activeTopic.title}` : 'Session / General DSA'}
            </span>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {messages.length > 0 && !streaming && (
              <>
                <button
                  onClick={handleRegenerate}
                  className="px-2 py-1 rounded text-[11px] font-mono uppercase tracking-wider inline-flex items-center gap-1 cursor-pointer"
                  style={{ color: 'var(--text-muted)' }}
                  title="Regenerate last answer"
                >
                  <RotateCcw className="w-3 h-3" />
                  <span className="hidden sm:inline">Retry</span>
                </button>
                <button
                  onClick={handleClear}
                  className="px-2 py-1 rounded text-[11px] font-mono uppercase tracking-wider inline-flex items-center gap-1 cursor-pointer"
                  style={{ color: 'var(--text-muted)' }}
                  title="Clear session"
                >
                  <Eraser className="w-3 h-3" />
                  <span className="hidden sm:inline">Clear</span>
                </button>
              </>
            )}
            <button
              onClick={() => startNewChat(null)}
              className="lg:hidden p-1.5 rounded-md cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label="New session"
            >
              <Plus className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* Notebook Timeline */}
        <main ref={scrollRef} onScroll={handleScroll} className="flex-1 overflow-y-auto overscroll-contain">
          <div className="max-w-3xl mx-auto w-full px-4 sm:px-8 py-8">
            {messages.length === 0 && !streaming ? (
              /* Editorial Left-Aligned Technical Index Welcome */
              <div className="pt-8 sm:pt-14 pb-10 space-y-10">
                <div className="space-y-4">
                  <div className="font-mono text-[11px] uppercase tracking-[0.18em]" style={{ color: 'var(--accent)' }}>
                    DSA-TUTOR · CS Reference Assistant
                  </div>
                  <h1
                    className="text-3xl sm:text-4xl font-semibold tracking-tight leading-[1.15] max-w-xl"
                    style={{ color: 'var(--text)' }}
                  >
                    Data structures, algorithms &amp; complexity — answered directly.
                  </h1>
                  <p className="text-sm leading-relaxed max-w-lg" style={{ color: 'var(--text-muted)' }}>
                    Ask in plain English for concepts, dry runs, comparisons, diagrams, or code in any supported language.
                  </p>
                  <div className="flex flex-wrap gap-x-4 gap-y-1.5 pt-1 text-[11px] font-mono" style={{ color: 'var(--text-muted)' }}>
                    {SPECIALIZATIONS.map((s) => (
                      <span key={s} className="inline-flex items-center gap-1.5">
                        <span className="w-1 h-1 rounded-full" style={{ backgroundColor: 'var(--accent)' }} />
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Indexed Starter Prompts */}
                <div className="border-t" style={{ borderColor: 'var(--border)' }}>
                  <div className="py-2.5 text-[10px] font-mono uppercase tracking-[0.18em]" style={{ color: 'var(--text-muted)' }}>
                    Start with a prompt
                  </div>
                  <div className="divide-y border-t border-b" style={{ borderColor: 'var(--border)' }}>
                    {EXAMPLE_QUERIES.map((q) => (
                      <button
                        key={q.index}
                        onClick={() => sendMessage(q.text)}
                        className="group w-full flex items-center justify-between gap-4 py-3.5 text-left transition-colors cursor-pointer"
                      >
                        <div className="flex items-baseline gap-4 min-w-0">
                          <span className="font-mono text-[11px] shrink-0" style={{ color: 'var(--accent)' }}>
                            {q.index}
                          </span>
                          <span className="text-sm truncate sm:whitespace-normal" style={{ color: 'var(--text)' }}>
                            {q.text}
                          </span>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <span className="hidden sm:inline font-mono text-[10px] uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
                            {q.category}
                          </span>
                          <ArrowUpRight className="w-3.5 h-3.5 opacity-40 group-hover:opacity-100 transition-opacity" style={{ color: 'var(--accent)' }} />
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              /* Left-Aligned Notebook Q/A Timeline (Distinct from ChatGPT bubbles) */
              <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
                {messages.map((m) => (
                  <div
                    key={m.id}
                    className={m.role === 'user' ? 'py-5' : 'pb-7 pt-2'}
                    style={{ borderColor: 'var(--border)' }}
                  >
                    {m.role === 'user' ? (
                      <div className="border-l-2 pl-4 py-1" style={{ borderColor: 'var(--accent)' }}>
                        <div className="font-mono text-[10px] uppercase tracking-widest mb-1" style={{ color: 'var(--accent)' }}>
                          Query
                        </div>
                        <p className="text-[15px] font-medium leading-relaxed whitespace-pre-wrap break-words" style={{ color: 'var(--text)' }}>
                          {m.content}
                        </p>
                      </div>
                    ) : (
                      <div className="space-y-3 min-w-0">
                        <div className="flex items-center justify-between text-[10px] font-mono uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
                          <span>Answer · {m.provider}</span>
                          <button
                            onClick={() => copyText(m.id, m.content)}
                            className="inline-flex items-center gap-1 cursor-pointer hover:opacity-80"
                          >
                            {copiedId === m.id ? <Check className="w-3 h-3" style={{ color: 'var(--success)' }} /> : <Copy className="w-3 h-3" />}
                            {copiedId === m.id ? 'Copied' : 'Copy'}
                          </button>
                        </div>
                        <div
                          className="text-sm min-w-0 overflow-x-auto"
                          style={
                            m.is_out_of_scope
                              ? {
                                  backgroundColor: 'var(--warning-soft)',
                                  border: '1px solid var(--warning-border)',
                                  color: 'var(--warning)',
                                  padding: '0.75rem 1rem',
                                  borderRadius: '6px',
                                }
                              : undefined
                          }
                        >
                          <StructuredResponseRenderer
                            blocks={m.is_out_of_scope ? undefined : m.blocks}
                            fallbackMarkdown={m.content}
                            sources={m.sources}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {streaming && (
              <div className="py-4 space-y-2 border-t" style={{ borderColor: 'var(--border)' }}>
                <div className="font-mono text-[10px] uppercase tracking-widest" style={{ color: 'var(--accent)' }}>
                  Generating...
                </div>
                {streamingText && (
                  <div className="tutor-prose">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{streamingText}</ReactMarkdown>
                  </div>
                )}
              </div>
            )}

            {streamMeta && !streaming && (
              <div className="pt-2 text-[10px] font-mono" style={{ color: 'var(--text-muted)' }}>
                {streamMeta}
              </div>
            )}

            {error && (
              <div
                className="mt-4 rounded-md border px-4 py-3 text-xs flex items-center justify-between gap-3"
                style={{
                  backgroundColor: 'var(--danger-soft)',
                  borderColor: 'var(--danger-border)',
                  color: 'var(--danger)',
                }}
                role="alert"
              >
                <div className="flex items-center gap-2 min-w-0">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span className="break-words">{error}</span>
                </div>
                {lastFailedPrompt && (
                  <button
                    onClick={handleRetry}
                    className="px-2.5 py-1 rounded border text-xs font-medium shrink-0 cursor-pointer"
                    style={{ borderColor: 'var(--danger-border)' }}
                  >
                    Retry
                  </button>
                )}
              </div>
            )}

            <div ref={endRef} />
          </div>
        </main>

        {/* Simplified Single-Row Workbench Composer — ZERO Dropdowns */}
        <footer
          className="shrink-0 px-3 sm:px-8 pt-3 pb-safe border-t"
          style={{ borderColor: 'var(--border)', backgroundColor: 'var(--bg)' }}
        >
          <div className="max-w-3xl mx-auto w-full">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              className="flex items-end gap-2.5 rounded-lg border px-3 py-2 transition-colors"
              style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-strong)' }}
            >
              <span
                aria-hidden="true"
                className="font-mono text-sm font-semibold pb-1.5 select-none shrink-0"
                style={{ color: 'var(--accent)' }}
              >
                &gt;
              </span>
              <textarea
                ref={textareaRef}
                rows={1}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask a DSA question — specify any language directly in your prompt"
                className="flex-1 resize-none bg-transparent py-1.5 text-sm leading-relaxed focus:outline-none max-h-36"
                style={{ color: 'var(--text)' }}
              />
              {streaming ? (
                <button
                  type="button"
                  onClick={stopGeneration}
                  className="inline-flex items-center justify-center w-8 h-8 rounded-md cursor-pointer shrink-0"
                  style={{ backgroundColor: 'var(--text)', color: 'var(--bg)' }}
                  aria-label="Stop generation"
                  title="Stop generation"
                >
                  <Square className="w-3 h-3 fill-current" />
                </button>
              ) : (
                <button
                  type="submit"
                  disabled={!input.trim()}
                  className="inline-flex items-center justify-center h-8 px-3 rounded-md text-xs font-mono font-medium gap-1.5 disabled:opacity-35 disabled:cursor-not-allowed cursor-pointer shrink-0 transition-opacity"
                  style={{ backgroundColor: 'var(--accent)', color: 'var(--accent-text)' }}
                  aria-label="Send message"
                >
                  <span className="hidden sm:inline">Send</span>
                  <CornerDownLeft className="w-3.5 h-3.5" />
                </button>
              )}
            </form>
          </div>
        </footer>
      </div>

      {/* Settings Modal */}
      {settingsOpen && (
        <div
          className="fixed inset-0 z-50 bg-black/45 flex items-center justify-center p-4"
          onClick={() => setSettingsOpen(false)}
        >
          <div
            className="w-full max-w-md rounded-lg border p-5 space-y-5"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border)', color: 'var(--text)' }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-mono uppercase tracking-wider font-semibold">Settings</h2>
              <button onClick={() => setSettingsOpen(false)} className="p-1 cursor-pointer" style={{ color: 'var(--text-muted)' }}>
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                Theme
              </label>
              <div className="grid grid-cols-3 gap-2">
                {themeOptions.map(({ id, label, icon: Icon }) => (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setPreference(id)}
                    className="flex items-center justify-center gap-1.5 py-2 rounded-md border text-xs font-medium cursor-pointer"
                    style={{
                      backgroundColor: preference === id ? 'var(--accent-soft)' : 'var(--bg-surface)',
                      borderColor: preference === id ? 'var(--accent)' : 'var(--border)',
                      color: preference === id ? 'var(--accent)' : 'var(--text-secondary)',
                    }}
                  >
                    <Icon className="w-3.5 h-3.5" /> {label}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-1.5 pt-3 border-t text-xs font-mono" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
              <div>
                <span style={{ color: 'var(--text-secondary)' }}>Provider:</span>{' '}
                {status?.ai_provider.provider ?? '—'} ({status?.ai_provider.model ?? '—'})
              </div>
              <div>
                <span style={{ color: 'var(--text-secondary)' }}>Knowledge base:</span>{' '}
                {status?.rag_index.total_documents ?? 110} topics / {status?.rag_index.total_chunks ?? 0} chunks
              </div>
              <div>
                <span style={{ color: 'var(--text-secondary)' }}>Auth:</span> Local single-user mode
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

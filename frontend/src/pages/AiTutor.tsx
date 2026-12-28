import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  ArrowUp,
  Square,
  Plus,
  Trash2,
  Copy,
  Check,
  RotateCcw,
  Eraser,
  AlertCircle,
  MessageSquare,
  PanelLeftClose,
  PanelLeftOpen,
  X,
  Search,
  Settings,
  User,
  Sun,
  Moon,
  Monitor,
} from 'lucide-react';
import { api } from '../api/client';
import type { ChatConversation, ChatMessage, ChatStatus, SectionData } from '../types/curriculum';
import { StructuredResponseRenderer } from '../components/tutor/StructuredResponseRenderer';
import { useTheme, type ThemePreference } from '../theme/ThemeProvider';

const SUGGESTED_PROMPTS = [
  'Explain binary search with an example.',
  'Write a C++ implementation of merge sort.',
  'Compare BFS and DFS.',
  'Explain AVL tree rotations.',
];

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
  const [difficulty, setDifficulty] = useState<'beginner' | 'intermediate' | 'advanced'>('intermediate');
  const [language, setLanguage] = useState<'python' | 'cpp' | 'java' | 'c'>('python');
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
    el.style.height = `${Math.min(el.scrollHeight, 168)}px`;
  }, [input]);

  const stopGeneration = () => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStreaming(false);
    setStreamingText('');
    setStreamMeta('Generation stopped.');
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
      setDifficulty(data.conversation.difficulty_level);
      setLanguage(data.conversation.preferred_language);
      shouldAutoScrollRef.current = true;
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load conversation');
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
          difficulty_level: difficulty,
          preferred_language: language,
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
      {/* Wordmark & New Chat */}
      <div className="p-3 pt-safe space-y-2.5 border-b" style={{ borderColor: 'var(--border)' }}>
        <div className="flex items-center justify-between px-1">
          <div className="flex items-center gap-2">
            <span
              className="w-6 h-6 rounded-md border flex items-center justify-center font-mono text-[10px] font-semibold"
              style={{ borderColor: 'var(--border-strong)', backgroundColor: 'var(--bg-elevated)', color: 'var(--text)' }}
            >
              DT
            </span>
            <span className="font-semibold text-sm tracking-tight" style={{ color: 'var(--text)' }}>
              DSA-TUTOR
            </span>
          </div>
          <button
            onClick={() => setMobileDrawerOpen(false)}
            className="lg:hidden p-1.5 rounded-md cursor-pointer"
            style={{ color: 'var(--text-muted)' }}
            aria-label="Close sidebar"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <button
          onClick={() => startNewChat(null)}
          className="w-full h-9 px-3 rounded-lg border text-xs font-medium inline-flex items-center gap-2 transition-colors cursor-pointer"
          style={{
            backgroundColor: 'var(--bg-elevated)',
            borderColor: 'var(--border-strong)',
            color: 'var(--text)',
          }}
        >
          <Plus className="w-3.5 h-3.5" /> New chat
        </button>

        <div
          className="flex items-center gap-2 h-8 px-2.5 rounded-lg border"
          style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border)' }}
        >
          <Search className="w-3.5 h-3.5 shrink-0" style={{ color: 'var(--text-muted)' }} />
          <input
            value={historyFilter}
            onChange={(e) => setHistoryFilter(e.target.value)}
            placeholder="Search conversations"
            aria-label="Search conversations"
            className="w-full bg-transparent text-xs focus:outline-none"
            style={{ color: 'var(--text)' }}
          />
        </div>
      </div>

      {/* Conversation History */}
      <div className="flex-1 overflow-y-auto px-2 py-2.5 space-y-0.5">
        <div className="px-2 pb-1 text-[11px] font-medium" style={{ color: 'var(--text-muted)' }}>
          Conversations
        </div>
        {filteredConversations.length === 0 ? (
          <div className="px-2 py-4 text-xs" style={{ color: 'var(--text-muted)' }}>
            {historyFilter ? 'No matching chats.' : 'No conversations yet.'}
          </div>
        ) : (
          filteredConversations.map((c) => {
            const isActive = activeConvId === c.id;
            return (
              <div
                key={c.id}
                onClick={() => openConversation(c.id)}
                className="group flex items-center justify-between gap-2 px-2.5 py-2 rounded-lg text-xs cursor-pointer transition-colors"
                style={{
                  backgroundColor: isActive ? 'var(--bg-hover)' : 'transparent',
                  color: isActive ? 'var(--text)' : 'var(--text-secondary)',
                  fontWeight: isActive ? 500 : 400,
                }}
              >
                <div className="flex items-center gap-2 min-w-0">
                  <MessageSquare className="w-3.5 h-3.5 shrink-0 opacity-60" />
                  <span className="truncate">{c.title}</span>
                </div>
                <button
                  onClick={(e) => handleDeleteConv(c.id, e)}
                  className="opacity-0 group-hover:opacity-100 focus:opacity-100 p-1 rounded cursor-pointer shrink-0"
                  style={{ color: 'var(--text-muted)' }}
                  title="Delete conversation"
                  aria-label={`Delete ${c.title}`}
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            );
          })
        )}
      </div>

      {/* Account, Settings & Theme Footer */}
      <div className="p-2.5 pb-safe border-t space-y-1" style={{ borderColor: 'var(--border)' }}>
        <div
          className="flex items-center justify-between px-2 py-1.5 rounded-lg"
          style={{ color: 'var(--text-secondary)' }}
        >
          <span className="text-xs">Theme</span>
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
                className="p-1 rounded transition-colors cursor-pointer"
                style={{
                  backgroundColor: preference === id ? 'var(--bg-hover)' : 'transparent',
                  color: preference === id ? 'var(--text)' : 'var(--text-muted)',
                }}
              >
                <Icon className="w-3.5 h-3.5" />
              </button>
            ))}
          </div>
        </div>

        <button
          onClick={() => setSettingsOpen(true)}
          className="w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs transition-colors cursor-pointer"
          style={{ color: 'var(--text-secondary)' }}
        >
          <Settings className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> Settings
        </button>

        <Link
          to="/login"
          className="w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs transition-colors"
          style={{ color: 'var(--text-secondary)' }}
        >
          <User className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> Account / Sign in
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

      {/* Main Conversation Column */}
      <div className="flex-1 flex flex-col min-w-0 h-full">
        {/* Clean Minimalist Header */}
        <header
          className="pt-safe shrink-0 h-13 px-3 sm:px-5 border-b flex items-center justify-between gap-2"
          style={{ borderColor: 'var(--border)', backgroundColor: 'var(--bg)' }}
        >
          <div className="flex items-center gap-2 min-w-0">
            <button
              onClick={() => setMobileDrawerOpen(true)}
              className="lg:hidden p-2 rounded-lg cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label="Open menu"
            >
              <PanelLeftOpen className="w-4 h-4" />
            </button>
            <button
              onClick={() => setSidebarOpen((v) => !v)}
              className="hidden lg:inline-flex p-1.5 rounded-md cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
            >
              {sidebarOpen ? <PanelLeftClose className="w-4 h-4" /> : <PanelLeftOpen className="w-4 h-4" />}
            </button>
            <span className="text-sm font-medium truncate" style={{ color: 'var(--text)' }}>
              {activeTopic ? activeTopic.title : 'DSA-TUTOR'}
            </span>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            {messages.length > 0 && !streaming && (
              <>
                <button
                  onClick={handleRegenerate}
                  className="px-2 py-1.5 rounded-md text-xs inline-flex items-center gap-1.5 cursor-pointer"
                  style={{ color: 'var(--text-muted)' }}
                  title="Regenerate last answer"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Regenerate</span>
                </button>
                <button
                  onClick={handleClear}
                  className="px-2 py-1.5 rounded-md text-xs inline-flex items-center gap-1.5 cursor-pointer"
                  style={{ color: 'var(--text-muted)' }}
                  title="Clear chat"
                >
                  <Eraser className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Clear</span>
                </button>
              </>
            )}

            <button
              onClick={() => startNewChat(null)}
              className="lg:hidden p-2 rounded-lg cursor-pointer"
              style={{ color: 'var(--text-muted)' }}
              aria-label="New chat"
            >
              <Plus className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* Scrollable Message Thread */}
        <main ref={scrollRef} onScroll={handleScroll} className="flex-1 overflow-y-auto overscroll-contain">
          <div className="max-w-3xl mx-auto w-full px-4 sm:px-6 py-8 space-y-6">
            {messages.length === 0 && !streaming ? (
              <div className="min-h-[60dvh] flex flex-col items-center justify-center text-center space-y-8">
                <div className="space-y-2 max-w-md">
                  <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight" style={{ color: 'var(--text)' }}>
                    Your DSA learning assistant.
                  </h1>
                  <p className="text-sm leading-relaxed" style={{ color: 'var(--text-muted)' }}>
                    Ask questions about data structures, algorithms, programming and complexity.
                  </p>
                </div>

                <div className="grid sm:grid-cols-2 gap-2.5 w-full max-w-xl text-left">
                  {SUGGESTED_PROMPTS.map((prompt) => (
                    <button
                      key={prompt}
                      onClick={() => sendMessage(prompt)}
                      className="px-4 py-3 rounded-lg border text-sm transition-colors text-left cursor-pointer"
                      style={{
                        backgroundColor: 'var(--bg-surface)',
                        borderColor: 'var(--border)',
                        color: 'var(--text-secondary)',
                      }}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((m) => (
                <div key={m.id} className={`flex w-full ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  {m.role === 'user' ? (
                    <div
                      className="max-w-[85%] sm:max-w-[75%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap break-words"
                      style={{ backgroundColor: 'var(--user-bubble)', color: 'var(--user-bubble-text)' }}
                    >
                      {m.content}
                    </div>
                  ) : (
                    <div className="w-full min-w-0 space-y-2">
                      <div
                        className="text-sm min-w-0 overflow-x-auto rounded-lg"
                        style={
                          m.is_out_of_scope
                            ? {
                                backgroundColor: 'var(--warning-soft)',
                                border: '1px solid var(--warning-border)',
                                color: 'var(--warning)',
                                padding: '0.75rem 1rem',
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
                      <div className="flex items-center gap-3 text-[11px]" style={{ color: 'var(--text-muted)' }}>
                        <span className="font-mono">{m.provider}</span>
                        <button
                          onClick={() => copyText(m.id, m.content)}
                          className="inline-flex items-center gap-1 cursor-pointer"
                        >
                          {copiedId === m.id ? <Check className="w-3 h-3" style={{ color: 'var(--success)' }} /> : <Copy className="w-3 h-3" />}
                          {copiedId === m.id ? 'Copied' : 'Copy'}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}

            {streaming && (
              <div className="w-full min-w-0 space-y-2">
                {streamingText ? (
                  <div className="tutor-prose">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{streamingText}</ReactMarkdown>
                  </div>
                ) : (
                  <div className="text-xs font-mono" style={{ color: 'var(--text-muted)' }}>
                    Thinking...
                  </div>
                )}
              </div>
            )}

            {streamMeta && !streaming && (
              <div className="text-[11px] font-mono" style={{ color: 'var(--text-muted)' }}>
                {streamMeta}
              </div>
            )}

            {error && (
              <div
                className="rounded-lg border px-4 py-3 text-xs flex items-center justify-between gap-3"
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

        {/* Anchored Minimal Composer */}
        <footer className="shrink-0 px-3 sm:px-6 pt-2 pb-safe" style={{ backgroundColor: 'var(--bg)' }}>
          <div className="max-w-3xl mx-auto w-full space-y-2">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              className="rounded-xl border transition-colors"
              style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-strong)' }}
            >
              <textarea
                ref={textareaRef}
                rows={1}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={activeTopic ? `Ask about ${activeTopic.title}...` : 'Message DSA-TUTOR...'}
                className="w-full resize-none bg-transparent px-4 pt-3 pb-2 text-sm focus:outline-none max-h-42"
                style={{ color: 'var(--text)' }}
              />
              <div className="flex items-center justify-between gap-2 px-3 pb-2.5">
                <div className="flex items-center gap-1.5 text-[11px]">
                  <select
                    aria-label="Explanation level"
                    value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value as 'beginner' | 'intermediate' | 'advanced')}
                    className="px-2 py-1 rounded-md border focus:outline-none"
                    style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border)', color: 'var(--text-secondary)' }}
                  >
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                  <select
                    aria-label="Preferred language"
                    value={language}
                    onChange={(e) => setLanguage(e.target.value as 'python' | 'cpp' | 'java' | 'c')}
                    className="px-2 py-1 rounded-md border focus:outline-none"
                    style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border)', color: 'var(--text-secondary)' }}
                  >
                    <option value="python">Python</option>
                    <option value="cpp">C++</option>
                    <option value="java">Java</option>
                    <option value="c">C</option>
                  </select>
                </div>

                {streaming ? (
                  <button
                    type="button"
                    onClick={stopGeneration}
                    className="inline-flex items-center justify-center w-8 h-8 rounded-lg cursor-pointer shrink-0"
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
                    className="inline-flex items-center justify-center w-8 h-8 rounded-lg disabled:opacity-35 disabled:cursor-not-allowed cursor-pointer shrink-0 transition-opacity"
                    style={{ backgroundColor: 'var(--accent)', color: 'var(--accent-text)' }}
                    aria-label="Send message"
                  >
                    <ArrowUp className="w-4 h-4" />
                  </button>
                )}
              </div>
            </form>
            <p className="text-center text-[11px] hidden sm:block" style={{ color: 'var(--text-muted)' }}>
              Enter to send · Shift+Enter for new line
            </p>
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
            className="w-full max-w-md rounded-xl border p-5 space-y-5"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border)', color: 'var(--text)' }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold">Settings</h2>
              <button onClick={() => setSettingsOpen(false)} className="p-1 cursor-pointer" style={{ color: 'var(--text-muted)' }}>
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                Appearance
              </label>
              <div className="grid grid-cols-3 gap-2">
                {themeOptions.map(({ id, label, icon: Icon }) => (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setPreference(id)}
                    className="flex items-center justify-center gap-1.5 py-2 rounded-lg border text-xs font-medium cursor-pointer"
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

            <div className="space-y-1.5 pt-2 border-t text-xs" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
              <div>
                <strong style={{ color: 'var(--text-secondary)' }}>Provider:</strong>{' '}
                {status?.ai_provider.provider ?? 'loading'} ({status?.ai_provider.model ?? '—'})
              </div>
              <div>
                <strong style={{ color: 'var(--text-secondary)' }}>Indexed curriculum:</strong>{' '}
                {status?.rag_index.total_documents ?? 110} topics ({status?.rag_index.total_chunks ?? 0} chunks)
              </div>
              <div>
                <strong style={{ color: 'var(--text-secondary)' }}>Authentication:</strong> Local single-user mode (not connected)
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

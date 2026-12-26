import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  Bookmark,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  BookOpen,
  Clock,
  HelpCircle,
  Bot,
} from 'lucide-react';
import { api } from '../api/client';
import type { ProgressState, TopicDetail } from '../types/curriculum';
import { CodeViewer } from '../components/CodeViewer';
import { VisualizerHost } from '../components/visualizers/VisualizerHost';

export function TopicLesson({
  progress,
  onProgressChange,
}: {
  progress: ProgressState | null;
  onProgressChange: () => void;
}) {
  const { docId } = useParams();
  const [topic, setTopic] = useState<TopicDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!docId) return;
    setError(null);
    api
      .getTopic(docId)
      .then(setTopic)
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed to load lesson'));
  }, [docId]);

  if (error) return <div className="p-8 text-center text-rose-300">{error}</div>;
  if (!topic) return <div className="p-8 text-center text-slate-400">Loading lesson...</div>;

  const pState = progress?.items[topic.doc_id];
  const isCompleted = Boolean(pState?.completed);
  const isBookmarked = Boolean(pState?.bookmarked);
  const c = topic.content;

  const toggle = async (patch: { completed?: boolean; bookmarked?: boolean }) => {
    setSaving(true);
    try {
      await api.updateProgress(topic.doc_id, patch);
      onProgressChange();
    } finally {
      setSaving(false);
    }
  };

  return (
    <article className="space-y-6 pb-12">
      {/* Header */}
      <header className="rounded-3xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-950/40 p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
          <div className="flex items-center gap-2 flex-wrap">
            <Link to={`/module/${topic.module_id}`} className="text-indigo-300 hover:underline font-medium">
              {topic.module_title}
            </Link>
            <span>/</span>
            <span className="font-mono">Topic {topic.navigation.index} of {topic.navigation.total}</span>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <Link
              to={`/tutor?topic=${encodeURIComponent(topic.doc_id)}`}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border border-cyan-500/40 bg-cyan-500/15 text-cyan-200 hover:bg-cyan-500/25 transition"
            >
              <Bot className="w-3.5 h-3.5" /> Ask AI Tutor
            </Link>
            <button
              disabled={saving}
              onClick={() => toggle({ bookmarked: !isBookmarked })}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
                isBookmarked ? 'bg-amber-500/20 border-amber-400/50 text-amber-200' : 'bg-slate-800 border-slate-700 text-slate-300 hover:text-white'
              }`}
            >
              <Bookmark className="w-3.5 h-3.5" /> {isBookmarked ? 'Bookmarked' : 'Bookmark'}
            </button>
            <button
              disabled={saving}
              onClick={() => toggle({ completed: !isCompleted })}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
                isCompleted ? 'bg-emerald-500/20 border-emerald-400/50 text-emerald-200' : 'bg-indigo-600 border-indigo-500 text-white hover:bg-indigo-500'
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" /> {isCompleted ? 'Completed' : 'Mark Complete'}
            </button>
          </div>
        </div>

        <div>
          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-white">{topic.title}</h1>
          <p className="text-slate-300 text-sm sm:text-base mt-2 leading-relaxed">{c.introduction}</p>
        </div>

        <div className="flex flex-wrap gap-2 text-[11px]">
          <span className="px-2.5 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-indigo-200 capitalize font-medium">
            {topic.difficulty}
          </span>
          <span className="px-2.5 py-1 rounded-full bg-slate-800 text-slate-300 capitalize">
            {topic.topic_type.replace('_', ' ')}
          </span>
          <span className="px-2.5 py-1 rounded-full bg-slate-800 text-slate-300 inline-flex items-center gap-1">
            <Clock className="w-3 h-3" /> {topic.estimated_minutes} min
          </span>
          <span className="px-2.5 py-1 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 font-mono">
            Syllabus: {topic.syllabus_exact}
          </span>
        </div>
      </header>

      {/* Definition & Intuition */}
      <section className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl border border-indigo-500/30 bg-indigo-500/5 p-5">
          <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-300 mb-2 flex items-center gap-1.5">
            <BookOpen className="w-3.5 h-3.5" /> Formal Definition
          </h2>
          <p className="text-sm text-slate-200 leading-relaxed">{c.definition}</p>
        </div>
        <div className="rounded-2xl border border-amber-500/30 bg-amber-500/5 p-5">
          <h2 className="text-xs font-bold uppercase tracking-wider text-amber-300 mb-2 flex items-center gap-1.5">
            <Lightbulb className="w-3.5 h-3.5" /> Intuitive Explanation
          </h2>
          <p className="text-sm text-slate-200 leading-relaxed">{c.intuitive_explanation}</p>
        </div>
      </section>

      {/* Interactive Visualizer */}
      {topic.visualizer_id && <VisualizerHost visualizerId={topic.visualizer_id} />}

      {/* Explanation & Working Principle */}
      <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 space-y-5">
        <div>
          <h2 className="text-lg font-bold text-white mb-2">Detailed Explanation</h2>
          <p className="text-sm text-slate-300 leading-relaxed">{c.detailed_explanation}</p>
        </div>
        <div className="border-t border-slate-800 pt-4">
          <h2 className="text-lg font-bold text-white mb-2">Working Principle</h2>
          <p className="text-sm text-slate-300 leading-relaxed">{c.working_principle}</p>
        </div>
        {topic.learning_objectives.length > 0 && (
          <div className="border-t border-slate-800 pt-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Learning Objectives</h3>
            <ul className="space-y-1.5 text-sm text-slate-300">
              {topic.learning_objectives.map((o, i) => (
                <li key={i} className="flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{o}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </section>

      {/* Pseudocode & Dry Run */}
      {(c.pseudocode || c.dry_run.length > 0) && (
        <section className="grid md:grid-cols-2 gap-4">
          {c.pseudocode && (
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-5">
              <h2 className="text-sm font-bold text-white mb-2">Pseudocode</h2>
              <pre className="text-xs font-mono text-sky-200 leading-relaxed overflow-x-auto">{c.pseudocode}</pre>
            </div>
          )}
          {c.dry_run.length > 0 && (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
              <h2 className="text-sm font-bold text-white mb-2">Step-by-Step Dry Run</h2>
              <ol className="list-decimal list-inside space-y-1.5 text-xs sm:text-sm font-mono text-slate-300">
                {c.dry_run.map((step, i) => <li key={i}>{step}</li>)}
              </ol>
            </div>
          )}
        </section>
      )}

      {/* 4-Language Code Implementations */}
      {Object.keys(c.code_implementations).length > 0 && (
        <section className="space-y-3">
          <h2 className="text-xl font-bold text-white">Implementations (Python · C++ · Java · C)</h2>
          <CodeViewer implementations={c.code_implementations} />
        </section>
      )}

      {/* Complexity Analysis */}
      <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 space-y-4">
        <h2 className="text-lg font-bold text-white">Complexity Analysis</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
          {[
            { label: 'Best Time', val: c.complexity.time_best, color: 'text-emerald-300' },
            { label: 'Average Time', val: c.complexity.time_average, color: 'text-sky-300' },
            { label: 'Worst Time', val: c.complexity.time_worst, color: 'text-amber-300' },
            { label: 'Space', val: c.complexity.space, color: 'text-indigo-300' },
          ].map((b) => (
            <div key={b.label} className="rounded-xl bg-slate-950 border border-slate-800 p-3">
              <div className="text-[10px] uppercase text-slate-500">{b.label}</div>
              <div className={`font-bold text-sm mt-1 ${b.color}`}>{b.val}</div>
            </div>
          ))}
        </div>
        <p className="text-sm text-slate-300">{c.complexity.explanation}</p>
      </section>

      {/* Terminology & Examples */}
      <section className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <h2 className="text-base font-bold text-white">Important Terminology</h2>
          <dl className="space-y-2.5 text-sm">
            {c.terminology.map((t, i) => (
              <div key={i}>
                <dt className="font-semibold text-indigo-300">{t.term}</dt>
                <dd className="text-slate-400 text-xs mt-0.5">{t.meaning}</dd>
              </div>
            ))}
          </dl>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <h2 className="text-base font-bold text-white">Examples</h2>
          <div className="space-y-3">
            {c.examples.map((ex, i) => (
              <div key={i} className="rounded-xl bg-slate-950 border border-slate-800 p-3">
                <div className="text-xs font-bold text-emerald-300">{ex.title}</div>
                <p className="text-xs text-slate-300 mt-1">{ex.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pros, Cons, Apps */}
      <section className="grid md:grid-cols-3 gap-4">
        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-5">
          <h3 className="text-sm font-bold text-emerald-300 mb-2">Advantages</h3>
          <ul className="space-y-1.5 text-xs text-slate-300 list-disc list-inside">
            {c.advantages.map((a, i) => <li key={i}>{a}</li>)}
          </ul>
        </div>
        <div className="rounded-2xl border border-rose-500/20 bg-rose-500/5 p-5">
          <h3 className="text-sm font-bold text-rose-300 mb-2">Disadvantages</h3>
          <ul className="space-y-1.5 text-xs text-slate-300 list-disc list-inside">
            {c.disadvantages.map((d, i) => <li key={i}>{d}</li>)}
          </ul>
        </div>
        <div className="rounded-2xl border border-sky-500/20 bg-sky-500/5 p-5">
          <h3 className="text-sm font-bold text-sky-300 mb-2">Practical Applications</h3>
          <ul className="space-y-1.5 text-xs text-slate-300 list-disc list-inside">
            {c.applications.map((a, i) => <li key={i}>{a}</li>)}
          </ul>
        </div>
      </section>

      {/* Common Mistakes & FAQs */}
      <section className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl border border-amber-500/25 bg-slate-900/70 p-5 space-y-2">
          <h3 className="text-sm font-bold text-amber-300 flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4" /> Common Mistakes
          </h3>
          <ul className="space-y-1.5 text-xs sm:text-sm text-slate-300 list-disc list-inside">
            {c.common_mistakes.map((m, i) => <li key={i}>{m}</li>)}
          </ul>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <h3 className="text-sm font-bold text-white flex items-center gap-1.5">
            <HelpCircle className="w-4 h-4 text-indigo-400" /> Frequently Asked Questions
          </h3>
          {c.faqs.map((f, i) => (
            <div key={i} className="text-xs sm:text-sm">
              <div className="font-semibold text-indigo-200">Q: {f.q}</div>
              <div className="text-slate-400 mt-0.5">A: {f.a}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Revision Summary */}
      <section className="rounded-2xl border border-indigo-500/30 bg-indigo-500/10 p-5">
        <h3 className="text-sm font-bold text-indigo-200 uppercase tracking-wider mb-2">Short Revision Summary</h3>
        <ul className="space-y-1 text-sm text-white list-disc list-inside">
          {c.revision_summary.map((r, i) => <li key={i}>{r}</li>)}
        </ul>
      </section>

      {/* Metadata & References (Phase 2 RAG provenance) */}
      <footer className="rounded-2xl border border-slate-800 bg-slate-950 p-4 text-[11px] text-slate-400 space-y-1">
        <div><span className="font-mono text-slate-500">RAG doc_id:</span> {topic.doc_id} · Chunks: {topic.chunk_boundaries.length}</div>
        <div>
          <span className="font-mono text-slate-500">References:</span>{' '}
          {topic.references.map((r) => `${r.title} (${r.license})`).join(' · ')}
        </div>
      </footer>

      {/* Prev / Next Navigation */}
      <nav className="flex flex-wrap justify-between gap-3 pt-2">
        {topic.navigation.prev ? (
          <Link
            to={`/topic/${topic.navigation.prev.doc_id}`}
            className="flex items-center gap-2 px-4 py-3 rounded-2xl border border-slate-800 bg-slate-900 hover:border-indigo-500/50 transition text-sm"
          >
            <ArrowLeft className="w-4 h-4 text-indigo-400" />
            <div>
              <div className="text-[10px] text-slate-500 uppercase">Previous Topic</div>
              <div className="font-semibold text-slate-100">{topic.navigation.prev.title}</div>
            </div>
          </Link>
        ) : <div />}

        {topic.navigation.next ? (
          <Link
            to={`/topic/${topic.navigation.next.doc_id}`}
            className="flex items-center gap-2 px-4 py-3 rounded-2xl border border-slate-800 bg-slate-900 hover:border-indigo-500/50 transition text-sm text-right ml-auto"
          >
            <div>
              <div className="text-[10px] text-slate-500 uppercase">Next Topic</div>
              <div className="font-semibold text-slate-100">{topic.navigation.next.title}</div>
            </div>
            <ArrowRight className="w-4 h-4 text-indigo-400" />
          </Link>
        ) : <div />}
      </nav>
    </article>
  );
}

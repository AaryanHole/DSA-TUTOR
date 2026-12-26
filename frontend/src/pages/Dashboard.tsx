import { Link } from 'react-router-dom';
import { BookOpen, Code2, CheckCircle2, Sparkles, Database, ArrowRight } from 'lucide-react';
import type { ManifestSummary, ProgressState, SectionData } from '../types/curriculum';

export function Dashboard({
  summary,
  sections,
  progress,
  ragChunks,
}: {
  summary: ManifestSummary | null;
  sections: SectionData[];
  progress: ProgressState | null;
  ragChunks: number | null;
}) {
  const stats = [
    { label: 'Curriculum Topics', value: summary ? `${summary.total_topics}` : '—', sub: `${summary?.total_modules ?? 6} modules · 2 sections`, icon: BookOpen, color: 'text-indigo-400' },
    { label: '4-Language Code Topics', value: summary ? `${summary.verified_implementation_count}` : '—', sub: 'C, C++, Java & Python', icon: Code2, color: 'text-sky-400' },
    { label: 'Manifest Verified', value: summary ? `${summary.content_completion_pct}%` : '—', sub: `${summary?.verified_validation_count ?? 0} validated entries`, icon: CheckCircle2, color: 'text-emerald-400' },
    { label: 'RAG Chunks Ready', value: ragChunks ?? '—', sub: 'ChromaDB Phase 2 foundation', icon: Database, color: 'text-amber-400' },
  ];

  return (
    <div className="space-y-8 pb-10">
      <section className="rounded-3xl border border-indigo-500/20 bg-gradient-to-br from-indigo-950/60 via-slate-900 to-slate-950 p-6 sm:p-8 relative overflow-hidden">
        <div className="max-w-2xl relative z-10">
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-indigo-300 mb-4">
            <Sparkles className="w-3.5 h-3.5" /> Phase 1 · Complete Foundational Curriculum
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-white">
            Master Data Structures &amp; Algorithms with Clarity
          </h1>
          <p className="text-slate-300 text-sm sm:text-base mt-3 leading-relaxed">
            A structured, interactive CS learning platform covering every topic across Sections 1 &amp; 2 with
            step-by-step dry runs, verified complexity proofs, four-language code examples, and 15 algorithmic visualizers.
          </p>
          <div className="flex flex-wrap gap-3 mt-6">
            <Link
              to="/topic/sec1-mod1-t01-introduction-to-data-structures"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition shadow-lg shadow-indigo-600/25"
            >
              Start Learning <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/visual-lab"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-100 text-sm font-semibold border border-slate-700 transition"
            >
              Open Visual Lab
            </Link>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((s) => {
          const Icon = s.icon;
          return (
            <div key={s.label} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 font-medium">{s.label}</span>
                <Icon className={`w-4 h-4 ${s.color}`} />
              </div>
              <div className="text-2xl sm:text-3xl font-extrabold text-white mt-2 font-mono">{s.value}</div>
              <div className="text-[11px] text-slate-500 mt-1">{s.sub}</div>
            </div>
          );
        })}
      </section>

      {sections.map((sec) => (
        <section key={sec.section_id} className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-white">{sec.section_title}</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-4">
            {sec.modules.map((mod) => {
              const studied = mod.topics.filter((t) => progress?.items[t.doc_id]?.completed).length;
              const pct = mod.total_topics ? Math.round((studied / mod.total_topics) * 100) : 0;
              return (
                <Link
                  key={mod.module_id}
                  to={`/module/${mod.module_id}`}
                  className="group rounded-2xl border border-slate-800 bg-slate-900/60 hover:border-indigo-500/50 hover:bg-slate-900 p-5 transition flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between text-[11px] text-indigo-300 font-semibold uppercase tracking-wider">
                      <span>{mod.module_id.replace('-', ' ')}</span>
                      <span className="font-mono">{mod.total_topics} topics</span>
                    </div>
                    <h3 className="text-base font-bold text-white mt-2 group-hover:text-indigo-200 transition">
                      {mod.module_title.replace(/^Module \d+:\s*/, '')}
                    </h3>
                    <p className="text-xs text-slate-400 mt-2">
                      {mod.verified_implementations} coding lessons · {mod.complete_topics}/{mod.total_topics} verified
                    </p>
                  </div>
                  <div className="mt-4">
                    <div className="flex justify-between text-[11px] text-slate-400 mb-1">
                      <span>Your progress</span>
                      <span className="font-mono">{pct}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                      <div className="h-full bg-indigo-500 transition-all" style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}

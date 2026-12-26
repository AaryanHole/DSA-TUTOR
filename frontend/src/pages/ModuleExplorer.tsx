import { Link, useParams } from 'react-router-dom';
import { CheckCircle2, Code2, Sparkles, Clock, ArrowRight } from 'lucide-react';
import type { ProgressState, SectionData } from '../types/curriculum';

export function ModuleExplorer({ sections, progress }: { sections: SectionData[]; progress: ProgressState | null }) {
  const { moduleId } = useParams();
  const mod = sections.flatMap((s) => s.modules).find((m) => m.module_id === moduleId);

  if (!mod) {
    return <div className="p-8 text-center text-slate-400">Module not found.</div>;
  }

  return (
    <div className="space-y-6 pb-10">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6">
        <div className="text-xs font-semibold uppercase tracking-wider text-indigo-300">{mod.topics[0]?.section_title}</div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white mt-1">{mod.module_title}</h1>
        <p className="text-sm text-slate-400 mt-2">
          {mod.total_topics} syllabus topics · {mod.verified_implementations} multi-language coding lessons · {mod.verified_validations} verified entries
        </p>
      </div>

      <div className="space-y-2.5">
        {mod.topics.map((t) => {
          const done = Boolean(progress?.items[t.doc_id]?.completed);
          return (
            <Link
              key={t.doc_id}
              to={`/topic/${t.doc_id}`}
              className="group flex items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 hover:border-indigo-500/50 hover:bg-slate-900 p-4 transition"
            >
              <div className="flex items-start gap-3 min-w-0">
                <div
                  className={`w-8 h-8 rounded-xl flex items-center justify-center font-mono text-xs font-bold shrink-0 ${
                    done ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-slate-800 text-slate-300 border border-slate-700'
                  }`}
                >
                  {done ? <CheckCircle2 className="w-4 h-4" /> : String(t.topic_number).padStart(2, '0')}
                </div>
                <div className="min-w-0">
                  <h3 className="text-sm sm:text-base font-semibold text-white group-hover:text-indigo-200 transition truncate">
                    {t.title}
                  </h3>
                  <div className="flex flex-wrap items-center gap-2 mt-1 text-[11px] text-slate-400">
                    <span className="capitalize px-2 py-0.5 rounded bg-slate-800">{t.difficulty}</span>
                    <span className="capitalize px-2 py-0.5 rounded bg-slate-800/70">{t.topic_type.replace('_', ' ')}</span>
                    <span className="inline-flex items-center gap-1"><Clock className="w-3 h-3" /> {t.estimated_minutes}m</span>
                    {t.has_code && <span className="inline-flex items-center gap-1 text-sky-300"><Code2 className="w-3 h-3" /> 4 langs</span>}
                    {t.visualizer_id && <span className="inline-flex items-center gap-1 text-indigo-300"><Sparkles className="w-3 h-3" /> Interactive</span>}
                  </div>
                </div>
              </div>
              <ArrowRight className="w-4 h-4 text-slate-600 group-hover:text-indigo-400 shrink-0" />
            </Link>
          );
        })}
      </div>
    </div>
  );
}

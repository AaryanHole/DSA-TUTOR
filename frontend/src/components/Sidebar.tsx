import { NavLink } from 'react-router-dom';
import { BookOpen, Home, Layers, FlaskConical, Table2, Search, ChevronRight, CheckCircle2, Bot } from 'lucide-react';
import type { ProgressState, SectionData } from '../types/curriculum';

interface SidebarProps {
  sections: SectionData[];
  progress: ProgressState | null;
  onOpenSearch: () => void;
  onNavigate?: () => void;
}

export function Sidebar({ sections, progress, onOpenSearch, onNavigate }: SidebarProps) {
  return (
    <aside className="flex flex-col h-full bg-slate-950 border-r border-slate-800/90 w-72 shrink-0">
      <div className="p-4 border-b border-slate-800/90">
        <NavLink to="/" onClick={onNavigate} className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center font-extrabold text-slate-950 shadow-lg shadow-indigo-500/20">
            DS
          </div>
          <div>
            <div className="font-bold text-white tracking-tight leading-none">DSA Mentor AI</div>
            <div className="text-[11px] text-indigo-300 mt-0.5">Phase 1 · Foundations</div>
          </div>
        </NavLink>

        <button
          onClick={onOpenSearch}
          className="mt-4 w-full flex items-center justify-between gap-2 px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-400 hover:border-indigo-500/50 hover:text-slate-200 transition"
        >
          <span className="flex items-center gap-2"><Search className="w-3.5 h-3.5" /> Search 110 topics...</span>
          <kbd className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">Ctrl K</kbd>
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto p-3 space-y-5">
        <div className="space-y-1">
          {[
            { to: '/', label: 'AI DSA Tutor', icon: Bot },
            { to: '/explore', label: 'Explore DSA', icon: Home },
            { to: '/visual-lab', label: 'Visual Lab (15)', icon: FlaskConical },
            { to: '/complexity', label: 'Complexity Hub', icon: Table2 },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                onClick={onNavigate}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3 py-2 rounded-xl text-sm font-medium transition ${
                    isActive
                      ? 'bg-indigo-500/15 text-indigo-200 border border-indigo-500/30'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-900'
                  }`
                }
              >
                <Icon className="w-4 h-4" />
                {item.label}
              </NavLink>
            );
          })}
        </div>

        {sections.map((sec) => (
          <div key={sec.section_id} className="space-y-1.5">
            <div className="px-2 text-[10px] font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <Layers className="w-3 h-3" />
              {sec.section_id === 'section-1' ? 'Section 1 · Core DSA' : 'Section 2 · Trees & Graphs'}
            </div>
            {sec.modules.map((mod) => {
              const done = mod.topics.filter((t) => progress?.items[t.doc_id]?.completed).length;
              return (
                <NavLink
                  key={mod.module_id}
                  to={`/module/${mod.module_id}`}
                  onClick={onNavigate}
                  className={({ isActive }) =>
                    `group flex items-center justify-between gap-2 px-3 py-2 rounded-xl text-xs transition ${
                      isActive
                        ? 'bg-slate-800 text-white border border-slate-700'
                        : 'text-slate-300 hover:bg-slate-900/90'
                    }`
                  }
                >
                  <div className="min-w-0">
                    <div className="font-semibold truncate flex items-center gap-1.5">
                      <BookOpen className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                      {mod.module_title.replace(/^Module \d+:\s*/, '')}
                    </div>
                    <div className="text-[10px] text-slate-500 mt-0.5 flex items-center gap-1">
                      {done === mod.total_topics && mod.total_topics > 0 && (
                        <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                      )}
                      {done}/{mod.total_topics} studied · {mod.verified_implementations} coded
                    </div>
                  </div>
                  <ChevronRight className="w-3.5 h-3.5 text-slate-600 group-hover:text-indigo-400 shrink-0" />
                </NavLink>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="p-3 border-t border-slate-800/90">
        <div className="rounded-xl bg-slate-900 border border-slate-800 p-3">
          <div className="flex justify-between text-[11px] text-slate-400 mb-1.5">
            <span>Study Progress</span>
            <span className="font-mono text-indigo-300">{progress?.completion_pct ?? 0}%</span>
          </div>
          <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400 transition-all duration-300"
              style={{ width: `${progress?.completion_pct ?? 0}%` }}
            />
          </div>
          <div className="text-[10px] text-slate-500 mt-1.5">
            {progress?.completed_count ?? 0} of {progress?.total_topics ?? 110} topics completed
          </div>
        </div>
      </div>
    </aside>
  );
}

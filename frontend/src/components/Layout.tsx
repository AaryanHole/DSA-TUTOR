import { useEffect, useState } from 'react';
import { Menu, X } from 'lucide-react';
import { Sidebar } from './Sidebar';
import { SearchModal } from './SearchModal';
import type { ProgressState, SectionData } from '../types/curriculum';

export function Layout({
  sections,
  progress,
  children,
}: {
  sections: SectionData[];
  progress: ProgressState | null;
  children: React.ReactNode;
}) {
  const [searchOpen, setSearchOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setSearchOpen((v) => !v);
      }
      if (e.key === 'Escape') setSearchOpen(false);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="hidden lg:flex h-full">
        <Sidebar sections={sections} progress={progress} onOpenSearch={() => setSearchOpen(true)} />
      </div>

      {mobileOpen && (
        <div className="fixed inset-0 z-40 lg:hidden flex">
          <div className="relative z-50 h-full">
            <Sidebar
              sections={sections}
              progress={progress}
              onOpenSearch={() => {
                setMobileOpen(false);
                setSearchOpen(true);
              }}
              onNavigate={() => setMobileOpen(false)}
            />
          </div>
          <div className="flex-1 bg-slate-950/75" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        <header className="lg:hidden flex items-center justify-between px-4 py-3 border-b border-slate-800 bg-slate-950">
          <button onClick={() => setMobileOpen((v) => !v)} className="p-1.5 rounded-lg bg-slate-900 border border-slate-800">
            {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
          <span className="font-bold text-sm tracking-tight">DSA Mentor AI</span>
          <button onClick={() => setSearchOpen(true)} className="text-xs px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-300">
            Search
          </button>
        </header>

        <main className="flex-1 overflow-y-auto px-4 sm:px-8 py-6 max-w-6xl w-full mx-auto">
          {children}
        </main>
      </div>

      <SearchModal open={searchOpen} onClose={() => setSearchOpen(false)} />
    </div>
  );
}

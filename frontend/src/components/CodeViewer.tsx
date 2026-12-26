import { useState } from 'react';
import { Check, Copy, Code2 } from 'lucide-react';

const LANG_META: Record<string, { label: string; color: string }> = {
  python: { label: 'Python', color: 'text-amber-300' },
  cpp: { label: 'C++', color: 'text-sky-300' },
  java: { label: 'Java', color: 'text-orange-300' },
  c: { label: 'C', color: 'text-emerald-300' },
};

const ORDER = ['python', 'cpp', 'java', 'c'];

export function CodeViewer({ implementations }: { implementations: Record<string, string> }) {
  const langs = ORDER.filter((l) => Boolean(implementations[l]));
  const [active, setActive] = useState(langs[0] ?? 'python');
  const [copied, setCopied] = useState(false);

  if (langs.length === 0) return null;
  const code = implementations[active] ?? '';

  const copy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  };

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/90 overflow-hidden shadow-lg">
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 bg-slate-950/90 border-b border-slate-800">
        <div className="flex items-center gap-1.5">
          <Code2 className="w-4 h-4 text-indigo-400 mr-1.5" />
          {langs.map((lang) => (
            <button
              key={lang}
              onClick={() => setActive(lang)}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition ${
                active === lang
                  ? 'bg-indigo-500/20 text-indigo-200 border border-indigo-400/40'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/70'
              }`}
            >
              <span className={active === lang ? LANG_META[lang]?.color : ''}>{LANG_META[lang]?.label ?? lang}</span>
            </button>
          ))}
        </div>
        <button
          onClick={copy}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 transition"
        >
          {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
      <pre className="p-4 text-xs sm:text-sm leading-relaxed overflow-x-auto text-slate-200 font-mono bg-[#0b1120]">
        <code>{code}</code>
      </pre>
    </div>
  );
}

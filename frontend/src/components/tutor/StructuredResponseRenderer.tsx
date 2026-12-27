import { useState } from 'react';
import { Link } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  BookOpen,
  Lightbulb,
  AlertTriangle,
  Check,
  Copy,
  ListChecks,
  Sparkles,
  Table2,
  Code2,
} from 'lucide-react';
import type { ChatSource, ResponseBlock } from '../../types/curriculum';
import { EducationalDiagram } from './EducationalDiagram';

export function StructuredResponseRenderer({
  blocks,
  fallbackMarkdown,
  sources,
}: {
  blocks?: ResponseBlock[];
  fallbackMarkdown: string;
  sources: ChatSource[];
}) {
  const [copiedKey, setCopiedKey] = useState<string | null>(null);

  const copyCode = async (key: string, text: string) => {
    await navigator.clipboard.writeText(text);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 1500);
  };

  if (!blocks || blocks.length === 0) {
    return (
      <div className="prose prose-invert prose-sm max-w-none prose-pre:bg-[#0b1120] prose-pre:border prose-pre:border-slate-800 prose-pre:rounded-xl prose-table:text-xs">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{fallbackMarkdown}</ReactMarkdown>
      </div>
    );
  }

  const ordered = [...blocks].sort((a, b) => a.ordering - b.ordering);

  return (
    <div className="space-y-4">
      {ordered.map((block) => {
        const key = `${block.ordering}-${block.block_type}`;

        if (block.block_type === 'intro') {
          return (
            <div key={key} className="space-y-1">
              <div className="text-[11px] font-bold uppercase tracking-wider text-indigo-300">{block.title}</div>
              <p className="text-sm text-slate-200 leading-relaxed">{block.content}</p>
            </div>
          );
        }

        if (block.block_type === 'definition') {
          return (
            <div key={key} className="border-l-2 border-indigo-400 bg-indigo-500/5 pl-3.5 py-2 pr-3 rounded-r-xl">
              <div className="text-[11px] font-bold uppercase tracking-wider text-indigo-300 flex items-center gap-1.5 mb-1">
                <BookOpen className="w-3.5 h-3.5" /> {block.title}
              </div>
              <p className="text-sm text-slate-100 leading-relaxed">{block.content}</p>
            </div>
          );
        }

        if (block.block_type === 'intuition') {
          return (
            <div key={key} className="border-l-2 border-amber-400 bg-amber-500/5 pl-3.5 py-2 pr-3 rounded-r-xl">
              <div className="text-[11px] font-bold uppercase tracking-wider text-amber-300 flex items-center gap-1.5 mb-1">
                <Lightbulb className="w-3.5 h-3.5" /> {block.title}
              </div>
              <p className="text-sm text-slate-200 leading-relaxed">{block.content}</p>
            </div>
          );
        }

        if (block.block_type === 'diagram' && block.visual_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div className="text-xs font-bold text-cyan-300 flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5" /> {block.title}
              </div>
              <EducationalDiagram visualData={block.visual_data} />
              {block.content && <p className="text-[11px] text-slate-400 italic">{block.content}</p>}
            </div>
          );
        }

        if (block.block_type === 'steps' && block.steps_data) {
          return (
            <div key={key} className="space-y-2">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <ListChecks className="w-3.5 h-3.5 text-emerald-400" /> {block.title}
              </div>
              <ol className="space-y-1.5 text-xs sm:text-sm font-mono">
                {block.steps_data.map((step, i) => (
                  <li key={i} className="flex items-start gap-2.5 bg-slate-900/90 border border-slate-800 px-3 py-2 rounded-lg">
                    <span className="w-5 h-5 rounded-md bg-indigo-500/20 text-indigo-300 flex items-center justify-center text-[11px] font-bold shrink-0">
                      {i + 1}
                    </span>
                    <span className="text-slate-200 leading-relaxed">{step}</span>
                  </li>
                ))}
              </ol>
            </div>
          );
        }

        if (block.block_type === 'components' && block.steps_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-300">{block.title}</div>
              <ul className="space-y-1 text-xs sm:text-sm text-slate-300">
                {block.steps_data.map((item, i) => (
                  <li key={i} className="prose prose-invert prose-sm max-w-none">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{item}</ReactMarkdown>
                  </li>
                ))}
              </ul>
            </div>
          );
        }

        if (block.block_type === 'code') {
          return (
            <div key={key} className="rounded-xl border border-slate-800 bg-[#0b1120] overflow-hidden">
              <div className="flex items-center justify-between px-3 py-1.5 bg-slate-900 border-b border-slate-800 text-[11px]">
                <span className="font-semibold text-sky-300 flex items-center gap-1.5">
                  <Code2 className="w-3.5 h-3.5" /> {block.title}
                </span>
                <button
                  onClick={() => copyCode(key, block.content)}
                  className="inline-flex items-center gap-1 text-slate-400 hover:text-white"
                >
                  {copiedKey === key ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                  {copiedKey === key ? 'Copied' : 'Copy'}
                </button>
              </div>
              <pre className="p-3 text-xs font-mono text-slate-200 overflow-x-auto leading-relaxed">
                <code>{block.content}</code>
              </pre>
            </div>
          );
        }

        if ((block.block_type === 'comparison_table' || block.block_type === 'complexity_table') && block.table_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div className="text-xs font-bold uppercase tracking-wider text-indigo-300 flex items-center gap-1.5">
                <Table2 className="w-3.5 h-3.5" /> {block.title}
              </div>
              <div className="overflow-x-auto rounded-xl border border-slate-800">
                <table className="w-full text-xs">
                  <thead className="bg-slate-900 text-indigo-200 border-b border-slate-800">
                    <tr>
                      {block.table_data.headers.map((h) => (
                        <th key={h} className="px-3 py-2 text-left font-semibold">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70 bg-slate-950">
                    {block.table_data.rows.map((row, ri) => (
                      <tr key={ri}>
                        {row.map((cell, ci) => (
                          <td key={ci} className={`px-3 py-2 ${ci === 0 ? 'font-semibold text-slate-100' : 'font-mono text-slate-300'}`}>
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {block.content && <p className="text-xs text-slate-400">{block.content}</p>}
            </div>
          );
        }

        if (block.block_type === 'note') {
          return (
            <div key={key} className="border-l-2 border-rose-400 bg-rose-500/5 pl-3.5 py-2 pr-3 rounded-r-xl text-xs sm:text-sm">
              <div className="font-bold text-rose-300 flex items-center gap-1.5 mb-0.5">
                <AlertTriangle className="w-3.5 h-3.5" /> {block.title}
              </div>
              <p className="text-slate-200">{block.content}</p>
            </div>
          );
        }

        if (block.block_type === 'takeaway') {
          return (
            <div key={key} className="rounded-xl bg-emerald-500/10 border border-emerald-500/25 p-3.5 space-y-1.5">
              <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-300">{block.title}</div>
              <div className="prose prose-invert prose-sm max-w-none text-slate-100">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{block.content}</ReactMarkdown>
              </div>
            </div>
          );
        }

        return (
          <div key={key} className="space-y-1">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-400">{block.title}</div>
            <div className="prose prose-invert prose-sm max-w-none prose-pre:bg-[#0b1120] prose-pre:border prose-pre:border-slate-800">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{block.content}</ReactMarkdown>
            </div>
          </div>
        );
      })}

      {sources.length > 0 && (
        <div className="pt-2 border-t border-slate-800/80 flex flex-wrap gap-1.5 items-center">
          <span className="text-[10px] uppercase tracking-wider text-slate-500 flex items-center gap-1 mr-1">
            <BookOpen className="w-3 h-3" /> Sources:
          </span>
          {sources.map((s) => (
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
    </div>
  );
}

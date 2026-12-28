import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { BookOpen, AlertTriangle, Check, Copy, ListChecks, Table2, Code2 } from 'lucide-react';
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
      <div className="tutor-prose">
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
              <div className="text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
                {block.title}
              </div>
              <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                {block.content}
              </p>
            </div>
          );
        }

        if (block.block_type === 'definition') {
          return (
            <div
              key={key}
              className="border-l-2 pl-3.5 py-2 pr-3 rounded-r-lg"
              style={{ borderColor: 'var(--accent)', backgroundColor: 'var(--accent-soft)' }}
            >
              <div
                className="text-[11px] font-semibold uppercase tracking-wider flex items-center gap-1.5 mb-1"
                style={{ color: 'var(--accent)' }}
              >
                <BookOpen className="w-3.5 h-3.5" /> {block.title}
              </div>
              <p className="text-sm leading-relaxed" style={{ color: 'var(--text)' }}>
                {block.content}
              </p>
            </div>
          );
        }

        if (block.block_type === 'intuition') {
          return (
            <div
              key={key}
              className="border-l-2 pl-3.5 py-2 pr-3 rounded-r-lg"
              style={{ borderColor: 'var(--border-strong)', backgroundColor: 'var(--bg-surface)' }}
            >
              <div className="text-[11px] font-semibold uppercase tracking-wider mb-1" style={{ color: 'var(--text-muted)' }}>
                {block.title}
              </div>
              <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                {block.content}
              </p>
            </div>
          );
        }

        if (block.block_type === 'diagram' && block.visual_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div className="text-xs font-semibold" style={{ color: 'var(--text)' }}>
                {block.title}
              </div>
              <div className="rounded-lg border p-2 overflow-x-auto" style={{ borderColor: 'var(--border)', backgroundColor: '#0f172a' }}>
                <EducationalDiagram visualData={block.visual_data} />
              </div>
              {block.content && (
                <p className="text-[11px]" style={{ color: 'var(--text-muted)' }}>
                  {block.content}
                </p>
              )}
            </div>
          );
        }

        if (block.block_type === 'steps' && block.steps_data) {
          return (
            <div key={key} className="space-y-2">
              <div
                className="text-xs font-semibold uppercase tracking-wider flex items-center gap-1.5"
                style={{ color: 'var(--text-secondary)' }}
              >
                <ListChecks className="w-3.5 h-3.5" style={{ color: 'var(--accent)' }} /> {block.title}
              </div>
              <ol className="space-y-1.5 text-xs sm:text-sm font-mono">
                {block.steps_data.map((step, i) => (
                  <li
                    key={i}
                    className="flex items-start gap-2.5 border px-3 py-2 rounded-lg"
                    style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border)', color: 'var(--text)' }}
                  >
                    <span
                      className="w-5 h-5 rounded flex items-center justify-center text-[11px] font-semibold shrink-0"
                      style={{ backgroundColor: 'var(--accent-soft)', color: 'var(--accent)' }}
                    >
                      {i + 1}
                    </span>
                    <span className="leading-relaxed">{step}</span>
                  </li>
                ))}
              </ol>
            </div>
          );
        }

        if (block.block_type === 'components' && block.steps_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div className="text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
                {block.title}
              </div>
              <ul className="space-y-1">
                {block.steps_data.map((item, i) => (
                  <li key={i} className="tutor-prose">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{item}</ReactMarkdown>
                  </li>
                ))}
              </ul>
            </div>
          );
        }

        if (block.block_type === 'code') {
          return (
            <div
              key={key}
              className="rounded-lg border overflow-hidden"
              style={{ borderColor: 'var(--border)', backgroundColor: 'var(--code-bg)' }}
            >
              <div
                className="flex items-center justify-between px-3 py-1.5 border-b text-[11px]"
                style={{ borderColor: 'var(--border)', backgroundColor: 'var(--code-header)' }}
              >
                <span className="font-medium flex items-center gap-1.5" style={{ color: 'var(--text-secondary)' }}>
                  <Code2 className="w-3.5 h-3.5" /> {block.title}
                </span>
                <button
                  onClick={() => copyCode(key, block.content)}
                  className="inline-flex items-center gap-1 cursor-pointer"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {copiedKey === key ? <Check className="w-3 h-3" style={{ color: 'var(--success)' }} /> : <Copy className="w-3 h-3" />}
                  {copiedKey === key ? 'Copied' : 'Copy'}
                </button>
              </div>
              <pre className="p-3.5 text-xs font-mono overflow-x-auto leading-relaxed" style={{ color: 'var(--code-text)' }}>
                <code>{block.content}</code>
              </pre>
            </div>
          );
        }

        if ((block.block_type === 'comparison_table' || block.block_type === 'complexity_table') && block.table_data) {
          return (
            <div key={key} className="space-y-1.5">
              <div
                className="text-xs font-semibold uppercase tracking-wider flex items-center gap-1.5"
                style={{ color: 'var(--text-secondary)' }}
              >
                <Table2 className="w-3.5 h-3.5" /> {block.title}
              </div>
              <div className="overflow-x-auto rounded-lg border" style={{ borderColor: 'var(--border)' }}>
                <table className="w-full text-xs">
                  <thead style={{ backgroundColor: 'var(--bg-surface)', color: 'var(--text)' }}>
                    <tr className="border-b" style={{ borderColor: 'var(--border)' }}>
                      {block.table_data.headers.map((h) => (
                        <th key={h} className="px-3 py-2 text-left font-semibold">
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody style={{ backgroundColor: 'var(--bg-elevated)' }}>
                    {block.table_data.rows.map((row, ri) => (
                      <tr key={ri} className="border-b last:border-b-0" style={{ borderColor: 'var(--border)' }}>
                        {row.map((cell, ci) => (
                          <td
                            key={ci}
                            className={`px-3 py-2 ${ci === 0 ? 'font-medium' : 'font-mono'}`}
                            style={{ color: ci === 0 ? 'var(--text)' : 'var(--text-secondary)' }}
                          >
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {block.content && (
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                  {block.content}
                </p>
              )}
            </div>
          );
        }

        if (block.block_type === 'note') {
          return (
            <div
              key={key}
              className="border-l-2 pl-3.5 py-2 pr-3 rounded-r-lg text-xs sm:text-sm"
              style={{ borderColor: 'var(--warning)', backgroundColor: 'var(--warning-soft)', color: 'var(--warning)' }}
            >
              <div className="font-semibold flex items-center gap-1.5 mb-0.5">
                <AlertTriangle className="w-3.5 h-3.5" /> {block.title}
              </div>
              <p>{block.content}</p>
            </div>
          );
        }

        if (block.block_type === 'takeaway') {
          return (
            <div
              key={key}
              className="rounded-lg border p-3.5 space-y-1"
              style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border)' }}
            >
              <div className="text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
                {block.title}
              </div>
              <div className="tutor-prose">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{block.content}</ReactMarkdown>
              </div>
            </div>
          );
        }

        return (
          <div key={key} className="tutor-prose">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{block.content}</ReactMarkdown>
          </div>
        );
      })}

      {sources.length > 0 && (
        <div
          className="pt-2.5 border-t flex flex-wrap gap-1.5 items-center"
          style={{ borderColor: 'var(--border)' }}
        >
          <span
            className="text-[10px] uppercase tracking-wider flex items-center gap-1 mr-1"
            style={{ color: 'var(--text-muted)' }}
          >
            <BookOpen className="w-3 h-3" /> Sources
          </span>
          {sources.map((s) => (
            <span
              key={s.doc_id}
              title={s.module_title}
              className="text-[11px] px-2 py-0.5 rounded-md border"
              style={{
                backgroundColor: 'var(--bg-surface)',
                borderColor: 'var(--border)',
                color: 'var(--text-secondary)',
              }}
            >
              {s.title}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

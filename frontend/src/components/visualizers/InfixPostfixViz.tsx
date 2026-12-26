import { useMemo, useState } from 'react';

interface TraceRow { token: string; action: string; stack: string; output: string }

function traceInfixToPostfix(expr: string): { rows: TraceRow[]; result: string } {
  const prec: Record<string, number> = { '+': 1, '-': 1, '*': 2, '/': 2, '^': 3 };
  const st: string[] = [];
  const out: string[] = [];
  const rows: TraceRow[] = [];

  for (const ch of expr) {
    if (ch === ' ') continue;
    if (/[a-zA-Z0-9]/.test(ch)) {
      out.push(ch);
      rows.push({ token: ch, action: 'Operand → append to output', stack: st.join(' '), output: out.join('') });
    } else if (ch === '(') {
      st.push(ch);
      rows.push({ token: ch, action: 'Push "(" onto stack', stack: st.join(' '), output: out.join('') });
    } else if (ch === ')') {
      while (st.length && st[st.length - 1] !== '(') out.push(st.pop()!);
      if (st.length) st.pop();
      rows.push({ token: ch, action: 'Pop until "(" and discard', stack: st.join(' '), output: out.join('') });
    } else if (prec[ch]) {
      while (
        st.length &&
        st[st.length - 1] !== '(' &&
        (prec[st[st.length - 1]] > prec[ch] || (prec[st[st.length - 1]] === prec[ch] && ch !== '^'))
      ) {
        out.push(st.pop()!);
      }
      st.push(ch);
      rows.push({ token: ch, action: `Pop higher/eq prec, push "${ch}"`, stack: st.join(' '), output: out.join('') });
    }
  }
  while (st.length) out.push(st.pop()!);
  rows.push({ token: 'END', action: 'Flush remaining operators', stack: 'empty', output: out.join('') });
  return { rows, result: out.join('') };
}

export function InfixPostfixViz() {
  const [expr, setExpr] = useState('(A+B)*C-D^E');
  const { rows, result } = useMemo(() => traceInfixToPostfix(expr), [expr]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-3 text-xs">
        <label className="text-slate-300 flex items-center gap-2">
          Infix:
          <input
            value={expr}
            onChange={(e) => setExpr(e.target.value)}
            className="w-52 px-2.5 py-1.5 rounded-lg bg-slate-800 border border-slate-700 font-mono text-white"
          />
        </label>
        <div className="px-3 py-1.5 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 font-mono">
          Postfix: <strong>{result || '—'}</strong>
        </div>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950">
        <table className="w-full text-xs font-mono">
          <thead className="bg-slate-900 text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-3 py-2 text-left">Token</th>
              <th className="px-3 py-2 text-left">Action</th>
              <th className="px-3 py-2 text-left">Operator Stack</th>
              <th className="px-3 py-2 text-left">Output</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {rows.map((r, i) => (
              <tr key={i} className="hover:bg-slate-900/50">
                <td className="px-3 py-1.5 text-amber-300 font-bold">{r.token}</td>
                <td className="px-3 py-1.5 text-slate-300 font-sans">{r.action}</td>
                <td className="px-3 py-1.5 text-sky-300">{r.stack || 'empty'}</td>
                <td className="px-3 py-1.5 text-emerald-300">{r.output}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

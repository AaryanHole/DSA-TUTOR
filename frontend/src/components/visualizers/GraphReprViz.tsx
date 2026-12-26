import { useState } from 'react';

const V = [0, 1, 2, 3];
const INITIAL_EDGES: [number, number][] = [[0, 1], [0, 2], [1, 3], [2, 3]];

export function GraphReprViz() {
  const [edges, setEdges] = useState<[number, number][]>(INITIAL_EDGES);

  const hasEdge = (u: number, v: number) => edges.some(([a, b]) => (a === u && b === v) || (a === v && b === u));
  const toggleEdge = (u: number, v: number) => {
    if (u === v) return;
    setEdges((prev) =>
      prev.some(([a, b]) => (a === u && b === v) || (a === v && b === u))
        ? prev.filter(([a, b]) => !((a === u && b === v) || (a === v && b === u)))
        : [...prev, [u, v]]
    );
  };

  return (
    <div className="grid md:grid-cols-2 gap-4">
      <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
        <div className="text-xs font-semibold text-indigo-300 mb-2">Adjacency Matrix O(V²) — click to toggle edge</div>
        <table className="w-full text-center font-mono text-xs">
          <thead>
            <tr>
              <th />
              {V.map((v) => <th key={v} className="text-slate-400 py-1">{v}</th>)}
            </tr>
          </thead>
          <tbody>
            {V.map((u) => (
              <tr key={u}>
                <td className="text-slate-400 font-bold">{u}</td>
                {V.map((v) => {
                  const on = hasEdge(u, v);
                  return (
                    <td key={v} className="p-1">
                      <button
                        disabled={u === v}
                        onClick={() => toggleEdge(u, v)}
                        className={`w-full h-9 rounded border transition ${
                          on ? 'bg-emerald-500/25 border-emerald-400 text-emerald-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-600'
                        }`}
                      >
                        {on ? 1 : 0}
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
        <div className="text-xs font-semibold text-amber-300 mb-2">Adjacency List O(V + E)</div>
        <div className="space-y-2 font-mono text-xs">
          {V.map((u) => {
            const nbrs = V.filter((v) => hasEdge(u, v));
            return (
              <div key={u} className="flex items-center gap-2 bg-slate-900 px-3 py-2 rounded-lg border border-slate-800">
                <span className="text-indigo-300 font-bold w-8">{u} →</span>
                <span className="text-slate-200">[{nbrs.join(', ')}]</span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

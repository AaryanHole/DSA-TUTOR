import { useState } from 'react';

const POS = [
  { id: 0, x: 200, y: 35 },
  { id: 1, x: 100, y: 100 },
  { id: 2, x: 300, y: 100 },
  { id: 3, x: 60, y: 170 },
  { id: 4, x: 160, y: 170 },
  { id: 5, x: 300, y: 170 },
];
const ADJ: Record<number, number[]> = { 0: [1, 2], 1: [3, 4], 2: [5], 3: [], 4: [], 5: [] };
const EDGES: [number, number][] = [[0, 1], [0, 2], [1, 3], [1, 4], [2, 5]];

function runBfs(): number[] {
  const vis = new Set([0]);
  const q = [0];
  const out: number[] = [];
  while (q.length) {
    const u = q.shift()!;
    out.push(u);
    for (const v of ADJ[u]) if (!vis.has(v)) { vis.add(v); q.push(v); }
  }
  return out;
}

function runDfs(): number[] {
  const vis = new Set<number>();
  const out: number[] = [];
  const go = (u: number) => {
    vis.add(u);
    out.push(u);
    for (const v of ADJ[u]) if (!vis.has(v)) go(v);
  };
  go(0);
  return out;
}

export function GraphTraversalViz() {
  const [algo, setAlgo] = useState<'bfs' | 'dfs'>('bfs');
  const [step, setStep] = useState(2);
  const order = algo === 'bfs' ? runBfs() : runDfs();
  const visited = order.slice(0, step);
  const cur = order[step - 1];

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        <button onClick={() => { setAlgo('bfs'); setStep(1); }} className={`px-3 py-1.5 rounded-lg font-semibold ${algo === 'bfs' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}>BFS (Queue)</button>
        <button onClick={() => { setAlgo('dfs'); setStep(1); }} className={`px-3 py-1.5 rounded-lg font-semibold ${algo === 'dfs' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}>DFS (Stack)</button>
        <button onClick={() => setStep((s) => Math.max(0, s - 1))} className="px-2.5 py-1.5 rounded bg-slate-800 border border-slate-700 ml-auto">Prev</button>
        <button onClick={() => setStep((s) => Math.min(order.length, s + 1))} className="px-2.5 py-1.5 rounded bg-emerald-600 text-white font-semibold">Next</button>
      </div>

      <svg viewBox="0 0 400 205" className="w-full max-w-md mx-auto bg-slate-950 border border-slate-800 rounded-xl">
        {EDGES.map(([a, b], i) => (
          <line key={i} x1={POS[a].x} y1={POS[a].y} x2={POS[b].x} y2={POS[b].y} stroke="#334155" strokeWidth="2" />
        ))}
        {POS.map((n) => {
          const isCur = n.id === cur;
          const isVis = visited.includes(n.id);
          return (
            <g key={n.id}>
              <circle cx={n.x} cy={n.y} r="19" fill={isCur ? '#f59e0b' : isVis ? '#4f46e5' : '#1e293b'} stroke={isCur ? '#fde68a' : '#64748b'} strokeWidth="2" />
              <text x={n.x} y={n.y + 5} textAnchor="middle" fill="#fff" fontSize="13" fontWeight="bold" fontFamily="JetBrains Mono">{n.id}</text>
            </g>
          );
        })}
      </svg>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">
        {algo.toUpperCase()} order: <span className="text-emerald-300 font-bold">[{visited.join(' → ')}]</span>
      </div>
    </div>
  );
}

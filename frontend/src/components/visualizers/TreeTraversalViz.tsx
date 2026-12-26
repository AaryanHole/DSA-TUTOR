import { useState } from 'react';

const NODES = [
  { id: 50, x: 200, y: 34 },
  { id: 30, x: 110, y: 100 },
  { id: 70, x: 290, y: 100 },
  { id: 20, x: 60, y: 168 },
  { id: 40, x: 160, y: 168 },
  { id: 60, x: 240, y: 168 },
  { id: 80, x: 340, y: 168 },
];

const EDGES = [
  [0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [2, 6],
];

const ORDERS: Record<string, number[]> = {
  inorder: [20, 30, 40, 50, 60, 70, 80],
  preorder: [50, 30, 20, 40, 70, 60, 80],
  postorder: [20, 40, 30, 60, 80, 70, 50],
};

export function TreeTraversalViz() {
  const [mode, setMode] = useState<'inorder' | 'preorder' | 'postorder'>('inorder');
  const [step, setStep] = useState(3);
  const seq = ORDERS[mode];
  const visited = seq.slice(0, step);
  const current = seq[step - 1];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        {(['inorder', 'preorder', 'postorder'] as const).map((m) => (
          <button
            key={m}
            onClick={() => { setMode(m); setStep(1); }}
            className={`px-3 py-1.5 rounded-lg capitalize font-semibold ${mode === m ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            {m}
          </button>
        ))}
        <button onClick={() => setStep((s) => Math.max(0, s - 1))} className="px-2.5 py-1.5 rounded bg-slate-800 border border-slate-700 ml-auto">Prev</button>
        <button onClick={() => setStep((s) => Math.min(seq.length, s + 1))} className="px-2.5 py-1.5 rounded bg-emerald-600 text-white font-semibold">Next Visit</button>
      </div>

      <svg viewBox="0 0 400 205" className="w-full max-w-md mx-auto bg-slate-950 border border-slate-800 rounded-xl">
        {EDGES.map(([a, b], i) => (
          <line key={i} x1={NODES[a].x} y1={NODES[a].y} x2={NODES[b].x} y2={NODES[b].y} stroke="#334155" strokeWidth="2" />
        ))}
        {NODES.map((n) => {
          const isCur = n.id === current;
          const isVis = visited.includes(n.id);
          return (
            <g key={n.id}>
              <circle
                cx={n.x}
                cy={n.y}
                r="20"
                fill={isCur ? '#f59e0b' : isVis ? '#4f46e5' : '#1e293b'}
                stroke={isCur ? '#fde68a' : isVis ? '#818cf8' : '#475569'}
                strokeWidth="2"
              />
              <text x={n.x} y={n.y + 5} textAnchor="middle" fill="#fff" fontSize="13" fontWeight="bold" fontFamily="JetBrains Mono">
                {n.id}
              </text>
            </g>
          );
        })}
      </svg>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">
        {mode.toUpperCase()} output: <span className="text-emerald-300 font-bold">[{visited.join(', ')}]</span>
      </div>
    </div>
  );
}

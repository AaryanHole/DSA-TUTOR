import { useState } from 'react';

const CASES = {
  LL: {
    label: 'LL (Right Rotate)',
    before: [{ k: 30, x: 200, y: 36, bf: '+2' }, { k: 20, x: 140, y: 98, bf: '+1' }, { k: 10, x: 80, y: 160, bf: '0' }],
    beforeEdges: [[0, 1], [1, 2]],
    after: [{ k: 20, x: 180, y: 50, bf: '0' }, { k: 10, x: 110, y: 130, bf: '0' }, { k: 30, x: 250, y: 130, bf: '0' }],
    afterEdges: [[0, 1], [0, 2]],
    note: 'Single Right Rotation at 30 restores BF=0 for all nodes while keeping inorder [10, 20, 30].',
  },
  RR: {
    label: 'RR (Left Rotate)',
    before: [{ k: 10, x: 120, y: 36, bf: '-2' }, { k: 20, x: 180, y: 98, bf: '-1' }, { k: 30, x: 240, y: 160, bf: '0' }],
    beforeEdges: [[0, 1], [1, 2]],
    after: [{ k: 20, x: 180, y: 50, bf: '0' }, { k: 10, x: 110, y: 130, bf: '0' }, { k: 30, x: 250, y: 130, bf: '0' }],
    afterEdges: [[0, 1], [0, 2]],
    note: 'Single Left Rotation at 10 restores balance while keeping inorder [10, 20, 30].',
  },
  LR: {
    label: 'LR (Left-Right)',
    before: [{ k: 30, x: 200, y: 36, bf: '+2' }, { k: 10, x: 125, y: 98, bf: '-1' }, { k: 20, x: 180, y: 160, bf: '0' }],
    beforeEdges: [[0, 1], [1, 2]],
    after: [{ k: 20, x: 180, y: 50, bf: '0' }, { k: 10, x: 110, y: 130, bf: '0' }, { k: 30, x: 250, y: 130, bf: '0' }],
    afterEdges: [[0, 1], [0, 2]],
    note: 'Left-Rotate(10) straightens the kink into LL, then Right-Rotate(30) balances it.',
  },
  RL: {
    label: 'RL (Right-Left)',
    before: [{ k: 10, x: 140, y: 36, bf: '-2' }, { k: 30, x: 215, y: 98, bf: '+1' }, { k: 20, x: 160, y: 160, bf: '0' }],
    beforeEdges: [[0, 1], [1, 2]],
    after: [{ k: 20, x: 180, y: 50, bf: '0' }, { k: 10, x: 110, y: 130, bf: '0' }, { k: 30, x: 250, y: 130, bf: '0' }],
    afterEdges: [[0, 1], [0, 2]],
    note: 'Right-Rotate(30) straightens the kink into RR, then Left-Rotate(10) balances it.',
  },
};

export function AvlViz() {
  const [rot, setRot] = useState<'LL' | 'RR' | 'LR' | 'RL'>('LR');
  const [balanced, setBalanced] = useState(false);
  const c = CASES[rot];
  const nodes = balanced ? c.after : c.before;
  const edges = balanced ? c.afterEdges : c.beforeEdges;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2 text-xs">
        {(['LL', 'RR', 'LR', 'RL'] as const).map((k) => (
          <button
            key={k}
            onClick={() => { setRot(k); setBalanced(false); }}
            className={`px-3 py-1.5 rounded-lg font-semibold ${rot === k ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            {CASES[k].label}
          </button>
        ))}
        <button
          onClick={() => setBalanced((b) => !b)}
          className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold ml-auto"
        >
          {balanced ? 'Show Imbalanced' : 'Apply Rotation'}
        </button>
      </div>

      <svg viewBox="0 0 360 195" className="w-full max-w-md mx-auto bg-slate-950 border border-slate-800 rounded-xl">
        {edges.map(([a, b], i) => (
          <line key={i} x1={nodes[a].x} y1={nodes[a].y} x2={nodes[b].x} y2={nodes[b].y} stroke="#475569" strokeWidth="2" />
        ))}
        {nodes.map((n) => {
          const bad = Math.abs(Number(n.bf)) >= 2;
          return (
            <g key={n.k}>
              <circle cx={n.x} cy={n.y} r="20" fill={bad ? '#e11d48' : balanced ? '#059669' : '#334155'} stroke="#cbd5e1" strokeWidth="1.5" />
              <text x={n.x} y={n.y + 4} textAnchor="middle" fill="#fff" fontSize="13" fontWeight="bold" fontFamily="JetBrains Mono">
                {n.k}
              </text>
              <text x={n.x + 28} y={n.y - 12} fill={bad ? '#fda4af' : '#6ee7b7'} fontSize="10" fontFamily="JetBrains Mono">
                BF={n.bf}
              </text>
            </g>
          );
        })}
      </svg>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">{c.note}</div>
    </div>
  );
}

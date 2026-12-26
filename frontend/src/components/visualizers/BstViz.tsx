import { useState } from 'react';

interface Node { key: number; left: Node | null; right: Node | null }

function insertBst(root: Node | null, key: number): Node {
  if (!root) return { key, left: null, right: null };
  if (key < root.key) return { ...root, left: insertBst(root.left, key) };
  if (key > root.key) return { ...root, right: insertBst(root.right, key) };
  return root;
}

function searchPath(root: Node | null, key: number): { path: number[]; found: boolean } {
  const path: number[] = [];
  let cur = root;
  while (cur) {
    path.push(cur.key);
    if (cur.key === key) return { path, found: true };
    cur = key < cur.key ? cur.left : cur.right;
  }
  return { path, found: false };
}

function inorder(n: Node | null): number[] {
  return n ? [...inorder(n.left), n.key, ...inorder(n.right)] : [];
}

function layout(n: Node | null, x: number, y: number, dx: number, out: { key: number; x: number; y: number; px?: number; py?: number }[], px?: number, py?: number) {
  if (!n) return;
  out.push({ key: n.key, x, y, px, py });
  layout(n.left, x - dx, y + 58, dx * 0.54, out, x, y);
  layout(n.right, x + dx, y + 58, dx * 0.54, out, x, y);
}

export function BstViz() {
  const [root, setRoot] = useState<Node | null>(() => [50, 30, 70, 20, 40, 60, 80].reduce<Node | null>(insertBst, null));
  const [val, setVal] = useState('45');
  const [highlight, setHighlight] = useState<number[]>([]);
  const [msg, setMsg] = useState('BST invariant: ALL left keys < node < ALL right keys.');

  const nodes: { key: number; x: number; y: number; px?: number; py?: number }[] = [];
  layout(root, 220, 32, 100, nodes);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        <input value={val} onChange={(e) => setVal(e.target.value)} className="w-20 px-2 py-1.5 rounded bg-slate-800 border border-slate-700 font-mono" />
        <button
          onClick={() => {
            const k = Number(val);
            if (Number.isNaN(k)) return;
            setRoot((r) => insertBst(r, k));
            setHighlight([k]);
            setMsg(`Inserted ${k} as a leaf preserving BST order.`);
          }}
          className="px-3 py-1.5 rounded bg-indigo-600 text-white font-semibold"
        >
          Insert
        </button>
        <button
          onClick={() => {
            const k = Number(val);
            const res = searchPath(root, k);
            setHighlight(res.path);
            setMsg(res.found ? `Found ${k}! Path: ${res.path.join(' → ')}` : `${k} not found. Checked: ${res.path.join(' → ')}`);
          }}
          className="px-3 py-1.5 rounded bg-emerald-600 text-white font-semibold"
        >
          Search
        </button>
      </div>

      <svg viewBox="0 0 440 230" className="w-full max-w-lg mx-auto bg-slate-950 border border-slate-800 rounded-xl">
        {nodes.map((n) =>
          n.px !== undefined && n.py !== undefined ? (
            <line key={`e-${n.key}`} x1={n.px} y1={n.py} x2={n.x} y2={n.y} stroke="#334155" strokeWidth="2" />
          ) : null
        )}
        {nodes.map((n) => {
          const hit = highlight.includes(n.key);
          return (
            <g key={n.key}>
              <circle cx={n.x} cy={n.y} r="17" fill={hit ? '#4f46e5' : '#1e293b'} stroke={hit ? '#a5b4fc' : '#475569'} strokeWidth="2" />
              <text x={n.x} y={n.y + 4} textAnchor="middle" fill="#fff" fontSize="12" fontFamily="JetBrains Mono" fontWeight="bold">
                {n.key}
              </text>
            </g>
          );
        })}
      </svg>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">
        {msg} | Inorder: <span className="text-emerald-300">[{inorder(root).join(', ')}]</span>
      </div>
    </div>
  );
}

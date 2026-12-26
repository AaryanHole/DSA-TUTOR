import { useState } from 'react';

const INITIAL = [
  [0, 0, 5, 0],
  [0, 8, 0, 0],
  [3, 0, 0, 0],
  [0, 0, 0, 9],
];

export function SparseMatrixViz() {
  const [grid, setGrid] = useState(INITIAL);

  const toggle = (r: number, c: number) => {
    setGrid((g) =>
      g.map((row, ri) =>
        row.map((val, ci) => (ri === r && ci === c ? (val === 0 ? Math.floor(Math.random() * 9) + 1 : 0) : val))
      )
    );
  };

  const triplets: { r: number; c: number; v: number }[] = [];
  grid.forEach((row, r) => row.forEach((v, c) => v !== 0 && triplets.push({ r, c, v })));
  const total = grid.length * grid[0].length;
  const sparsity = (((total - triplets.length) / total) * 100).toFixed(1);

  return (
    <div className="grid md:grid-cols-2 gap-4 items-start">
      <div>
        <div className="text-xs text-slate-400 mb-2">Click any cell to toggle zero / non-zero ({sparsity}% sparse)</div>
        <div className="grid grid-cols-4 gap-1.5 max-w-[260px]">
          {grid.map((row, r) =>
            row.map((val, c) => (
              <button
                key={`${r}-${c}`}
                onClick={() => toggle(r, c)}
                className={`h-12 rounded-lg font-mono font-bold text-sm border transition ${
                  val !== 0
                    ? 'bg-indigo-500/25 border-indigo-400 text-indigo-200'
                    : 'bg-slate-900 border-slate-800 text-slate-600 hover:border-slate-600'
                }`}
              >
                {val}
              </button>
            ))
          )}
        </div>
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
        <div className="text-xs font-semibold text-emerald-300 mb-2">Triplet (COO) Representation</div>
        <table className="w-full text-xs font-mono">
          <thead className="text-slate-400 border-b border-slate-800">
            <tr><th className="py-1 text-left">Row</th><th className="py-1 text-left">Col</th><th className="py-1 text-left">Value</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            <tr className="text-amber-300"><td>{grid.length}</td><td>{grid[0].length}</td><td>{triplets.length} (header)</td></tr>
            {triplets.map((t, idx) => (
              <tr key={idx} className="text-slate-200"><td>{t.r}</td><td>{t.c}</td><td className="text-indigo-300 font-bold">{t.v}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

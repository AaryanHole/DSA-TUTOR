import { useState } from 'react';

export function ArrayMemoryViz() {
  const [values, setValues] = useState([12, 27, 34, 48, 55, 69]);
  const [selected, setSelected] = useState(2);
  const [baseAddr, setBaseAddr] = useState(1000);
  const [elemSize, setElemSize] = useState(4);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-3 text-xs">
        <label className="flex items-center gap-2 text-slate-300">
          Base Address:
          <input
            type="number"
            value={baseAddr}
            onChange={(e) => setBaseAddr(Number(e.target.value) || 0)}
            className="w-24 px-2 py-1 rounded bg-slate-800 border border-slate-700 font-mono"
          />
        </label>
        <label className="flex items-center gap-2 text-slate-300">
          sizeof(T):
          <select
            value={elemSize}
            onChange={(e) => setElemSize(Number(e.target.value))}
            className="px-2 py-1 rounded bg-slate-800 border border-slate-700 font-mono"
          >
            <option value={1}>1 byte (char)</option>
            <option value={4}>4 bytes (int)</option>
            <option value={8}>8 bytes (double)</option>
          </select>
        </label>
        <button
          onClick={() => setValues((v) => (v.length < 10 ? [...v, Math.floor(Math.random() * 90) + 10] : v))}
          className="px-3 py-1 rounded bg-indigo-600 hover:bg-indigo-500 text-white font-medium"
        >
          Append
        </button>
        <button
          onClick={() => setValues((v) => (v.length > 2 ? v.slice(0, -1) : v))}
          className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
        >
          Remove Last
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {values.map((val, i) => {
          const addr = baseAddr + i * elemSize;
          const isSel = i === selected;
          return (
            <button
              key={i}
              onClick={() => setSelected(i)}
              className={`min-w-[74px] rounded-xl border p-2.5 text-center transition ${
                isSel
                  ? 'border-indigo-400 bg-indigo-500/20 shadow-md shadow-indigo-500/20'
                  : 'border-slate-700 bg-slate-800/70 hover:border-slate-500'
              }`}
            >
              <div className="text-[10px] text-slate-400 font-mono">idx [{i}]</div>
              <div className="text-lg font-bold text-white my-0.5 font-mono">{val}</div>
              <div className="text-[10px] text-emerald-400 font-mono">0x{addr.toString(16).toUpperCase()} ({addr})</div>
            </button>
          );
        })}
      </div>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-300">
        Address(A[{Math.min(selected, values.length - 1)}]) = Base + (i × w) ={' '}
        <span className="text-amber-300">{baseAddr}</span> + (
        <span className="text-indigo-300">{Math.min(selected, values.length - 1)}</span> ×{' '}
        <span className="text-sky-300">{elemSize}</span>) ={' '}
        <span className="text-emerald-400 font-bold">
          {baseAddr + Math.min(selected, values.length - 1) * elemSize}
        </span>{' '}
        — O(1) direct calculation
      </div>
    </div>
  );
}

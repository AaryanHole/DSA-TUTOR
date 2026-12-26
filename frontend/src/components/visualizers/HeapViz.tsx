import { useState } from 'react';

function siftUp(arr: number[], isMin: boolean): number[] {
  const h = [...arr];
  let i = h.length - 1;
  while (i > 0) {
    const p = Math.floor((i - 1) / 2);
    const bad = isMin ? h[p] > h[i] : h[p] < h[i];
    if (!bad) break;
    [h[p], h[i]] = [h[i], h[p]];
    i = p;
  }
  return h;
}

function popRoot(arr: number[], isMin: boolean): { root: number | null; next: number[] } {
  if (!arr.length) return { root: null, next: [] };
  const h = [...arr];
  const root = h[0];
  const last = h.pop()!;
  if (h.length) {
    h[0] = last;
    let i = 0;
    while (true) {
      const l = 2 * i + 1;
      const r = 2 * i + 2;
      let best = i;
      if (l < h.length && (isMin ? h[l] < h[best] : h[l] > h[best])) best = l;
      if (r < h.length && (isMin ? h[r] < h[best] : h[r] > h[best])) best = r;
      if (best === i) break;
      [h[i], h[best]] = [h[best], h[i]];
      i = best;
    }
  }
  return { root, next: h };
}

export function HeapViz() {
  const [isMin, setIsMin] = useState(true);
  const [heap, setHeap] = useState<number[]>([10, 20, 15, 30, 40]);
  const [val, setVal] = useState('5');
  const [msg, setMsg] = useState('Min-Heap: root at index 0 is always the minimum.');

  const toggleMode = (minMode: boolean) => {
    setIsMin(minMode);
    let rebuilt: number[] = [];
    for (const x of heap) rebuilt = siftUp([...rebuilt, x], minMode);
    setHeap(rebuilt);
    setMsg(`Rebuilt as ${minMode ? 'Min-Heap' : 'Max-Heap'}.`);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        <button onClick={() => toggleMode(true)} className={`px-3 py-1.5 rounded-lg font-semibold ${isMin ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}>Min-Heap</button>
        <button onClick={() => toggleMode(false)} className={`px-3 py-1.5 rounded-lg font-semibold ${!isMin ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}>Max-Heap</button>
        <input value={val} onChange={(e) => setVal(e.target.value)} className="w-16 px-2 py-1.5 rounded bg-slate-800 border border-slate-700 font-mono" />
        <button
          onClick={() => {
            const n = Number(val);
            if (Number.isNaN(n)) return;
            setHeap((h) => siftUp([...h, n], isMin));
            setMsg(`Inserted ${n} and sifted up (O(log n)).`);
            setVal(String(Math.floor(Math.random() * 60) + 1));
          }}
          className="px-3 py-1.5 rounded bg-emerald-600 text-white font-semibold"
        >
          Push
        </button>
        <button
          onClick={() => {
            const res = popRoot(heap, isMin);
            if (res.root === null) return setMsg('Heap is empty.');
            setHeap(res.next);
            setMsg(`Extracted root ${res.root} and sifted down (O(log n)).`);
          }}
          className="px-3 py-1.5 rounded bg-rose-600/80 text-white font-semibold"
        >
          Extract Root
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {heap.map((v, i) => (
          <div
            key={i}
            className={`w-16 rounded-xl border p-2 text-center font-mono ${
              i === 0 ? 'bg-amber-500/20 border-amber-400 text-amber-200' : 'bg-slate-800 border-slate-700 text-slate-200'
            }`}
          >
            <div className="text-[10px] text-slate-400">idx {i}</div>
            <div className="font-bold text-base">{v}</div>
            <div className="text-[9px] text-slate-500">p:{i === 0 ? '-' : Math.floor((i - 1) / 2)}</div>
          </div>
        ))}
      </div>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">{msg}</div>
    </div>
  );
}

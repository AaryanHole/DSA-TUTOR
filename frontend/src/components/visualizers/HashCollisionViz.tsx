import { useMemo, useState } from 'react';

type Method = 'chaining' | 'linear' | 'quadratic' | 'double';

export function HashCollisionViz() {
  const [method, setMethod] = useState<Method>('linear');
  const [raw, setRaw] = useState('10, 17, 24, 31, 5');
  const m = 7;

  const keys = useMemo(
    () =>
      raw
        .split(',')
        .map((s) => Number(s.trim()))
        .filter((n) => !Number.isNaN(n) && n >= 0)
        .slice(0, m),
    [raw]
  );

  const table = useMemo(() => {
    if (method === 'chaining') {
      const b: number[][] = Array.from({ length: m }, () => []);
      for (const k of keys) b[k % m].push(k);
      return b;
    }
    const t: (number | null)[] = Array(m).fill(null);
    for (const k of keys) {
      const h1 = k % m;
      const h2 = 5 - (k % 5);
      for (let i = 0; i < m; i++) {
        const idx =
          method === 'linear' ? (h1 + i) % m : method === 'quadratic' ? (h1 + i * i) % m : (h1 + i * h2) % m;
        if (t[idx] === null) {
          t[idx] = k;
          break;
        }
      }
    }
    return t;
  }, [method, keys]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2 text-xs items-center">
        {(['chaining', 'linear', 'quadratic', 'double'] as Method[]).map((md) => (
          <button
            key={md}
            onClick={() => setMethod(md)}
            className={`px-3 py-1.5 rounded-lg capitalize font-semibold ${method === md ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            {md === 'double' ? 'Double Hash' : md}
          </button>
        ))}
        <label className="flex items-center gap-2 ml-auto text-slate-300">
          Keys (mod 7):
          <input value={raw} onChange={(e) => setRaw(e.target.value)} className="w-40 px-2 py-1 rounded bg-slate-800 border border-slate-700 font-mono text-white" />
        </label>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-7 gap-2">
        {table.map((slot, idx) => (
          <div key={idx} className="rounded-xl border border-slate-800 bg-slate-950 p-2.5 text-center font-mono">
            <div className="text-[10px] text-slate-400">slot {idx}</div>
            {Array.isArray(slot) ? (
              <div className="mt-1 space-y-1">
                {slot.length ? (
                  slot.map((v, i) => (
                    <div key={i} className="px-1.5 py-0.5 rounded bg-indigo-500/25 border border-indigo-400/50 text-xs text-white font-bold">
                      {v}
                    </div>
                  ))
                ) : (
                  <div className="text-slate-600 text-xs">—</div>
                )}
              </div>
            ) : (
              <div className={`mt-1 text-base font-bold ${slot !== null ? 'text-emerald-300' : 'text-slate-600'}`}>
                {slot ?? '—'}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

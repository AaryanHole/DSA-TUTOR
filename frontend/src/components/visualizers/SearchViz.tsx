import { useState } from 'react';

const DATA = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91];

interface Step {
  low?: number;
  high?: number;
  mid?: number;
  idx?: number;
  found?: boolean;
  msg: string;
}

function buildSteps(algo: 'linear' | 'binary', target: number): Step[] {
  const steps: Step[] = [];
  if (algo === 'linear') {
    for (let i = 0; i < DATA.length; i++) {
      if (DATA[i] === target) {
        steps.push({ idx: i, found: true, msg: `Index ${i}: ${DATA[i]} == ${target}. Found!` });
        return steps;
      }
      steps.push({ idx: i, msg: `Index ${i}: ${DATA[i]} != ${target}. Move right.` });
    }
    steps.push({ msg: `Reached end. ${target} not found (-1).` });
    return steps;
  }
  let low = 0;
  let high = DATA.length - 1;
  while (low <= high) {
    const mid = low + Math.floor((high - low) / 2);
    if (DATA[mid] === target) {
      steps.push({ low, high, mid, found: true, msg: `low=${low}, high=${high}, mid=${mid}: A[${mid}]=${DATA[mid]} == ${target}. Found!` });
      return steps;
    }
    if (target < DATA[mid]) {
      steps.push({ low, high, mid, msg: `low=${low}, high=${high}, mid=${mid}: ${target} < ${DATA[mid]} → discard right half (high=${mid - 1}).` });
      high = mid - 1;
    } else {
      steps.push({ low, high, mid, msg: `low=${low}, high=${high}, mid=${mid}: ${target} > ${DATA[mid]} → discard left half (low=${mid + 1}).` });
      low = mid + 1;
    }
  }
  steps.push({ msg: `low > high. ${target} not found (-1).` });
  return steps;
}

export function SearchViz() {
  const [algo, setAlgo] = useState<'linear' | 'binary'>('binary');
  const [target, setTarget] = useState(23);
  const [stepIdx, setStepIdx] = useState(0);

  const steps = buildSteps(algo, target);
  const cur = steps[Math.min(stepIdx, steps.length - 1)];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <button
          onClick={() => { setAlgo('binary'); setStepIdx(0); }}
          className={`px-3 py-1.5 rounded-lg font-semibold ${algo === 'binary' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
        >
          Binary Search
        </button>
        <button
          onClick={() => { setAlgo('linear'); setStepIdx(0); }}
          className={`px-3 py-1.5 rounded-lg font-semibold ${algo === 'linear' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
        >
          Linear Search
        </button>
        <label className="flex items-center gap-1.5 ml-2 text-slate-300">
          Target:
          <input
            type="number"
            value={target}
            onChange={(e) => { setTarget(Number(e.target.value)); setStepIdx(0); }}
            className="w-16 px-2 py-1 rounded bg-slate-800 border border-slate-700 font-mono"
          />
        </label>
        <button
          onClick={() => setStepIdx((s) => Math.max(0, s - 1))}
          className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700"
        >
          Prev
        </button>
        <button
          onClick={() => setStepIdx((s) => Math.min(steps.length - 1, s + 1))}
          className="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-semibold"
        >
          Next Step
        </button>
        <span className="text-slate-400 font-mono ml-auto">
          Step {Math.min(stepIdx, steps.length - 1) + 1} / {steps.length}
        </span>
      </div>

      <div className="flex flex-wrap gap-2">
        {DATA.map((v, i) => {
          const isMid = algo === 'binary' && cur.mid === i;
          const isLin = algo === 'linear' && cur.idx === i;
          const inRange = algo === 'binary' && cur.low !== undefined && cur.high !== undefined && i >= cur.low && i <= cur.high;
          const cls = (isMid || isLin) && cur.found
            ? 'bg-emerald-500/30 border-emerald-400 text-emerald-200 scale-105'
            : isMid || isLin
            ? 'bg-amber-500/25 border-amber-400 text-amber-200'
            : algo === 'binary' && cur.low !== undefined && !inRange
            ? 'bg-slate-900/50 border-slate-800 text-slate-600'
            : 'bg-slate-800 border-slate-700 text-slate-200';
          return (
            <div key={i} className={`w-12 rounded-xl border p-2 text-center font-mono transition ${cls}`}>
              <div className="text-[10px] opacity-60">{i}</div>
              <div className="font-bold text-sm">{v}</div>
            </div>
          );
        })}
      </div>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">
        {cur.msg}
      </div>
    </div>
  );
}

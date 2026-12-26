import { useMemo, useState } from 'react';

type Algo = 'bubble' | 'selection' | 'insertion' | 'merge' | 'quick';
interface Frame { arr: number[]; active: number[]; msg: string }

function recordSort(algo: Algo, init: number[]): Frame[] {
  const a = [...init];
  const frames: Frame[] = [{ arr: [...a], active: [], msg: `Initial array: [${a.join(', ')}]` }];

  if (algo === 'bubble') {
    for (let i = 0; i < a.length - 1; i++) {
      let swapped = false;
      for (let j = 0; j < a.length - 1 - i; j++) {
        frames.push({ arr: [...a], active: [j, j + 1], msg: `Compare A[${j}]=${a[j]} and A[${j + 1}]=${a[j + 1]}` });
        if (a[j] > a[j + 1]) {
          [a[j], a[j + 1]] = [a[j + 1], a[j]];
          swapped = true;
          frames.push({ arr: [...a], active: [j, j + 1], msg: `Swapped → [${a.join(', ')}]` });
        }
      }
      if (!swapped) {
        frames.push({ arr: [...a], active: [], msg: 'No swaps in pass — early exit!' });
        break;
      }
    }
  } else if (algo === 'selection') {
    for (let i = 0; i < a.length - 1; i++) {
      let m = i;
      for (let j = i + 1; j < a.length; j++) {
        if (a[j] < a[m]) m = j;
      }
      if (m !== i) [a[i], a[m]] = [a[m], a[i]];
      frames.push({ arr: [...a], active: [i, m], msg: `Pass ${i + 1}: placed min ${a[i]} at index ${i}` });
    }
  } else if (algo === 'insertion') {
    for (let i = 1; i < a.length; i++) {
      const key = a[i];
      let j = i - 1;
      while (j >= 0 && a[j] > key) {
        a[j + 1] = a[j];
        j--;
      }
      a[j + 1] = key;
      frames.push({ arr: [...a], active: [j + 1], msg: `Inserted key=${key} at index ${j + 1}` });
    }
  } else if (algo === 'merge') {
    const ms = (l: number, r: number) => {
      if (l >= r) return;
      const m = l + Math.floor((r - l) / 2);
      ms(l, m);
      ms(m + 1, r);
      const L = a.slice(l, m + 1);
      const R = a.slice(m + 1, r + 1);
      let i = 0, j = 0, k = l;
      while (i < L.length && j < R.length) a[k++] = L[i] <= R[j] ? L[i++] : R[j++];
      while (i < L.length) a[k++] = L[i++];
      while (j < R.length) a[k++] = R[j++];
      frames.push({ arr: [...a], active: Array.from({ length: r - l + 1 }, (_, x) => l + x), msg: `Merged [${l}..${r}] → [${a.slice(l, r + 1).join(', ')}]` });
    };
    ms(0, a.length - 1);
  } else {
    const qs = (low: number, high: number) => {
      if (low >= high) return;
      const pivot = a[high];
      let i = low - 1;
      for (let j = low; j < high; j++) {
        if (a[j] <= pivot) {
          i++;
          [a[i], a[j]] = [a[j], a[i]];
        }
      }
      [a[i + 1], a[high]] = [a[high], a[i + 1]];
      const p = i + 1;
      frames.push({ arr: [...a], active: [p], msg: `Partition pivot=${pivot} landed at index ${p}` });
      qs(low, p - 1);
      qs(p + 1, high);
    };
    qs(0, a.length - 1);
  }

  frames.push({ arr: [...a], active: [], msg: `Sorted: [${a.join(', ')}]` });
  return frames;
}

const DEFAULT = [38, 12, 43, 3, 27, 19, 8];

export function SortViz() {
  const [algo, setAlgo] = useState<Algo>('merge');
  const [input, setInput] = useState(DEFAULT);
  const [idx, setIdx] = useState(0);

  const frames = useMemo(() => recordSort(algo, input), [algo, input]);
  const cur = frames[Math.min(idx, frames.length - 1)];
  const maxVal = Math.max(...input, 1);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2 text-xs items-center">
        {(['bubble', 'selection', 'insertion', 'merge', 'quick'] as Algo[]).map((k) => (
          <button
            key={k}
            onClick={() => { setAlgo(k); setIdx(0); }}
            className={`px-3 py-1.5 rounded-lg capitalize font-semibold ${algo === k ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            {k}
          </button>
        ))}
        <button
          onClick={() => {
            setInput(Array.from({ length: 7 }, () => Math.floor(Math.random() * 48) + 4));
            setIdx(0);
          }}
          className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 ml-auto"
        >
          Shuffle
        </button>
        <button onClick={() => setIdx((i) => Math.max(0, i - 1))} className="px-2.5 py-1.5 rounded-lg bg-slate-800 border border-slate-700">Prev</button>
        <button onClick={() => setIdx((i) => Math.min(frames.length - 1, i + 1))} className="px-2.5 py-1.5 rounded-lg bg-emerald-600 text-white font-semibold">Next</button>
      </div>

      <div className="h-44 flex items-end justify-center gap-3 px-4 py-3 rounded-xl bg-slate-950 border border-slate-800">
        {cur.arr.map((val, i) => {
          const isAct = cur.active.includes(i);
          const pct = Math.max(12, Math.round((val / maxVal) * 100));
          return (
            <div key={i} className="flex flex-col items-center gap-1 flex-1 max-w-[54px] h-full justify-end">
              <span className="text-[11px] font-mono text-slate-300">{val}</span>
              <div
                style={{ height: `${pct}%` }}
                className={`w-full rounded-t-lg transition-all duration-200 ${
                  isAct ? 'bg-amber-400 shadow-lg shadow-amber-400/20' : 'bg-indigo-500/80'
                }`}
              />
              <span className="text-[10px] font-mono text-slate-500">{i}</span>
            </div>
          );
        })}
      </div>

      <div className="flex justify-between text-xs font-mono text-indigo-200 bg-slate-950 border border-slate-800 px-3 py-2 rounded-xl">
        <span>{cur.msg}</span>
        <span className="text-slate-400">Step {Math.min(idx, frames.length - 1) + 1}/{frames.length}</span>
      </div>
    </div>
  );
}

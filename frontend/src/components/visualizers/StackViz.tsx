import { useState } from 'react';

const CAP = 6;

export function StackViz() {
  const [stack, setStack] = useState<number[]>([10, 20, 30]);
  const [val, setVal] = useState('40');
  const [log, setLog] = useState('Ready — LIFO stack (capacity 6).');

  const push = () => {
    const n = Number(val);
    if (Number.isNaN(n)) return;
    if (stack.length >= CAP) return setLog('STACK OVERFLOW: stack is full (top == capacity - 1).');
    setStack((s) => [...s, n]);
    setLog(`push(${n}) → top is now ${stack.length}`);
    setVal(String(n + 10));
  };

  const pop = () => {
    if (stack.length === 0) return setLog('STACK UNDERFLOW: stack is empty (top == -1).');
    const top = stack[stack.length - 1];
    setStack((s) => s.slice(0, -1));
    setLog(`pop() → returned ${top}`);
  };

  const peek = () => {
    if (stack.length === 0) return setLog('STACK UNDERFLOW: nothing to peek.');
    setLog(`peek() → top element is ${stack[stack.length - 1]}`);
  };

  return (
    <div className="grid sm:grid-cols-2 gap-4 items-start">
      <div className="space-y-3">
        <div className="flex gap-2">
          <input value={val} onChange={(e) => setVal(e.target.value)} className="w-20 px-2.5 py-1.5 rounded-lg bg-slate-800 border border-slate-700 font-mono text-sm" />
          <button onClick={push} className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white">Push</button>
          <button onClick={pop} className="px-3 py-1.5 rounded-lg bg-rose-600/80 hover:bg-rose-500 text-xs font-semibold text-white">Pop</button>
          <button onClick={peek} className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 border border-slate-700">Peek</button>
        </div>
        <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-amber-300">{log}</div>
        <div className="text-xs text-slate-400 font-mono">top = {stack.length - 1} | size = {stack.length} / {CAP}</div>
      </div>

      <div className="flex flex-col-reverse gap-1.5 p-3 rounded-xl bg-slate-950 border border-slate-800 min-h-[210px] items-center">
        {Array.from({ length: CAP }).map((_, i) => {
          const item = stack[i];
          const isTop = i === stack.length - 1;
          return (
            <div
              key={i}
              className={`w-44 h-8 rounded-lg border flex items-center justify-between px-3 font-mono text-xs transition ${
                item !== undefined
                  ? isTop
                    ? 'bg-indigo-500/30 border-indigo-400 text-white font-bold'
                    : 'bg-slate-800 border-slate-700 text-slate-200'
                  : 'bg-slate-900/40 border-dashed border-slate-800 text-slate-600'
              }`}
            >
              <span>[{i}]</span>
              <span>{item !== undefined ? item : 'empty'}</span>
              <span>{isTop ? '← TOP' : ''}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

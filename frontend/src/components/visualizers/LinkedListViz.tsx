import { useState } from 'react';
import { ArrowRight } from 'lucide-react';

export function LinkedListViz() {
  const [nodes, setNodes] = useState([10, 20, 30, 40]);
  const [val, setVal] = useState('25');
  const [msg, setMsg] = useState('Singly linked list — head points to the first node.');

  const insertHead = () => {
    const n = Number(val);
    if (Number.isNaN(n)) return;
    setNodes((a) => [n, ...a]);
    setMsg(`O(1) insertHead(${n}): newNode.next = head; head = newNode.`);
  };

  const insertTail = () => {
    const n = Number(val);
    if (Number.isNaN(n)) return;
    setNodes((a) => [...a, n]);
    setMsg(`insertTail(${n}): tail.next = newNode.`);
  };

  const deleteVal = () => {
    const n = Number(val);
    const idx = nodes.indexOf(n);
    if (idx === -1) return setMsg(`Value ${n} not found in list.`);
    setNodes((a) => a.filter((_, i) => i !== idx));
    setMsg(`delete(${n}): bypassed node at position ${idx} and reclaimed memory.`);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        <input value={val} onChange={(e) => setVal(e.target.value)} className="w-20 px-2 py-1.5 rounded-lg bg-slate-800 border border-slate-700 font-mono" />
        <button onClick={insertHead} className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white font-semibold">Insert Head</button>
        <button onClick={insertTail} className="px-3 py-1.5 rounded-lg bg-sky-600 text-white font-semibold">Insert Tail</button>
        <button onClick={deleteVal} className="px-3 py-1.5 rounded-lg bg-rose-600/80 text-white font-semibold">Delete Value</button>
      </div>

      <div className="flex flex-wrap items-center gap-2 p-4 rounded-xl bg-slate-950 border border-slate-800 min-h-[82px]">
        <span className="text-[11px] font-mono text-emerald-400 font-bold mr-1">HEAD →</span>
        {nodes.map((v, i) => (
          <div key={`${v}-${i}`} className="flex items-center gap-1.5">
            <div className="flex rounded-lg overflow-hidden border border-indigo-400/60 font-mono text-sm">
              <span className="px-3 py-1.5 bg-indigo-500/20 text-white font-bold">{v}</span>
              <span className="px-2 py-1.5 bg-slate-900 text-slate-400 text-xs flex items-center">next</span>
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500" />
          </div>
        ))}
        <span className="px-2.5 py-1 rounded bg-slate-800 text-slate-400 font-mono text-xs">NULL</span>
      </div>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">{msg}</div>
    </div>
  );
}

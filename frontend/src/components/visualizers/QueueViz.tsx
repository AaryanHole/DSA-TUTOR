import { useState } from 'react';

const CAP = 6;

export function QueueViz() {
  const [buf, setBuf] = useState<(number | null)[]>([10, 20, 30, null, null, null]);
  const [front, setFront] = useState(0);
  const [rear, setRear] = useState(3);
  const [size, setSize] = useState(3);
  const [nextVal, setNextVal] = useState(40);
  const [msg, setMsg] = useState('Circular Queue ready (modulo wrap-around, capacity 6).');

  const enqueue = () => {
    if (size === CAP) return setMsg('QUEUE OVERFLOW: size == capacity (6).');
    const copy = [...buf];
    copy[rear] = nextVal;
    setBuf(copy);
    setMsg(`enqueue(${nextVal}) at slot [${rear}] → rear = (${rear}+1)%${CAP} = ${(rear + 1) % CAP}`);
    setRear((rear + 1) % CAP);
    setSize(size + 1);
    setNextVal(nextVal + 10);
  };

  const dequeue = () => {
    if (size === 0) return setMsg('QUEUE UNDERFLOW: size == 0.');
    const removed = buf[front];
    const copy = [...buf];
    copy[front] = null;
    setBuf(copy);
    setMsg(`dequeue() removed ${removed} from slot [${front}] → front = (${front}+1)%${CAP} = ${(front + 1) % CAP}`);
    setFront((front + 1) % CAP);
    setSize(size - 1);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2 items-center text-xs">
        <button onClick={enqueue} className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold">
          Enqueue {nextVal}
        </button>
        <button onClick={dequeue} className="px-3 py-1.5 rounded-lg bg-rose-600/80 hover:bg-rose-500 text-white font-semibold">
          Dequeue
        </button>
        <span className="font-mono text-slate-400 ml-auto">
          front={front} | rear={rear} | size={size}/{CAP}
        </span>
      </div>

      <div className="grid grid-cols-3 sm:grid-cols-6 gap-2">
        {buf.map((val, i) => {
          const isF = i === front && size > 0;
          const isR = i === rear;
          return (
            <div
              key={i}
              className={`rounded-xl border p-3 text-center font-mono transition ${
                val !== null
                  ? 'bg-indigo-500/20 border-indigo-400/60 text-white'
                  : 'bg-slate-900 border-dashed border-slate-800 text-slate-600'
              }`}
            >
              <div className="text-[10px] text-slate-400">[{i}]</div>
              <div className="text-lg font-bold my-0.5">{val ?? '—'}</div>
              <div className="text-[9px] space-x-1">
                {isF && <span className="text-emerald-300 font-bold">F</span>}
                {isR && <span className="text-amber-300 font-bold">R</span>}
              </div>
            </div>
          );
        })}
      </div>

      <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-200">{msg}</div>
    </div>
  );
}

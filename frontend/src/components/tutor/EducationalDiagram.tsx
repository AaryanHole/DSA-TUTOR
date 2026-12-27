/**
 * Native, safe, mathematically accurate SVG educational diagrams for DSA Mentor AI Tutor.
 * Driven strictly by validated JSON visual_data — never executes model HTML/JS.
 */
export function EducationalDiagram({ visualData }: { visualData: Record<string, unknown> }) {
  const kind = String(visualData.kind || '');

  if (kind === 'asymptotic_curves') {
    return (
      <svg viewBox="0 0 460 220" className="w-full max-w-xl mx-auto rounded-xl bg-slate-950 border border-slate-800">
        {/* Axes */}
        <line x1="48" y1="185" x2="430" y2="185" stroke="#64748b" strokeWidth="1.5" />
        <line x1="48" y1="185" x2="48" y2="20" stroke="#64748b" strokeWidth="1.5" />
        <text x="435" y="189" fill="#94a3b8" fontSize="11" fontFamily="JetBrains Mono">n</text>
        <text x="20" y="28" fill="#94a3b8" fontSize="11" fontFamily="JetBrains Mono">T(n)</text>
        {/* Threshold n0 */}
        <line x1="165" y1="185" x2="165" y2="30" stroke="#475569" strokeDasharray="4 4" strokeWidth="1" />
        <text x="159" y="201" fill="#fde68a" fontSize="11" fontFamily="JetBrains Mono">n₀</text>
        {/* c2*g(n) upper bound (Big-O) */}
        <path d="M 48 165 Q 200 115 415 35" fill="none" stroke="#f59e0b" strokeWidth="2.5" />
        <text x="315" y="45" fill="#fbbf24" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">c₂·g(n)  [Big-O]</text>
        {/* f(n) actual */}
        <path d="M 48 175 C 120 120, 210 130, 415 72" fill="none" stroke="#818cf8" strokeWidth="2.5" />
        <text x="330" y="96" fill="#a5b4fc" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">f(n)  [Big-Θ]</text>
        {/* c1*g(n) lower bound (Big-Omega) */}
        <path d="M 48 180 Q 220 155 415 112" fill="none" stroke="#34d399" strokeWidth="2.5" />
        <text x="312" y="136" fill="#6ee7b7" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">c₁·g(n)  [Big-Ω]</text>
      </svg>
    );
  }

  if (kind === 'recursion_call_stack') {
    const frames = [
      { label: 'factorial(4)', call: '4 × fact(3)', ret: '→ 24', color: '#4f46e5' },
      { label: 'factorial(3)', call: '3 × fact(2)', ret: '→ 6', color: '#0284c7' },
      { label: 'factorial(2)', call: '2 × fact(1)', ret: '→ 2', color: '#0d9488' },
      { label: 'factorial(1)', call: 'base case', ret: '→ 1', color: '#059669' },
    ];
    return (
      <svg viewBox="0 0 460 215" className="w-full max-w-xl mx-auto rounded-xl bg-slate-950 border border-slate-800">
        <text x="70" y="24" fill="#94a3b8" fontSize="11" fontWeight="bold">PUSH (Winding ↓)</text>
        <text x="315" y="24" fill="#6ee7b7" fontSize="11" fontWeight="bold">POP (Unwinding ↑)</text>
        {frames.map((f, i) => {
          const y = 38 + i * 40;
          return (
            <g key={f.label}>
              <rect x="85" y={y} width="265" height="32" rx="7" fill={f.color} fillOpacity="0.22" stroke={f.color} strokeWidth="1.5" />
              <text x="100" y={y + 20} fill="#f8fafc" fontSize="12" fontWeight="bold" fontFamily="JetBrains Mono">{f.label}</text>
              <text x="205" y={y + 20} fill="#cbd5e1" fontSize="11" fontFamily="JetBrains Mono">{f.call}</text>
              <text x="362" y={y + 20} fill="#6ee7b7" fontSize="12" fontWeight="bold" fontFamily="JetBrains Mono">{f.ret}</text>
              {i < frames.length - 1 && <line x1="65" y1={y + 16} x2="65" y2={y + 52} stroke="#818cf8" strokeWidth="1.5" />}
            </g>
          );
        })}
        <text x="220" y="205" textAnchor="middle" fill="#64748b" fontSize="10" fontFamily="JetBrains Mono">Peak Stack Space = O(n) frames</text>
      </svg>
    );
  }

  if (kind === 'binary_search_trace') {
    const arr = (visualData.array as number[]) || [10, 20, 30, 40, 50, 60, 70];
    const steps = (visualData.steps as { low: number; mid: number; high: number; found?: boolean; note: string }[]) || [];
    return (
      <div className="space-y-3 rounded-xl bg-slate-950 border border-slate-800 p-4">
        {steps.map((st, sIdx) => (
          <div key={sIdx} className="space-y-1.5">
            <div className="flex flex-wrap items-center justify-between text-[11px] font-mono">
              <span className="text-indigo-300 font-bold">Step {sIdx + 1}: low={st.low}, mid={st.mid}, high={st.high}</span>
              <span className={st.found ? 'text-emerald-300 font-bold' : 'text-amber-200'}>{st.note}</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {arr.map((v, i) => {
                const isMid = i === st.mid;
                const inRange = i >= st.low && i <= st.high;
                return (
                  <div
                    key={i}
                    className={`w-12 py-1.5 rounded-lg border text-center font-mono text-xs ${
                      isMid && st.found
                        ? 'bg-emerald-500/30 border-emerald-400 text-emerald-100 font-bold'
                        : isMid
                        ? 'bg-amber-500/25 border-amber-400 text-amber-100 font-bold'
                        : inRange
                        ? 'bg-slate-800 border-slate-600 text-slate-200'
                        : 'bg-slate-900/40 border-slate-800 text-slate-600 line-through'
                    }`}
                  >
                    <div className="text-[9px] opacity-60">{i}</div>
                    <div>{v}</div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (kind === 'bubble_sort_trace') {
    const passes = (visualData.passes as { label: string; arr: number[]; active: number[]; note: string }[]) || [];
    return (
      <div className="space-y-2.5 rounded-xl bg-slate-950 border border-slate-800 p-4">
        {passes.map((p, idx) => (
          <div key={idx} className="flex flex-wrap items-center gap-3 text-xs font-mono">
            <span className="w-24 text-slate-400">{p.label}</span>
            <div className="flex gap-1.5">
              {p.arr.map((v, i) => (
                <span
                  key={i}
                  className={`w-9 h-8 rounded-lg flex items-center justify-center border font-bold ${
                    p.active.includes(i) ? 'bg-amber-500/25 border-amber-400 text-amber-100' : 'bg-slate-800 border-slate-700 text-slate-200'
                  }`}
                >
                  {v}
                </span>
              ))}
            </div>
            <span className="text-[11px] text-indigo-300">{p.note}</span>
          </div>
        ))}
      </div>
    );
  }

  if (kind === 'sparse_matrix') {
    const matrix = (visualData.matrix as number[][]) || [[0, 0, 5, 0], [0, 8, 0, 0], [3, 0, 0, 0], [0, 0, 0, 9]];
    const triplets: { r: number; c: number; v: number }[] = [];
    matrix.forEach((row, r) => row.forEach((v, c) => v !== 0 && triplets.push({ r, c, v })));
    return (
      <div className="grid sm:grid-cols-2 gap-4 rounded-xl bg-slate-950 border border-slate-800 p-4 items-center">
        <div>
          <div className="text-[11px] font-bold text-slate-400 mb-2">Dense 4×4 Matrix (12 zeros)</div>
          <div className="grid grid-cols-4 gap-1 max-w-[180px] font-mono text-xs">
            {matrix.flatMap((row, r) =>
              row.map((v, c) => (
                <div key={`${r}-${c}`} className={`h-9 rounded flex items-center justify-center border ${v ? 'bg-indigo-500/25 border-indigo-400 text-white font-bold' : 'bg-slate-900 border-slate-800 text-slate-600'}`}>
                  {v}
                </div>
              ))
            )}
          </div>
        </div>
        <div>
          <div className="text-[11px] font-bold text-emerald-300 mb-2">→ Triplet (COO) Table</div>
          <table className="w-full text-xs font-mono border border-slate-800">
            <thead className="bg-slate-900 text-slate-400">
              <tr><th className="py-1 px-2 text-left">row</th><th className="py-1 px-2 text-left">col</th><th className="py-1 px-2 text-left">val</th></tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              <tr className="text-amber-300"><td className="px-2 py-1">{matrix.length}</td><td className="px-2 py-1">{matrix[0].length}</td><td className="px-2 py-1">{triplets.length} (hdr)</td></tr>
              {triplets.map((t, i) => (
                <tr key={i} className="text-slate-200"><td className="px-2 py-1">{t.r}</td><td className="px-2 py-1">{t.c}</td><td className="px-2 py-1 text-indigo-300 font-bold">{t.v}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  if (kind === 'infix_postfix_flow') {
    const steps = (visualData.steps as { token: string; stack: string; out: string }[]) || [];
    return (
      <div className="rounded-xl bg-slate-950 border border-slate-800 overflow-x-auto">
        <table className="w-full text-xs font-mono">
          <thead className="bg-slate-900 text-slate-400 border-b border-slate-800">
            <tr><th className="px-3 py-2 text-left">Token</th><th className="px-3 py-2 text-left">Operator Stack</th><th className="px-3 py-2 text-left">Postfix Output</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {steps.map((s, i) => (
              <tr key={i}><td className="px-3 py-1.5 text-amber-300 font-bold">{s.token}</td><td className="px-3 py-1.5 text-sky-300">{s.stack}</td><td className="px-3 py-1.5 text-emerald-300">{s.out}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  if (kind === 'circular_queue_diagram') {
    const slots = (visualData.slots as (number | null)[]) || [40, 50, null, 10, 20, 30];
    const front = Number(visualData.front ?? 3);
    const rear = Number(visualData.rear ?? 2);
    return (
      <div className="rounded-xl bg-slate-950 border border-slate-800 p-4">
        <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 font-mono text-xs">
          {slots.map((v, i) => (
            <div key={i} className={`rounded-xl border p-2.5 text-center ${v !== null ? 'bg-indigo-500/20 border-indigo-400/60 text-white' : 'bg-slate-900 border-dashed border-slate-800 text-slate-600'}`}>
              <div className="text-[10px] text-slate-400">[{i}]</div>
              <div className="text-base font-bold my-0.5">{v ?? '—'}</div>
              <div className="text-[9px]">
                {i === front && <span className="text-emerald-300 font-bold">FRONT</span>}
                {i === rear && <span className="text-amber-300 font-bold">REAR</span>}
              </div>
            </div>
          ))}
        </div>
        <div className="text-[10px] font-mono text-slate-400 mt-3 text-center">
          Wrap-around rule: next = (index + 1) % {slots.length}
        </div>
      </div>
    );
  }

  if (kind === 'linked_list_diagram') {
    const vals = (visualData.values as number[]) || [10, 20, 30];
    const variant = String(visualData.variant || 'singly');
    return (
      <div className="space-y-3 rounded-xl bg-slate-950 border border-slate-800 p-4 overflow-x-auto">
        {(variant === 'singly' || variant === 'both') && (
          <div className="flex items-center gap-2 font-mono text-xs whitespace-nowrap">
            <span className="text-emerald-400 font-bold">SLL HEAD →</span>
            {vals.map((v, i) => (
              <div key={i} className="flex items-center gap-1.5">
                <span className="inline-flex rounded-lg overflow-hidden border border-indigo-400/60">
                  <span className="px-2.5 py-1 bg-indigo-500/20 text-white font-bold">{v}</span>
                  <span className="px-2 py-1 bg-slate-900 text-slate-400">next</span>
                </span>
                <span className="text-slate-500">→</span>
              </div>
            ))}
            <span className="px-2 py-1 rounded bg-slate-800 text-slate-400">NULL</span>
          </div>
        )}
        {(variant === 'doubly' || variant === 'both') && (
          <div className="flex items-center gap-2 font-mono text-xs whitespace-nowrap">
            <span className="text-cyan-400 font-bold">DLL NULL ⇄</span>
            {vals.map((v, i) => (
              <div key={i} className="flex items-center gap-1.5">
                <span className="inline-flex rounded-lg overflow-hidden border border-cyan-400/60">
                  <span className="px-1.5 py-1 bg-slate-900 text-slate-400">prev</span>
                  <span className="px-2.5 py-1 bg-cyan-500/20 text-white font-bold">{v}</span>
                  <span className="px-1.5 py-1 bg-slate-900 text-slate-400">next</span>
                </span>
                <span className="text-slate-500">⇄</span>
              </div>
            ))}
            <span className="px-2 py-1 rounded bg-slate-800 text-slate-400">NULL</span>
          </div>
        )}
      </div>
    );
  }

  if (kind === 'avl_rotation_diagram') {
    return (
      <svg viewBox="0 0 460 175" className="w-full max-w-xl mx-auto rounded-xl bg-slate-950 border border-slate-800">
        {/* Before */}
        <text x="90" y="20" textAnchor="middle" fill="#fda4af" fontSize="11" fontWeight="bold">RR Imbalanced (BF=-2)</text>
        <line x1="65" y1="50" x2="105" y2="95" stroke="#475569" strokeWidth="2" />
        <line x1="105" y1="95" x2="145" y2="140" stroke="#475569" strokeWidth="2" />
        {[{ k: 10, x: 65, y: 50, bf: '-2', bad: true }, { k: 20, x: 105, y: 95, bf: '-1' }, { k: 30, x: 145, y: 140, bf: '0' }].map((n) => (
          <g key={n.k}>
            <circle cx={n.x} cy={n.y} r="17" fill={n.bad ? '#e11d48' : '#334155'} stroke="#cbd5e1" strokeWidth="1.5" />
            <text x={n.x} y={n.y + 4} textAnchor="middle" fill="#fff" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">{n.k}</text>
            <text x={n.x + 22} y={n.y - 8} fill={n.bad ? '#fda4af' : '#94a3b8'} fontSize="9" fontFamily="JetBrains Mono">BF={n.bf}</text>
          </g>
        ))}
        {/* Arrow */}
        <text x="230" y="88" textAnchor="middle" fill="#fde68a" fontSize="11" fontWeight="bold">Left Rotate(10)</text>
        <line x1="190" y1="98" x2="265" y2="98" stroke="#fde68a" strokeWidth="2" />
        <polygon points="265,93 275,98 265,103" fill="#fde68a" />
        {/* After */}
        <text x="360" y="20" textAnchor="middle" fill="#6ee7b7" fontSize="11" fontWeight="bold">Balanced (all BF=0)</text>
        <line x1="360" y1="65" x2="310" y2="130" stroke="#475569" strokeWidth="2" />
        <line x1="360" y1="65" x2="410" y2="130" stroke="#475569" strokeWidth="2" />
        {[{ k: 20, x: 360, y: 65 }, { k: 10, x: 310, y: 130 }, { k: 30, x: 410, y: 130 }].map((n) => (
          <g key={n.k}>
            <circle cx={n.x} cy={n.y} r="17" fill="#059669" stroke="#a7f3d0" strokeWidth="1.5" />
            <text x={n.x} y={n.y + 4} textAnchor="middle" fill="#fff" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">{n.k}</text>
          </g>
        ))}
      </svg>
    );
  }

  if (kind === 'tree_traversal_diagram') {
    return (
      <div className="grid sm:grid-cols-2 gap-4 items-center rounded-xl bg-slate-950 border border-slate-800 p-4">
        <svg viewBox="0 0 240 160" className="w-full max-w-[240px] mx-auto">
          <line x1="120" y1="30" x2="65" y2="85" stroke="#475569" strokeWidth="2" />
          <line x1="120" y1="30" x2="175" y2="85" stroke="#475569" strokeWidth="2" />
          <line x1="65" y1="85" x2="35" y2="135" stroke="#475569" strokeWidth="2" />
          <line x1="65" y1="85" x2="95" y2="135" stroke="#475569" strokeWidth="2" />
          {[{ k: 4, x: 120, y: 30 }, { k: 2, x: 65, y: 85 }, { k: 5, x: 175, y: 85 }, { k: 1, x: 35, y: 135 }, { k: 3, x: 95, y: 135 }].map((n) => (
            <g key={n.k}>
              <circle cx={n.x} cy={n.y} r="16" fill="#4f46e5" stroke="#a5b4fc" strokeWidth="1.5" />
              <text x={n.x} y={n.y + 4} textAnchor="middle" fill="#fff" fontSize="12" fontWeight="bold" fontFamily="JetBrains Mono">{n.k}</text>
            </g>
          ))}
        </svg>
        <div className="space-y-2 text-xs font-mono">
          <div className="p-2 rounded-lg bg-slate-900 border border-slate-800"><span className="text-emerald-300 font-bold">Inorder (L-Root-R):</span> 1 → 2 → 3 → 4 → 5</div>
          <div className="p-2 rounded-lg bg-slate-900 border border-slate-800"><span className="text-sky-300 font-bold">Preorder (Root-L-R):</span> 4 → 2 → 1 → 3 → 5</div>
          <div className="p-2 rounded-lg bg-slate-900 border border-slate-800"><span className="text-amber-300 font-bold">Postorder (L-R-Root):</span> 1 → 3 → 2 → 5 → 4</div>
        </div>
      </div>
    );
  }

  if (kind === 'graph_repr_diagram') {
    return (
      <div className="grid sm:grid-cols-2 gap-4 rounded-xl bg-slate-950 border border-slate-800 p-4 text-xs font-mono">
        <div>
          <div className="text-indigo-300 font-bold mb-2">Adjacency Matrix O(V²)</div>
          <table className="w-full text-center border border-slate-800">
            <thead className="bg-slate-900 text-slate-400"><tr><th /><th>0</th><th>1</th><th>2</th><th>3</th></tr></thead>
            <tbody className="divide-y divide-slate-800">
              {[[0,1,1,0],[1,0,0,1],[1,0,0,1],[0,1,1,0]].map((row, i) => (
                <tr key={i}><td className="text-slate-400 font-bold">{i}</td>{row.map((v, j) => <td key={j} className={v ? 'text-emerald-300 font-bold' : 'text-slate-600'}>{v}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <div className="text-amber-300 font-bold mb-2">Adjacency List O(V + E)</div>
          <div className="space-y-1.5">
            {['0 → [1, 2]', '1 → [0, 3]', '2 → [0, 3]', '3 → [1, 2]'].map((line) => (
              <div key={line} className="px-2.5 py-1 rounded bg-slate-900 border border-slate-800 text-slate-200">{line}</div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (kind === 'graph_traversal_diagram') {
    return (
      <div className="grid sm:grid-cols-2 gap-4 rounded-xl bg-slate-950 border border-slate-800 p-4 items-center">
        <svg viewBox="0 0 260 155" className="w-full max-w-[260px] mx-auto">
          {[[130,25,65,80],[130,25,195,80],[65,80,35,130],[65,80,100,130],[195,80,195,130]].map(([x1,y1,x2,y2],i)=>(
            <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#475569" strokeWidth="2" />
          ))}
          {[{id:0,x:130,y:25},{id:1,x:65,y:80},{id:2,x:195,y:80},{id:3,x:35,y:130},{id:4,x:100,y:130},{id:5,x:195,y:130}].map((n)=>(
            <g key={n.id}>
              <circle cx={n.x} cy={n.y} r="15" fill="#0284c7" stroke="#7dd3fc" strokeWidth="1.5" />
              <text x={n.x} y={n.y+4} textAnchor="middle" fill="#fff" fontSize="11" fontWeight="bold" fontFamily="JetBrains Mono">{n.id}</text>
            </g>
          ))}
        </svg>
        <div className="space-y-2 text-xs font-mono">
          <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800"><span className="text-emerald-300 font-bold">BFS (FIFO Queue):</span><br />0 → 1 → 2 → 3 → 4 → 5</div>
          <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800"><span className="text-amber-300 font-bold">DFS (Stack / Rec):</span><br />0 → 1 → 3 → 4 → 2 → 5</div>
        </div>
      </div>
    );
  }

  if (kind === 'hash_collision_diagram') {
    return (
      <div className="grid sm:grid-cols-2 gap-4 rounded-xl bg-slate-950 border border-slate-800 p-4 text-xs font-mono">
        <div className="space-y-1.5">
          <div className="text-indigo-300 font-bold">Separate Chaining (mod 10)</div>
          <div className="p-2 rounded bg-slate-900 border border-slate-800">bucket [2] → <span className="text-emerald-300">12 → 22 → 32</span></div>
          <div className="text-[11px] text-slate-400">Each colliding key appends to the bucket list.</div>
        </div>
        <div className="space-y-1.5">
          <div className="text-amber-300 font-bold">Linear Probing (mod 10)</div>
          <div className="flex gap-1.5">
            {[{ i: 2, v: 12 }, { i: 3, v: 22 }, { i: 4, v: 32 }].map((s) => (
              <div key={s.i} className="flex-1 p-1.5 rounded bg-slate-900 border border-slate-700 text-center">
                <div className="text-[9px] text-slate-400">[{s.i}]</div>
                <div className="text-amber-200 font-bold">{s.v}</div>
              </div>
            ))}
          </div>
          <div className="text-[11px] text-slate-400">Steps +1 mod m until finding an empty slot.</div>
        </div>
      </div>
    );
  }

  if (kind === 'array_memory') {
    const vals = (visualData.values as number[]) || [12, 27, 34, 48, 55];
    const base = Number(visualData.base ?? 1000);
    const stride = Number(visualData.stride ?? 4);
    return (
      <div className="flex flex-wrap gap-2 rounded-xl bg-slate-950 border border-slate-800 p-4 font-mono text-xs">
        {vals.map((v, i) => (
          <div key={i} className="min-w-[68px] rounded-xl border border-indigo-400/50 bg-indigo-500/15 p-2 text-center">
            <div className="text-[10px] text-slate-400">idx {i}</div>
            <div className="text-base font-bold text-white">{v}</div>
            <div className="text-[9px] text-emerald-300">{base + i * stride}</div>
          </div>
        ))}
      </div>
    );
  }

  if (kind === 'stack_diagram') {
    const vals = (visualData.values as number[]) || [10, 20, 30];
    return (
      <div className="flex flex-col-reverse gap-1.5 items-center rounded-xl bg-slate-950 border border-slate-800 p-4 font-mono text-xs">
        {vals.map((v, i) => (
          <div key={i} className={`w-44 py-1.5 px-3 rounded-lg border flex justify-between ${i === vals.length - 1 ? 'bg-indigo-500/30 border-indigo-400 text-white font-bold' : 'bg-slate-800 border-slate-700 text-slate-200'}`}>
            <span>[{i}]</span><span>{v}</span><span>{i === vals.length - 1 ? '← TOP' : ''}</span>
          </div>
        ))}
      </div>
    );
  }

  if (kind === 'flowchart') {
    const nodes = (visualData.nodes as string[]) || ['Input', 'Process', 'Output'];
    return (
      <div className="flex flex-wrap items-center justify-center gap-2 rounded-xl bg-slate-950 border border-slate-800 p-4 text-xs font-medium">
        {nodes.map((label, i) => (
          <div key={i} className="flex items-center gap-2">
            <span className="px-3 py-1.5 rounded-xl bg-indigo-500/15 border border-indigo-400/40 text-indigo-100">{label}</span>
            {i < nodes.length - 1 && <span className="text-slate-500">→</span>}
          </div>
        ))}
      </div>
    );
  }

  return null;
}

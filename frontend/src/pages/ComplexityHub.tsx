import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Table2 } from 'lucide-react';
import { api } from '../api/client';
import type { ComplexityTables } from '../types/curriculum';

function DataTable({ title, rows, columns }: { title: string; rows: Record<string, string>[]; columns: { key: string; label: string }[] }) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/70 overflow-hidden">
      <div className="px-5 py-3 border-b border-slate-800 font-bold text-white text-sm">{title}</div>
      <div className="overflow-x-auto">
        <table className="w-full text-xs sm:text-sm">
          <thead className="bg-slate-950 text-slate-400 border-b border-slate-800">
            <tr>
              {columns.map((c) => (
                <th key={c.key} className="px-4 py-2.5 text-left font-semibold">{c.label}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {rows.map((r, i) => (
              <tr key={i} className="hover:bg-slate-800/40 transition">
                {columns.map((col, ci) => (
                  <td key={col.key} className={`px-4 py-2.5 ${ci === 0 ? 'font-semibold text-indigo-200' : 'font-mono text-slate-300'}`}>
                    {ci === 0 && r.doc_id ? (
                      <Link to={`/topic/${r.doc_id}`} className="hover:underline">{r[col.key]}</Link>
                    ) : (
                      r[col.key]
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export function ComplexityHub() {
  const [tables, setTables] = useState<ComplexityTables | null>(null);

  useEffect(() => {
    api.getComplexityTables().then(setTables);
  }, []);

  if (!tables) return <div className="p-8 text-center text-slate-400">Loading complexity tables...</div>;

  return (
    <div className="space-y-6 pb-10">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white flex items-center gap-2">
          <Table2 className="w-6 h-6 text-indigo-400" /> Complexity Comparison Hub
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Side-by-side asymptotic time and space complexity tables across searching, sorting, data structures, and graphs.
        </p>
      </div>

      <DataTable
        title="Searching Algorithms"
        rows={tables.searching}
        columns={[
          { key: 'algorithm', label: 'Algorithm' },
          { key: 'best', label: 'Best' },
          { key: 'average', label: 'Average' },
          { key: 'worst', label: 'Worst' },
          { key: 'space', label: 'Space' },
          { key: 'sorted_required', label: 'Sorted?' },
        ]}
      />

      <DataTable
        title="Sorting Algorithms"
        rows={tables.sorting}
        columns={[
          { key: 'algorithm', label: 'Algorithm' },
          { key: 'best', label: 'Best' },
          { key: 'average', label: 'Average' },
          { key: 'worst', label: 'Worst' },
          { key: 'space', label: 'Space' },
          { key: 'stable', label: 'Stable' },
          { key: 'in_place', label: 'In-Place' },
        ]}
      />

      <DataTable
        title="Core Data Structures"
        rows={tables.data_structures}
        columns={[
          { key: 'structure', label: 'Structure' },
          { key: 'access', label: 'Access' },
          { key: 'search', label: 'Search' },
          { key: 'insert', label: 'Insert' },
          { key: 'delete', label: 'Delete' },
          { key: 'space', label: 'Space' },
        ]}
      />

      <DataTable
        title="Graph Representations"
        rows={tables.graph_representations}
        columns={[
          { key: 'representation', label: 'Representation' },
          { key: 'space', label: 'Space' },
          { key: 'add_edge', label: 'Add Edge' },
          { key: 'check_edge', label: 'Check Edge' },
          { key: 'iterate_neighbors', label: 'Neighbors' },
          { key: 'best_for', label: 'Best For' },
        ]}
      />
    </div>
  );
}

import { Sparkles } from 'lucide-react';
import { ArrayMemoryViz } from './ArrayMemoryViz';
import { SparseMatrixViz } from './SparseMatrixViz';
import { SearchViz } from './SearchViz';
import { SortViz } from './SortViz';
import { StackViz } from './StackViz';
import { InfixPostfixViz } from './InfixPostfixViz';
import { QueueViz } from './QueueViz';
import { LinkedListViz } from './LinkedListViz';
import { TreeTraversalViz } from './TreeTraversalViz';
import { BstViz } from './BstViz';
import { AvlViz } from './AvlViz';
import { HeapViz } from './HeapViz';
import { GraphReprViz } from './GraphReprViz';
import { GraphTraversalViz } from './GraphTraversalViz';
import { HashCollisionViz } from './HashCollisionViz';

export const VISUALIZER_META: Record<string, { title: string; subtitle: string; render: () => JSX.Element }> = {
  'array-memory': { title: 'Array Indexing & Memory Layout', subtitle: 'Interactive byte-address calculator (Base + i × w)', render: () => <ArrayMemoryViz /> },
  'sparse-matrix': { title: 'Sparse Matrix ↔ Triplet (COO)', subtitle: 'Click cells to toggle zeros and watch compact storage update', render: () => <SparseMatrixViz /> },
  search: { title: 'Linear vs Binary Search', subtitle: 'Step through real comparison bounds (low, mid, high)', render: () => <SearchViz /> },
  sort: { title: 'Sorting Step Visualizer', subtitle: 'Real trace of Bubble, Selection, Insertion, Merge & Quick Sort', render: () => <SortViz /> },
  stack: { title: 'Stack Operations (LIFO)', subtitle: 'Push, Pop, Peek with overflow & underflow guards', render: () => <StackViz /> },
  'infix-postfix': { title: 'Infix-to-Postfix Converter', subtitle: 'Live Shunting-Yard operator stack trace', render: () => <InfixPostfixViz /> },
  queue: { title: 'Circular Queue (Ring Buffer)', subtitle: 'Modulo wrap-around eliminating false overflow', render: () => <QueueViz /> },
  'linked-list': { title: 'Linked List Operations', subtitle: 'Insert Head/Tail and Delete with pointer updates', render: () => <LinkedListViz /> },
  'tree-traversal': { title: 'Binary Tree Traversals', subtitle: 'Step through Inorder, Preorder, and Postorder visits', render: () => <TreeTraversalViz /> },
  bst: { title: 'Binary Search Tree Lab', subtitle: 'Insert keys and trace exact search paths', render: () => <BstViz /> },
  avl: { title: 'AVL Rotation Lab', subtitle: 'Inspect LL, RR, LR, and RL balance-factor restoration', render: () => <AvlViz /> },
  heap: { title: 'Min-Heap & Max-Heap Lab', subtitle: 'Real sift-up insertion and sift-down extraction', render: () => <HeapViz /> },
  'graph-repr': { title: 'Graph Representations', subtitle: 'Toggle edges to sync Adjacency Matrix & Adjacency List', render: () => <GraphReprViz /> },
  'graph-traversal': { title: 'BFS vs DFS Traversal', subtitle: 'Compare Queue (level-order) and Stack (deep) exploration', render: () => <GraphTraversalViz /> },
  'hash-collision': { title: 'Hash Collision Resolution', subtitle: 'Compare Chaining, Linear, Quadratic & Double Hashing', render: () => <HashCollisionViz /> },
};

export function VisualizerHost({ visualizerId }: { visualizerId: string }) {
  const meta = VISUALIZER_META[visualizerId];
  if (!meta) return null;
  return (
    <section className="rounded-2xl border border-indigo-500/30 bg-slate-900/80 p-5 space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-indigo-400" />
            Interactive Visualizer: {meta.title}
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">{meta.subtitle}</p>
        </div>
      </div>
      {meta.render()}
    </section>
  );
}

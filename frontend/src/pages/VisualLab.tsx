import { useState } from 'react';
import { FlaskConical } from 'lucide-react';
import { VISUALIZER_META, VisualizerHost } from '../components/visualizers/VisualizerHost';

const KEYS = Object.keys(VISUALIZER_META);

export function VisualLab() {
  const [selected, setSelected] = useState(KEYS[0]);

  return (
    <div className="space-y-6 pb-10">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white flex items-center gap-2">
          <FlaskConical className="w-6 h-6 text-indigo-400" /> Interactive Visual Lab
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          All {KEYS.length} algorithmic visualizers reflecting actual operations, pointer updates, and comparisons.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {KEYS.map((k) => (
          <button
            key={k}
            onClick={() => setSelected(k)}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
              selected === k
                ? 'bg-indigo-600 border-indigo-400 text-white shadow'
                : 'bg-slate-900 border-slate-800 text-slate-300 hover:border-slate-600'
            }`}
          >
            {VISUALIZER_META[k].title}
          </button>
        ))}
      </div>

      <VisualizerHost visualizerId={selected} />
    </div>
  );
}

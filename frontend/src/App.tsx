import { useCallback, useEffect, useState } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { api } from './api/client';
import type { ManifestSummary, ProgressState, SectionData } from './types/curriculum';
import { Layout } from './components/Layout';
import { Dashboard } from './pages/Dashboard';
import { ModuleExplorer } from './pages/ModuleExplorer';
import { TopicLesson } from './pages/TopicLesson';
import { ComplexityHub } from './pages/ComplexityHub';
import { VisualLab } from './pages/VisualLab';
import { AiTutor } from './pages/AiTutor';

export function App() {
  const [sections, setSections] = useState<SectionData[]>([]);
  const [summary, setSummary] = useState<ManifestSummary | null>(null);
  const [progress, setProgress] = useState<ProgressState | null>(null);
  const [ragChunks, setRagChunks] = useState<number | null>(null);

  const loadProgress = useCallback(() => {
    api.getProgress().then(setProgress).catch(() => {});
  }, []);

  useEffect(() => {
    api.getCurriculum().then((res) => {
      setSections(res.sections);
      setSummary(res.summary);
    });
    api.getRagStats().then((r) => setRagChunks(r.total_chunks)).catch(() => {});
    loadProgress();
  }, [loadProgress]);

  return (
    <BrowserRouter>
      <Layout sections={sections} progress={progress}>
        <Routes>
          <Route path="/" element={<Dashboard summary={summary} sections={sections} progress={progress} ragChunks={ragChunks} />} />
          <Route path="/module/:moduleId" element={<ModuleExplorer sections={sections} progress={progress} />} />
          <Route path="/topic/:docId" element={<TopicLesson progress={progress} onProgressChange={loadProgress} />} />
          <Route path="/tutor" element={<AiTutor sections={sections} />} />
          <Route path="/complexity" element={<ComplexityHub />} />
          <Route path="/visual-lab" element={<VisualLab />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;

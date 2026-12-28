import { useEffect, useState } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { api } from './api/client';
import type { SectionData } from './types/curriculum';
import { ThemeProvider } from './theme/ThemeProvider';
import { AiTutor } from './pages/AiTutor';
import { ForgotPasswordPage, LoginPage, SignupPage } from './pages/AuthPages';

export function App() {
  const [sections, setSections] = useState<SectionData[]>([]);

  useEffect(() => {
    api.getCurriculum().then((res) => setSections(res.sections)).catch(() => {});
  }, []);

  return (
    <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<AiTutor sections={sections} />} />
          <Route path="/tutor" element={<AiTutor sections={sections} />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/explore" element={<Navigate to="/" replace />} />
          <Route path="/module/:moduleId" element={<Navigate to="/" replace />} />
          <Route path="/topic/:docId" element={<Navigate to="/" replace />} />
          <Route path="/complexity" element={<Navigate to="/" replace />} />
          <Route path="/visual-lab" element={<Navigate to="/" replace />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;

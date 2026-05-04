import { HashRouter, Navigate, Route, Routes } from "react-router-dom";
import AppShell from "./components/AppShell";
import DefensePage from "./pages/DefensePage";
import FilesPage from "./pages/FilesPage";
import GalleryPage from "./pages/GalleryPage";
import HomePage from "./pages/HomePage";
import ModelDemoPage from "./pages/ModelDemoPage";
import OverviewPage from "./pages/OverviewPage";
import ResearchSetupPage from "./pages/ResearchSetupPage";
import ResultsPage from "./pages/ResultsPage";
import WorkflowPage from "./pages/WorkflowPage";

function App() {
  return (
    <HashRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/overview" element={<OverviewPage />} />
          <Route path="/setup" element={<ResearchSetupPage />} />
          <Route path="/workflow" element={<WorkflowPage />} />
          <Route path="/demo" element={<ModelDemoPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route path="/defense" element={<DefensePage />} />
          <Route path="/gallery" element={<GalleryPage />} />
          <Route path="/files" element={<FilesPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </HashRouter>
  );
}

export default App;

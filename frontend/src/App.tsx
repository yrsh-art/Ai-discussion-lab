import { BrowserRouter, Routes, Route } from 'react-router-dom';
import AppLayout from './components/layout/AppLayout';
import HomePage from './pages/HomePage';
import SettingsPage from './pages/SettingsPage';
import MeetingSetup from './pages/MeetingSetup';
import MeetingRoom from './pages/MeetingRoom';
import ReportView from './pages/ReportView';
import RoleCardLibrary from './pages/RoleCardLibrary';
import FlowTemplateLibrary from './pages/FlowTemplateLibrary';

function App() {
  return (
    <BrowserRouter>
      <div className="app-shell min-h-screen text-gray-100">
        <Routes>
          {/* 带导航栏的页面 */}
          <Route element={<AppLayout />}>
            <Route path="/" element={<HomePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/meeting/new" element={<MeetingSetup />} />
            <Route path="/meeting/:id/report" element={<ReportView />} />
            <Route path="/role-cards" element={<RoleCardLibrary />} />
            <Route path="/flow-templates" element={<FlowTemplateLibrary />} />
          </Route>
          {/* 全屏页面（MeetingRoom 有自己的布局） */}
          <Route path="/meeting/:id" element={<MeetingRoom />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;

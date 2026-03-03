import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import ChatPage from './pages/ChatPage';
import DataPage from './pages/DataPage';
import DashboardsPage from './pages/DashboardsPage';
import GeneratedPage from './pages/GeneratedPage';
import './App.css';

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ChatPage />} />
          <Route path="/data" element={<DataPage />} />
          <Route path="/dashboards" element={<DashboardsPage />} />
          <Route path="/generated" element={<GeneratedPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;

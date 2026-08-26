import React, { useState } from 'react';
import { Search, Layers, LayoutGrid } from 'lucide-react';
import SearchEngine from './components/SearchEngine';
import DocumentClassifier from './components/DocumentClassifier';
import './index.css';

function App() {
  const [activeTab, setActiveTab] = useState('search');

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <aside className="sidebar glass-panel" style={{ borderRadius: 0, borderTop: 'none', borderBottom: 'none', borderLeft: 'none' }}>
        <div className="brand">
          <LayoutGrid size={28} />
          <span>IR Platform</span>
        </div>

        <nav className="nav-menu">
          <div
            className={`nav-item ${activeTab === 'search' ? 'active' : ''}`}
            onClick={() => setActiveTab('search')}
          >
            <Search size={20} />
            Search Engine
          </div>

          <div
            className={`nav-item ${activeTab === 'classify' ? 'active' : ''}`}
            onClick={() => setActiveTab('classify')}
          >
            <Layers size={20} />
            Document Classifier
          </div>
        </nav>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        <div style={{ display: activeTab === 'search' ? 'block' : 'none', height: '100%' }}>
          <SearchEngine />
        </div>
        <div style={{ display: activeTab === 'classify' ? 'block' : 'none', height: '100%' }}>
          <DocumentClassifier />
        </div>
      </main>
    </div>
  );
}

export default App;

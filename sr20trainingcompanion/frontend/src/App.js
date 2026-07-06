import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navigation from './components/Navigation';
import QAInterface from './components/QAInterface';
import DocumentUpload from './components/DocumentUpload';
import TrainingLog from './components/TrainingLog';
import Requirements from './components/Requirements';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<QAInterface />} />
            <Route path="/documents" element={<DocumentUpload />} />
            <Route path="/training-log" element={<TrainingLog />} />
            <Route path="/requirements" element={<Requirements />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;

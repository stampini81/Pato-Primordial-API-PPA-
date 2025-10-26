import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import NavBar from './components/NavBar';
import PrimordialHero from './components/PrimordialHero';
import PatosList from './components/PatosList';
import Cadastro from './components/Cadastro';
import Plano from './components/Plano';
import Analise from './components/Analise';

function App() {
  return (
    <Router>
      <div style={{ minHeight: '100vh', background: '#181818', width: '100vw', height: '100vh', overflow: 'auto' }}>
        <NavBar />
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '2rem 1rem', minHeight: 'calc(100vh - 60px)' }}>
          <Routes>
            <Route path="/" element={<PrimordialHero />} />
            <Route path="/patos" element={<PatosList />} />
            <Route path="/cadastro" element={<Cadastro />} />
            <Route path="/plano" element={<Plano />} />
            <Route path="/analise" element={<Analise />} />
            {/* Fallback: show home for unknown paths */}
            <Route path="*" element={<PrimordialHero />} />
            {/* Outras rotas futuras */}
          </Routes>
        </div>
      </div>
    </Router>
  );
}

export default App;

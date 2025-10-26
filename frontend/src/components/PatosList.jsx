import React, { useEffect, useState, useRef } from 'react';
import './PatosList.css';
import api from '../lib/api';
import Modal from './Modal';

const PatosList = () => {
  const [patos, setPatos] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [planOpen, setPlanOpen] = useState(false);
  const [planData, setPlanData] = useState(null);
  const mounted = useRef(true);

  async function fetchPatos() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listPatos(50);
      if (!mounted.current) return;
      setPatos(data);
    } catch (err) {
      setError(err?.body || err.message || 'Erro ao buscar patos');
    } finally { if (mounted.current) setLoading(false); }
  }

  useEffect(() => {
    mounted.current = true;
    fetchPatos();
    const id = setInterval(fetchPatos, 30_000); // auto-refresh every 30s
    return () => { mounted.current = false; clearInterval(id); };
  }, []);

  async function handlePlan(id) {
    setPlanData(null);
    setPlanOpen(true);
    try {
      const p = await api.postPlan(id);
      setPlanData(p);
    } catch (err) {
      setPlanData({ error: err?.body || err.message || 'Erro ao gerar plano' });
    }
  }

  if (loading) return <div className="patos-list">Carregando patos...</div>;
  if (error) return <div className="patos-list erro">{typeof error === 'string' ? error : JSON.stringify(error)}</div>;

  return (
    <div className="patos-list">
      <h2>Lista de Patos Primordiais</h2>
      <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
        <button onClick={fetchPatos}>Atualizar</button>
      </div>
      <ul>
        {patos.length === 0 && <li>Nenhum pato encontrado.</li>}
        {patos.map((pato) => (
          <li key={pato.id} className="pato-item">
            <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
              <div>
                <strong>{pato.drone_serial || pato.id}</strong>
                <div style={{fontSize:12}}>{pato.city || '—'}, {pato.country || '—'} | Status: {pato.status}</div>
              </div>
              <div style={{display:'flex', gap:8}}>
                <button onClick={() => handlePlan(pato.id)}>Gerar Plano</button>
              </div>
            </div>
          </li>
        ))}
      </ul>

      <Modal open={planOpen} onClose={() => setPlanOpen(false)} title={planData ? `Plano: ${planData.id||''}` : 'Gerando plano...'}>
        {planData ? (
          planData.error ? <div style={{color:'salmon'}}>{JSON.stringify(planData.error)}</div> : (
            <div>
              <div>Prioridade: {planData.prioridade}</div>
              <h4>Passos</h4>
              <ol>
                {planData.passos && planData.passos.map((s, i) => <li key={i}>{s}</li>)}
              </ol>
            </div>
          )
        ) : (
          <div>Gerando...</div>
        )}
      </Modal>
    </div>
  );
};

export default PatosList;

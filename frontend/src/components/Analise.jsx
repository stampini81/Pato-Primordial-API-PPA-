import React, { useEffect, useState } from 'react';
import api from '../lib/api';

function toCSV(arr) {
  if (!arr || !arr.length) return '';
  const keys = Object.keys(arr[0]);
  const rows = [keys.join(',')];
  for (const r of arr) rows.push(keys.map(k => JSON.stringify(r[k] ?? '')).join(','));
  return rows.join('\n');
}

function BarChart({ data }) {
  const width = 600, height = 220, padding = 36;
  const max = Math.max(...data.map(d => d.count), 1);
  const barW = (width - padding*2) / Math.max(data.length,1);
  const ticks = 4;
  return (
    <svg width={width} height={height} style={{ background: 'transparent' }}>
      {/* horizontal grid + y-axis labels */}
      {[...Array(ticks+1)].map((_, i) => {
        const t = i / ticks;
        const y = height - padding - t * (height - padding*2);
        const val = Math.round(t * max);
        return (
          <g key={i}>
            <line x1={padding} x2={width - padding} y1={y} y2={y} stroke="#333" strokeWidth={1} opacity={0.25} />
            <text x={padding - 8} y={y + 4} fontSize={11} fill="#e0e0e0" textAnchor="end">{val}</text>
          </g>
        );
      })}

      {/* bars */}
      {data.map((d, i) => {
        const h = (d.count / max) * (height - padding*2);
        const x = padding + i * barW;
        const bw = Math.max(12, barW * 0.6);
        const bx = x + (barW - bw) / 2;
        const by = height - padding - h;
        return (
          <g key={d.country}>
            <rect x={bx} y={by} width={bw} height={h} fill="#bfa76f" rx={4} />
            <text x={bx + bw/2} y={height - padding + 14} fontSize={12} fill="#e0e0e0" textAnchor="middle">{d.country}</text>
            <text x={bx + bw/2} y={by - 6} fontSize={11} fill="#e0e0e0" textAnchor="middle">{d.count}</text>
          </g>
        );
      })}
    </svg>
  );
}

function Scatter({ data }) {
  const width = 600, height = 320, padding = 40;
  const maxX = Math.max(...data.map(d=>d.risco_total), 1);
  const maxY = Math.max(...data.map(d=>d.valor_cientifico), 1);
  const xTicks = 4, yTicks = 4;
  return (
    <svg width={width} height={height} style={{ background: 'transparent' }}>
      {/* grid and ticks */}
      {[...Array(yTicks+1)].map((_, i) => {
        const t = i / yTicks;
        const y = height - padding - t * (height - padding*2);
        const val = Math.round(t * maxY);
        return (
          <g key={`y${i}`}>
            <line x1={padding} x2={width - padding} y1={y} y2={y} stroke="#333" strokeWidth={1} opacity={0.18} />
            <text x={padding - 8} y={y + 4} fontSize={11} fill="#e0e0e0" textAnchor="end">{val}</text>
          </g>
        );
      })}
      {[...Array(xTicks+1)].map((_, i) => {
        const t = i / xTicks;
        const x = padding + t * (width - padding*2);
        const val = Math.round(t * maxX);
        return (
          <g key={`x${i}`}>
            <line x1={x} x2={x} y1={padding} y2={height - padding} stroke="#333" strokeWidth={1} opacity={0.08} />
            <text x={x} y={height - padding + 14} fontSize={11} fill="#e0e0e0" textAnchor="middle">{val}</text>
          </g>
        );
      })}

      {/* points */}
      {data.map((d) => {
        const x = padding + (d.risco_total / (maxX || 1)) * (width - padding*2);
        const y = height - padding - (d.valor_cientifico / (maxY || 1)) * (height - padding*2);
        return (
          <g key={d.id}>
            <circle cx={x} cy={y} r={6} fill="#646cff" />
            <text x={x+8} y={y+4} fontSize={10} fill="#e0e0e0">{d.id}</text>
          </g>
        );
      })}

      <text x={padding} y={12} fontSize={12} fill="#e0e0e0">Risco ↑ / Valor →</text>
    </svg>
  );
}

const Analise = () => {
  const [summary, setSummary] = useState(null);
  const [patos, setPatos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let mounted = true;
    async function load() {
      setLoading(true);
      try {
        const s = await api.getSummary();
        const list = await api.listPatos(200);
        if (!mounted) return;
        setSummary(s);
        setPatos(list);
      } catch (err) {
        setError(err?.body || err.message || 'Erro');
      } finally { if (mounted) setLoading(false); }
    }
    load();
    return () => { mounted = false; };
  }, []);

  if (loading) return <div style={{color:'#e0e0e0'}}>Carregando análise...</div>;
  if (error) return <div style={{color:'salmon'}}>{JSON.stringify(error)}</div>;

  const byCountry = summary?.por_pais || [];
  const top = summary?.top_prioridades || [];
  const scatterData = patos.map(p => ({ id: p.id, risco_total: p.risco_total || 0, valor_cientifico: p.valor_cientifico || 0 }));

  return (
    <div style={{ color: '#e0e0e0' }}>
      <h2>Análise e Estatísticas</h2>
      <div style={{ display: 'flex', gap: 20, flexWrap: 'wrap' }}>
        <div style={{ minWidth: 260 }}>
          <h3>Resumo</h3>
          <div>Total de patos: <strong>{summary?.total ?? 0}</strong></div>
          <div>Média mutações: <strong>{summary?.media_mutacoes ?? 0}</strong></div>
        </div>
        <div>
          <h3>Top prioridades</h3>
          <ol>
            {top.map(t => <li key={t.id}>{t.id} — prioridade: {t.prioridade}</li>)}
          </ol>
        </div>
      </div>

      <h3>Patos por país</h3>
      <BarChart data={byCountry} />

      <h3>Risco vs Valor Científico (scatter)</h3>
      <Scatter data={scatterData} />

      <div style={{ marginTop: 12 }}>
        <button onClick={() => {
          const csv = toCSV(patos);
          const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a'); a.href = url; a.download = 'patos.csv'; a.click(); URL.revokeObjectURL(url);
        }}>Exportar CSV</button>
      </div>
    </div>
  );
};

export default Analise;

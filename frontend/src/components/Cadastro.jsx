import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../lib/api';

const Cadastro = () => {
  const nav = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [form, setForm] = useState({
    id: '',
    altura_value: '', altura_unit: 'm',
    peso_value: '', peso_unit: 'kg',
    city: '', country: '', latitude: '', longitude: '', precision_value: '', precision_unit: 'm',
    status: 'desperto', batimentos_bpm: '', mutacoes: '',
    power_nome: '', power_descricao: '', power_classificacao: '',
  });

  function update(k, v) { setForm(f => ({ ...f, [k]: v })); }

  async function onSubmit(e) {
    e.preventDefault();
    setError(null);
    // basic validation
    if (!form.id) return setError('ID é obrigatório');
    if (!form.latitude || !form.longitude) return setError('Latitude e longitude são obrigatórias');

    const payload = {
      drone_serial: `web-${Date.now()}`,
      drone_brand: 'web-ui',
      drone_manufacturer: 'user',
      drone_country: (form.country || '').slice(0,2),
      pato: {
        id: form.id,
        altura: { value: Number(form.altura_value) || 0, unit: form.altura_unit },
        peso: { value: Number(form.peso_value) || 0, unit: form.peso_unit },
        local: {
          city: form.city || null,
          country: form.country || null,
          latitude: Number(form.latitude),
          longitude: Number(form.longitude),
          precision: form.precision_value ? { value: Number(form.precision_value), unit: form.precision_unit } : undefined
        },
        status: form.status,
        batimentos_bpm: form.batimentos_bpm ? Number(form.batimentos_bpm) : 0,
        mutacoes: form.mutacoes ? Number(form.mutacoes) : 0,
        superpoder: form.power_nome ? { nome: form.power_nome, descricao: form.power_descricao, classificacao: form.power_classificacao } : undefined
      },
      timestamp: new Date().toISOString()
    };

    try {
      setLoading(true);
      await api.postIngest(payload);
      // navigate to list
      nav('/patos');
    } catch (err) {
      setError(err?.body || err.message || 'Erro ao enviar');
    } finally { setLoading(false); }
  }

  return (
    <div style={{ color: '#e0e0e0' }}>
      <h2>Cadastro de Pato</h2>
      <form onSubmit={onSubmit} style={{ display: 'grid', gap: '0.5rem', maxWidth: 720 }}>
        <label>Id
          <input value={form.id} onChange={e => update('id', e.target.value)} />
        </label>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <label style={{flex:1}}>Altura
            <input value={form.altura_value} onChange={e => update('altura_value', e.target.value)} />
          </label>
          <label>Unidade
            <select value={form.altura_unit} onChange={e => update('altura_unit', e.target.value)}>
              <option value="m">m</option>
              <option value="cm">cm</option>
              <option value="ft">ft</option>
            </select>
          </label>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <label style={{flex:1}}>Peso
            <input value={form.peso_value} onChange={e => update('peso_value', e.target.value)} />
          </label>
          <label>Unidade
            <select value={form.peso_unit} onChange={e => update('peso_unit', e.target.value)}>
              <option value="kg">kg</option>
              <option value="g">g</option>
              <option value="lb">lb</option>
            </select>
          </label>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <label style={{flex:1}}>Latitude
            <input value={form.latitude} onChange={e => update('latitude', e.target.value)} />
          </label>
          <label style={{flex:1}}>Longitude
            <input value={form.longitude} onChange={e => update('longitude', e.target.value)} />
          </label>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <label>City
            <input value={form.city} onChange={e => update('city', e.target.value)} />
          </label>
          <label>Country
            <input value={form.country} onChange={e => update('country', e.target.value)} />
          </label>
        </div>

        <label>Precision (m)
          <input value={form.precision_value} onChange={e => update('precision_value', e.target.value)} />
        </label>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <label>Status
            <select value={form.status} onChange={e => update('status', e.target.value)}>
              <option value="desperto">desperto</option>
              <option value="transe">transe</option>
              <option value="hibernacao_profunda">hibernacao_profunda</option>
            </select>
          </label>
          <label>Batimentos
            <input value={form.batimentos_bpm} onChange={e => update('batimentos_bpm', e.target.value)} />
          </label>
          <label>Mutacoes
            <input value={form.mutacoes} onChange={e => update('mutacoes', e.target.value)} />
          </label>
        </div>

        <label>Superpoder - Nome
          <input value={form.power_nome} onChange={e => update('power_nome', e.target.value)} />
        </label>
        <label>Superpoder - Descrição
          <input value={form.power_descricao} onChange={e => update('power_descricao', e.target.value)} />
        </label>
        <label>Superpoder - Classificação
          <input value={form.power_classificacao} onChange={e => update('power_classificacao', e.target.value)} />
        </label>

        {error && <div style={{ color: 'salmon' }}>{typeof error === 'string' ? error : JSON.stringify(error)}</div>}
        <div>
          <button type="submit" disabled={loading}>{loading ? 'Enviando...' : 'Enviar'}</button>
        </div>
      </form>
    </div>
  );
};

export default Cadastro;

import React from 'react';

const Modal = ({ open, onClose, title, children }) => {
  if (!open) return null;
  return (
    <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
      <div style={{ background: '#222', color: '#fff', padding: '1rem', borderRadius: 8, maxWidth: '90%', maxHeight: '90%', overflow: 'auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ margin: 0 }}>{title}</h3>
          <button onClick={onClose}>Fechar</button>
        </div>
        <div style={{ marginTop: '0.5rem' }}>{children}</div>
      </div>
    </div>
  );
};

export default Modal;

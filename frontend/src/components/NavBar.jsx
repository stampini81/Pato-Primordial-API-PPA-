import React from 'react';
import { Link } from 'react-router-dom';
import './NavBar.css';

const NavBar = () => (
  <nav className="navbar">
    <ul>
      <li><Link to="/">Início</Link></li>
      <li><Link to="/patos">Listar Patos</Link></li>
      <li><Link to="/cadastro">Cadastrar Pato</Link></li>
      <li><Link to="/analise">Análise</Link></li>
      <li><Link to="/plano">Plano de Captura</Link></li>
    </ul>
  </nav>
);

export default NavBar;

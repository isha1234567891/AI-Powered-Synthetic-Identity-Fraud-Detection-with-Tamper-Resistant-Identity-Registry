import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Navbar = () => {
  const location = useLocation();

  const navStyle = {
    backgroundColor: '#1E40AF',
    color: '#FFFFFF',
    padding: '1rem 2rem',
    boxShadow: '0 2px 4px rgba(0, 0, 0, 0.1)'
  };

  const containerStyle = {
    maxWidth: '1200px',
    margin: '0 auto',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center'
  };

  const logoStyle = {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#FFFFFF',
    textDecoration: 'none'
  };

  const linksStyle = {
    display: 'flex',
    gap: '2rem',
    listStyle: 'none',
    margin: 0,
    padding: 0
  };

  const linkStyle = (path) => ({
    color: '#FFFFFF',
    textDecoration: 'none',
    fontWeight: '500',
    padding: '0.5rem 1rem',
    borderRadius: '0.375rem',
    backgroundColor: location.pathname === path ? 'rgba(255, 255, 255, 0.2)' : 'transparent',
    transition: 'background-color 0.2s'
  });

  return (
    <nav style={navStyle}>
      <div style={containerStyle}>
        <Link to="/" style={logoStyle}>
          🛡️ Fraud Detection System
        </Link>
        <ul style={linksStyle}>
          <li>
            <Link to="/" style={linkStyle('/')}>Dashboard</Link>
          </li>
          <li>
            <Link to="/registration" style={linkStyle('/registration')}>Register User</Link>
          </li>
          <li>
            <Link to="/transaction" style={linkStyle('/transaction')}>Transaction</Link>
          </li>
          <li>
            <Link to="/register" style={linkStyle('/register')}>Test Analysis</Link>
          </li>
          <li>
            <Link to="/blockchain" style={linkStyle('/blockchain')}>Blockchain</Link>
          </li>
        </ul>
      </div>
    </nav>
  );
};

export default Navbar;

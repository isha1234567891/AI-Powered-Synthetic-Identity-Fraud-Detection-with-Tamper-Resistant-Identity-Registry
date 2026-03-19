import React from 'react';

const Alert = ({ type = 'info', message, onClose }) => {
  const types = {
    success: {
      bg: '#D1FAE5',
      border: '#10B981',
      text: '#065F46',
      icon: '✓'
    },
    error: {
      bg: '#FEE2E2',
      border: '#EF4444',
      text: '#991B1B',
      icon: '✕'
    },
    warning: {
      bg: '#FEF3C7',
      border: '#F59E0B',
      text: '#92400E',
      icon: '⚠'
    },
    info: {
      bg: '#DBEAFE',
      border: '#3B82F6',
      text: '#1E40AF',
      icon: 'ℹ'
    }
  };

  const config = types[type];

  const alertStyle = {
    backgroundColor: config.bg,
    border: `1px solid ${config.border}`,
    borderLeft: `4px solid ${config.border}`,
    borderRadius: '0.5rem',
    padding: '1rem',
    marginBottom: '1rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between'
  };

  const contentStyle = {
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem',
    color: config.text
  };

  const iconStyle = {
    fontSize: '1.25rem',
    fontWeight: 'bold'
  };

  const closeStyle = {
    background: 'none',
    border: 'none',
    fontSize: '1.25rem',
    cursor: 'pointer',
    color: config.text,
    padding: '0.25rem'
  };

  return (
    <div style={alertStyle}>
      <div style={contentStyle}>
        <span style={iconStyle}>{config.icon}</span>
        <span>{message}</span>
      </div>
      {onClose && (
        <button style={closeStyle} onClick={onClose}>×</button>
      )}
    </div>
  );
};

export default Alert;

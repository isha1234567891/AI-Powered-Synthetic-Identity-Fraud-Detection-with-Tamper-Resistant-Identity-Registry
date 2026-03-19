import React from 'react';

const Loader = ({ size = 'medium', text = 'Loading...' }) => {
  const sizes = {
    small: '24px',
    medium: '48px',
    large: '64px'
  };

  const containerStyle = {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '1rem',
    padding: '2rem'
  };

  const spinnerStyle = {
    width: sizes[size],
    height: sizes[size],
    border: '4px solid #E5E7EB',
    borderTop: '4px solid #1E40AF',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite'
  };

  return (
    <div style={containerStyle}>
      <style>
        {`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}
      </style>
      <div style={spinnerStyle}></div>
      {text && <p style={{ color: '#6B7280', fontSize: '0.875rem' }}>{text}</p>}
    </div>
  );
};

export default Loader;

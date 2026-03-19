import React from 'react';

const FormField = ({ 
  label, 
  name, 
  type = 'text', 
  value, 
  onChange, 
  onBlur,
  error, 
  placeholder,
  required = false 
}) => {
  const containerStyle = {
    marginBottom: '1.5rem'
  };

  const labelStyle = {
    display: 'block',
    fontSize: '0.875rem',
    fontWeight: '600',
    color: '#374151',
    marginBottom: '0.5rem'
  };

  const inputStyle = {
    width: '100%',
    padding: '0.75rem',
    fontSize: '1rem',
    border: error ? '2px solid #EF4444' : '1px solid #D1D5DB',
    borderRadius: '0.5rem',
    outline: 'none',
    transition: 'border-color 0.2s'
  };

  const errorStyle = {
    color: '#EF4444',
    fontSize: '0.75rem',
    marginTop: '0.25rem'
  };

  return (
    <div style={containerStyle}>
      <label style={labelStyle}>
        {label} {required && <span style={{ color: '#EF4444' }}>*</span>}
      </label>
      <input
        type={type}
        name={name}
        value={value}
        onChange={(e) => onChange(name, e.target.value)}
        placeholder={placeholder}
        style={inputStyle}
        onFocus={(e) => e.target.style.borderColor = '#1E40AF'}
        onBlur={(e) => {
          e.target.style.borderColor = error ? '#EF4444' : '#D1D5DB';
          onBlur && onBlur(name);
        }}
      />
      {error && <div style={errorStyle}>{error}</div>}
    </div>
  );
};

export default FormField;

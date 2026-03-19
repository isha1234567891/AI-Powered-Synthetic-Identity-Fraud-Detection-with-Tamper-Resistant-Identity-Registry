import React, { useState } from 'react';
import Button from '../common/Button';

const TransactionInput = ({ value, onChange }) => {
  const [inputMode, setInputMode] = useState('manual'); // 'manual' or 'csv'
  const [csvText, setCsvText] = useState('');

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

  const buttonGroupStyle = {
    display: 'flex',
    gap: '0.5rem',
    marginBottom: '1rem'
  };

  const textareaStyle = {
    width: '100%',
    padding: '0.75rem',
    fontSize: '0.875rem',
    border: '1px solid #D1D5DB',
    borderRadius: '0.5rem',
    minHeight: '100px',
    fontFamily: 'monospace'
  };

  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))',
    gap: '1rem'
  };

  const inputStyle = {
    width: '100%',
    padding: '0.5rem',
    fontSize: '0.875rem',
    border: '1px solid #D1D5DB',
    borderRadius: '0.375rem'
  };

  const handleCSVParse = () => {
    try {
      const values = csvText.split(',').map(v => parseFloat(v.trim()));
      if (values.length === 30 && values.every(v => !isNaN(v))) {
        onChange('transaction_features', values);
      } else {
        alert('Please enter exactly 30 comma-separated numbers');
      }
    } catch (error) {
      alert('Invalid CSV format');
    }
  };

  const handleManualChange = (index, val) => {
    const newValues = [...value];
    newValues[index] = parseFloat(val) || 0;
    onChange('transaction_features', newValues);
  };

  const generateSample = () => {
    const sample = Array(30).fill(0).map(() => (Math.random() * 200 - 100).toFixed(2));
    onChange('transaction_features', sample.map(v => parseFloat(v)));
  };

  return (
    <div style={containerStyle}>
      <label style={labelStyle}>
        Transaction Features (30 values) <span style={{ color: '#EF4444' }}>*</span>
      </label>
      
      <div style={buttonGroupStyle}>
        <Button 
          variant={inputMode === 'manual' ? 'primary' : 'secondary'}
          onClick={() => setInputMode('manual')}
        >
          Manual Input
        </Button>
        <Button 
          variant={inputMode === 'csv' ? 'primary' : 'secondary'}
          onClick={() => setInputMode('csv')}
        >
          CSV Input
        </Button>
        <Button variant="secondary" onClick={generateSample}>
          Generate Sample
        </Button>
      </div>

      {inputMode === 'csv' ? (
        <>
          <textarea
            style={textareaStyle}
            placeholder="Enter 30 comma-separated values (e.g., 0.5, 1.2, -0.3, ...)"
            value={csvText}
            onChange={(e) => setCsvText(e.target.value)}
          />
          <Button onClick={handleCSVParse} style={{ marginTop: '0.5rem' }}>
            Parse CSV
          </Button>
        </>
      ) : (
        <div style={gridStyle}>
          {value.map((val, idx) => (
            <div key={idx}>
              <label style={{ fontSize: '0.75rem', color: '#6B7280' }}>
                {idx === 0 ? 'Time' : idx === 29 ? 'Amount' : `V${idx}`}
              </label>
              <input
                type="number"
                step="0.01"
                value={val}
                onChange={(e) => handleManualChange(idx, e.target.value)}
                style={inputStyle}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TransactionInput;

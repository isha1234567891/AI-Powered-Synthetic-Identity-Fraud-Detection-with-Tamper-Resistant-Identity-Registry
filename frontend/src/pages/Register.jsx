import React, { useState } from 'react';
import RegistrationForm from '../components/forms/RegistrationForm';
import FraudResult from '../components/results/FraudResult';
import Alert from '../components/common/Alert';

const Register = () => {
  const [result, setResult] = useState(null);

  const headerStyle = {
    marginBottom: '2rem'
  };

  const titleStyle = {
    fontSize: '2rem',
    fontWeight: '700',
    color: '#111827',
    marginBottom: '0.5rem'
  };

  const subtitleStyle = {
    fontSize: '1rem',
    color: '#6B7280',
    marginBottom: '1rem'
  };

  const bannerStyle = {
    backgroundColor: '#DBEAFE',
    border: '1px solid #3B82F6',
    borderLeft: '4px solid #1E40AF',
    borderRadius: '0.5rem',
    padding: '1rem',
    marginBottom: '2rem',
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem'
  };

  const bannerTextStyle = {
    color: '#1E40AF',
    fontSize: '0.875rem'
  };

  const handleSuccess = (data) => {
    setResult(data);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleNewAnalysis = () => {
    setResult(null);
  };

  return (
    <div>
      <div style={headerStyle}>
        <h1 style={titleStyle}>Analyze Identity for Fraud</h1>
        <p style={subtitleStyle}>
          Test the fraud detection system with identity and transaction data
        </p>
        
        <div style={bannerStyle}>
          <span style={{ fontSize: '1.25rem' }}>🔒</span>
          <div style={bannerTextStyle}>
            <strong>Internal Use Only:</strong> This is a fraud detection tool for testing synthetic identity patterns. 
            In production, this analysis runs automatically on real transactions.
          </div>
        </div>
      </div>

      {result ? (
        <FraudResult result={result} onNewAnalysis={handleNewAnalysis} />
      ) : (
        <RegistrationForm onSuccess={handleSuccess} />
      )}
    </div>
  );
};

export default Register;

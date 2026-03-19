import React, { useState } from 'react';
import Card from '../common/Card';
import Button from '../common/Button';
import Loader from '../common/Loader';
import Alert from '../common/Alert';
import { validateBlockchain } from '../../services/api';

const BlockchainStatus = () => {
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);

  const handleValidate = async () => {
    setLoading(true);
    setError(null);

    const result = await validateBlockchain();

    setLoading(false);

    if (result.success) {
      setStatus(result.data);
    } else {
      setError(result.error);
    }
  };

  const containerStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '1.5rem',
    marginBottom: '1.5rem'
  };

  const statBoxStyle = {
    textAlign: 'center',
    padding: '1rem',
    backgroundColor: '#F9FAFB',
    borderRadius: '0.5rem'
  };

  const statValueStyle = (color) => ({
    fontSize: '2rem',
    fontWeight: '700',
    color: color,
    marginBottom: '0.5rem'
  });

  const statLabelStyle = {
    fontSize: '0.75rem',
    color: '#6B7280',
    textTransform: 'uppercase',
    letterSpacing: '0.05em'
  };

  const buttonContainerStyle = {
    textAlign: 'center',
    marginTop: '1.5rem'
  };

  return (
    <Card title="Blockchain Validation">
      {error && <Alert type="error" message={error} onClose={() => setError(null)} />}

      {loading ? (
        <Loader text="Validating blockchain integrity..." />
      ) : status ? (
        <>
          <div style={containerStyle}>
            <div style={statBoxStyle}>
              <div style={statValueStyle(status.valid ? '#10B981' : '#EF4444')}>
                {status.valid ? '✓' : '✗'}
              </div>
              <div style={statLabelStyle}>
                {status.valid ? 'Valid Chain' : 'Invalid Chain'}
              </div>
            </div>

            <div style={statBoxStyle}>
              <div style={statValueStyle('#1E40AF')}>
                {status.chain_length || status.total_blocks || 0}
              </div>
              <div style={statLabelStyle}>Total Blocks</div>
            </div>

            <div style={statBoxStyle}>
              <div style={statValueStyle('#6B7280')}>
                {new Date().toLocaleTimeString()}
              </div>
              <div style={statLabelStyle}>Last Validated</div>
            </div>
          </div>

          <Alert 
            type={status.valid ? 'success' : 'error'} 
            message={status.message}
          />
        </>
      ) : (
        <p style={{ textAlign: 'center', color: '#6B7280', padding: '2rem' }}>
          Click the button below to validate blockchain integrity
        </p>
      )}

      <div style={buttonContainerStyle}>
        <Button onClick={handleValidate} disabled={loading}>
          {loading ? 'Validating...' : 'Validate Blockchain'}
        </Button>
      </div>
    </Card>
  );
};

export default BlockchainStatus;

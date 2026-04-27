import React from 'react';
import Card from '../common/Card';
import RiskBadge from './RiskBadge';
import Button from '../common/Button';
import { formatScore, formatPercentage, formatDate, truncateHash } from '../../utils/formatters';

const FraudResult = ({ result, onNewAnalysis }) => {
  const headerStyle = {
    textAlign: 'center',
    marginBottom: '2rem'
  };

  const iconStyle = {
    fontSize: '4rem',
    marginBottom: '1rem'
  };

  const titleStyle = {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#111827',
    marginBottom: '1rem'
  };

  const gridStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '1rem',
    marginBottom: '2rem'
  };

  const metricStyle = {
    textAlign: 'center',
    padding: '1rem',
    backgroundColor: '#F9FAFB',
    borderRadius: '0.5rem'
  };

  const metricValueStyle = {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#1E40AF',
    marginBottom: '0.25rem'
  };

  const metricLabelStyle = {
    fontSize: '0.75rem',
    color: '#6B7280',
    textTransform: 'uppercase'
  };

  const detailRowStyle = {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '0.75rem',
    borderBottom: '1px solid #E5E7EB'
  };

  return (
    <div>
      <Card>
        <div style={headerStyle}>
          <div style={iconStyle}>
            {result.risk_level === 'Low' ? '✅' : 
             result.risk_level === 'Medium' ? '⚠️' : 
             result.risk_level === 'High' ? '🔶' : '🚨'}
          </div>
          <h2 style={titleStyle}>Analysis Complete</h2>
          <RiskBadge riskLevel={result.risk_level} size="large" />
        </div>

        <div style={gridStyle}>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatScore(result.fraud_score)}%</div>
            <div style={metricLabelStyle}>Fraud Score</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatScore(result.ml_fraud_probability)}%</div>
            <div style={metricLabelStyle}>ML Probability</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatScore(result.identity_score)}%</div>
            <div style={metricLabelStyle}>Identity Score</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatScore(result.propagation_score)}%</div>
            <div style={metricLabelStyle}>Propagation Score</div>
          </div>
        </div>
      </Card>

      <Card title="Identity Details" style={{ marginTop: '1.5rem' }}>
        <div style={detailRowStyle}>
          <span style={{ fontWeight: '600' }}>Identity Hash:</span>
          <span style={{ fontFamily: 'monospace', fontSize: '0.875rem' }}>
            {truncateHash(result.identity_hash, 24)}
          </span>
        </div>
        <div style={detailRowStyle}>
          <span style={{ fontWeight: '600' }}>Block Index:</span>
          <span>#{result.block_index}</span>
        </div>
        <div style={detailRowStyle}>
          <span style={{ fontWeight: '600' }}>Timestamp:</span>
          <span>{formatDate(result.timestamp)}</span>
        </div>
        <div style={{ ...detailRowStyle, borderBottom: 'none' }}>
          <span style={{ fontWeight: '600' }}>Message:</span>
          <span style={{ color: '#10B981' }}>{result.message}</span>
        </div>
      </Card>

      {result.ml_explanation && result.ml_explanation.length > 0 && (
        <Card title="ML Fraud Indicators" style={{ marginTop: '1.5rem' }}>
          <p style={{ fontSize: '0.875rem', color: '#6B7280', marginBottom: '1rem' }}>
            Reasons flagged by the fraud detection model:
          </p>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {result.ml_explanation.map((reason, idx) => (
              <li key={idx} style={{
                padding: '0.5rem',
                marginBottom: '0.5rem',
                backgroundColor: '#FEE2E2',
                borderLeft: '3px solid #EF4444',
                borderRadius: '0.25rem',
                fontSize: '0.875rem'
              }}>
                🚨 {reason}
              </li>
            ))}
          </ul>
        </Card>
      )}

      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <Button onClick={onNewAnalysis}>
          Analyze Another Identity
        </Button>
      </div>
    </div>
  );
};

export default FraudResult;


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

  const shapStyle = {
    marginTop: '1rem'
  };

  const featureBarStyle = (impact) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '1rem',
    marginBottom: '0.5rem'
  });

  const barStyle = (impact) => ({
    flex: 1,
    height: '24px',
    backgroundColor: impact > 0 ? '#FEE2E2' : '#D1FAE5',
    borderRadius: '0.25rem',
    position: 'relative',
    overflow: 'hidden'
  });

  const barFillStyle = (impact) => ({
    height: '100%',
    width: `${Math.abs(impact) * 10}%`,
    backgroundColor: impact > 0 ? '#EF4444' : '#10B981',
    transition: 'width 0.5s'
  });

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
            <div style={metricValueStyle}>{formatScore(result.fraud_score)}</div>
            <div style={metricLabelStyle}>Fraud Score</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatPercentage(result.ml_fraud_probability)}</div>
            <div style={metricLabelStyle}>ML Fraud Probability</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{formatScore(result.identity_score)}</div>
            <div style={metricLabelStyle}>Identity Score</div>
          </div>
          <div style={metricStyle}>
            <div style={metricValueStyle}>{result.risk_propagation_penalty || 0}</div>
            <div style={metricLabelStyle}>Risk Penalty</div>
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

      {result.shap_explanation && Array.isArray(result.shap_explanation) && result.shap_explanation.length > 0 && (
        <Card title="SHAP Feature Importance" style={{ marginTop: '1.5rem' }}>
          <p style={{ fontSize: '0.875rem', color: '#6B7280', marginBottom: '1rem' }}>
            Top features influencing the fraud detection decision:
          </p>
          <div style={shapStyle}>
            {result.shap_explanation.slice(0, 5).map((feature, idx) => (
              <div key={idx} style={featureBarStyle(feature.impact)}>
                <span style={{ width: '80px', fontWeight: '600', fontSize: '0.875rem' }}>
                  {feature.feature}
                </span>
                <div style={barStyle(feature.impact)}>
                  <div style={barFillStyle(feature.impact)}></div>
                </div>
                <span style={{ 
                  width: '60px', 
                  textAlign: 'right',
                  color: feature.impact > 0 ? '#EF4444' : '#10B981',
                  fontWeight: '600',
                  fontSize: '0.875rem'
                }}>
                  {feature.impact > 0 ? '+' : ''}{feature.impact.toFixed(2)}
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}

      {result.identity_reasons && result.identity_reasons.length > 0 && (
        <Card title="Identity Analysis" style={{ marginTop: '1.5rem' }}>
          <p style={{ fontSize: '0.875rem', color: '#6B7280', marginBottom: '1rem' }}>
            Identity validation findings:
          </p>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {result.identity_reasons.map((reason, idx) => (
              <li key={idx} style={{ 
                padding: '0.5rem', 
                marginBottom: '0.5rem',
                backgroundColor: '#FEF3C7',
                borderLeft: '3px solid #F59E0B',
                borderRadius: '0.25rem',
                fontSize: '0.875rem'
              }}>
                ⚠️ {reason}
              </li>
            ))}
          </ul>
        </Card>
      )}

      {result.network_reasons && result.network_reasons.length > 0 && (
        <Card title="Network Risk Detection" style={{ marginTop: '1.5rem' }}>
          <p style={{ fontSize: '0.875rem', color: '#6B7280', marginBottom: '1rem' }}>
            Network-based fraud indicators:
          </p>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {result.network_reasons.map((reason, idx) => (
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

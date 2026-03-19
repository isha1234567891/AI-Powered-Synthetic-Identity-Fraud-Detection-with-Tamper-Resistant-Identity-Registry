import React from 'react';
import Card from '../common/Card';
import RiskBadge from '../results/RiskBadge';
import { formatScore, formatDate, truncateHash } from '../../utils/formatters';

const RecentActivity = ({ identities }) => {
  if (!identities || identities.length === 0) {
    return (
      <Card title="Recent Activity">
        <p style={{ textAlign: 'center', color: '#6B7280', padding: '2rem' }}>
          No activity yet. Analyze an identity to get started.
        </p>
      </Card>
    );
  }

  const tableStyle = {
    width: '100%',
    borderCollapse: 'collapse',
    fontSize: '0.875rem'
  };

  const thStyle = {
    textAlign: 'left',
    padding: '0.75rem',
    backgroundColor: '#F9FAFB',
    borderBottom: '2px solid #E5E7EB',
    fontWeight: '600',
    color: '#374151',
    textTransform: 'uppercase',
    fontSize: '0.75rem',
    letterSpacing: '0.05em'
  };

  const tdStyle = {
    padding: '0.75rem',
    borderBottom: '1px solid #E5E7EB',
    color: '#111827'
  };

  const emailStyle = {
    color: '#6B7280',
    fontSize: '0.75rem'
  };

  return (
    <Card title="Recent Activity">
      <div style={{ overflowX: 'auto' }}>
        <table style={tableStyle}>
          <thead>
            <tr>
              <th style={thStyle}>Identity</th>
              <th style={thStyle}>Email</th>
              <th style={thStyle}>Risk Level</th>
              <th style={thStyle}>Score</th>
              <th style={thStyle}>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {identities.slice(0, 10).map((identity, idx) => (
              <tr key={idx}>
                <td style={tdStyle}>
                  <div style={{ fontWeight: '600' }}>{identity.name || 'N/A'}</div>
                  <div style={emailStyle}>
                    {truncateHash(identity.identity_hash, 16)}
                  </div>
                </td>
                <td style={tdStyle}>{identity.email || 'N/A'}</td>
                <td style={tdStyle}>
                  <RiskBadge riskLevel={identity.risk_level} size="small" />
                </td>
                <td style={tdStyle}>
                  <span style={{ fontWeight: '600' }}>
                    {formatScore(identity.final_score * 100 || identity.fraud_score)}
                  </span>
                </td>
                <td style={tdStyle}>
                  {formatDate(identity.timestamp || identity.created_at)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
};

export default RecentActivity;

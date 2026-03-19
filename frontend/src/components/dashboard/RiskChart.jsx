import React from 'react';
import Card from '../common/Card';
import { RISK_LEVELS } from '../../utils/constants';

const RiskChart = ({ data }) => {
  // Calculate totals
  const total = Object.values(data).reduce((sum, count) => sum + count, 0);

  if (total === 0) {
    return (
      <Card title="Risk Distribution">
        <p style={{ textAlign: 'center', color: '#6B7280', padding: '2rem' }}>
          No data available yet
        </p>
      </Card>
    );
  }

  const chartContainerStyle = {
    display: 'flex',
    gap: '2rem',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '1rem'
  };

  const pieChartStyle = {
    width: '200px',
    height: '200px',
    borderRadius: '50%',
    background: `conic-gradient(
      ${RISK_LEVELS.Low.color} 0deg ${(data.Low / total) * 360}deg,
      ${RISK_LEVELS.Medium.color} ${(data.Low / total) * 360}deg ${((data.Low + data.Medium) / total) * 360}deg,
      ${RISK_LEVELS.High.color} ${((data.Low + data.Medium) / total) * 360}deg ${((data.Low + data.Medium + data.High) / total) * 360}deg,
      ${RISK_LEVELS.Critical.color} ${((data.Low + data.Medium + data.High) / total) * 360}deg 360deg
    )`,
    boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
  };

  const legendStyle = {
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem'
  };

  const legendItemStyle = {
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem'
  };

  const colorBoxStyle = (color) => ({
    width: '20px',
    height: '20px',
    backgroundColor: color,
    borderRadius: '0.25rem'
  });

  const legendTextStyle = {
    fontSize: '0.875rem',
    color: '#374151'
  };

  const legendValueStyle = {
    fontWeight: '700',
    color: '#111827'
  };

  return (
    <Card title="Risk Distribution">
      <div style={chartContainerStyle}>
        <div style={pieChartStyle}></div>
        
        <div style={legendStyle}>
          {Object.entries(data).map(([level, count]) => {
            const percentage = ((count / total) * 100).toFixed(1);
            return (
              <div key={level} style={legendItemStyle}>
                <div style={colorBoxStyle(RISK_LEVELS[level].color)}></div>
                <div style={legendTextStyle}>
                  <span style={legendValueStyle}>{count}</span> {level} ({percentage}%)
                </div>
              </div>
            );
          })}
          <div style={{ ...legendItemStyle, marginTop: '0.5rem', paddingTop: '0.5rem', borderTop: '1px solid #E5E7EB' }}>
            <div style={legendTextStyle}>
              <span style={legendValueStyle}>Total: {total}</span> identities
            </div>
          </div>
        </div>
      </div>
    </Card>
  );
};

export default RiskChart;

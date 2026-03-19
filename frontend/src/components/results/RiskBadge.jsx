import React from 'react';
import { RISK_LEVELS } from '../../utils/constants';

const RiskBadge = ({ riskLevel, size = 'medium' }) => {
  const config = RISK_LEVELS[riskLevel] || RISK_LEVELS.Low;

  const sizes = {
    small: { padding: '0.25rem 0.5rem', fontSize: '0.75rem' },
    medium: { padding: '0.5rem 1rem', fontSize: '0.875rem' },
    large: { padding: '0.75rem 1.5rem', fontSize: '1rem' }
  };

  const badgeStyle = {
    display: 'inline-flex',
    alignItems: 'center',
    gap: '0.5rem',
    backgroundColor: config.bgColor,
    color: config.color,
    borderRadius: '9999px',
    fontWeight: '600',
    border: `2px solid ${config.color}`,
    ...sizes[size]
  };

  return (
    <span style={badgeStyle}>
      <span>{config.icon}</span>
      <span>{config.label}</span>
    </span>
  );
};

export default RiskBadge;

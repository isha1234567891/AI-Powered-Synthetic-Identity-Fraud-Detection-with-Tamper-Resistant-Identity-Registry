// Risk levels and their properties
export const RISK_LEVELS = {
  Low: {
    color: '#10B981',
    bgColor: '#D1FAE5',
    label: 'Low Risk',
    icon: '✓'
  },
  Medium: {
    color: '#F59E0B',
    bgColor: '#FEF3C7',
    label: 'Medium Risk',
    icon: '⚠'
  },
  High: {
    color: '#F97316',
    bgColor: '#FFEDD5',
    label: 'High Risk',
    icon: '⚠'
  },
  Critical: {
    color: '#EF4444',
    bgColor: '#FEE2E2',
    label: 'Critical Risk',
    icon: '✕'
  }
};

// API endpoints
export const API_ENDPOINTS = {
  REGISTER: '/register',
  VALIDATE_CHAIN: '/validate-chain'
};

// Form validation rules
export const VALIDATION_RULES = {
  PAN_LENGTH: 10,
  PHONE_LENGTH: 10,
  TRANSACTION_FEATURES_COUNT: 30
};

// Risk score thresholds
export const RISK_THRESHOLDS = {
  LOW: 70,
  MEDIUM: 50,
  HIGH: 30
};

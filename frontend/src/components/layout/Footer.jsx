import React from 'react';

const Footer = () => {
  const footerStyle = {
    backgroundColor: '#F9FAFB',
    borderTop: '1px solid #E5E7EB',
    padding: '1.5rem 2rem',
    marginTop: 'auto',
    textAlign: 'center',
    color: '#6B7280',
    fontSize: '0.875rem'
  };

  return (
    <footer style={footerStyle}>
      <p>© 2024 AI-Powered Fraud Detection System | Built with React + Flask</p>
    </footer>
  );
};

export default Footer;

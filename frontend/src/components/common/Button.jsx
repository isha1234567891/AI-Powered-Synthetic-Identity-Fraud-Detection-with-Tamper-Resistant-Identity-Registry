import React from 'react';

const Button = ({ 
  children, 
  onClick, 
  type = 'button', 
  variant = 'primary', 
  disabled = false,
  fullWidth = false 
}) => {
  const baseStyle = {
    padding: '0.75rem 1.5rem',
    borderRadius: '0.5rem',
    border: 'none',
    fontSize: '1rem',
    fontWeight: '500',
    cursor: disabled ? 'not-allowed' : 'pointer',
    transition: 'all 0.2s',
    width: fullWidth ? '100%' : 'auto'
  };

  const variants = {
    primary: {
      backgroundColor: disabled ? '#9CA3AF' : '#1E40AF',
      color: '#FFFFFF',
      hover: '#1E3A8A'
    },
    secondary: {
      backgroundColor: disabled ? '#E5E7EB' : '#F3F4F6',
      color: disabled ? '#9CA3AF' : '#374151',
      hover: '#E5E7EB'
    },
    danger: {
      backgroundColor: disabled ? '#FCA5A5' : '#EF4444',
      color: '#FFFFFF',
      hover: '#DC2626'
    }
  };

  const style = { ...baseStyle, ...variants[variant] };

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      style={style}
      onMouseEnter={(e) => !disabled && (e.target.style.opacity = '0.9')}
      onMouseLeave={(e) => !disabled && (e.target.style.opacity = '1')}
    >
      {children}
    </button>
  );
};

export default Button;

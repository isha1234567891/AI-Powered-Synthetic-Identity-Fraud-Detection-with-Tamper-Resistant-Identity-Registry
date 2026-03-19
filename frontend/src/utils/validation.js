// Email validation
export const validateEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

// Phone validation (10 digits)
export const validatePhone = (phone) => {
  const phoneRegex = /^\d{10}$/;
  return phoneRegex.test(String(phone).trim());
};

// PAN validation (exactly 10 alphanumeric characters)
export const validatePAN = (pan) => {
  const trimmed = String(pan).trim();
  return trimmed && trimmed.length === 10 && /^[A-Za-z0-9]{10}$/.test(trimmed);
};

// IP address validation
export const validateIP = (ip) => {
  const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/;
  if (!ipRegex.test(ip)) return false;
  
  const parts = ip.split('.');
  return parts.every(part => {
    const num = parseInt(part, 10);
    return num >= 0 && num <= 255;
  });
};

// Device ID validation
export const validateDeviceId = (deviceId) => {
  return deviceId && /^[A-Za-z0-9_-]+$/.test(deviceId);
};

// Name validation
export const validateName = (name) => {
  return name && String(name).trim().length >= 2;
};

// Transaction features validation
export const validateTransactionFeatures = (features) => {
  if (!Array.isArray(features)) return false;
  if (features.length !== 30) return false;
  return features.every(f => typeof f === 'number' && !isNaN(f));
};

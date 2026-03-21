export const validateName = (name) => name && name.trim().length >= 2;

export const validateEmail = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

export const validatePhone = (phone) => /^\d{10}$/.test(phone);

export const validatePAN = (pan) => /^[A-Z0-9]{10}$/.test(pan?.toUpperCase());

export const validateDeviceId = (deviceId) => deviceId && deviceId.trim().length >= 3;

export const validateIP = (ip) =>
  /^(25[0-5]|2[0-4]\d|[01]?\d\d?)\.(25[0-5]|2[0-4]\d|[01]?\d\d?)\.(25[0-5]|2[0-4]\d|[01]?\d\d?)\.(25[0-5]|2[0-4]\d|[01]?\d\d?)$/.test(ip);

export const validateAmount = (amount) => !isNaN(amount) && parseFloat(amount) >= 0;

export const validateBalance = (balance) => !isNaN(balance) && parseFloat(balance) >= 0;

export const validateTransactionType = (type) =>
  ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'CASH_IN', 'DEBIT'].includes(type);

export const validateRecipientId = (recipientId) => {
  // Optional field - if empty, it's valid
  if (!recipientId || recipientId.trim() === '') return true;
  // If provided, must be alphanumeric and reasonable length (3-20 chars)
  return /^[A-Z0-9]{3,20}$/i.test(recipientId.trim());
};

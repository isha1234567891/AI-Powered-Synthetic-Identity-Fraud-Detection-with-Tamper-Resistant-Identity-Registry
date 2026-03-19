import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Register new identity
export const registerIdentity = async (data) => {
  try {
    const response = await api.post('/register', data);
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.error || error.message || 'Registration failed'
    };
  }
};

// Validate blockchain
export const validateBlockchain = async () => {
  try {
    const response = await api.get('/validate-chain');
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.error || error.message || 'Validation failed'
    };
  }
};

// Get all identities with statistics
export const getIdentities = async () => {
  try {
    const response = await api.get('/identities');
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.error || error.message || 'Failed to fetch identities'
    };
  }
};

export default api;

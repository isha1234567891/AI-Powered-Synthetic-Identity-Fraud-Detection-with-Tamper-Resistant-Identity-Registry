import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Register new user (identity verification only)
export const registerUser = async (data) => {
  try {
    const response = await api.post('/register', data);
    return { success: true, data: response.data };
  } catch (error) {
    // Handle 403 (rejected identity) as a successful response with data
    if (error.response && error.response.status === 403) {
      return { success: true, data: error.response.data };
    }
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Registration failed'
    };
  }
};

// Submit transaction (fraud detection)
export const submitTransaction = async (data) => {
  try {
    const response = await api.post('/transaction', data);
    return { success: true, data: response.data };
  } catch (error) {
    // Handle 403 (user not authorized) as error with message
    if (error.response && error.response.status === 403) {
      return {
        success: false,
        error: error.response.data?.message || 'User not authorized to transact'
      };
    }
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Transaction failed'
    };
  }
};

// Get user details
export const getUser = async (userId) => {
  try {
    const response = await api.get(`/user/${userId}`);
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Failed to fetch user'
    };
  }
};

// Get user transactions
export const getUserTransactions = async (userId, limit = 100) => {
  try {
    const response = await api.get(`/user/${userId}/transactions?limit=${limit}`);
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Failed to fetch transactions'
    };
  }
};

// Get all users
export const getAllUsers = async () => {
  try {
    const response = await api.get('/users');
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Failed to fetch users'
    };
  }
};

// Get all transactions
export const getAllTransactions = async (limit = 100) => {
  try {
    const response = await api.get(`/transactions?limit=${limit}`);
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Failed to fetch transactions'
    };
  }
};

// Register identity (for fraud analysis testing)
export const registerIdentity = async (data) => {
  try {
    const response = await api.post('/register', data);
    return { success: true, data: response.data };
  } catch (error) {
    // Handle 403 (rejected identity) as a successful response with data
    if (error.response && error.response.status === 403) {
      return { success: true, data: error.response.data };
    }
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Registration failed'
    };
  }
};

// Register identity - TEST MODE (skips face verification)
export const registerIdentityTest = async (data) => {
  try {
    // Exclude face_image for test endpoint
    const testData = {
      name: data.name,
      email: data.email,
      phone: data.phone,
      pan: data.pan,
      ip_address: data.ip_address
    };
    const response = await api.post('/register-test', testData);
    return { success: true, data: response.data };
  } catch (error) {
    // Handle 403 (rejected identity) as a successful response with data
    if (error.response && error.response.status === 403) {
      return { success: true, data: error.response.data };
    }
    return {
      success: false,
      error: error.response?.data?.message || error.message || 'Registration failed'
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


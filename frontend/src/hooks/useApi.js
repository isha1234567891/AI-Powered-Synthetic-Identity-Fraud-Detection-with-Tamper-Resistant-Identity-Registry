import { useState } from 'react';

export const useApi = (apiFunction) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  const execute = async (...args) => {
    setLoading(true);
    setError(null);
    
    const result = await apiFunction(...args);
    
    if (result.success) {
      setData(result.data);
      setError(null);
    } else {
      setError(result.error);
      setData(null);
    }
    
    setLoading(false);
    return result;
  };

  const reset = () => {
    setLoading(false);
    setError(null);
    setData(null);
  };

  return { loading, error, data, execute, reset };
};

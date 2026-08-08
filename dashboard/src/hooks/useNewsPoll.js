import { useState } from 'react';
import { newsApi } from '../services/api';

export const useNewsPoll = () => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState([]);

  const startPolling = async (taskId) => {
    setLoading(true);
    const interval = setInterval(async () => {
      const status = await newsApi.checkStatus(taskId);
      
      if (status.status === "COMPLETED") {
        setResults(status.articles);
        setLoading(false);
        clearInterval(interval);
      }
    }, 3000); // Check every 3 seconds
  };

  return { startPolling, loading, results };
};
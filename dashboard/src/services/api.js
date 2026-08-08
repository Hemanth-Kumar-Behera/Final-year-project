// src/services/api.js
import axios from 'axios';

// Use 127.0.0.1 (it's more stable than 'localhost' on Windows)
const API_BASE_URL = 'http://127.0.0.1:8000/api'; 

export const fetchClusteredNews = async () => {
    try {
        // This hits http://127.0.0.1:8000/api/news/dashboard
        const response = await axios.get(`${API_BASE_URL}/news/dashboard`);
        return response.data.clusters || []; 
    } catch (error) {
        console.error("Connection Failed:", error);
        return [];
    }
};
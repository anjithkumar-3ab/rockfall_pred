import axios from 'axios';
import type { AxiosInstance, AxiosRequestConfig } from 'axios';

// Create a base API client with configuration
const createApiClient = (config?: AxiosRequestConfig): AxiosInstance => {
  const client = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
    headers: {
      'Content-Type': 'application/json',
    },
    timeout: 30000,
    ...config,
  });

  // Request interceptor
  client.interceptors.request.use(
    (config) => {
      // You can add token handling here if needed
      // const token = localStorage.getItem('token');
      // if (token) {
      //   config.headers['Authorization'] = `Bearer ${token}`;
      // }
      return config;
    },
    (error) => {
      return Promise.reject(error);
    }
  );

  // Response interceptor
  client.interceptors.response.use(
    (response) => {
      return response;
    },
    (error) => {
      // Handle common errors here
      if (error.response) {
        // Server responded with a status code outside of 2xx range
        console.error('API Error:', error.response.data);
      } else if (error.request) {
        // The request was made but no response was received
        console.error('API No Response:', error.request);
      } else {
        // Something happened in setting up the request
        console.error('API Request Error:', error.message);
      }
      return Promise.reject(error);
    }
  );

  return client;
};

export const apiClient = createApiClient();

export default apiClient;
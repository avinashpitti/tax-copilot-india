import axios from 'axios';

const API = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api',
});

export const calculateTax = (payload) => API.post('/tax/calculate', payload);
export const fetchTaxHistory = () => API.get('/tax/history');
export const deleteTaxRecord = (id) => API.delete(`/tax/history/${id}`);
export const askTaxCopilot = (question, recordId = null) =>
  API.post('/chat', { question, record_id: recordId });
import { useState, useEffect } from 'react';
import { calculateTax, fetchTaxHistory, deleteTaxRecord } from './api';
import TaxForm from './components/TaxForm';
import TaxComparisonCard from './components/TaxComparisonCard';
import TaxChatPanel from './components/TaxChatPanel';
import HistoryList from './components/HistoryList';

export default function App() {
  const [comparisonResult, setComparisonResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [activeRecordId, setActiveRecordId] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadHistory = async () => {
    try {
      const res = await fetchTaxHistory();
      setHistory(res.data);
      if (res.data.length > 0 && !activeRecordId) {
        setActiveRecordId(res.data[0].id);
      }
    } catch (err) {
      console.error('Failed to fetch history:', err);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleCalculate = async (formData) => {
    setLoading(true);
    try {
      const res = await calculateTax(formData);
      setComparisonResult(res.data);
      setActiveRecordId(res.data.record_id);
      await loadHistory();
    } catch (err) {
      alert('Calculation error: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await deleteTaxRecord(id);
      if (activeRecordId === id) setActiveRecordId(null);
      await loadHistory();
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  return (
    <div className="bg-body-tertiary min-vh-100 pb-5">
      <nav className="navbar navbar-dark bg-dark shadow-sm mb-4">
        <div className="container">
          <span className="navbar-brand fw-bold">
            AI Personal Tax & Wealth Co-Pilot (India)
          </span>
          <span className="text-light small">
            React + FastAPI + MySQL + Gemini RAG
          </span>
        </div>
      </nav>

      <div className="container">
        <div className="row g-4">
          <div className="col-lg-6">
            <TaxForm onCalculate={handleCalculate} loading={loading} />
            <HistoryList
              history={history}
              activeRecordId={activeRecordId}
              onSelect={(id) => setActiveRecordId(id)}
              onDelete={handleDelete}
            />
          </div>

          <div className="col-lg-6">
            <TaxComparisonCard result={comparisonResult} />
            <TaxChatPanel activeRecordId={activeRecordId} />
          </div>
        </div>
      </div>
    </div>
  );
}
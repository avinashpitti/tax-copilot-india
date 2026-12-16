import { useState } from 'react';
import { parseDocument } from '../api';

export default function TaxForm({ onCalculate, loading }) {
  const [formData, setFormData] = useState({
    profile_name: 'FY 2026-27 Salary Plan',
    financial_year: '2026-27',
    age_bracket: 'below_60',
    is_salaried: true,
    gross_salary: 1450000,
    basic_salary: 600000,
    hra_received: 240000,
    rent_paid: 216000,
    is_metro_city: true,
    other_income: 25000,
    sec_80c: 90000,
    sec_80ccd_1b: 0,
    sec_80d_self: 15000,
    sec_80d_parents: 0,
    sec_24b_home_loan: 0,
  });

  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState(null);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]:
        type === 'checkbox'
          ? checked
          : type === 'number'
          ? Number(value) || 0
          : value,
    }));
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setUploadMessage(null);

    try {
      const res = await parseDocument(file);
      const extracted = res.data.extracted_data || {};

      setFormData((prev) => ({
        ...prev,
        profile_name: extracted.profile_name || extracted.scenario_name || prev.profile_name,
        age_bracket: extracted.age_bracket || prev.age_bracket,
        is_salaried: extracted.is_salaried ?? prev.is_salaried,
        is_metro_city: extracted.is_metro_city ?? prev.is_metro_city,
        gross_salary: Number(extracted.gross_salary ?? prev.gross_salary) || 0,
        basic_salary: Number(extracted.basic_salary ?? prev.basic_salary) || 0,
        hra_received: Number(extracted.hra_received ?? prev.hra_received) || 0,
        rent_paid: Number(extracted.rent_paid ?? extracted.annual_rent_paid ?? prev.rent_paid) || 0,
        other_income: Number(extracted.other_income ?? prev.other_income) || 0,
        sec_80c: Number(extracted.sec_80c ?? extracted.deduction_80c ?? prev.sec_80c) || 0,
        sec_80ccd_1b: Number(extracted.sec_80ccd_1b ?? extracted.deduction_80ccd_1b ?? prev.sec_80ccd_1b) || 0,
        sec_80d_self: Number(extracted.sec_80d_self ?? extracted.deduction_80d_self ?? prev.sec_80d_self) || 0,
        sec_80d_parents: Number(extracted.sec_80d_parents ?? extracted.deduction_80d_parents ?? prev.sec_80d_parents) || 0,
        sec_24b_home_loan: Number(extracted.sec_24b_home_loan ?? extracted.deduction_24b_home_loan ?? prev.sec_24b_home_loan) || 0,
      }));

      setUploadMessage({
        type: 'success',
        text: `Auto-filled from "${res.data.filename}". Review values and click Compare Regimes & Save.`,
      });
    } catch (err) {
      setUploadMessage({
        type: 'danger',
        text: err.response?.data?.detail || err.message || 'Failed to parse document.',
      });
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onCalculate(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="card shadow-sm border-0 mb-4">
      <div className="card-header bg-dark text-white fw-semibold">
        1. Income & Deduction Details (Annual ₹)
      </div>
      <div className="card-body">
        <div className="p-3 mb-3 bg-light border rounded">
          <div className="d-flex justify-content-between align-items-center mb-2">
            <span className="small fw-semibold text-dark">
              Auto-Fill from Form-16 (.pdf) or Salary CSV
            </span>
            <a
              href={`${import.meta.env.BASE_URL}sample_salary_statement.csv`}
              download="sample_salary_statement.csv"
              className="small text-decoration-none fw-semibold"
            >
              Download Sample CSV
            </a>
          </div>
          <input
            type="file"
            accept=".pdf,.csv"
            className="form-control form-control-sm"
            onChange={handleFileUpload}
            disabled={uploading}
          />
          {uploading && (
            <div className="small text-primary mt-2">
              Parsing document and extracting tax figures...
            </div>
          )}
          {uploadMessage && (
            <div className={`small text-${uploadMessage.type} mt-2`}>
              {uploadMessage.text}
            </div>
          )}
        </div>

        <div className="row g-3">
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Scenario Name</label>
            <input
              type="text"
              className="form-control form-control-sm"
              name="profile_name"
              value={formData.profile_name}
              onChange={handleChange}
              required
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Age Bracket</label>
            <select
              className="form-select form-select-sm"
              name="age_bracket"
              value={formData.age_bracket}
              onChange={handleChange}
            >
              <option value="below_60">Below 60 Years</option>
              <option value="60_to_80">Senior Citizen (60 - 80)</option>
              <option value="above_80">Super Senior (Above 80)</option>
            </select>
          </div>

          <div className="col-md-6">
            <label className="form-label small fw-semibold">Gross Salary (₹)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="gross_salary"
              value={formData.gross_salary}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Other Income (₹)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="other_income"
              value={formData.other_income}
              onChange={handleChange}
            />
          </div>

          <div className="col-md-4">
            <label className="form-label small fw-semibold">Basic Salary (₹)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="basic_salary"
              value={formData.basic_salary}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-4">
            <label className="form-label small fw-semibold">HRA Received (₹)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="hra_received"
              value={formData.hra_received}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-4">
            <label className="form-label small fw-semibold">Annual Rent Paid (₹)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="rent_paid"
              value={formData.rent_paid}
              onChange={handleChange}
            />
          </div>

          <div className="col-12 d-flex gap-4">
            <div className="form-check">
              <input
                className="form-check-input"
                type="checkbox"
                name="is_metro_city"
                checked={formData.is_metro_city}
                onChange={handleChange}
                id="metroCheck"
              />
              <label className="form-check-label small" htmlFor="metroCheck">
                Metro City (50% HRA)
              </label>
            </div>
            <div className="form-check">
              <input
                className="form-check-input"
                type="checkbox"
                name="is_salaried"
                checked={formData.is_salaried}
                onChange={handleChange}
                id="salariedCheck"
              />
              <label className="form-check-label small" htmlFor="salariedCheck">
                Salaried (Standard Deduction)
              </label>
            </div>
          </div>

          <hr className="my-2" />
          <div className="col-12 small fw-bold text-secondary">
            Old Regime Deductions
          </div>

          <div className="col-md-6">
            <label className="form-label small">Section 80C (Max ₹1.5L)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="sec_80c"
              value={formData.sec_80c}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small">Sec 80CCD(1B) NPS (Max ₹50k)</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="sec_80ccd_1b"
              value={formData.sec_80ccd_1b}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-4">
            <label className="form-label small">80D Self Health</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="sec_80d_self"
              value={formData.sec_80d_self}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-4">
            <label className="form-label small">80D Parents Health</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="sec_80d_parents"
              value={formData.sec_80d_parents}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-4">
            <label className="form-label small">24(b) Home Loan Int.</label>
            <input
              type="number"
              className="form-control form-control-sm"
              name="sec_24b_home_loan"
              value={formData.sec_24b_home_loan}
              onChange={handleChange}
            />
          </div>
        </div>

        <button
          type="submit"
          className="btn btn-primary w-100 mt-3 fw-semibold"
          disabled={loading}
        >
          {loading ? 'Calculating & Saving...' : 'Compare Regimes & Save'}
        </button>
      </div>
    </form>
  );
}
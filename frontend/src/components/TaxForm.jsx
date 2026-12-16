import { useState } from 'react';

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
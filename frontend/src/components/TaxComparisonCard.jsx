const formatINR = (num) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(num || 0);

export default function TaxComparisonCard({ result }) {
  if (!result) return null;

  const { old_regime, new_regime, recommended_regime, tax_savings, record_id } = result;

  return (
    <div className="card shadow-sm border-0 mb-4">
      <div className="card-header bg-success text-white d-flex justify-content-between align-items-center">
        <span className="fw-semibold">
          Recommended: {recommended_regime} (Saves {formatINR(tax_savings)})
        </span>
        <span className="badge bg-light text-dark">Record #{record_id}</span>
      </div>
      <div className="card-body">
        <div className="table-responsive">
          <table className="table table-bordered table-sm align-middle mb-0">
            <thead className="table-light">
              <tr>
                <th>Component</th>
                <th className="text-end">Old Tax Regime</th>
                <th className="text-end">New Tax Regime</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Gross Total Income</td>
                <td className="text-end">{formatINR(old_regime.gross_total_income)}</td>
                <td className="text-end">{formatINR(new_regime.gross_total_income)}</td>
              </tr>
              <tr>
                <td>Total Deductions</td>
                <td className="text-end text-success">- {formatINR(old_regime.total_deductions)}</td>
                <td className="text-end text-success">- {formatINR(new_regime.total_deductions)}</td>
              </tr>
              <tr className="fw-semibold">
                <td>Net Taxable Income</td>
                <td className="text-end">{formatINR(old_regime.net_taxable_income)}</td>
                <td className="text-end">{formatINR(new_regime.net_taxable_income)}</td>
              </tr>
              <tr>
                <td>Base Tax (Before Rebate)</td>
                <td className="text-end">{formatINR(old_regime.base_tax)}</td>
                <td className="text-end">{formatINR(new_regime.base_tax)}</td>
              </tr>
              <tr>
                <td>Section 87A Rebate</td>
                <td className="text-end text-success">- {formatINR(old_regime.rebate_87a)}</td>
                <td className="text-end text-success">- {formatINR(new_regime.rebate_87a)}</td>
              </tr>
              <tr>
                <td>4% Health & Edu Cess</td>
                <td className="text-end">{formatINR(old_regime.cess_4_percent)}</td>
                <td className="text-end">{formatINR(new_regime.cess_4_percent)}</td>
              </tr>
              <tr className="table-warning fw-bold">
                <td>Total Tax Payable</td>
                <td className="text-end">{formatINR(old_regime.total_tax_payable)}</td>
                <td className="text-end">{formatINR(new_regime.total_tax_payable)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
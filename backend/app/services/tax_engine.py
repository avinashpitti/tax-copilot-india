from app.schemas import TaxInput, RegimeResult, SlabBreakdownItem, TaxComparisonResponse


def _apply_progressive_slabs(taxable_income: float, slabs: list[tuple[float, float, str]]) -> tuple[float, list[SlabBreakdownItem]]:
    """
    slabs format: [(upper_limit, rate, label), ...]
    Example: [(400000, 0.0, "Up to ₹4L"), (800000, 0.05, "₹4L - ₹8L"), ...]
    """
    total_tax = 0.0
    prev_limit = 0.0
    breakdown = []

    for upper_limit, rate, label in slabs:
        if taxable_income > prev_limit:
            taxable_in_slab = min(taxable_income, upper_limit) - prev_limit
            tax_in_slab = taxable_in_slab * rate
            total_tax += tax_in_slab
            breakdown.append(
                SlabBreakdownItem(
                    slab_range=label,
                    rate_percent=round(rate * 100, 2),
                    taxable_amount=round(taxable_in_slab, 2),
                    tax_amount=round(tax_in_slab, 2),
                )
            )
            prev_limit = upper_limit
        else:
            break

    return total_tax, breakdown


def calculate_hra_exemption(basic_salary: float, hra_received: float, rent_paid: float, is_metro: bool) -> float:
    if rent_paid <= 0 or hra_received <= 0 or basic_salary <= 0:
        return 0.0
    cond_1 = hra_received
    cond_2 = max(0.0, rent_paid - (0.10 * basic_salary))
    cond_3 = (0.50 if is_metro else 0.40) * basic_salary
    return round(min(cond_1, cond_2, cond_3), 2)


def calculate_new_regime(data: TaxInput) -> RegimeResult:
    gross_income = data.gross_salary + data.other_income
    std_deduction = min(75000.0, data.gross_salary) if data.is_salaried else 0.0
    net_taxable = max(0.0, gross_income - std_deduction)

    slabs = [
        (400000, 0.00, "Up to ₹4,00,000"),
        (800000, 0.05, "₹4,00,001 - ₹8,00,000"),
        (1200000, 0.10, "₹8,00,001 - ₹12,00,000"),
        (1600000, 0.15, "₹12,00,001 - ₹16,00,000"),
        (2000000, 0.20, "₹16,00,001 - ₹20,00,000"),
        (2400000, 0.25, "₹20,00,001 - ₹24,00,000"),
        (float("inf"), 0.30, "Above ₹24,00,000"),
    ]

    base_tax, breakdown = _apply_progressive_slabs(net_taxable, slabs)

    # Section 87A Rebate: Up to ₹60,000 if net taxable income <= ₹12,00,000
    rebate = min(base_tax, 60000.0) if net_taxable <= 1200000 else 0.0
    tax_after_rebate = max(0.0, base_tax - rebate)
    cess = tax_after_rebate * 0.04
    total_tax = round(tax_after_rebate + cess, 2)
    effective_rate = round((total_tax / gross_income * 100), 2) if gross_income > 0 else 0.0

    return RegimeResult(
        regime_name="New Tax Regime (u/s 115BAC)",
        gross_total_income=round(gross_income, 2),
        total_deductions=round(std_deduction, 2),
        net_taxable_income=round(net_taxable, 2),
        base_tax=round(base_tax, 2),
        rebate_87a=round(rebate, 2),
        cess_4_percent=round(cess, 2),
        total_tax_payable=total_tax,
        effective_tax_rate=effective_rate,
        slab_breakdown=breakdown,
    )


def calculate_old_regime(data: TaxInput) -> tuple[RegimeResult, dict]:
    gross_income = data.gross_salary + data.other_income

    std_deduction = min(50000.0, data.gross_salary) if data.is_salaried else 0.0
    hra_exempt = calculate_hra_exemption(data.basic_salary, data.hra_received, data.rent_paid, data.is_metro_city) if data.is_salaried else 0.0

    capped_80c = min(data.sec_80c, 150000.0)
    capped_80ccd = min(data.sec_80ccd_1b, 50000.0)
    self_80d_limit = 50000.0 if data.age_bracket != "below_60" else 25000.0
    capped_80d_self = min(data.sec_80d_self, self_80d_limit)
    capped_80d_parents = min(data.sec_80d_parents, 50000.0)
    capped_24b = min(data.sec_24b_home_loan, 200000.0)

    total_deductions = std_deduction + hra_exempt + capped_80c + capped_80ccd + capped_80d_self + capped_80d_parents + capped_24b
    net_taxable = max(0.0, gross_income - total_deductions)

    # Age-dependent basic exemption limit
    if data.age_bracket == "above_80":
        slabs = [
            (500000, 0.00, "Up to ₹5,00,000"),
            (1000000, 0.20, "₹5,00,001 - ₹10,00,000"),
            (float("inf"), 0.30, "Above ₹10,00,000"),
        ]
    elif data.age_bracket == "60_to_80":
        slabs = [
            (300000, 0.00, "Up to ₹3,00,000"),
            (500000, 0.05, "₹3,00,001 - ₹5,00,000"),
            (1000000, 0.20, "₹5,00,001 - ₹10,00,000"),
            (float("inf"), 0.30, "Above ₹10,00,000"),
        ]
    else:
        slabs = [
            (250000, 0.00, "Up to ₹2,50,000"),
            (500000, 0.05, "₹2,50,001 - ₹5,00,000"),
            (1000000, 0.20, "₹5,00,001 - ₹10,00,000"),
            (float("inf"), 0.30, "Above ₹10,00,000"),
        ]

    base_tax, breakdown = _apply_progressive_slabs(net_taxable, slabs)

    # Section 87A Rebate: Up to ₹12,500 if net taxable income <= ₹5,00,000
    rebate = min(base_tax, 12500.0) if net_taxable <= 500000 else 0.0
    tax_after_rebate = max(0.0, base_tax - rebate)
    cess = tax_after_rebate * 0.04
    total_tax = round(tax_after_rebate + cess, 2)
    effective_rate = round((total_tax / gross_income * 100), 2) if gross_income > 0 else 0.0

    # Track unused deduction headroom for the AI Co-Pilot later
    unused_headroom = {
        "sec_80c_remaining": max(0.0, 150000.0 - capped_80c),
        "sec_80ccd_1b_nps_remaining": max(0.0, 50000.0 - capped_80ccd),
        "sec_80d_self_remaining": max(0.0, self_80d_limit - capped_80d_self),
    }

    result = RegimeResult(
        regime_name="Old Tax Regime",
        gross_total_income=round(gross_income, 2),
        total_deductions=round(total_deductions, 2),
        net_taxable_income=round(net_taxable, 2),
        base_tax=round(base_tax, 2),
        rebate_87a=round(rebate, 2),
        cess_4_percent=round(cess, 2),
        total_tax_payable=total_tax,
        effective_tax_rate=effective_rate,
        slab_breakdown=breakdown,
    )
    return result, unused_headroom


def compare_tax_regimes(data: TaxInput) -> TaxComparisonResponse:
    new_res = calculate_new_regime(data)
    old_res, unused_headroom = calculate_old_regime(data)

    if new_res.total_tax_payable <= old_res.total_tax_payable:
        recommended = "New Tax Regime"
        savings = round(old_res.total_tax_payable - new_res.total_tax_payable, 2)
    else:
        recommended = "Old Tax Regime"
        savings = round(new_res.total_tax_payable - old_res.total_tax_payable, 2)

    return TaxComparisonResponse(
        old_regime=old_res,
        new_regime=new_res,
        recommended_regime=recommended,
        tax_savings=savings,
        unused_old_deductions=unused_headroom,
    )
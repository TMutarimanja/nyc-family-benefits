"""Childcare cost calculator service."""


def calculate_childcare_costs(
    cost_type,
    rate,
    hours_per_week=40,
    weeks_per_year=50,
    subsidy_monthly=0,
    num_children=1,
    free_seat_annual=0,
):
    """
    Calculate childcare costs and show subsidy / free-seat impact.

    free_seat_annual: estimated value of free 3-K/Pre-K already reflected in
    the monthly subsidy figure from the screener (avoid double-counting in UI
    by treating free_seat as informational when subsidy already includes it).
    """
    if cost_type == "hourly":
        weekly_cost = rate * hours_per_week
    else:
        weekly_cost = rate

    weekly_cost_total = weekly_cost * num_children
    annual_cost = weekly_cost_total * weeks_per_year
    monthly_cost = annual_cost / 12

    annual_subsidy = subsidy_monthly * 12
    # Cap relief at the cost of care so we never show negative "profit"
    annual_relief = min(annual_cost, annual_subsidy)
    annual_after_subsidy = max(0, annual_cost - annual_relief)
    monthly_after_subsidy = annual_after_subsidy / 12

    nyc_averages = {
        "infant_center": 26400,  # ~$2200/mo updated ballpark
        "toddler_center": 22800,
        "preschool_center": 19200,
        "family_daycare": 16800,
        "nanny_share": 31200,
        "full_time_nanny": 54000,
    }

    comparisons = []
    for care_type, avg_cost in nyc_averages.items():
        diff = avg_cost - annual_cost
        label = care_type.replace("_", " ").title()
        comparisons.append({
            "type": label,
            "annual_cost": avg_cost,
            "monthly_cost": avg_cost / 12,
            "difference": diff,
            "is_savings": diff > 0,
        })

    coop_savings_low = int(annual_after_subsidy * 0.30)
    coop_savings_high = int(annual_after_subsidy * 0.50)

    days_per_week = 5
    daily_cost = weekly_cost_total / days_per_week
    effective_hourly = weekly_cost_total / hours_per_week if hours_per_week > 0 else 0

    return {
        "weekly_cost": round(weekly_cost_total, 2),
        "monthly_cost": round(monthly_cost, 2),
        "annual_cost": round(annual_cost, 2),
        "daily_cost": round(daily_cost, 2),
        "effective_hourly": round(effective_hourly, 2),
        "subsidy_monthly": round(subsidy_monthly, 2),
        "annual_subsidy": round(annual_relief, 2),
        "annual_after_subsidy": round(annual_after_subsidy, 2),
        "monthly_after_subsidy": round(monthly_after_subsidy, 2),
        "coop_savings_low": coop_savings_low,
        "coop_savings_high": coop_savings_high,
        "comparisons": comparisons,
        "num_children": num_children,
        "weeks_per_year": weeks_per_year,
        "hours_per_week": hours_per_week,
        "free_seat_annual": round(free_seat_annual or 0, 2),
        "pct_covered": round((annual_relief / annual_cost) * 100, 1) if annual_cost else 0,
    }

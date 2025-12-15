"""Childcare cost calculator service."""


def calculate_childcare_costs(cost_type, rate, hours_per_week=40, weeks_per_year=50, 
                               subsidy_monthly=0, num_children=1):
    """
    Calculate comprehensive childcare costs and potential savings.
    
    Args:
        cost_type: 'weekly' or 'hourly'
        rate: Dollar amount (weekly cost or hourly rate)
        hours_per_week: Hours of care per week (for hourly calculation)
        weeks_per_year: Weeks of childcare needed per year
        subsidy_monthly: Monthly subsidy amount received
        num_children: Number of children in care
    
    Returns:
        Dictionary with cost breakdowns and savings comparisons
    """
    # Calculate base weekly cost
    if cost_type == 'hourly':
        weekly_cost = rate * hours_per_week
    else:
        weekly_cost = rate
    
    # Apply for all children
    weekly_cost_total = weekly_cost * num_children
    
    # Calculate annual and monthly costs
    annual_cost = weekly_cost_total * weeks_per_year
    monthly_cost = annual_cost / 12
    
    # Calculate subsidy impact
    annual_subsidy = subsidy_monthly * 12
    annual_after_subsidy = max(0, annual_cost - annual_subsidy)
    monthly_after_subsidy = annual_after_subsidy / 12
    
    # NYC average childcare costs for comparison (2024 estimates)
    nyc_averages = {
        'infant_center': 24000,  # $2000/month
        'toddler_center': 20400,  # $1700/month
        'preschool_center': 18000,  # $1500/month
        'family_daycare': 15600,  # $1300/month
        'nanny_share': 30000,  # $2500/month
        'full_time_nanny': 52000  # $4333/month
    }
    
    # Calculate comparisons
    comparisons = []
    for care_type, avg_cost in nyc_averages.items():
        diff = avg_cost - annual_cost
        label = care_type.replace('_', ' ').title()
        comparisons.append({
            'type': label,
            'annual_cost': avg_cost,
            'monthly_cost': avg_cost / 12,
            'difference': diff,
            'is_savings': diff > 0
        })
    
    # Co-op savings estimate (30-50% savings)
    coop_savings_low = int(annual_cost * 0.30)
    coop_savings_high = int(annual_cost * 0.50)
    
    # Calculate daily and hourly rates
    days_per_week = 5  # Assume 5-day week
    daily_cost = weekly_cost_total / days_per_week
    effective_hourly = weekly_cost_total / hours_per_week if hours_per_week > 0 else 0
    
    return {
        'weekly_cost': round(weekly_cost_total, 2),
        'monthly_cost': round(monthly_cost, 2),
        'annual_cost': round(annual_cost, 2),
        'daily_cost': round(daily_cost, 2),
        'effective_hourly': round(effective_hourly, 2),
        'subsidy_monthly': round(subsidy_monthly, 2),
        'annual_subsidy': round(annual_subsidy, 2),
        'annual_after_subsidy': round(annual_after_subsidy, 2),
        'monthly_after_subsidy': round(monthly_after_subsidy, 2),
        'coop_savings_low': coop_savings_low,
        'coop_savings_high': coop_savings_high,
        'comparisons': comparisons,
        'num_children': num_children,
        'weeks_per_year': weeks_per_year,
        'hours_per_week': hours_per_week
    }
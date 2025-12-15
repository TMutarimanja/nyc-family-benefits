"""Tools routes for the application."""
from flask import Blueprint, render_template, request
from ..services.calculator import calculate_childcare_costs

tools_bp = Blueprint('tools', __name__, url_prefix='/tools')


@tools_bp.route('/childcare-calculator', methods=['GET', 'POST'])
def childcare_calculator():
    """Handle the childcare cost calculator."""
    results = None
    form_data = {}
    
    if request.method == 'POST':
        # Get form data
        cost_type = request.form.get('cost_type', 'weekly')
        rate = request.form.get('rate', type=float, default=0)
        hours_per_week = request.form.get('hours_per_week', type=float, default=40)
        weeks_per_year = request.form.get('weeks_per_year', type=int, default=50)
        subsidy_monthly = request.form.get('subsidy_monthly', type=float, default=0)
        num_children = request.form.get('num_children', type=int, default=1)
        
        form_data = {
            'cost_type': cost_type,
            'rate': rate,
            'hours_per_week': hours_per_week,
            'weeks_per_year': weeks_per_year,
            'subsidy_monthly': subsidy_monthly,
            'num_children': num_children
        }
        
        results = calculate_childcare_costs(
            cost_type=cost_type,
            rate=rate,
            hours_per_week=hours_per_week,
            weeks_per_year=weeks_per_year,
            subsidy_monthly=subsidy_monthly,
            num_children=num_children
        )
    
    return render_template(
        'tools/calculator.html',
        results=results,
        form_data=form_data
    )
"""Benefits routes for the application."""
from flask import Blueprint, render_template, request, redirect, url_for, session
from ..services.benefits_engine import optimize_benefits

benefits_bp = Blueprint('benefits', __name__, url_prefix='/benefits')


@benefits_bp.route('/screener', methods=['GET', 'POST'])
def screener():
    """Handle the benefits screener form."""
    if request.method == 'POST':
        # Get form data
        zip_code = request.form.get('zip_code', '').strip()
        income = request.form.get('income', type=int, default=0)
        family_size = request.form.get('family_size', type=int, default=1)
        num_children = request.form.get('num_children', type=int, default=1)
        youngest_child_age = request.form.get('youngest_child_age', type=int, default=0)
        
        # Store in session for results page
        session['benefits_data'] = {
            'zip_code': zip_code,
            'income': income,
            'family_size': family_size,
            'num_children': num_children,
            'youngest_child_age': youngest_child_age
        }
        session.modified = True  # Force session save
        
        # Redirect with query params as fallback for session issues
        return redirect(url_for('benefits.results', 
                                zip_code=zip_code, 
                                income=income, 
                                family_size=family_size,
                                num_children=num_children,
                                youngest_child_age=youngest_child_age))
    
    return render_template('benefits/screener.html')


@benefits_bp.route('/results')
def results():
    """Display optimized benefits results."""
    # Try session first, then query params as fallback
    data = session.get('benefits_data')
    
    if not data:
        # Try query params
        zip_code = request.args.get('zip_code', '')
        income = request.args.get('income', type=int, default=0)
        family_size = request.args.get('family_size', type=int, default=1)
        num_children = request.args.get('num_children', type=int, default=1)
        youngest_child_age = request.args.get('youngest_child_age', type=int, default=0)
        
        if not zip_code and not income:
            return redirect(url_for('benefits.screener'))
            
        data = {
            'zip_code': zip_code,
            'income': income,
            'family_size': family_size,
            'num_children': num_children,
            'youngest_child_age': youngest_child_age
        }
    
    # Calculate savings and get eligible programs
    income = data.get('income', 0)
    family_size = data.get('family_size', 1)
    num_children = data.get('num_children', 1)
    youngest_child_age = data.get('youngest_child_age', 0)
    
    # Get optimization data (includes ranked programs and recommendations)
    optimization = optimize_benefits(income, family_size, num_children, youngest_child_age)
    
    # Calculate total estimated savings
    estimated_savings = optimization['total_possible']
    
    # Programs are already sorted by value in optimize_benefits
    # Add priority info to each program
    programs_with_priority = []
    for program in optimization['unclaimed_benefits']:
        priority = 'high' if program['estimated_value'] >= 5000 else 'medium' if program['estimated_value'] >= 2000 else 'low'
        programs_with_priority.append({
            **program,
            'priority': priority,
            'priority_label': 'High Priority' if priority == 'high' else 'Medium Priority' if priority == 'medium' else 'Worth Considering'
        })
    
    return render_template(
        'benefits/results.html',
        estimated_savings=estimated_savings,
        programs=programs_with_priority,
        recommendations=optimization['recommendations'],
        application_plan=optimization['application_plan'],
        profile_summary=optimization['profile_summary'],
        user_data=data
    )

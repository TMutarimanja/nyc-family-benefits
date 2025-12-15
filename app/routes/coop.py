"""Co-op routes for the application."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_login import login_required, current_user
from ..models import User
from .. import db

coop_bp = Blueprint('coop', __name__, url_prefix='/coop')


@coop_bp.route('/onboarding', methods=['GET', 'POST'])
def onboarding():
    """Handle the co-op onboarding - redirect to signup if not logged in."""
    if not current_user.is_authenticated:
        flash('Please create an account to join the childcare co-op.', 'info')
        return redirect(url_for('auth.signup'))
    
    # If user is logged in but hasn't set up their profile for co-op, redirect to profile
    if not current_user.looking_for_coop:
        return redirect(url_for('auth.profile'))
    
    # Otherwise go straight to matches
    return redirect(url_for('coop.matches'))


@coop_bp.route('/matches')
@login_required
def matches():
    """Display co-op matches from registered users."""
    # Get all users looking for co-op, excluding current user
    potential_matches = User.query.filter(
        User.looking_for_coop == True,
        User.id != current_user.id
    ).all()
    
    # Score and rank matches
    scored_matches = []
    for user in potential_matches:
        score = 0
        match_reasons = []
        
        # Same neighborhood = high match
        if user.neighborhood and current_user.neighborhood:
            if user.neighborhood == current_user.neighborhood:
                score += 50
                match_reasons.append(f"Same neighborhood ({user.neighborhood})")
        
        # Same ZIP code prefix = medium match
        if user.zip_code and current_user.zip_code:
            if user.zip_code[:3] == current_user.zip_code[:3]:
                score += 30
                match_reasons.append("Nearby location")
        
        # Similar child ages
        if user.child_status and current_user.child_status:
            if user.child_status == current_user.child_status:
                score += 40
                match_reasons.append(f"Similar age children ({user.child_status})")
        
        # Overlapping availability
        if user.availability and current_user.availability:
            user_avail = set(user.availability_list)
            current_avail = set(current_user.availability_list)
            overlap = user_avail.intersection(current_avail)
            if overlap:
                score += len(overlap) * 15
                match_reasons.append(f"Matching availability: {', '.join(overlap)}")
        
        if score > 0 or not current_user.neighborhood:  # Show all if user hasn't set preferences
            scored_matches.append({
                'user': user,
                'score': score,
                'match_reasons': match_reasons,
                'match_percent': min(100, score)
            })
    
    # Sort by score descending
    scored_matches.sort(key=lambda x: x['score'], reverse=True)
    
    return render_template(
        'coop/matches.html',
        matches=scored_matches,
        user_data={
            'family_name': current_user.family_name,
            'neighborhood': current_user.neighborhood,
            'zip_code': current_user.zip_code,
            'availability': current_user.availability_list,
            'child_status': current_user.child_status
        }
    )


@coop_bp.route('/request-intro/<int:user_id>', methods=['POST'])
@login_required
def request_intro(user_id):
    """Handle intro request to another user."""
    target_user = User.query.get_or_404(user_id)
    
    # In a real app, this would send an email or in-app notification
    flash(f'Introduction request sent to {target_user.family_name}! They will be notified and can respond within 48 hours.', 'success')
    return redirect(url_for('coop.matches'))
"""Co-op routes for the application."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from ..models import User, Connection, Message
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
    
    # Check if connection already exists
    existing = Connection.query.filter(
        ((Connection.requester_id == current_user.id) & (Connection.receiver_id == user_id)) |
        ((Connection.requester_id == user_id) & (Connection.receiver_id == current_user.id))
    ).first()
    
    if existing:
        if existing.status == 'accepted':
            flash(f'You are already connected with {target_user.family_name}!', 'info')
            return redirect(url_for('coop.chat', connection_id=existing.id))
        elif existing.status == 'pending':
            flash(f'A connection request is already pending with {target_user.family_name}.', 'info')
        return redirect(url_for('coop.matches'))
    
    # Create new connection request
    connection = Connection(
        requester_id=current_user.id,
        receiver_id=user_id,
        status='pending'
    )
    db.session.add(connection)
    db.session.commit()
    
    flash(f'Connection request sent to {target_user.family_name}! They will be notified and can respond.', 'success')
    return redirect(url_for('coop.matches'))


@coop_bp.route('/connections')
@login_required
def connections():
    """View all connections and pending requests."""
    # Get accepted connections
    accepted = Connection.query.filter(
        ((Connection.requester_id == current_user.id) | (Connection.receiver_id == current_user.id)),
        Connection.status == 'accepted'
    ).all()
    
    # Get pending requests received
    pending_received = Connection.query.filter(
        Connection.receiver_id == current_user.id,
        Connection.status == 'pending'
    ).all()
    
    # Get pending requests sent
    pending_sent = Connection.query.filter(
        Connection.requester_id == current_user.id,
        Connection.status == 'pending'
    ).all()
    
    # Get unread message counts for each connection
    connections_with_unread = []
    for conn in accepted:
        other_user = conn.receiver if conn.requester_id == current_user.id else conn.requester
        unread_count = Message.query.filter(
            Message.connection_id == conn.id,
            Message.sender_id != current_user.id,
            Message.read == False
        ).count()
        
        # Get last message
        last_message = Message.query.filter(
            Message.connection_id == conn.id
        ).order_by(Message.created_at.desc()).first()
        
        connections_with_unread.append({
            'connection': conn,
            'other_user': other_user,
            'unread_count': unread_count,
            'last_message': last_message
        })
    
    return render_template(
        'coop/connections.html',
        connections=connections_with_unread,
        pending_received=pending_received,
        pending_sent=pending_sent
    )


@coop_bp.route('/connection/<int:connection_id>/accept', methods=['POST'])
@login_required
def accept_connection(connection_id):
    """Accept a connection request."""
    connection = Connection.query.get_or_404(connection_id)
    
    if connection.receiver_id != current_user.id:
        flash('You cannot accept this request.', 'error')
        return redirect(url_for('coop.connections'))
    
    connection.status = 'accepted'
    connection.accepted_at = datetime.utcnow()
    db.session.commit()
    
    flash(f'You are now connected with {connection.requester.family_name}! Start chatting.', 'success')
    return redirect(url_for('coop.chat', connection_id=connection.id))


@coop_bp.route('/connection/<int:connection_id>/decline', methods=['POST'])
@login_required
def decline_connection(connection_id):
    """Decline a connection request."""
    connection = Connection.query.get_or_404(connection_id)
    
    if connection.receiver_id != current_user.id:
        flash('You cannot decline this request.', 'error')
        return redirect(url_for('coop.connections'))
    
    connection.status = 'declined'
    db.session.commit()
    
    flash('Connection request declined.', 'info')
    return redirect(url_for('coop.connections'))


@coop_bp.route('/chat/<int:connection_id>')
@login_required
def chat(connection_id):
    """Chat with a connected user."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Verify user is part of this connection
    if connection.requester_id != current_user.id and connection.receiver_id != current_user.id:
        flash('You do not have access to this chat.', 'error')
        return redirect(url_for('coop.connections'))
    
    if connection.status != 'accepted':
        flash('This connection is not active.', 'error')
        return redirect(url_for('coop.connections'))
    
    # Get the other user
    other_user = connection.receiver if connection.requester_id == current_user.id else connection.requester
    
    # Get messages
    messages = Message.query.filter(
        Message.connection_id == connection_id
    ).order_by(Message.created_at.asc()).all()
    
    # Mark messages as read
    unread_messages = Message.query.filter(
        Message.connection_id == connection_id,
        Message.sender_id != current_user.id,
        Message.read == False
    ).all()
    for msg in unread_messages:
        msg.read = True
    db.session.commit()
    
    return render_template(
        'coop/chat.html',
        connection=connection,
        other_user=other_user,
        messages=messages
    )


@coop_bp.route('/chat/<int:connection_id>/send', methods=['POST'])
@login_required
def send_message(connection_id):
    """Send a message in a chat."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Verify user is part of this connection
    if connection.requester_id != current_user.id and connection.receiver_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    if connection.status != 'accepted':
        return jsonify({'error': 'Connection not active'}), 400
    
    content = request.form.get('message', '').strip()
    if not content:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    message = Message(
        connection_id=connection_id,
        sender_id=current_user.id,
        content=content
    )
    db.session.add(message)
    db.session.commit()
    
    # Check if this is an AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True,
            'message': {
                'id': message.id,
                'content': message.content,
                'sender_id': message.sender_id,
                'created_at': message.created_at.strftime('%I:%M %p')
            }
        })
    
    return redirect(url_for('coop.chat', connection_id=connection_id))


@coop_bp.route('/chat/<int:connection_id>/messages')
@login_required
def get_messages(connection_id):
    """Get new messages for polling."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Verify user is part of this connection
    if connection.requester_id != current_user.id and connection.receiver_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Get messages after a certain ID
    after_id = request.args.get('after', 0, type=int)
    
    messages = Message.query.filter(
        Message.connection_id == connection_id,
        Message.id > after_id
    ).order_by(Message.created_at.asc()).all()
    
    # Mark received messages as read
    for msg in messages:
        if msg.sender_id != current_user.id and not msg.read:
            msg.read = True
    db.session.commit()
    
    return jsonify({
        'messages': [{
            'id': msg.id,
            'content': msg.content,
            'sender_id': msg.sender_id,
            'is_mine': msg.sender_id == current_user.id,
            'created_at': msg.created_at.strftime('%I:%M %p')
        } for msg in messages]
    })
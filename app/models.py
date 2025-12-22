"""Database models for the NYC Family Benefits application."""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import db


class User(UserMixin, db.Model):
    """Model for user accounts."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    family_name = db.Column(db.String(100), nullable=False)
    neighborhood = db.Column(db.String(100), nullable=True)
    zip_code = db.Column(db.String(10), nullable=True)
    availability = db.Column(db.String(200), nullable=True)  # Comma-separated
    child_ages = db.Column(db.String(100), nullable=True)  # Comma-separated ages
    child_status = db.Column(db.String(50), nullable=True)  # Infant, Toddler, etc.
    bio = db.Column(db.Text, nullable=True)
    looking_for_coop = db.Column(db.Boolean, default=False)
    vetting_badges = db.Column(db.String(200), nullable=True)
    rating = db.Column(db.Float, nullable=True, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        # Use pbkdf2:sha256 which is widely supported
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    @property
    def availability_list(self):
        if self.availability:
            return self.availability.split(',')
        return []
    
    @property
    def badges_list(self):
        if self.vetting_badges:
            return self.vetting_badges.split(',')
        return []
    
    @property
    def child_ages_list(self):
        if self.child_ages:
            return self.child_ages.split(',')
        return []


class BenefitsProgram(db.Model):
    """Model for benefits programs."""
    __tablename__ = 'benefits_programs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    eligibility_notes = db.Column(db.Text, nullable=True)
    min_value = db.Column(db.Integer, nullable=False, default=0)
    max_value = db.Column(db.Integer, nullable=False, default=0)
    apply_url = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return f'<BenefitsProgram {self.name}>'
    
    @property
    def estimated_value_range(self):
        return f"${self.min_value:,} - ${self.max_value:,}"


class CoopFamily(db.Model):
    """Model for co-op families."""
    __tablename__ = 'coop_families'
    
    id = db.Column(db.Integer, primary_key=True)
    family_name = db.Column(db.String(100), nullable=False)
    neighborhood = db.Column(db.String(100), nullable=False)
    zip_code = db.Column(db.String(10), nullable=False)
    availability = db.Column(db.String(200), nullable=False)
    child_age = db.Column(db.String(20), nullable=False)
    child_status = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    vetting_badges = db.Column(db.String(200), nullable=True)
    rating = db.Column(db.Float, nullable=True, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<CoopFamily {self.family_name}>'
    
    @property
    def badges_list(self):
        if self.vetting_badges:
            return self.vetting_badges.split(',')
        return []


class AnalyticsEvent(db.Model):
    """Model for analytics events."""
    __tablename__ = 'analytics_events'
    
    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(100), nullable=False)
    page = db.Column(db.String(200), nullable=False)
    element = db.Column(db.String(100), nullable=True)
    session_id = db.Column(db.String(100), nullable=True)
    meta = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<AnalyticsEvent {self.event_name}>'


class UserSubmission(db.Model):
    """Model for storing user form submissions."""
    __tablename__ = 'user_submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    form_type = db.Column(db.String(50), nullable=False)
    zip_code = db.Column(db.String(10), nullable=True)
    income = db.Column(db.Integer, nullable=True)
    family_size = db.Column(db.Integer, nullable=True)
    data = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<UserSubmission {self.form_type}>'


class Connection(db.Model):
    """Model for connections between co-op families."""
    __tablename__ = 'connections'
    
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, declined
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    accepted_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    requester = db.relationship('User', foreign_keys=[requester_id], backref='sent_requests')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_requests')
    
    def __repr__(self):
        return f'<Connection {self.requester_id} -> {self.receiver_id} ({self.status})>'


class Message(db.Model):
    """Model for chat messages between connected users."""
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    connection_id = db.Column(db.Integer, db.ForeignKey('connections.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    connection = db.relationship('Connection', backref='messages')
    sender = db.relationship('User', backref='sent_messages')
    
    def __repr__(self):
        return f'<Message {self.id} from {self.sender_id}>'
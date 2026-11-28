"""Database models for the NYC Family Benefits application."""
from datetime import datetime
from . import db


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

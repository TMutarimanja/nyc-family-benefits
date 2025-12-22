"""Analytics service for event tracking and metrics."""
import json
from datetime import datetime
from sqlalchemy import func
from ..models import AnalyticsEvent
from .. import db


def log_event(event_name, page, element='', session_id='', meta=None):
    """
    Log an analytics event to the database.
    
    Args:
        event_name: Name of the event (e.g., 'button_click', 'form_submit')
        page: URL/path where event occurred
        element: Element that triggered the event
        session_id: User's session identifier
        meta: Additional metadata (dict)
    """
    try:
        event = AnalyticsEvent(
            event_name=event_name,
            page=page,
            element=element,
            session_id=session_id,
            meta=json.dumps(meta) if meta else None,
            timestamp=datetime.utcnow()
        )
        db.session.add(event)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error logging event: {e}")


def get_device_breakdown():
    """
    Parse device type from analytics events meta field.
    
    Returns:
        Dictionary with device counts and percentages
    """
    try:
        events = AnalyticsEvent.query.filter(
            AnalyticsEvent.meta.isnot(None)
        ).all()
        
        device_counts = {
            'mobile': 0,
            'tablet': 0,
            'desktop': 0,
            'unknown': 0
        }
        
        sessions_by_device = {}
        
        for event in events:
            try:
                meta = json.loads(event.meta)
                device_type = meta.get('device_type', 'unknown')
                session_id = event.session_id
                
                # Track unique sessions by device
                if session_id and session_id not in sessions_by_device:
                    sessions_by_device[session_id] = device_type
                    if device_type in device_counts:
                        device_counts[device_type] += 1
                    else:
                        device_counts['unknown'] += 1
            except (json.JSONDecodeError, TypeError):
                continue
        
        total_sessions = sum(device_counts.values())
        
        return {
            'mobile': {
                'count': device_counts['mobile'],
                'percentage': round((device_counts['mobile'] / total_sessions * 100) if total_sessions > 0 else 0, 1)
            },
            'tablet': {
                'count': device_counts['tablet'],
                'percentage': round((device_counts['tablet'] / total_sessions * 100) if total_sessions > 0 else 0, 1)
            },
            'desktop': {
                'count': device_counts['desktop'],
                'percentage': round((device_counts['desktop'] / total_sessions * 100) if total_sessions > 0 else 0, 1)
            },
            'unknown': {
                'count': device_counts['unknown'],
                'percentage': round((device_counts['unknown'] / total_sessions * 100) if total_sessions > 0 else 0, 1)
            },
            'total_sessions': total_sessions
        }
    except Exception as e:
        print(f"Error getting device breakdown: {e}")
        return {
            'mobile': {'count': 0, 'percentage': 0},
            'tablet': {'count': 0, 'percentage': 0},
            'desktop': {'count': 0, 'percentage': 0},
            'unknown': {'count': 0, 'percentage': 0},
            'total_sessions': 0
        }


def get_metrics():
    """
    Get aggregated analytics metrics.
    
    Returns:
        Dictionary with various metric summaries
    """
    try:
        # Total events
        total_events = AnalyticsEvent.query.count()
        
        # Events by type
        events_by_type = db.session.query(
            AnalyticsEvent.event_name,
            func.count(AnalyticsEvent.id)
        ).group_by(AnalyticsEvent.event_name).all()
        
        # Top clicked elements
        top_clicks = db.session.query(
            AnalyticsEvent.element,
            func.count(AnalyticsEvent.id)
        ).filter(
            AnalyticsEvent.event_name == 'button_click'
        ).group_by(AnalyticsEvent.element).order_by(
            func.count(AnalyticsEvent.id).desc()
        ).limit(10).all()
        
        # Page views
        page_views = db.session.query(
            AnalyticsEvent.page,
            func.count(AnalyticsEvent.id)
        ).filter(
            AnalyticsEvent.event_name == 'page_view'
        ).group_by(AnalyticsEvent.page).order_by(
            func.count(AnalyticsEvent.id).desc()
        ).limit(10).all()
        
        # Form submissions
        form_submissions = db.session.query(
            AnalyticsEvent.element,
            func.count(AnalyticsEvent.id)
        ).filter(
            AnalyticsEvent.event_name == 'form_submit'
        ).group_by(AnalyticsEvent.element).all()
        
        # Device type breakdown from meta field
        device_breakdown = get_device_breakdown()
        
        # Calculate completion rates
        screener_starts = AnalyticsEvent.query.filter(
            AnalyticsEvent.page.like('%/benefits/screener%'),
            AnalyticsEvent.event_name == 'page_view'
        ).count()
        
        screener_completes = AnalyticsEvent.query.filter(
            AnalyticsEvent.page.like('%/benefits/results%'),
            AnalyticsEvent.event_name == 'page_view'
        ).count()
        
        screener_completion_rate = (
            (screener_completes / screener_starts * 100) 
            if screener_starts > 0 else 0
        )
        
        calculator_views = AnalyticsEvent.query.filter(
            AnalyticsEvent.page.like('%/calculator%'),
            AnalyticsEvent.event_name == 'page_view'
        ).count()
        
        calculator_submits = AnalyticsEvent.query.filter(
            AnalyticsEvent.page.like('%/calculator%'),
            AnalyticsEvent.event_name == 'form_submit'
        ).count()
        
        calculator_engagement = (
            (calculator_submits / calculator_views * 100)
            if calculator_views > 0 else 0
        )
        
        # Unique sessions
        unique_sessions = db.session.query(
            func.count(func.distinct(AnalyticsEvent.session_id))
        ).scalar() or 0
        
        return {
            'total_events': total_events,
            'unique_sessions': unique_sessions,
            'device_breakdown': device_breakdown,
            'events_by_type': [
                {'name': name, 'count': count} 
                for name, count in events_by_type
            ],
            'top_cta_clicks': [
                {'element': elem or 'Unknown', 'count': count} 
                for elem, count in top_clicks
            ],
            'page_views': [
                {'page': page, 'count': count} 
                for page, count in page_views
            ],
            'form_submissions': [
                {'form': elem or 'Unknown', 'count': count} 
                for elem, count in form_submissions
            ],
            'screener_completion_rate': round(screener_completion_rate, 1),
            'calculator_engagement': round(calculator_engagement, 1)
        }
    except Exception as e:
        print(f"Error getting metrics: {e}")
        return {
            'total_events': 0,
            'unique_sessions': 0,
            'device_breakdown': {
                'mobile': {'count': 0, 'percentage': 0},
                'tablet': {'count': 0, 'percentage': 0},
                'desktop': {'count': 0, 'percentage': 0},
                'unknown': {'count': 0, 'percentage': 0},
                'total_sessions': 0
            },
            'events_by_type': [],
            'top_cta_clicks': [],
            'page_views': [],
            'form_submissions': [],
            'screener_completion_rate': 0,
            'calculator_engagement': 0
        }
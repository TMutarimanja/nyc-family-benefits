"""API routes for the application."""
from flask import Blueprint, request, jsonify
from ..services.analytics import log_event, get_metrics

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/events', methods=['POST'])
def track_event():
    """Track an analytics event."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    event_name = data.get('event_name', 'unknown')
    page = data.get('page', '')
    element = data.get('element', '')
    meta = data.get('meta', {})
    session_id = request.cookies.get('session_id', 'anonymous')
    
    try:
        log_event(
            event_name=event_name,
            page=page,
            element=element,
            session_id=session_id,
            meta=meta
        )
        return jsonify({'status': 'success'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/metrics', methods=['GET'])
def api_metrics():
    """Get analytics metrics."""
    try:
        metrics_data = get_metrics()
        return jsonify(metrics_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
"""Co-op matching service for finding compatible families."""
from ..models import CoopFamily


def get_coop_matches(zip_code, availability, child_status):
    """
    Get matched co-op families based on user preferences.
    
    Uses simple matching logic:
    - ZIP code proximity (first 3 digits match = nearby)
    - Availability overlap
    - Child status compatibility
    
    Returns ranked list with match explanations.
    """
    # Get all families from database
    all_families = CoopFamily.query.all()
    
    matches = []
    user_zip_prefix = zip_code[:3] if zip_code else ''
    
    # Convert availability to set for comparison
    user_availability_set = set(availability) if isinstance(availability, list) else set()
    
    for family in all_families:
        score = 0
        match_reasons = []
        
        # ZIP code proximity scoring
        family_zip_prefix = family.zip_code[:3] if family.zip_code else ''
        if user_zip_prefix and family_zip_prefix:
            if family.zip_code == zip_code:
                score += 30
                match_reasons.append("Same ZIP code")
            elif family_zip_prefix == user_zip_prefix:
                score += 20
                match_reasons.append("Nearby neighborhood")
            else:
                score += 5  # Still include but lower score
        
        # Availability overlap scoring
        family_availability = set(family.availability.lower().split(', ')) if family.availability else set()
        
        # Check for day overlap
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        user_days = {a.lower() for a in user_availability_set}
        
        for day in days:
            if any(day in ua for ua in user_days) and any(day in fa for fa in family_availability):
                score += 10
                match_reasons.append(f"Available on {day.capitalize()}")
                break  # Just note one day overlap for simplicity
        
        # Check for general availability keywords
        if 'weekday' in str(user_availability_set).lower() and 'weekday' in family.availability.lower():
            score += 15
            if "Available on weekdays" not in match_reasons:
                match_reasons.append("Weekday availability matches")
        
        if 'weekend' in str(user_availability_set).lower() and 'weekend' in family.availability.lower():
            score += 15
            if "Available on weekends" not in match_reasons:
                match_reasons.append("Weekend availability matches")
        
        if 'flexible' in family.availability.lower():
            score += 10
            match_reasons.append("Flexible schedule")
        
        # Child status compatibility
        child_status_lower = child_status.lower() if child_status else ''
        family_status_lower = family.child_status.lower() if family.child_status else ''
        
        if child_status_lower and family_status_lower:
            if child_status_lower == family_status_lower:
                score += 25
                match_reasons.append(f"Same child stage ({family.child_status})")
            elif child_status_lower in family_status_lower or family_status_lower in child_status_lower:
                score += 15
                match_reasons.append(f"Compatible child ages")
            elif 'mixed' in family_status_lower:
                score += 10
                match_reasons.append("Accepts mixed ages")
        
        # Bonus for established co-ops
        if family.vetting_badges and 'Established Co-op' in family.vetting_badges:
            score += 10
            match_reasons.append("Established co-op with experience")
        
        # Rating bonus
        if family.rating and family.rating >= 4.5:
            score += 10
            match_reasons.append("Highly rated by other families")
        
        # Calculate distance placeholder (would use real geocoding in production)
        if family_zip_prefix == user_zip_prefix:
            distance = round(0.5 + (abs(int(family.zip_code[-2:] or 0) - int(zip_code[-2:] if len(zip_code) >= 5 else 0)) * 0.1), 1)
        else:
            distance = round(3 + (abs(int(family_zip_prefix or 0) - int(user_zip_prefix or 0)) * 0.5), 1)
        
        # Only include if there's some match
        if score > 0 or not zip_code:  # Include all if no zip provided
            matches.append({
                'id': family.id,
                'family_name': family.family_name,
                'neighborhood': family.neighborhood,
                'zip_code': family.zip_code,
                'distance': min(distance, 15),  # Cap at 15 miles
                'availability': family.availability,
                'child_age': family.child_age,
                'child_status': family.child_status,
                'notes': family.notes,
                'badges': family.badges_list,
                'rating': family.rating,
                'score': score,
                'why_match': ' • '.join(match_reasons[:3]) if match_reasons else 'Nearby family in co-op network'
            })
    
    # Sort by score (highest first), then by distance
    matches.sort(key=lambda x: (-x['score'], x['distance']))
    
    return matches
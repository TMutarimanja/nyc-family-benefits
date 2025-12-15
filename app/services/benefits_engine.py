"""Benefits engine for calculating estimated savings and eligible programs."""
from ..models import BenefitsProgram


def calculate_estimated_savings(income, family_size, num_children):
    """
    Calculate estimated annual savings based on income and family composition.
    
    Uses simplified logic for prototype - real implementation would use
    actual program eligibility rules and benefit calculations.
    """
    base_savings = 0
    
    # Federal Poverty Level 2024 (approximate) for family size
    fpl_levels = {
        1: 15060, 2: 20440, 3: 25820, 4: 31200,
        5: 36580, 6: 41960, 7: 47340, 8: 52720
    }
    fpl = fpl_levels.get(min(family_size, 8), 52720 + (family_size - 8) * 5380)
    income_as_fpl_percent = (income / fpl) * 100 if fpl > 0 else 999
    
    # Calculate potential savings based on income level
    if income_as_fpl_percent <= 130:
        # Very low income - eligible for most programs
        base_savings = 15000 + (num_children * 3000)
    elif income_as_fpl_percent <= 185:
        # Low income - eligible for many programs
        base_savings = 10000 + (num_children * 2500)
    elif income_as_fpl_percent <= 200:
        # Moderate-low income
        base_savings = 8000 + (num_children * 2000)
    elif income_as_fpl_percent <= 300:
        # Moderate income
        base_savings = 5000 + (num_children * 1500)
    elif income_as_fpl_percent <= 400:
        # Middle income
        base_savings = 3000 + (num_children * 1000)
    else:
        # Higher income - still eligible for some universal programs
        base_savings = 1500 + (num_children * 500)
    
    return base_savings


def get_eligible_programs(income, family_size, num_children, youngest_child_age):
    """
    Get list of programs the user may be eligible for.
    
    Returns programs from database with calculated estimated values
    based on user's specific situation.
    """
    # Get all programs from database
    all_programs = BenefitsProgram.query.all()
    
    # Federal Poverty Level calculation
    fpl_levels = {
        1: 15060, 2: 20440, 3: 25820, 4: 31200,
        5: 36580, 6: 41960, 7: 47340, 8: 52720
    }
    fpl = fpl_levels.get(min(family_size, 8), 52720 + (family_size - 8) * 5380)
    income_as_fpl_percent = (income / fpl) * 100 if fpl > 0 else 999
    
    eligible_programs = []
    
    for program in all_programs:
        is_eligible = False
        estimated_value = 0
        eligibility_reason = ""
        
        # Check eligibility based on program category and rules
        if program.category == "Childcare Subsidy":
            if income_as_fpl_percent <= 200:
                is_eligible = True
                # Higher savings for lower income
                value_percent = max(0.3, 1 - (income_as_fpl_percent / 300))
                estimated_value = int(program.min_value + (program.max_value - program.min_value) * value_percent)
                eligibility_reason = f"Income is {income_as_fpl_percent:.0f}% of FPL (under 200% threshold)"
        
        elif program.category == "Pre-K Program":
            if youngest_child_age >= 3 and youngest_child_age <= 5:
                is_eligible = True
                estimated_value = program.max_value
                eligibility_reason = f"Child age ({youngest_child_age}) qualifies for Pre-K programs"
        
        elif program.category == "Tax Credit":
            if income <= 150000 and youngest_child_age < 4:
                is_eligible = True
                # Higher credit for lower income
                if income <= 50000:
                    estimated_value = program.max_value
                elif income <= 100000:
                    estimated_value = int((program.min_value + program.max_value) / 2)
                else:
                    estimated_value = program.min_value
                eligibility_reason = "Income and child age qualify for tax credit"
        
        elif program.category == "Food Assistance":
            if "SNAP" in program.name and income_as_fpl_percent <= 130:
                is_eligible = True
                # SNAP benefits vary by family size
                snap_amounts = {1: 291, 2: 535, 3: 766, 4: 973, 5: 1155, 6: 1386}
                monthly = snap_amounts.get(min(family_size, 6), 1386 + (family_size - 6) * 211)
                estimated_value = monthly * 12
                eligibility_reason = f"Income is {income_as_fpl_percent:.0f}% of FPL (under 130% threshold)"
            elif "WIC" in program.name and income_as_fpl_percent <= 185 and youngest_child_age < 5:
                is_eligible = True
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = f"Income under 185% FPL with child under 5"
        
        elif program.category == "Healthcare":
            if youngest_child_age < 19:
                is_eligible = True
                if income_as_fpl_percent <= 200:
                    estimated_value = program.max_value
                elif income_as_fpl_percent <= 400:
                    estimated_value = int((program.min_value + program.max_value) / 2)
                else:
                    estimated_value = program.min_value
                eligibility_reason = "Child under 19 qualifies for health coverage"
        
        elif program.category == "Utility Assistance":
            if income_as_fpl_percent <= 150:
                is_eligible = True
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = f"Income is {income_as_fpl_percent:.0f}% of FPL (under 150% threshold)"
        
        if is_eligible:
            eligible_programs.append({
                'id': program.id,
                'name': program.name,
                'description': program.description,
                'category': program.category,
                'eligibility_notes': program.eligibility_notes,
                'estimated_value': estimated_value,
                'value_range': program.estimated_value_range,
                'apply_url': program.apply_url,
                'eligibility_reason': eligibility_reason
            })
    
    # Sort by estimated value (highest first)
    eligible_programs.sort(key=lambda x: x['estimated_value'], reverse=True)
    
    return eligible_programs


def optimize_benefits(income, family_size, num_children, youngest_child_age, current_benefits=None):
    """
    Analyze user's profile and provide optimization recommendations.
    
    Returns a comprehensive optimization report with:
    - Current benefits status
    - Unclaimed benefits opportunities
    - Action items prioritized by value
    - Timeline recommendations
    - Total optimization potential
    """
    if current_benefits is None:
        current_benefits = []
    
    # Get all eligible programs
    eligible_programs = get_eligible_programs(income, family_size, num_children, youngest_child_age)
    
    # Federal Poverty Level calculation
    fpl_levels = {
        1: 15060, 2: 20440, 3: 25820, 4: 31200,
        5: 36580, 6: 41960, 7: 47340, 8: 52720
    }
    fpl = fpl_levels.get(min(family_size, 8), 52720 + (family_size - 8) * 5380)
    income_as_fpl_percent = (income / fpl) * 100 if fpl > 0 else 999
    
    # Separate into claimed and unclaimed
    claimed = []
    unclaimed = []
    
    for program in eligible_programs:
        if program['name'].lower() in [b.lower() for b in current_benefits]:
            claimed.append(program)
        else:
            unclaimed.append(program)
    
    # Calculate totals
    current_value = sum(p['estimated_value'] for p in claimed)
    potential_value = sum(p['estimated_value'] for p in unclaimed)
    total_possible = current_value + potential_value
    
    # Generate action items with priority and timeline
    action_items = []
    
    # Priority 1: High-value unclaimed benefits (urgent)
    for program in unclaimed:
        if program['estimated_value'] >= 5000:
            action_items.append({
                'priority': 'high',
                'priority_label': 'High Priority',
                'program': program['name'],
                'value': program['estimated_value'],
                'action': f"Apply for {program['name']}",
                'reason': program['eligibility_reason'],
                'timeline': 'Apply within 2 weeks',
                'url': program['apply_url'],
                'effort': 'Medium',
                'documents_needed': get_required_documents(program['category'])
            })
    
    # Priority 2: Medium-value benefits
    for program in unclaimed:
        if 2000 <= program['estimated_value'] < 5000:
            action_items.append({
                'priority': 'medium',
                'priority_label': 'Medium Priority',
                'program': program['name'],
                'value': program['estimated_value'],
                'action': f"Apply for {program['name']}",
                'reason': program['eligibility_reason'],
                'timeline': 'Apply within 1 month',
                'url': program['apply_url'],
                'effort': 'Low to Medium',
                'documents_needed': get_required_documents(program['category'])
            })
    
    # Priority 3: Lower-value but still worthwhile
    for program in unclaimed:
        if program['estimated_value'] < 2000:
            action_items.append({
                'priority': 'low',
                'priority_label': 'Worth Considering',
                'program': program['name'],
                'value': program['estimated_value'],
                'action': f"Consider applying for {program['name']}",
                'reason': program['eligibility_reason'],
                'timeline': 'Apply when convenient',
                'url': program['apply_url'],
                'effort': 'Low',
                'documents_needed': get_required_documents(program['category'])
            })
    
    # Generate smart recommendations
    recommendations = generate_smart_recommendations(
        income, family_size, num_children, youngest_child_age, 
        income_as_fpl_percent, claimed, unclaimed
    )
    
    # Generate application plan
    application_plan = generate_application_plan(unclaimed, youngest_child_age)
    
    # Calculate optimization score (0-100)
    if total_possible > 0:
        optimization_score = int((current_value / total_possible) * 100)
    else:
        optimization_score = 100
    
    return {
        'optimization_score': optimization_score,
        'current_benefits': claimed,
        'current_value': current_value,
        'unclaimed_benefits': unclaimed,
        'potential_value': potential_value,
        'total_possible': total_possible,
        'action_items': action_items,
        'recommendations': recommendations,
        'application_plan': application_plan,
        'income_fpl_percent': income_as_fpl_percent,
        'profile_summary': {
            'income': income,
            'family_size': family_size,
            'num_children': num_children,
            'youngest_child_age': youngest_child_age,
            'income_category': get_income_category(income_as_fpl_percent)
        }
    }


def generate_application_plan(programs, youngest_child_age):
    """
    Generate a step-by-step application plan with timing recommendations.
    
    Orders programs by:
    1. Time-sensitive programs (Pre-K enrollment windows)
    2. Highest value programs first
    3. Programs that unlock other benefits
    """
    if not programs:
        return []
    
    plan = []
    step = 1
    cumulative_days = 0
    
    # Categorize programs by urgency and dependencies
    time_sensitive = []  # Pre-K, 3-K (enrollment windows)
    high_value = []      # >$5000/year
    medium_value = []    # $2000-$5000/year
    other = []           # <$2000/year
    
    for program in programs:
        name_lower = program['name'].lower()
        value = program['estimated_value']
        
        # Check if time-sensitive (education programs with enrollment windows)
        if any(x in name_lower for x in ['pre-k', '3-k', 'prek', '3k', 'universal pre']):
            time_sensitive.append(program)
        elif value >= 5000:
            high_value.append(program)
        elif value >= 2000:
            medium_value.append(program)
        else:
            other.append(program)
    
    # Sort each category by value (highest first)
    time_sensitive.sort(key=lambda x: x['estimated_value'], reverse=True)
    high_value.sort(key=lambda x: x['estimated_value'], reverse=True)
    medium_value.sort(key=lambda x: x['estimated_value'], reverse=True)
    other.sort(key=lambda x: x['estimated_value'], reverse=True)
    
    # Build the plan in order
    all_ordered = time_sensitive + high_value + medium_value + other
    
    for i, program in enumerate(all_ordered):
        name_lower = program['name'].lower()
        category = program['category']
        
        # Determine timing and wait period
        if i == 0:
            when_to_apply = "Start immediately"
            wait_before_next = 3  # days
            reason = "This is your highest-priority benefit."
        elif any(x in name_lower for x in ['pre-k', '3-k', 'prek', '3k']):
            when_to_apply = "Apply during enrollment window (typically Jan-Mar)"
            wait_before_next = 0
            reason = "Education programs have specific enrollment periods."
        elif 'snap' in name_lower or 'food' in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 7  # SNAP can take time to process
            reason = "SNAP applications typically take 7-30 days to process."
        elif 'wic' in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 3
            reason = "WIC appointments are usually quick to schedule."
        elif 'childcare' in name_lower or 'subsidy' in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 5} days"
            wait_before_next = 14  # Childcare subsidies need documentation
            reason = "Childcare subsidies require documentation gathering."
        elif 'tax' in name_lower or 'credit' in name_lower:
            when_to_apply = "Claim during tax season (Jan-Apr)"
            wait_before_next = 0
            reason = "Tax credits are claimed when filing taxes."
        elif 'health' in name_lower or 'medicaid' in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 7
            reason = "Health coverage applications can take 1-2 weeks."
        else:
            when_to_apply = f"Apply after {cumulative_days + 5} days"
            wait_before_next = 5
            reason = "Standard processing time."
        
        # Get required documents
        documents = get_required_documents(category)
        
        # Estimate processing time
        if 'snap' in name_lower:
            processing_time = "7-30 days"
        elif 'medicaid' in name_lower or 'health' in name_lower:
            processing_time = "7-14 days"
        elif 'childcare' in name_lower or 'subsidy' in name_lower:
            processing_time = "2-4 weeks"
        elif 'pre-k' in name_lower or '3-k' in name_lower:
            processing_time = "Varies by enrollment period"
        elif 'tax' in name_lower:
            processing_time = "With tax refund"
        else:
            processing_time = "1-3 weeks"
        
        plan.append({
            'step': step,
            'program_name': program['name'],
            'program_value': program['estimated_value'],
            'category': category,
            'when_to_apply': when_to_apply,
            'wait_before_next': f"{wait_before_next} days" if wait_before_next > 0 else "Continue immediately",
            'reason': reason,
            'documents_needed': documents,
            'processing_time': processing_time,
            'apply_url': program['apply_url'],
            'tips': get_application_tips(name_lower, category)
        })
        
        cumulative_days += wait_before_next
        step += 1
    
    return plan


def get_application_tips(program_name, category):
    """Get helpful tips for applying to specific programs."""
    tips = []
    
    if 'snap' in program_name:
        tips = [
            "Apply online at ACCESS HRA for fastest processing",
            "You may receive emergency SNAP within 7 days if eligible",
            "Keep all pay stubs from the last 30 days ready"
        ]
    elif 'wic' in program_name:
        tips = [
            "Find your nearest WIC office at growingupnyc.com",
            "Bring your child to the appointment",
            "You can apply during pregnancy or up to child's 5th birthday"
        ]
    elif 'pre-k' in program_name or '3-k' in program_name:
        tips = [
            "Apply at MySchools.nyc during the enrollment window",
            "You can rank up to 12 programs in order of preference",
            "Consider both DOE and community-based programs"
        ]
    elif 'childcare' in program_name or 'subsidy' in program_name:
        tips = [
            "You'll need proof of work or school enrollment",
            "Keep childcare provider information handy",
            "Processing may be faster at your local HRA office"
        ]
    elif 'tax' in program_name or 'credit' in program_name:
        tips = [
            "Use free tax prep (VITA) if income under $60,000",
            "Keep all childcare receipts and provider Tax ID",
            "File electronically for fastest refund"
        ]
    elif 'medicaid' in program_name or 'health' in program_name:
        tips = [
            "Apply at nystateofhealth.ny.gov",
            "Coverage can be retroactive up to 3 months",
            "Children may qualify even if parents don't"
        ]
    elif category == 'Utility Assistance':
        tips = [
            "Apply before disconnection notices if possible",
            "HEAP has both regular and emergency benefits",
            "Keep recent utility bills ready"
        ]
    else:
        tips = [
            "Gather all required documents before starting",
            "Take photos/copies of everything you submit",
            "Note confirmation numbers and follow up dates"
        ]
    
    return tips


def get_required_documents(category):
    """Get commonly required documents for a program category."""
    documents = {
        'Childcare Subsidy': ['Proof of income (pay stubs, tax return)', 'Proof of childcare need (work schedule)', 'Child birth certificate', 'Proof of residence'],
        'Pre-K Program': ['Child birth certificate', 'Proof of NYC residence', 'Immunization records'],
        'Tax Credit': ['Tax return', 'Child birth certificate', 'Childcare expense receipts'],
        'Food Assistance': ['Proof of income', 'Proof of identity', 'Proof of residence', 'Social Security numbers'],
        'Healthcare': ['Proof of income', 'Proof of residence', 'Immigration status documents (if applicable)'],
        'Utility Assistance': ['Utility bills', 'Proof of income', 'Proof of residence']
    }
    return documents.get(category, ['Proof of income', 'Proof of identity', 'Proof of residence'])


def get_income_category(fpl_percent):
    """Get a human-readable income category."""
    if fpl_percent <= 100:
        return 'Very Low Income'
    elif fpl_percent <= 150:
        return 'Low Income'
    elif fpl_percent <= 200:
        return 'Moderate-Low Income'
    elif fpl_percent <= 300:
        return 'Moderate Income'
    elif fpl_percent <= 400:
        return 'Middle Income'
    else:
        return 'Above Middle Income'


def generate_smart_recommendations(income, family_size, num_children, youngest_child_age, 
                                   fpl_percent, claimed, unclaimed):
    """Generate personalized recommendations based on user profile."""
    recommendations = []
    
    # Timing-based recommendations
    if youngest_child_age == 2:
        recommendations.append({
            'type': 'timing',
            'icon': '⏰',
            'title': 'Pre-K Enrollment Coming Up',
            'description': 'Your child will be eligible for 3-K next year. NYC 3-K applications typically open in late winter. Mark your calendar!',
            'action': 'Set a reminder for January to check 3-K enrollment dates'
        })
    
    if youngest_child_age == 3:
        recommendations.append({
            'type': 'urgent',
            'icon': '🚨',
            'title': 'Apply for 3-K Now',
            'description': 'Your 3-year-old is eligible for FREE 3-K. This is worth $10,000-$15,000 annually. Don\'t miss the enrollment window!',
            'action': 'Visit MySchools.nyc to apply'
        })
    
    if youngest_child_age == 4:
        recommendations.append({
            'type': 'urgent',
            'icon': '🚨',
            'title': 'Apply for Pre-K Now',
            'description': 'Your 4-year-old is eligible for FREE Universal Pre-K. This is worth $10,000-$15,000 annually.',
            'action': 'Visit MySchools.nyc to apply'
        })
    
    # Income-based recommendations
    if fpl_percent <= 130 and not any('SNAP' in p['name'] for p in claimed):
        recommendations.append({
            'type': 'high-value',
            'icon': '💰',
            'title': 'You May Qualify for SNAP',
            'description': f'At {fpl_percent:.0f}% of the Federal Poverty Level, you likely qualify for SNAP (food assistance). A family of {family_size} could receive up to $7,200/year.',
            'action': 'Apply at ACCESS HRA or visit your local SNAP office'
        })
    
    if fpl_percent <= 185 and youngest_child_age < 5 and not any('WIC' in p['name'] for p in claimed):
        recommendations.append({
            'type': 'high-value',
            'icon': '🍎',
            'title': 'You May Qualify for WIC',
            'description': 'WIC provides free healthy food, nutrition education, and breastfeeding support for pregnant women and children under 5.',
            'action': 'Find your nearest WIC office at growingupnyc.com'
        })
    
    # Tax season recommendations
    recommendations.append({
        'type': 'tax',
        'icon': '📋',
        'title': 'Maximize Tax Credits',
        'description': f'With {num_children} child(ren), you may be eligible for the Child Tax Credit (up to ${2000 * num_children:,}/year) and NYC Child Care Tax Credit.',
        'action': 'Consult a tax professional or use free tax prep services (VITA)'
    })
    
    # Childcare co-op recommendation
    if youngest_child_age <= 5:
        recommendations.append({
            'type': 'savings',
            'icon': '👨‍👩‍👧‍👦',
            'title': 'Consider a Childcare Co-op',
            'description': 'Joining a childcare co-op can save 30-50% on childcare costs by sharing care with other families.',
            'action': 'Explore our Co-op Matching feature'
        })
    
    # Document organization
    recommendations.append({
        'type': 'preparation',
        'icon': '📁',
        'title': 'Organize Your Documents',
        'description': 'Having documents ready speeds up applications. Gather: recent pay stubs, tax returns, birth certificates, and proof of residence.',
        'action': 'Create a benefits application folder'
    })
    
    return recommendations
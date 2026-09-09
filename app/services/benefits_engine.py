"""Benefits engine for eligibility screening and estimated savings."""
from ..models import BenefitsProgram

# Approximate 2025 HHS Federal Poverty Level (contiguous US)
FPL_LEVELS = {
    1: 15650,
    2: 21150,
    3: 26650,
    4: 32150,
    5: 37650,
    6: 43150,
    7: 48650,
    8: 54150,
}
FPL_INCREMENT = 5500

# NYC ZIP → borough (prefixes / ranges used for guidance, not hard eligibility)
NYC_ZIP_BOROUGHS = {
    "100": "Manhattan",
    "101": "Manhattan",
    "102": "Manhattan",
    "103": "Staten Island",
    "104": "Bronx",
    "111": "Queens",
    "112": "Brooklyn",
    "113": "Queens",
    "114": "Queens",
    "116": "Queens",
    "110": "Queens",  # partial (Floral Park / Queens border)
}


def get_fpl(family_size):
    size = max(1, int(family_size or 1))
    if size <= 8:
        return FPL_LEVELS[size]
    return FPL_LEVELS[8] + (size - 8) * FPL_INCREMENT


def income_as_fpl_percent(income, family_size):
    fpl = get_fpl(family_size)
    return (income / fpl) * 100 if fpl > 0 else 999


def resolve_borough(zip_code):
    """Map a ZIP to an NYC borough when possible."""
    if not zip_code:
        return None, False
    digits = "".join(c for c in str(zip_code) if c.isdigit())
    if len(digits) < 3:
        return None, False
    prefix = digits[:3]
    borough = NYC_ZIP_BOROUGHS.get(prefix)
    # 11004–11005 are NYC (Queens); many 110xx are Nassau — treat 110 as soft match
    is_nyc = borough is not None and not (prefix == "110" and digits[:5] not in ("11004", "11005"))
    if prefix == "110" and digits[:5] in ("11004", "11005"):
        return "Queens", True
    if prefix == "110":
        return None, False
    return borough, bool(borough)


def calculate_estimated_savings(income, family_size, num_children, youngest_child_age=0, zip_code=""):
    """Conservative headline savings from stacked eligible programs."""
    result = optimize_benefits(
        income=income,
        family_size=family_size,
        num_children=num_children,
        youngest_child_age=youngest_child_age,
        zip_code=zip_code,
    )
    return result["total_possible"]


def _program_key(name):
    return (name or "").strip().lower()


def get_eligible_programs(income, family_size, num_children, youngest_child_age, zip_code=""):
    """
    Screen programs with name-specific rules.

    Free seats (3-K / Pre-K) and paid childcare subsidies are treated as
    alternatives for the same care hours so totals stay realistic.
    """
    all_programs = BenefitsProgram.query.all()
    fpl_pct = income_as_fpl_percent(income, family_size)
    borough, is_nyc = resolve_borough(zip_code)
    location_note = (
        f"ZIP {zip_code} maps to {borough}"
        if is_nyc and borough
        else ("Enter a NYC ZIP for borough-specific tips" if not zip_code else "ZIP outside NYC — confirm NYC residency for city programs")
    )

    candidates = []

    for program in all_programs:
        key = _program_key(program.name)
        is_eligible = False
        estimated_value = 0
        eligibility_reason = ""
        stack_group = "other"
        replaces_paid_care = False

        if "acs child care" in key or key == "acs childcare subsidy":
            # ACS income-eligible childcare assistance (working/in school assumed for screening)
            if is_nyc is False and zip_code:
                pass
            elif fpl_pct <= 300 and youngest_child_age < 13:
                is_eligible = True
                stack_group = "paid_care"
                replaces_paid_care = True
                # Sliding scale: lower income → higher subsidy estimate
                value_percent = max(0.35, 1 - (fpl_pct / 400))
                estimated_value = int(
                    program.min_value + (program.max_value - program.min_value) * value_percent
                )
                # Scale lightly by number of children needing care
                if num_children > 1:
                    estimated_value = int(estimated_value * min(1.5, 1 + 0.25 * (num_children - 1)))
                eligibility_reason = (
                    f"Income ~{fpl_pct:.0f}% FPL (screening uses ≤300% FPL). "
                    f"{location_note}. Final ACS eligibility also requires work/school and provider rules."
                )

        elif "earlylearn" in key:
            if (is_nyc or not zip_code) and fpl_pct <= 200 and youngest_child_age <= 4:
                is_eligible = True
                stack_group = "paid_care"
                replaces_paid_care = True
                value_percent = max(0.4, 1 - (fpl_pct / 300))
                estimated_value = int(
                    program.min_value + (program.max_value - program.min_value) * value_percent
                )
                eligibility_reason = (
                    f"Income ~{fpl_pct:.0f}% FPL (under ~200% EarlyLearn screen). "
                    f"{location_note}."
                )

        elif "3-k" in key:
            # Age 3 only (turns 3 by Dec 31 of school year — we use current age == 3)
            if (is_nyc or not zip_code) and youngest_child_age == 3:
                is_eligible = True
                stack_group = "free_seat"
                replaces_paid_care = True
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = (
                    f"Child age {youngest_child_age} may qualify for free 3-K. "
                    f"{location_note}. Apply at MySchools during the enrollment window."
                )

        elif "pre-k" in key:
            # Age 4 only
            if (is_nyc or not zip_code) and youngest_child_age == 4:
                is_eligible = True
                stack_group = "free_seat"
                replaces_paid_care = True
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = (
                    f"Child age {youngest_child_age} may qualify for free Pre-K for All. "
                    f"{location_note}. Apply at MySchools during the enrollment window."
                )

        elif "child care tax credit" in key or "childcare tax credit" in key:
            if income <= 150000 and youngest_child_age < 4:
                is_eligible = True
                stack_group = "tax"
                if income <= 50000:
                    estimated_value = program.max_value
                elif income <= 100000:
                    estimated_value = int((program.min_value + program.max_value) / 2)
                else:
                    estimated_value = program.min_value
                eligibility_reason = "NYC resident screen + income ≤ $150k + child under 4"

        elif "snap" in key:
            if fpl_pct <= 130:
                is_eligible = True
                stack_group = "food"
                # Conservative: ~70% of max allotment (not everyone gets the maximum)
                snap_max_monthly = {1: 292, 2: 536, 3: 768, 4: 975, 5: 1158, 6: 1390}
                monthly = snap_max_monthly.get(min(family_size, 6), 1390 + (family_size - 6) * 211)
                estimated_value = int(monthly * 0.70 * 12)
                eligibility_reason = f"Income ~{fpl_pct:.0f}% FPL (gross income screen ≤130% FPL)"

        elif key == "wic" or key.startswith("wic"):
            if fpl_pct <= 185 and youngest_child_age < 5:
                is_eligible = True
                stack_group = "food"
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = f"Income under 185% FPL with child under 5 ({location_note})"

        elif "child health plus" in key:
            # Medicaid typically covers ≤~200% FPL for kids; CHP is the higher-income path
            if youngest_child_age < 19:
                is_eligible = True
                stack_group = "healthcare"
                if fpl_pct <= 200:
                    # Point user toward Medicaid-value estimate (still list CHP portal as entry)
                    estimated_value = program.max_value
                    eligibility_reason = (
                        f"Child under 19; at ~{fpl_pct:.0f}% FPL they may qualify for "
                        "Medicaid or low/no-cost Child Health Plus via NY State of Health"
                    )
                elif fpl_pct <= 400:
                    estimated_value = int((program.min_value + program.max_value) / 2)
                    eligibility_reason = "Child under 19 may qualify for Child Health Plus (premiums vary by income)"
                else:
                    estimated_value = program.min_value
                    eligibility_reason = "Child under 19 can apply; higher incomes may pay premiums"

        elif "heap" in key:
            # Align with seed note: ~60% SMI ≈ ~200% FPL rough screen for prototype
            if fpl_pct <= 200:
                is_eligible = True
                stack_group = "utility"
                estimated_value = int((program.min_value + program.max_value) / 2)
                eligibility_reason = f"Income ~{fpl_pct:.0f}% FPL (HEAP income screen)"

        if is_eligible:
            candidates.append({
                "id": program.id,
                "name": program.name,
                "description": program.description,
                "category": program.category,
                "eligibility_notes": program.eligibility_notes,
                "estimated_value": estimated_value,
                "value_range": program.estimated_value_range,
                "apply_url": program.apply_url,
                "eligibility_reason": eligibility_reason,
                "stack_group": stack_group,
                "replaces_paid_care": replaces_paid_care,
            })

    # Resolve care stacking: prefer free seat over paid subsidy for the same hours
    free_seats = [p for p in candidates if p["stack_group"] == "free_seat"]
    paid_care = [p for p in candidates if p["stack_group"] == "paid_care"]
    others = [p for p in candidates if p["stack_group"] not in ("free_seat", "paid_care")]

    selected = list(others)
    if free_seats:
        # Only one free seat program (3-K or Pre-K)
        free_seats.sort(key=lambda x: x["estimated_value"], reverse=True)
        selected.append(free_seats[0])
        # Keep highest paid-care as a "backup / wraparound" at reduced value if still eligible
        if paid_care:
            paid_care.sort(key=lambda x: x["estimated_value"], reverse=True)
            backup = dict(paid_care[0])
            backup["estimated_value"] = int(backup["estimated_value"] * 0.25)
            backup["eligibility_reason"] += (
                " Shown as wraparound/after-school or waitlist backup — "
                "not fully stacked on top of a free 3-K/Pre-K seat."
            )
            backup["name"] = backup["name"] + " (wraparound estimate)"
            selected.append(backup)
    elif paid_care:
        # Prefer ACS over EarlyLearn when both match (higher/more general path)
        paid_care.sort(key=lambda x: x["estimated_value"], reverse=True)
        selected.append(paid_care[0])
        if len(paid_care) > 1 and "earlylearn" in _program_key(paid_care[0]["name"]):
            pass
        elif len(paid_care) > 1:
            # If ACS won, skip EarlyLearn duplicate
            pass

    selected.sort(key=lambda x: x["estimated_value"], reverse=True)
    return selected, {"borough": borough, "is_nyc": is_nyc, "location_note": location_note, "fpl_percent": fpl_pct}


def optimize_benefits(income, family_size, num_children, youngest_child_age, current_benefits=None, zip_code=""):
    """Build ranked programs, action plan, and conservative savings total."""
    if current_benefits is None:
        current_benefits = []

    eligible_programs, location = get_eligible_programs(
        income, family_size, num_children, youngest_child_age, zip_code=zip_code
    )
    fpl_pct = location["fpl_percent"]

    claimed = []
    unclaimed = []
    for program in eligible_programs:
        base_name = program["name"].replace(" (wraparound estimate)", "")
        if base_name.lower() in [b.lower() for b in current_benefits]:
            claimed.append(program)
        else:
            unclaimed.append(program)

    current_value = sum(p["estimated_value"] for p in claimed)
    potential_value = sum(p["estimated_value"] for p in unclaimed)
    total_possible = current_value + potential_value

    action_items = []
    for program in unclaimed:
        if program["estimated_value"] >= 5000:
            priority, label, timeline, effort = "high", "High Priority", "Apply within 2 weeks", "Medium"
        elif program["estimated_value"] >= 2000:
            priority, label, timeline, effort = "medium", "Medium Priority", "Apply within 1 month", "Low to Medium"
        else:
            priority, label, timeline, effort = "low", "Worth Considering", "Apply when convenient", "Low"
        action_items.append({
            "priority": priority,
            "priority_label": label,
            "program": program["name"],
            "value": program["estimated_value"],
            "action": f"Apply for {program['name']}",
            "reason": program["eligibility_reason"],
            "timeline": timeline,
            "url": program["apply_url"],
            "effort": effort,
            "documents_needed": get_required_documents(program["category"]),
        })

    recommendations = generate_smart_recommendations(
        income, family_size, num_children, youngest_child_age,
        fpl_pct, claimed, unclaimed, location
    )
    application_plan = generate_application_plan(unclaimed, youngest_child_age)

    childcare_annual = sum(
        p["estimated_value"] for p in unclaimed
        if p.get("stack_group") in ("free_seat", "paid_care") or p.get("replaces_paid_care")
    )
    # Monthly figure for calculator prefill (free seat + subsidy relief)
    suggested_monthly_subsidy = int(round(childcare_annual / 12)) if childcare_annual else 0

    if total_possible > 0:
        optimization_score = int((current_value / total_possible) * 100)
    else:
        optimization_score = 100

    return {
        "optimization_score": optimization_score,
        "current_benefits": claimed,
        "current_value": current_value,
        "unclaimed_benefits": unclaimed,
        "potential_value": potential_value,
        "total_possible": total_possible,
        "action_items": action_items,
        "recommendations": recommendations,
        "application_plan": application_plan,
        "income_fpl_percent": fpl_pct,
        "location": location,
        "suggested_monthly_subsidy": suggested_monthly_subsidy,
        "childcare_relief_annual": childcare_annual,
        "profile_summary": {
            "income": income,
            "family_size": family_size,
            "num_children": num_children,
            "youngest_child_age": youngest_child_age,
            "zip_code": zip_code,
            "borough": location.get("borough"),
            "income_category": get_income_category(fpl_pct),
        },
    }


def generate_application_plan(programs, youngest_child_age):
    """Step-by-step plan ordered by enrollment windows then value."""
    if not programs:
        return []

    plan = []
    step = 1
    cumulative_days = 0

    time_sensitive = []
    high_value = []
    medium_value = []
    other = []

    for program in programs:
        name_lower = program["name"].lower()
        value = program["estimated_value"]
        if any(x in name_lower for x in ["pre-k", "3-k", "prek", "3k"]):
            time_sensitive.append(program)
        elif value >= 5000:
            high_value.append(program)
        elif value >= 2000:
            medium_value.append(program)
        else:
            other.append(program)

    for group in (time_sensitive, high_value, medium_value, other):
        group.sort(key=lambda x: x["estimated_value"], reverse=True)

    for i, program in enumerate(time_sensitive + high_value + medium_value + other):
        name_lower = program["name"].lower()
        category = program["category"]

        if any(x in name_lower for x in ["pre-k", "3-k", "prek", "3k"]):
            when_to_apply = "Apply during enrollment window (typically Jan–Mar)"
            wait_before_next = 0
            reason = "Education seats have limited enrollment windows — prioritize these."
        elif i == 0:
            when_to_apply = "Start immediately"
            wait_before_next = 3
            reason = "Highest-impact application for your profile."
        elif "snap" in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 7
            reason = "SNAP can take 7–30 days; emergency SNAP may be faster."
        elif "wic" in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 3
            reason = "WIC appointments are usually quick to schedule."
        elif "childcare" in name_lower or "subsidy" in name_lower or "acs" in name_lower or "earlylearn" in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 5} days"
            wait_before_next = 14
            reason = "Childcare subsidies need work/school proof and provider details."
        elif "tax" in name_lower or "credit" in name_lower:
            when_to_apply = "Claim during tax season (Jan–Apr)"
            wait_before_next = 0
            reason = "Claimed when you file taxes."
        elif "health" in name_lower:
            when_to_apply = f"Apply after {cumulative_days + 3} days"
            wait_before_next = 7
            reason = "Coverage applications often take 1–2 weeks."
        else:
            when_to_apply = f"Apply after {cumulative_days + 5} days"
            wait_before_next = 5
            reason = "Standard processing time."

        if "snap" in name_lower:
            processing_time = "7–30 days"
        elif "health" in name_lower:
            processing_time = "7–14 days"
        elif any(x in name_lower for x in ["childcare", "subsidy", "acs", "earlylearn"]):
            processing_time = "2–8 weeks (waitlists possible)"
        elif any(x in name_lower for x in ["pre-k", "3-k"]):
            processing_time = "Varies by enrollment period"
        elif "tax" in name_lower:
            processing_time = "With tax refund"
        else:
            processing_time = "1–3 weeks"

        plan.append({
            "step": step,
            "program_name": program["name"],
            "program_value": program["estimated_value"],
            "category": category,
            "when_to_apply": when_to_apply,
            "wait_before_next": f"{wait_before_next} days" if wait_before_next > 0 else "Continue immediately",
            "reason": reason,
            "documents_needed": get_required_documents(category),
            "processing_time": processing_time,
            "apply_url": program["apply_url"],
            "tips": get_application_tips(name_lower, category),
        })
        cumulative_days += wait_before_next
        step += 1

    return plan


def get_application_tips(program_name, category):
    tips = []
    if "snap" in program_name:
        tips = [
            "Apply online at ACCESS HRA for fastest processing",
            "You may receive emergency SNAP within 7 days if eligible",
            "Keep pay stubs from the last 30 days ready",
        ]
    elif "wic" in program_name:
        tips = [
            "Find your nearest WIC office via NYC/NYS WIC locators",
            "Bring your child to the appointment",
            "You can apply during pregnancy or until the child’s 5th birthday",
        ]
    elif "pre-k" in program_name or "3-k" in program_name:
        tips = [
            "Apply at MySchools.nyc during the enrollment window",
            "Rank multiple programs in order of preference",
            "Consider DOE and community-based options",
        ]
    elif "acs" in program_name or "childcare" in program_name or "subsidy" in program_name or "earlylearn" in program_name:
        tips = [
            "You’ll need proof of work or school enrollment",
            "Ask about contracted EarlyLearn seats vs. vouchers",
            "Waitlists are common — apply early and follow up",
        ]
    elif "tax" in program_name or "credit" in program_name:
        tips = [
            "Use free tax prep (VITA) if income is under $60,000",
            "Keep childcare receipts and provider Tax ID",
            "File electronically for the fastest refund",
        ]
    elif "health" in program_name:
        tips = [
            "Start at nystateofhealth.ny.gov",
            "Children may qualify even if parents don’t",
            "Coverage can be retroactive up to 3 months in some cases",
        ]
    elif category == "Utility Assistance":
        tips = [
            "Apply before disconnection if possible",
            "HEAP has regular and emergency benefits",
            "Keep recent utility bills ready",
        ]
    else:
        tips = [
            "Gather documents before you start",
            "Save confirmation numbers",
            "Follow up if you don’t hear back",
        ]
    return tips


def get_required_documents(category):
    documents = {
        "Childcare Subsidy": [
            "Proof of income (pay stubs, tax return)",
            "Proof of childcare need (work/school schedule)",
            "Child birth certificate",
            "Proof of NYC residence",
        ],
        "Pre-K Program": [
            "Child birth certificate",
            "Proof of NYC residence",
            "Immunization records",
        ],
        "Tax Credit": [
            "Tax return",
            "Child birth certificate",
            "Childcare expense receipts",
        ],
        "Food Assistance": [
            "Proof of income",
            "Proof of identity",
            "Proof of residence",
            "Social Security numbers (if applicable)",
        ],
        "Healthcare": [
            "Proof of income",
            "Proof of residence",
            "Immigration status documents (if applicable)",
        ],
        "Utility Assistance": [
            "Utility bills",
            "Proof of income",
            "Proof of residence",
        ],
    }
    return documents.get(category, ["Proof of income", "Proof of identity", "Proof of residence"])


def get_income_category(fpl_percent):
    if fpl_percent <= 100:
        return "Very Low Income"
    if fpl_percent <= 150:
        return "Low Income"
    if fpl_percent <= 200:
        return "Moderate-Low Income"
    if fpl_percent <= 300:
        return "Moderate Income"
    if fpl_percent <= 400:
        return "Middle Income"
    return "Above Middle Income"


def generate_smart_recommendations(
    income, family_size, num_children, youngest_child_age,
    fpl_percent, claimed, unclaimed, location=None
):
    recommendations = []
    location = location or {}

    if location.get("borough"):
        recommendations.append({
            "type": "location",
            "icon": "📍",
            "title": f"Programs for {location['borough']} families",
            "description": (
                f"We used your ZIP to place you in {location['borough']}. "
                "City programs still require NYC residency verification at application."
            ),
            "action": "Use borough-friendly providers when ranking 3-K/Pre-K choices",
        })
    elif location.get("is_nyc") is False:
        recommendations.append({
            "type": "timing",
            "icon": "⚠️",
            "title": "Confirm NYC residency",
            "description": (
                "Your ZIP may be outside NYC. Many city programs require living in the five boroughs."
            ),
            "action": "Double-check your ZIP or apply to NYS programs that cover your county",
        })

    if youngest_child_age == 2:
        recommendations.append({
            "type": "timing",
            "icon": "⏰",
            "title": "3-K enrollment is coming up",
            "description": (
                "Next year your child may qualify for free 3-K. Applications usually open in late winter."
            ),
            "action": "Set a January reminder to check MySchools.nyc",
        })

    if youngest_child_age == 3 and any("3-k" in p["name"].lower() for p in unclaimed):
        recommendations.append({
            "type": "urgent",
            "icon": "🚨",
            "title": "Apply for 3-K now",
            "description": (
                "A free 3-K seat can replace thousands in daycare costs. Don’t miss the enrollment window."
            ),
            "action": "Visit MySchools.nyc to apply",
        })

    if youngest_child_age == 4 and any("pre-k" in p["name"].lower() for p in unclaimed):
        recommendations.append({
            "type": "urgent",
            "icon": "🚨",
            "title": "Apply for Pre-K now",
            "description": "Free Universal Pre-K can replace a large share of preschool tuition.",
            "action": "Visit MySchools.nyc to apply",
        })

    if fpl_percent <= 130 and not any("SNAP" in p["name"] for p in claimed):
        recommendations.append({
            "type": "high-value",
            "icon": "💰",
            "title": "You may qualify for SNAP",
            "description": (
                f"At ~{fpl_percent:.0f}% of FPL, many families of {family_size} qualify for food assistance."
            ),
            "action": "Apply at ACCESS HRA",
        })

    if fpl_percent <= 185 and youngest_child_age < 5 and not any("WIC" in p["name"] for p in claimed):
        recommendations.append({
            "type": "high-value",
            "icon": "🍎",
            "title": "You may qualify for WIC",
            "description": "WIC helps with healthy food and nutrition support for children under 5.",
            "action": "Find a WIC office and book an appointment",
        })

    if any(p.get("stack_group") == "paid_care" for p in unclaimed):
        recommendations.append({
            "type": "high-value",
            "icon": "🧒",
            "title": "Childcare subsidy can cut monthly tuition",
            "description": (
                "ACS / EarlyLearn pathways can lower what you pay a provider. "
                "Use the cost calculator with your estimated monthly relief."
            ),
            "action": "Open the Childcare Cost Calculator with your estimate prefilled",
        })

    recommendations.append({
        "type": "tax",
        "icon": "📋",
        "title": "Check tax credits too",
        "description": (
            f"With {num_children} child(ren), review the federal Child Tax Credit and NYC Child Care Tax Credit."
        ),
        "action": "Use free VITA help if eligible, or a trusted tax preparer",
    })

    if youngest_child_age <= 5:
        recommendations.append({
            "type": "savings",
            "icon": "👨‍👩‍👧‍👦",
            "title": "Co-op care can lower costs further",
            "description": "Sharing care with nearby families can cut 30–50% of remaining out-of-pocket costs.",
            "action": "Explore Childcare Co-op after you apply for benefits",
        })

    recommendations.append({
        "type": "preparation",
        "icon": "📁",
        "title": "Organize documents once",
        "description": "Pay stubs, tax return, birth certificates, and proof of address unlock most applications.",
        "action": "Create a single benefits folder before you start Apply Now links",
    })

    return recommendations

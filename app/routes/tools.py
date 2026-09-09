"""Tools routes for the application."""
from flask import Blueprint, render_template, request, session
from ..services.calculator import calculate_childcare_costs

tools_bp = Blueprint("tools", __name__, url_prefix="/tools")


@tools_bp.route("/childcare-calculator", methods=["GET", "POST"])
def childcare_calculator():
    """Handle the childcare cost calculator."""
    results = None
    prefill = session.get("calculator_prefill") or {}
    benefits_data = session.get("benefits_data") or {}

    form_data = {
        "cost_type": "weekly",
        "rate": "",
        "hours_per_week": 40,
        "weeks_per_year": 50,
        "subsidy_monthly": prefill.get("subsidy_monthly", 0) or 0,
        "num_children": prefill.get("num_children")
        or benefits_data.get("num_children")
        or 1,
    }

    if request.method == "POST":
        cost_type = request.form.get("cost_type", "weekly")
        rate = request.form.get("rate", type=float, default=0)
        hours_per_week = request.form.get("hours_per_week", type=float, default=40)
        weeks_per_year = request.form.get("weeks_per_year", type=int, default=50)
        subsidy_monthly = request.form.get("subsidy_monthly", type=float, default=0)
        num_children = request.form.get("num_children", type=int, default=1)

        form_data = {
            "cost_type": cost_type,
            "rate": rate,
            "hours_per_week": hours_per_week,
            "weeks_per_year": weeks_per_year,
            "subsidy_monthly": subsidy_monthly,
            "num_children": num_children,
        }

        results = calculate_childcare_costs(
            cost_type=cost_type,
            rate=rate,
            hours_per_week=hours_per_week,
            weeks_per_year=weeks_per_year,
            subsidy_monthly=subsidy_monthly,
            num_children=num_children,
            free_seat_annual=prefill.get("childcare_relief_annual", 0),
        )

    return render_template(
        "tools/calculator.html",
        results=results,
        form_data=form_data,
        prefill=prefill,
        has_screener_estimate=bool(prefill.get("subsidy_monthly")),
    )

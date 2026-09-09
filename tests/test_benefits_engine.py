"""Smoke tests for benefits eligibility stacking and calculator wiring."""
import pytest

from app import create_app, db
from app.services.benefits_engine import optimize_benefits, resolve_borough
from app.services.calculator import calculate_childcare_costs


@pytest.fixture()
def app_ctx():
    app = create_app()
    app.config["TESTING"] = True
    with app.app_context():
        yield app


def test_zip_maps_to_borough(app_ctx):
    assert resolve_borough("10025") == ("Manhattan", True)
    assert resolve_borough("11215") == ("Brooklyn", True)
    assert resolve_borough("07030")[1] is False


def test_prek_and_3k_do_not_double_count(app_ctx):
    """Age 3 gets 3-K only; age 4 gets Pre-K only — never both full seats."""
    low = optimize_benefits(
        income=28000, family_size=3, num_children=1, youngest_child_age=3, zip_code="10025"
    )
    names_age3 = [p["name"].lower() for p in low["unclaimed_benefits"]]
    assert any("3-k" in n for n in names_age3)
    assert not any(n.startswith("pre-k") for n in names_age3)

    four = optimize_benefits(
        income=28000, family_size=3, num_children=1, youngest_child_age=4, zip_code="11215"
    )
    names_age4 = [p["name"].lower() for p in four["unclaimed_benefits"]]
    assert any("pre-k" in n for n in names_age4)
    assert not any("3-k" in n and "wraparound" not in n for n in names_age4)

    # Previously inflated ~$60k; keep a realistic ceiling for this profile
    assert low["total_possible"] < 45000
    assert four["total_possible"] < 45000


def test_acs_appears_for_working_family_infant(app_ctx):
    result = optimize_benefits(
        income=45000, family_size=3, num_children=1, youngest_child_age=1, zip_code="11103"
    )
    names = " ".join(p["name"].lower() for p in result["unclaimed_benefits"])
    assert "acs child care" in names or "earlylearn" in names
    assert result["suggested_monthly_subsidy"] > 0


def test_calculator_caps_relief_at_cost(app_ctx):
    result = calculate_childcare_costs(
        cost_type="weekly",
        rate=400,
        weeks_per_year=50,
        subsidy_monthly=5000,
        num_children=1,
    )
    assert result["annual_after_subsidy"] == 0
    assert result["annual_subsidy"] == result["annual_cost"]

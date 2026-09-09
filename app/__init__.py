"""Flask application factory."""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager

from .config import Config

# Initialize extensions
db = SQLAlchemy()
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please sign in to access this page.'
login_manager.login_message_category = 'info'


def create_app(config_class=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    
    # User loader for Flask-Login
    from .models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Import and register blueprints
    from .routes.main import main_bp
    from .routes.benefits import benefits_bp
    from .routes.coop import coop_bp
    from .routes.tools import tools_bp
    from .routes.api import api_bp
    from .routes.auth import auth_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(benefits_bp)
    app.register_blueprint(coop_bp)
    app.register_blueprint(tools_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    
    # Exempt blueprints from CSRF for prototype
    # In production, ensure proper session/cookie handling
    csrf.exempt(api_bp)
    csrf.exempt(benefits_bp)
    csrf.exempt(coop_bp)
    csrf.exempt(tools_bp)
    csrf.exempt(auth_bp)

    # Create database tables and seed data
    with app.app_context():
        db.create_all()
        seed_data()

    return app


def seed_data():
    """Seed / sync benefits programs and sample co-op families."""
    from .models import BenefitsProgram, CoopFamily

    program_specs = [
        {
            "name": "NYC Child Care Tax Credit",
            "description": "A refundable tax credit for NYC families paying for childcare. Get back a percentage of your childcare expenses.",
            "eligibility_notes": "NYC resident, income under $150,000, children under 4",
            "min_value": 500,
            "max_value": 1733,
            "apply_url": "https://www.nyc.gov/site/finance/taxes/nyc-child-care-tax-credit.page",
            "category": "Tax Credit",
        },
        {
            "name": "ACS Child Care Subsidy",
            "description": "NYC Administration for Children's Services help paying for licensed childcare so parents can work or attend school.",
            "eligibility_notes": "NYC resident; income guidelines apply; work/school/training requirement; child under 13",
            "min_value": 6000,
            "max_value": 18000,
            "apply_url": "https://www.nyc.gov/site/acs/early-care/subsidy.page",
            "category": "Childcare Subsidy",
        },
        {
            "name": "EarlyLearn NYC",
            "description": "Free or low-cost childcare and early education for eligible families. Full-day, year-round programs available.",
            "eligibility_notes": "Income below ~200% FPL, working or in school/training",
            "min_value": 8000,
            "max_value": 15000,
            "apply_url": "https://www.nyc.gov/site/acs/early-care/earlylearn.page",
            "category": "Childcare Subsidy",
        },
        {
            "name": "3-K for All",
            "description": "Free, full-day, high-quality education for three-year-olds in NYC. No income requirements.",
            "eligibility_notes": "Child turns 3 by December 31, NYC resident",
            "min_value": 10000,
            "max_value": 15000,
            "apply_url": "https://www.myschools.nyc/en/",
            "category": "Pre-K Program",
        },
        {
            "name": "Pre-K for All",
            "description": "Free, full-day, high-quality education for four-year-olds. Universal program for all NYC families.",
            "eligibility_notes": "Child turns 4 by December 31, NYC resident",
            "min_value": 10000,
            "max_value": 15000,
            "apply_url": "https://www.myschools.nyc/en/",
            "category": "Pre-K Program",
        },
        {
            "name": "SNAP (Food Stamps)",
            "description": "Monthly benefits to help buy groceries. Benefits loaded onto an EBT card accepted at most grocery stores.",
            "eligibility_notes": "Income below 130% FPL, limited assets",
            "min_value": 2400,
            "max_value": 7200,
            "apply_url": "https://www.nyc.gov/site/hra/help/snap-special-supplemental-nutrition-assistance-program.page",
            "category": "Food Assistance",
        },
        {
            "name": "WIC",
            "description": "Nutrition program for pregnant women, new mothers, and children under 5. Includes food benefits and nutrition counseling.",
            "eligibility_notes": "Pregnant, postpartum, or child under 5; income below 185% FPL",
            "min_value": 600,
            "max_value": 1200,
            "apply_url": "https://www.health.ny.gov/prevention/nutrition/wic/",
            "category": "Food Assistance",
        },
        {
            "name": "Child Health Plus",
            "description": "Free or low-cost health insurance for children under 19 (Medicaid / Child Health Plus via NY State of Health).",
            "eligibility_notes": "Child under 19; income affects premium; apply via NY State of Health",
            "min_value": 1200,
            "max_value": 4800,
            "apply_url": "https://www.nystateofhealth.ny.gov/",
            "category": "Healthcare",
        },
        {
            "name": "HEAP (Energy Assistance)",
            "description": "Help paying heating and utility bills. One-time benefit per heating season.",
            "eligibility_notes": "Income below ~60% state median income (HEAP guidelines)",
            "min_value": 350,
            "max_value": 750,
            "apply_url": "https://www.nyc.gov/site/hra/help/energy-assistance.page",
            "category": "Utility Assistance",
        },
    ]

    for spec in program_specs:
        existing = BenefitsProgram.query.filter_by(name=spec["name"]).first()
        if existing:
            for field, value in spec.items():
                if field != "name":
                    setattr(existing, field, value)
        else:
            db.session.add(BenefitsProgram(**spec))
    db.session.commit()

    # Seed coop families if empty
    if CoopFamily.query.count() == 0:
        families = [
            CoopFamily(
                family_name="The Garcia Family",
                neighborhood="Upper West Side",
                zip_code="10025",
                availability="Weekday mornings, Saturday afternoons",
                child_age="3",
                child_status="Toddler",
                notes="Looking for consistent weekday morning care swap. Bilingual Spanish/English household.",
                vetting_badges="Background Check,First Aid Certified,References Verified",
                rating=4.8
            ),
            CoopFamily(
                family_name="The Kim Family",
                neighborhood="Astoria",
                zip_code="11103",
                availability="Weekday afternoons, Flexible weekends",
                child_age="4",
                child_status="Preschooler",
                notes="Former preschool teacher in the family. Great with arts and crafts activities.",
                vetting_badges="Background Check,CPR Certified,References Verified,Early Childhood Education",
                rating=4.9
            ),
            CoopFamily(
                family_name="Brooklyn Parents Collective",
                neighborhood="Park Slope",
                zip_code="11215",
                availability="Rotating schedule, All days",
                child_age="2-5",
                child_status="Mixed ages",
                notes="Established co-op with 6 families. Weekly rotation system. Indoor/outdoor play space.",
                vetting_badges="Background Check,First Aid Certified,Established Co-op,Insured",
                rating=4.7
            ),
            CoopFamily(
                family_name="The Johnson Family",
                neighborhood="Harlem",
                zip_code="10030",
                availability="Weekday evenings, Weekend mornings",
                child_age="1",
                child_status="Infant",
                notes="New parents looking to connect with other families with infants. Flexible scheduling.",
                vetting_badges="Background Check,References Verified",
                rating=4.5
            ),
            CoopFamily(
                family_name="The Patel Family",
                neighborhood="Jackson Heights",
                zip_code="11372",
                availability="Monday, Wednesday, Friday afternoons",
                child_age="5",
                child_status="Kindergartner",
                notes="After-school care swap preferred. Can help with homework and provide healthy snacks.",
                vetting_badges="Background Check,First Aid Certified,References Verified",
                rating=4.6
            ),
            CoopFamily(
                family_name="Queens Village Co-op",
                neighborhood="Flushing",
                zip_code="11355",
                availability="Weekdays, Flexible",
                child_age="3-4",
                child_status="Toddler/Preschooler",
                notes="Small co-op of 4 families. Mandarin and English spoken. Focus on early learning activities.",
                vetting_badges="Background Check,CPR Certified,Established Co-op,References Verified",
                rating=4.8
            ),
        ]
        for family in families:
            db.session.add(family)
        db.session.commit()
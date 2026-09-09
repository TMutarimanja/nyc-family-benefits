"""Main routes for the application."""
from flask import Blueprint, render_template
from ..services.analytics import get_metrics

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def home():
    """Render the homepage."""
    return render_template('home.html')


@main_bp.route('/faq')
def faq():
    """Render the FAQ page."""
    faqs = [
        {
            'question': 'What benefits can I apply for?',
            'answer': 'Bloom2gether screens NYC-relevant help including ACS Child Care Subsidy, EarlyLearn, free 3-K and Pre-K, SNAP, WIC, Child Health Plus / Medicaid pathways, HEAP, and the NYC Child Care Tax Credit. Results include official Apply Now links.'
        },
        {
            'question': 'How accurate is the Benefits Screener?',
            'answer': 'The screener is a fast estimate using income, household size, child age, and ZIP (for borough context). It avoids double-counting free 3-K/Pre-K with full daycare subsidies. Final eligibility and amounts are decided by each agency when you apply.'
        },
        {
            'question': 'How does this lower what I pay for childcare?',
            'answer': 'Free 3-K/Pre-K seats can replace tuition. ACS/EarlyLearn subsidies can reduce what you pay a licensed provider. After you screen, the Cost Calculator prefills estimated monthly relief so you can see net cost vs what you pay today.'
        },
        {
            'question': 'How does the childcare co-op work?',
            'answer': 'The co-op connects families who want to share care after benefits. It is a secondary savings path (often 30–50% of remaining out-of-pocket costs), not a substitute for applying to subsidies and free seats first.'
        },
        {
            'question': 'How are co-op families vetted?',
            'answer': 'Profiles may show badges such as background check or CPR. Treat badges as signals to verify directly with families—always meet in person and follow your own safety checks.'
        },
        {
            'question': 'How much can I save with childcare co-ops?',
            'answer': 'Families who exchange care often target 30–50% savings on remaining paid hours. Use the calculator after the screener to estimate your leftover bill, then model co-op savings on that amount.'
        },
        {
            'question': 'Is my information secure?',
            'answer': 'We store screener answers in your session to personalize results and calculator prefills. Do not enter SSNs or bank details here—apply on official government sites for those steps.'
        },
        {
            'question': 'How do I apply for benefits I\'m eligible for?',
            'answer': 'Use Apply Now on each program card. Links go to official NYC/NYS sites (ACS, MySchools, ACCESS HRA, NY State of Health, etc.). Follow the application plan for timing, documents, and enrollment windows.'
        }
    ]
    return render_template('faq.html', faqs=faqs)


@main_bp.route('/metrics')
def metrics():
    """Render the analytics metrics dashboard."""
    metrics_data = get_metrics()
    return render_template('metrics.html', metrics=metrics_data)
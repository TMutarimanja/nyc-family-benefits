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
            'answer': 'NYC families may be eligible for various programs including childcare subsidies (EarlyLearn NYC), free Pre-K and 3-K, food assistance (SNAP, WIC), healthcare coverage (Child Health Plus, Medicaid), and tax credits. Our Benefits Screener helps identify which programs you may qualify for.'
        },
        {
            'question': 'How does the childcare co-op work?',
            'answer': 'Our childcare co-op connects NYC families who want to share childcare responsibilities. After completing our onboarding form, we match you with vetted local families based on your location, schedule, and children\'s ages. You can then coordinate care swaps that work for everyone.'
        },
        {
            'question': 'How are co-op families vetted?',
            'answer': 'All families in our co-op network complete a verification process that may include background checks, reference verification, first aid/CPR certification, and community reviews. Look for vetting badges on match profiles to see what verifications each family has completed.'
        },
        {
            'question': 'Is the Benefits Screener accurate?',
            'answer': 'Our screener provides estimates based on the information you provide. Actual eligibility is determined by each program when you apply. We recommend using our results as a starting point and contacting programs directly for definitive answers.'
        },
        {
            'question': 'How much can I save with childcare co-ops?',
            'answer': 'Families in co-ops typically save 30-50% on childcare costs by exchanging care hours instead of paying for all care. Use our Childcare Cost Calculator to estimate your potential savings based on your current expenses.'
        },
        {
            'question': 'What if I don\'t find a good co-op match?',
            'answer': 'Matching takes time! We continuously add new families to our network. You can update your preferences anytime, and we\'ll notify you when new matches become available in your area.'
        },
        {
            'question': 'Is my information secure?',
            'answer': 'Yes. We take privacy seriously. Your personal information is encrypted and never shared with third parties. We only share the information you choose to display on your co-op profile with potential matches.'
        },
        {
            'question': 'How do I apply for benefits I\'m eligible for?',
            'answer': 'Each program card on your results page includes an "Apply Now" button that links directly to the official application. Some programs allow online applications, while others may require in-person visits or phone calls.'
        }
    ]
    return render_template('faq.html', faqs=faqs)


@main_bp.route('/metrics')
def metrics():
    """Render the analytics metrics dashboard."""
    metrics_data = get_metrics()
    return render_template('metrics.html', metrics=metrics_data)
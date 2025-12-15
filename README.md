# NYC Family Benefits Application

A polished Flask web application prototype that helps NYC families discover benefits, join childcare co-ops, and calculate childcare costs.

## 🎯 Features

### 1. Benefits Maximizer
- **Screener Form**: Captures ZIP code, income, family size, number of children, and youngest child's age
- **Personalized Results**: Shows estimated annual savings with eligible NYC programs
- **Smart Eligibility**: Uses income-based calculations against Federal Poverty Level thresholds
- **Direct Apply Links**: One-click access to official program applications

### 2. Childcare Co-op Matching
- **Onboarding Form**: Captures family preferences, availability, and child details
- **Smart Matching**: Ranks families by ZIP proximity, availability overlap, and child age compatibility
- **Vetted Families**: Shows verification badges (Background Check, First Aid, CPR, etc.)
- **Introduction Requests**: Connect with matched families through the platform

### 3. Childcare Cost Calculator
- **Flexible Input**: Weekly or hourly rate options
- **Comprehensive Results**: Annual, monthly, weekly, and daily cost breakdowns
- **Subsidy Support**: Factor in any monthly subsidies you receive
- **NYC Comparisons**: Compare your costs against NYC averages for different care types
- **Co-op Savings**: See potential 30-50% savings by joining a co-op

### 4. Additional Features
- **FAQ Page**: Answers common questions about benefits and co-ops
- **Analytics Dashboard**: View site metrics (events, page views, completion rates)
- **Tooltips**: Contextual help on all form fields
- **Responsive Design**: Works on desktop, tablet, and mobile

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Navigate to project directory**:
   ```bash
   cd nyc-family-benefits
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate virtual environment**:
   ```bash
   # macOS/Linux
   source .venv/bin/activate
   
   # Windows
   .venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:
   ```bash
   flask --app run.py run --debug
   ```

6. **Open in browser**:
   ```
   http://127.0.0.1:5000
   ```

## 📁 Project Structure
```
nyc-family-benefits/
├── app/
│   ├── __init__.py         # App factory, database setup, seed data
│   ├── config.py           # Configuration settings
│   ├── models.py           # SQLAlchemy database models
│   ├── routes/
│   │   ├── main.py         # Homepage, FAQ, metrics routes
│   │   ├── benefits.py     # Benefits screener & results
│   │   ├── coop.py         # Co-op onboarding & matches
│   │   ├── tools.py        # Calculator route
│   │   └── api.py          # Analytics API endpoints
│   ├── services/
│   │   ├── benefits_engine.py  # Eligibility & savings calculations
│   │   ├── coop_matching.py    # Family matching algorithm
│   │   ├── calculator.py       # Cost calculation logic
│   │   └── analytics.py        # Event logging & metrics
│   ├── templates/          # Jinja2 HTML templates
│   └── static/
│       ├── css/app.css     # Apple HIG-inspired styles
│       └── js/
│           ├── app.js      # UI interactions
│           └── analytics.js # Event tracking
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
└── README.md
```

## 🎨 Design Principles

The UI follows Apple Human Interface Guidelines:
- **Clarity**: Clean typography, high contrast, clear hierarchy
- **Deference**: Content-first, minimal chrome
- **Depth**: Subtle shadows, layered cards, smooth animations

### Key Design Elements
- System font stack (SF Pro, -apple-system)
- 8px spacing grid
- Rounded corners (8-24px)
- Subtle shadows for depth
- Primary blue (#007AFF) accent color
- Success green (#34C759) for savings/positive outcomes

## 🔧 Technology Stack

- **Backend**: Flask 3.0, Flask-SQLAlchemy, Flask-WTF
- **Database**: SQLite (auto-created on first run)
- **Frontend**: Vanilla HTML/CSS/JS (no frameworks)
- **Styling**: Custom CSS with CSS variables
- **Analytics**: Custom event tracking to SQLite

## 📊 Sample Data

The app automatically seeds sample data on first run:
- **8 NYC Benefits Programs**: EarlyLearn, Pre-K, SNAP, WIC, Child Health Plus, etc.
- **6 Co-op Families**: Diverse neighborhoods across NYC

## 🔐 Security

- CSRF protection on all forms
- Session-based data storage
- No sensitive data persistence
- Input validation on all forms

## 📈 Analytics Events Tracked

- Page views
- Button clicks (CTAs)
- Form submissions
- Scroll depth (25%, 50%, 75%, 100%)
- Time on page
- External link clicks

## 🛣️ Routes

| Route | Description |
|-------|-------------|
| `/` | Homepage with hero and CTAs |
| `/benefits/screener` | Benefits eligibility form |
| `/benefits/results` | Personalized savings & programs |
| `/coop/onboarding` | Co-op registration form |
| `/coop/matches` | Matched families display |
| `/tools/childcare-calculator` | Cost calculator |
| `/faq` | Frequently asked questions |
| `/metrics` | Analytics dashboard |
| `/api/events` | Analytics event endpoint |

## 📝 License

This is a prototype application for demonstration purposes.
│   │   ├── tools
│   │   │   └── calculator.html
│   │   └── components
│   │       ├── _navbar.html
│   │       ├── _footer.html
│   │       ├── _card.html
│   │       ├── _tooltip.html
│   │       └── _program_card.html
│   └── static
│       ├── css
│       │   └── app.css
│       └── js
│           ├── app.js
│           └── analytics.js
├── run.py
├── requirements.txt
└── README.md
```

## Setup Instructions
1. **Clone the Repository**:
   ```
   git clone <repository-url>
   cd nyc-family-benefits
   ```

2. **Create a Virtual Environment**:
   ```
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   - On macOS/Linux:
     ```
     source .venv/bin/activate
     ```
   - On Windows:
     ```
     .venv\Scripts\activate
     ```

4. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   ```

5. **Run the Application**:
   ```
   flask --app run.py run --debug
   ```

## Usage
- Navigate to `http://127.0.0.1:5000` in your web browser to access the application.
- Explore the benefits flow, childcare co-op options, and the childcare cost calculator.

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.
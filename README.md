# Bloom2gether: NYC Childcare Benefits Finder

Our team built a web app that helps NYC parents find childcare help and benefits they may qualify for, see how much they could save, and go straight to the official application.

**Tools:** Python, Flask, SQLite, HTML/CSS/JavaScript

## Why

Childcare in NYC can cost as much as rent. Many families miss out on help like childcare subsidies, free 3-K and Pre-K, SNAP and WIC because the programs are spread across different agencies and hard to compare.

## What we did

1. **Interviewed 15 parents.** Cost was the biggest worry for most of them.
2. **Tested an early version with 3 users.** A plain list of programs felt like a "dead end", and users wanted to know which programs fit them and what to do next.
3. **Built the app:**
   - a 5-question screener (ZIP code, income, household size, number of children, youngest child's age)
   - a ranked list of programs with estimated savings
   - "Apply Now" links to official NYC and NY State websites
   - a cost calculator that shows childcare cost before and after help
4. **Ran an A/B test with 100 users over 10 days.** The new design raised engagement from **41% to 53%**.

## Limitations

- This is a prototype, not an official benefits decision tool. Savings are estimates.
- The A/B test was small (100 users).

## What I'd do next

- Add Spanish and Chinese versions.
- Make the subsidy rules more exact.

## Files

- [`app/`](app/): Flask app (pages, eligibility logic, calculator)
- [`tests/`](tests/): tests for the eligibility rules and calculator

**How to run:** `pip install -r requirements.txt`, then `flask --app run.py run`, then open http://127.0.0.1:5000

---
*Team project (Dataholics), Data Product Design, M.S. Data Analytics & Visualization, Yeshiva University (Fall 2025)*

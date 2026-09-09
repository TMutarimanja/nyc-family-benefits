# Bloom2gether

**Personalized NYC family benefits — find help, see cost impact, apply in under 3 minutes.**

Portfolio project · Data Product Design · Flask web app  
GitHub: [TMutarimanja/nyc-family-benefits](https://github.com/TMutarimanja/nyc-family-benefits)

---

## Portfolio summary (copy for project cards)

> **Bloom2gether** helps NYC parents overwhelmed by childcare costs discover subsidies and free programs they may qualify for, estimate how that help lowers their bill, and apply through official government links — in under 3 minutes.

| | |
|---|---|
| **Role** | Product design + full-stack implementation (team: Dataholics) |
| **Timeline** | Fall 2025 · research → MVP → validation |
| **Stack** | Python, Flask, SQLAlchemy, SQLite, Jinja2, vanilla JS/CSS |
| **Focus** | Benefits screener, eligibility estimates, Apply Now conversion, cost calculator |

---

## Problem

Raising kids in NYC is expensive. Childcare often rivals rent, yet many families miss subsidies and free seats (ACS childcare help, EarlyLearn, 3-K/Pre-K, SNAP, WIC, and more) because programs are scattered across agencies and hard to compare.

**Jobs-to-be-done:**  
*When I’m deciding if I can afford to start or grow my family in NYC, I want to quickly understand my costs and available financial help, so I can decide with confidence without weeks of research.*

### Evidence (research highlights)

- Interviews (N=15): cost was the #1 barrier for most parents  
- Usability (N=3): static benefit lists felt like a “dead end”; users expected a screener + direct next steps  
- A/B test (N=100, 10 days): engagement **41% → 53% (+12pp)**; mobile **+20pp**

---

## Solution

Bloom2gether is a **mobile-first benefits navigator** (not another directory):

1. **Benefits Finder** — 5 inputs (ZIP, income, household, children, youngest age)  
2. **Personalized results** — ranked programs, illustrative annual value, documents & tips  
3. **Apply Now** — links to official NYC/NYS sites (ACS, MySchools, ACCESS HRA, NY State of Health, etc.)  
4. **Cost calculator** — prefills estimated monthly childcare relief from the screener so parents see net cost  

Secondary: childcare co-op exploration after benefits (not the MVP lead).

### Programs screened

ACS Child Care Subsidy · EarlyLearn NYC · 3-K for All · Pre-K for All · SNAP · WIC · Child Health Plus · HEAP · NYC Child Care Tax Credit

### Design choices that matter

- **No double-counting** free 3-K/Pre-K with full daycare subsidies  
- **ZIP → borough** context for NYC residency guidance  
- **Conservative estimates** labeled as illustrative, not guarantees  
- **Clear CTA hierarchy:** Find benefits → see impact → apply / calculate costs  

---

## Outcome & positioning

| Claim (product goal) | How the MVP supports it |
|---|---|
| Under ~3 minutes to clarity | Single screener → results; no account required for benefits |
| Action, not just information | Apply Now + application plan + official URLs |
| Cost clarity | Calculator wired to screener subsidy / free-seat estimate |
| Trust | Disclaimers, FAQ, realistic stacking rules |

**Portfolio framing:** MVP / prototype benefits navigator validated with research and A/B testing — not a live government benefits determination system.

---

## Product screens (suggested portfolio gallery)

1. Homepage — problem framing + primary CTA  
2. Benefits screener — five fields + tooltips  
3. Results — savings headline, ranked programs, Apply Now  
4. Calculator — prefilled relief + before/after annual cost  

---

## Tech stack

- **Backend:** Flask 3, Flask-SQLAlchemy, Flask-Login (co-op), Flask-WTF  
- **Data:** SQLite (seeded NYC program catalog)  
- **Frontend:** Jinja2 templates, custom CSS, analytics event tracking  
- **Deploy:** gunicorn · `render.yaml` / Procfile ready  

```
nyc-family-benefits/
├── app/
│   ├── routes/          # benefits, tools, coop, auth, api
│   ├── services/        # eligibility engine, calculator, matching
│   ├── templates/       # UI
│   └── static/          # CSS / JS
├── tests/               # eligibility & calculator unit tests
├── run.py
└── requirements.txt
```

---

## Run locally

```bash
cd nyc-family-benefits
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
flask --app run.py run --debug
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000)

```bash
pytest tests/test_benefits_engine.py -q
```

---

## What I’d build next

1. Spanish (then Chinese) UI for NYC reach  
2. Tighter ACS voucher rules + enrollment-window calendar  
3. Ship co-op only after benefits funnel hits completion / Apply CTR gates  
4. Stronger privacy + CSRF posture for production  

---

## Team & course

**Dataholics** · Data Product Design · Final product case  

Built to demonstrate: problem framing, JTBD, MVP scoping, instrumentation, and a working conversion path from research insight → shippable prototype.

---

## License

Prototype for demonstration and portfolio use.

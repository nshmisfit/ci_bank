# 🔁 CI Bank — Continuous Improvement Idea Bank

A production-ready internal tool to capture, organise, and track improvement ideas, lessons learned, and recurring challenges.

## Features

| Module | What it does |
|--------|-------------|
| 📊 Dashboard | KPI cards, charts by status/priority/department, submission trend |
| 💡 Submit Idea | Validated form with category tagging and impact capture |
| 📋 All Ideas | Filter by department/status/priority, search, detail view, CSV export |
| 📚 Lessons Learned | Root-cause capture, severity tracking, department breakdown |
| ⚠️ Recurring Challenges | Auto-increments frequency, heatmap by department × category |
| 🔄 Update Status | Manager workflow — move ideas through lifecycle with audit trail |

## Project Structure

```
ci_bank/
├── app.py                  # Entry point, global CSS, routing
├── requirements.txt
├── data/                   # SQLite DB auto-created here
├── config/
│   └── constants.py        # Departments, priorities, colors
├── db/
│   └── database.py         # Schema + context-managed connection
├── services/
│   ├── idea_service.py     # All idea CRUD + analytics queries
│   └── lesson_service.py   # Lessons + challenges CRUD
└── pages/
    ├── dashboard.py
    ├── submit_idea.py
    ├── all_ideas.py
    ├── lessons.py
    ├── challenges.py
    └── update_status.py
```

## Setup

```bash
# 1. Clone / download the folder
cd ci_bank

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

The SQLite database is created automatically in `data/improvement.db` on first run. No configuration needed.

## Key Architecture Decisions

- **SQLite with WAL mode** — safe for concurrent reads, zero-config
- **Context-manager connections** — auto-commit / rollback, no leaked connections
- **Service layer** — UI never calls SQL directly; all logic in `services/`
- **`@st.cache_data(ttl=30)`** — dashboard queries cached for 30s, refresh button clears manually
- **Status audit trail** — every status change logged to `status_history` table with who changed it and when
- **Input validation** — every form validates before writing to DB
- **Frequency dedup** — logging the same challenge category + department increments frequency instead of duplicating rows

## Adding More Departments / Categories

Edit `config/constants.py` — no code changes needed elsewhere.

## V2 Roadmap (after MVP)

- [ ] Login / user authentication (streamlit-authenticator)
- [ ] Email notifications on status change
- [ ] AI categorisation using NLP
- [ ] Manager approval workflow
- [ ] Idea upvoting / reactions
- [ ] Slack / Teams webhook notifications

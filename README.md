# Unified Claims Review Agent

An AI agent that reviews pharmacy and medical claims stored in one unified format, flags suspicious ones, and explains why in plain English. A human always makes the final decision.

Built as a small-scale version of the unified claims idea: one platform, one claim format, transparent prices.

## The business problem
Health plans pay thousands of claims. Some are duplicates or billed far above normal prices. Catching them by hand across separate pharmacy and medical systems is slow and costly.

## How it works
1. Every claim, drug or procedure, fits one shared schema (Pydantic).
2. Claims live in a SQLite database (SQLAlchemy).
3. Three tools return facts: look up a claim, find duplicates, compare to a benchmark price.
4. A FastAPI service runs the checks and asks an LLM (Gemini) to explain the flags, using only the tool results.
5. A Streamlit dashboard lets an administrator review claims.

## Data
All claims are synthetic, generated with Faker. Benchmark drug prices come from the real public CMS NADAC dataset. About 30 problems (duplicates and overpriced claims) are planted so results can be checked.

## Responsible AI
- The model sees only tool results, never raw patient identifiers.
- It is told to say when it is unsure and never to invent prices or rules.
- Every output is a recommendation, not a decision.

## Setup
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
1. Download the NADAC CSV from data.medicaid.gov and save it as `data/nadac.csv`.
2. Create a `.env` file containing `GEMINI_API_KEY=your_key`.
3. Generate and load data:
```
python scripts/generate_data.py
python scripts/load_data.py
```
4. Start the API: `uvicorn app.main:app --reload`
5. Start the dashboard: `streamlit run app/dashboard.py`
6. Run tests: `python -m pytest`

## Results
Checked against the 30 planted problems in 515 synthetic claims:
- Duplicates: 15 of 15 caught
- Overpriced: 15 of 15 caught

Planted problems are obvious by design, so this shows the pipeline works, not that it would catch subtle real-world fraud. Run `python scripts/evaluate.py` to reproduce.

## Plan rules and audit
- Retrieval (RAG) finds the relevant plan rule sections and the explanation cites them.
- Every review is written to an audit log table.
- See docs/RISKS.md for privacy and responsible AI notes.

## Limitations and next steps
- Risk rules are simple thresholds.
- The rulebook is small and synthetic.
- No authentication yet.
- Explanation quality is not scored automatically.
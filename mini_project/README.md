# Internship Opportunity Matcher

An AI mini-project (AI-47) that matches a student's skills, interests and location preferences
to internship opportunities. The app uses Streamlit for the interface, Pandas for dataset
validation and filtering, and Groq API (`openai/gpt-oss-20b`) for profile extraction,
recommendation explanations and an honest cover note.

## Problem & Dataset Source

Students often spend time searching for internships that do not fit their skills or preferences.
This project ranks suitable opportunities from a synthetic internship dataset.

Dataset files:
- `data/dataset.json` — 120 records converted from the supplied internship CSV.
- `data/internships.csv` — source-format copy.

Fields: internship_id, company, role, skills_required, mode, city, stipend, deadline.

## AI Workflow

1. Student describes skills and preferences in plain English.
2. Groq extracts a structured JSON profile.
3. Pandas applies the deadline, city, mode, role and stipend filters BEFORE the recommendation AI call.
4. Groq ranks up to five records from the filtered candidates and explains each match.
5. Python verifies every returned internship_id exists in the filtered Pandas DataFrame.
6. Groq drafts a short cover note for the top match.

Expired internships are removed before the AI recommendation step. An internship with a deadline
equal to today's date is still eligible.

## Model Used

`openai/gpt-oss-20b` through the Groq API.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` locally:

```toml
GROQ_API_KEY = "gsk_your_real_key_here"
```

Alternatively, set the `GROQ_API_KEY` environment variable. Never commit real API keys.

## Run

```bash
streamlit run app.py
```

## Test Results Summary

Run the ten cases in `test-log.md` and record actual Pass/Fail results. No test is claimed as passed
until it has been run in the app.

## Prompt Improvement & Re-test

Complete this section after testing: record one prompt change and the honest re-test result in
`test-log.md`.

## Responsible AI Checks

- Cover notes must not claim skills the student did not list.
- Do not rank using gender, college name or place of origin.
- Do not upload real personal or confidential data.
- AI recommendations are restricted to Pandas-filtered candidate rows and IDs are verified in Python.

## Live App Link

Add your deployed Streamlit Community Cloud URL here after deployment.

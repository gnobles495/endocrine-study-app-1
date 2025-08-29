# Endocrine Self‑Study App (Unit V)

A Streamlit app for nursing students to self‑study the Endocrine System.
Includes Learn (flashcards), Quiz (MCQ with feedback), Adaptive Review (mastery),
and CSV export of results. You can also upload a CSV to extend the question bank.

## Quickstart (Local)
```bash
pip install -r requirements.txt
streamlit run endocrine_study_app.py
```

## Deploy to Streamlit Cloud
1. Create a new GitHub repo (e.g., `endocrine-study-app`).
2. Upload **all three files** in this folder:
   - `endocrine_study_app.py`
   - `requirements.txt`
   - `README.md`
3. Go to Streamlit Cloud → **New app** and select:
   - Repo: `your-username/endocrine-study-app`
   - Branch: `main` (or your default branch)
   - File: `endocrine_study_app.py`
4. Click **Deploy**. Copy the app URL and post it in Blackboard as a Web Link.

## CSV Format for Question Bank
Upload a CSV with columns:
- `stem`
- `choices` (pipe-separated, e.g., `Choice A|Choice B|Choice C|Choice D`)
- `answer_index` (0-based correct index)
- `rationale`
- `topic`
- `tag` (comma-separated)

You can also click **Download Current Bank (CSV)** in the app to get a template.

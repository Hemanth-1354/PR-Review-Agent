# PR Review Agent (Hackathon Starter)

Minimal PR Review Agent built with **FastAPI** (backend) and a very simple static frontend.
This is a hackathon-ready starter code base that implements:
- Accept a GitHub PR URL or upload a diff file
- Run rule-based analyzers (unused imports, long functions, missing docstrings, use of eval)
- Produce a simple JSON report and an HTML report page
- FastAPI serves static frontend from `/` and API under `/api/*`

## Quick start (local)
1. Create a virtualenv and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. (Optional) Set a GitHub token to let the server fetch PR diffs programmatically:
   ```bash
   export GITHUB_TOKEN=ghp_xxx    # or set in your environment manager
   ```
3. Run the app:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
4. Open `http://localhost:8000` in your browser.

## Files of interest
- `main.py` - FastAPI application, endpoints for submitting PR URL / diff upload
- `github_client.py` - Lightweight GitHub helper (uses PyGithub if token present)
- `analyzers.py` - Rule-based static analyzers
- `static/` - Frontend (index.html + simple JS)

## Notes for hackathon submission
- CodeMate Build / Extension integration: make sure to open this repo in CodeMate IDE and follow the platform steps.
- For "multiple git servers" requirement: this starter implements GitHub fetching and a design that can be extended via adapters (see `github_client.py`).
- Keep repo clean: remove `venv/`, large files before uploading.

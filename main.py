from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import os
from github_client import fetch_pr_diff_from_github
from analyzers import analyze_diff
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title='PR Review Agent - Starter')
app.mount('/static', StaticFiles(directory='static'), name='static')

@app.get('/', response_class=HTMLResponse)
async def index():
    with open('static/index.html', 'r', encoding='utf-8') as f:
        return HTMLResponse(f.read())

@app.post('/api/review')
async def review(pr_url: str = Form(None), diff_file: UploadFile = File(None)):
    """Accept either a GitHub PR URL (recommended with GITHUB_TOKEN) or an uploaded diff file."""
    diff_text = None
    if pr_url:
        try:
            owner, repo, pr_number = fetch_pr_diff_from_github.parse_pr_url(pr_url)
            diff_text = fetch_pr_diff_from_github(owner, repo, pr_number)
        except Exception as e:
            return JSONResponse({'error': 'Failed to fetch PR diff: ' + str(e),
                                 'hint': 'You can also upload a diff patch file.'}, status_code=400)
    elif diff_file:
        diff_bytes = await diff_file.read()
        diff_text = diff_bytes.decode('utf-8', errors='replace')
    else:
        return JSONResponse({'error': 'No PR URL or diff file provided.'}, status_code=400)

    report = analyze_diff(diff_text)
    return JSONResponse(report)

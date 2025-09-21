import os, re

def parse_pr_url(pr_url: str):
    """Parse typical GitHub PR URL formats and return owner, repo, pr_number.
    Example: https://github.com/owner/repo/pull/123
    """
    m = re.search(r'github.com/([^/]+)/([^/]+)/pull/(\d+)', pr_url)
    if not m:
        raise ValueError('PR URL not recognized as GitHub PR.')
    owner = m.group(1)
    repo = m.group(2)
    pr_number = int(m.group(3))
    return owner, repo, pr_number

def __get_github_client():
    try:
        from github import Github
    except Exception as e:
        raise RuntimeError('PyGithub is not installed or importable. Check requirements.txt') from e
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('GITHUB_TOKEN not set in environment. Set it or upload a diff patch instead.')
    return Github(token)

def fetch_pr_diff_from_github(owner: str, repo: str, pr_number: int) -> str:
    """Fetches the combined diff/patch text for a given PR using PyGithub.
    Returns a unified diff string.
    """
    gh = __get_github_client()
    repository = gh.get_repo(f"{owner}/{repo}")
    pr = repository.get_pull(pr_number)
    # PyGithub exposes `patch_url` which returns the raw patch if requested via HTTP.
    # But PyGithub does not automatically fetch patches via attribute, so we use the API.
    headers, data = repository._requester.requestJsonAndCheck(
        "GET", pr.patch_url, headers={'Accept': 'application/vnd.github.v3.patch'})
    # data is the patch text
    if isinstance(data, dict):
        # unexpected; raise
        raise RuntimeError('Unexpected response when fetching patch.')
    # In some environments patch comes in the response body directly.
    return str(data)

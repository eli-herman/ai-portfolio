"""Read public repository info from the GitHub REST API.

Results are cached for an hour, so a page view costs at most one API call per repo
per hour (well inside GitHub's 60 requests/hour unauthenticated limit). If GitHub is
slow or down, the page renders without the panel instead of failing.
"""

import json
import logging
from datetime import datetime
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.core.cache import cache

log = logging.getLogger(__name__)
API = "https://api.github.com/repos/"
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "portfolio-site"}


def _get(path):
    with urlopen(Request(API + path, headers=HEADERS), timeout=3) as resp:
        return json.load(resp)


def _date(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def repo_info(full_name):
    """Return a small dict about a public repo, or None if it can't be read."""
    if not full_name:
        return None
    key = "gh:" + full_name
    cached = cache.get(key)
    if cached is not None:
        return cached or None

    try:
        repo = _get(full_name)
        commits = _get(f"{full_name}/commits?per_page=3")
        languages = _get(f"{full_name}/languages")
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        log.warning("GitHub read failed for %s: %s", full_name, exc)
        cache.set(key, {}, 300)  # don't retry on every page view
        return None

    total = sum(languages.values()) or 1
    info = {
        "name": repo["full_name"],
        "url": repo["html_url"],
        "description": repo.get("description") or "",
        "pushed_at": _date(repo.get("pushed_at")),
        "languages": [
            (name, round(100 * size / total)) for name, size in list(languages.items())[:3]
        ],
        "commits": [
            {
                "sha": c["sha"][:7],
                "message": c["commit"]["message"].splitlines()[0][:90],
                "date": _date(c["commit"]["author"]["date"]),
                "url": c["html_url"],
            }
            for c in commits
        ],
    }
    cache.set(key, info, 3600)
    return info

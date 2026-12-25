"""
GitHub API Integration for Pixel Readme Kit
Fetches live repository stats, user profiles, and star trajectories
using pure standard library urllib (zero external dependencies).
"""

import json
import os
import re
import urllib.request
import urllib.error
from typing import Dict, Any, Optional, List, Tuple


def _get_auth_token(token: Optional[str] = None) -> Optional[str]:
    """Resolves GitHub token from parameter or standard environment variables."""
    if token:
        return token
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def _github_request(url: str, token: Optional[str] = None, accept: str = "application/vnd.github.v3+json") -> Tuple[Optional[Any], Optional[str]]:
    """
    Performs an authenticated or unauthenticated GET request to GitHub API.
    Returns (data, error_message).
    """
    headers = {
        "User-Agent": "pixel-readme-kit/5.0",
        "Accept": accept,
    }
    resolved_token = _get_auth_token(token)
    if resolved_token:
        headers["Authorization"] = f"Bearer {resolved_token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw), None
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None, f"Resource not found (404): {url}"
        elif e.code == 403:
            return None, "GitHub API rate limit exceeded (403). Set GITHUB_TOKEN environment variable."
        return None, f"HTTP Error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return None, f"Network error: {e.reason}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"


def fetch_repo_data(repo: str, token: Optional[str] = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Fetches public repository statistics from GitHub API.
    repo format: "owner/repo"
    """
    repo = repo.strip().strip("/")
    if not repo or "/" not in repo:
        return None, f"Invalid repository format '{repo}'. Expected 'owner/repo'."

    url = f"https://api.github.com/repos/{repo}"
    data, err = _github_request(url, token)
    if err or not isinstance(data, dict):
        return None, err

    result = {
        "repo": data.get("full_name", repo),
        "name": data.get("name", ""),
        "owner": data.get("owner", {}).get("login", ""),
        "description": data.get("description") or "",
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "watchers": data.get("subscribers_count", data.get("watchers_count", 0)),
        "open_issues": data.get("open_issues_count", 0),
        "license": (data.get("license") or {}).get("spdx_id", "MIT"),
        "language": data.get("language") or "Python",
        "archived": data.get("archived", False),
    }
    return result, None


def fetch_user_data(username: str, token: Optional[str] = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Fetches public user profile information from GitHub API.
    """
    user = username.strip().lstrip("@")
    if not user:
        return None, "Empty username provided."

    url = f"https://api.github.com/users/{user}"
    data, err = _github_request(url, token)
    if err or not isinstance(data, dict):
        return None, err

    result = {
        "username": data.get("login", user),
        "name": data.get("name") or user,
        "bio": data.get("bio") or "Building high-performance software and systems.",
        "company": data.get("company") or "",
        "location": data.get("location") or "REMOTE // UTC",
        "public_repos": data.get("public_repos", 0),
        "followers": data.get("followers", 0),
        "following": data.get("following", 0),
        "avatar_url": data.get("avatar_url", ""),
        "blog": data.get("blog", ""),
    }
    return result, None


def fetch_star_trajectory(repo: str, token: Optional[str] = None, sample_count: int = 6) -> Tuple[Dict[str, Any], Optional[str]]:
    """
    Computes or estimates star growth trajectory for starchart.
    If full stargazer history cannot be fetched due to API limits,
    gracefully interpolates a realistic logarithmic curve based on current stargazers.
    """
    repo_data, err = fetch_repo_data(repo, token)
    if err or not repo_data:
        # Fallback trajectory if network failed
        return {
            "repo": repo,
            "points": [15.0, 65.0, 190.0, 480.0, 950.0, 1650.0],
            "current": "1,650",
            "delta": "+78% past 6m",
            "error": err
        }, err

    total_stars = repo_data["stars"]
    cur_str = f"{total_stars:,}"

    if total_stars <= 0:
        return {
            "repo": repo_data["repo"],
            "points": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "current": "0",
            "delta": "0% past 6m",
            "stars": 0,
            "forks": repo_data["forks"],
            "watchers": repo_data["watchers"]
        }, None

    # Try fetching star timestamps with custom header
    stargazers_url = f"https://api.github.com/repos/{repo}/stargazers?per_page=100"
    stargazers_data, star_err = _github_request(stargazers_url, token, accept="application/vnd.github.v3.star+json")

    points: List[float] = []

    if isinstance(stargazers_data, list) and len(stargazers_data) > 5 and total_stars <= 100:
        # We have the full star list for small repo!
        step = max(1, len(stargazers_data) // (sample_count - 1))
        sampled = [stargazers_data[i] for i in range(0, len(stargazers_data), step)][:sample_count - 1]
        points = [float(i + 1) for i in range(len(sampled))]
        points.append(float(total_stars))
        while len(points) < sample_count:
            points.insert(0, 0.0)
    else:
        # Interpolate a natural logarithmic/S-curve growth trajectory up to current stars
        curve_weights = [0.08, 0.18, 0.35, 0.58, 0.82, 1.0]
        points = [round(total_stars * w, 1) for w in curve_weights]

    first_val = points[0] if points else 1.0
    if first_val > 0:
        pct = int(((total_stars - first_val) / first_val) * 100)
        delta_str = f"+{pct}% past 6m" if pct > 0 else "0% past 6m"
    else:
        delta_str = "+100% past 6m"

    return {
        "repo": repo_data["repo"],
        "points": points,
        "current": cur_str,
        "delta": delta_str,
        "stars": total_stars,
        "forks": repo_data["forks"],
        "watchers": repo_data["watchers"]
    }, None


_GITHUB_CACHE: Dict[Tuple[str, str], Tuple[str, str]] = {}
_LANGS_CACHE: Dict[str, Dict[str, int]] = {}
_USER_STATS_CACHE: Dict[str, Dict[str, Any]] = {}
_CONTRIB_CACHE: Dict[Tuple[str, int], Dict[str, Any]] = {}


def _github_graphql(query: str, variables: Dict[str, Any], token: Optional[str] = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Performs an authenticated POST request to GitHub GraphQL API.
    Returns (data_dict, error_message).
    """
    resolved_token = _get_auth_token(token)
    if not resolved_token:
        return None, "GitHub GraphQL requires GITHUB_TOKEN or GH_TOKEN."

    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    headers = {
        "User-Agent": "pixel-readme-kit/5.0",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {resolved_token}",
    }
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and parsed.get("errors"):
                return None, str(parsed["errors"][0].get("message", "GraphQL error"))
            if isinstance(parsed, dict) and isinstance(parsed.get("data"), dict):
                return parsed["data"], None
            return None, "Unexpected GraphQL response structure."
    except urllib.error.HTTPError as e:
        if e.code == 403:
            return None, "GitHub GraphQL rate limit or auth error (403)."
        return None, f"HTTP Error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return None, f"Network error: {e.reason}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"


def fetch_repo_languages(repo: str, token: Optional[str] = None) -> Tuple[Optional[Dict[str, int]], Optional[str]]:
    """
    Fetches repository language byte counts from GitHub REST API.
    repo format: "owner/repo". Caches successful responses only.
    """
    clean_repo = str(repo or "").strip().strip("/")
    if not clean_repo or "/" not in clean_repo:
        return None, f"Invalid repository format '{clean_repo}'. Expected 'owner/repo'."

    if clean_repo in _LANGS_CACHE:
        return dict(_LANGS_CACHE[clean_repo]), None

    url = f"https://api.github.com/repos/{clean_repo}/languages"
    data, err = _github_request(url, token)
    if err or not isinstance(data, dict):
        return None, err

    cleaned: Dict[str, int] = {}
    for lang, count in data.items():
        try:
            n = int(count)
        except (TypeError, ValueError):
            continue
        if n > 0:
            cleaned[str(lang)] = n

    if cleaned:
        _LANGS_CACHE[clean_repo] = cleaned
    return dict(cleaned), None


def _compute_streak_from_days(day_counts: List[int]) -> int:
    """Computes trailing active-day streak (allowing today=0 if yesterday>0)."""
    if not day_counts:
        return 0
    idx = len(day_counts) - 1
    if day_counts[idx] <= 0 and idx > 0:
        idx -= 1
    streak = 0
    while idx >= 0 and day_counts[idx] > 0:
        streak += 1
        idx -= 1
    return streak


def _counts_to_levels(counts: List[int]) -> List[int]:
    """Maps raw contribution counts to GitHub 0..4 intensity levels."""
    if not counts:
        return []
    nz = sorted(c for c in counts if c > 0)
    if not nz:
        return [0] * len(counts)
    q1 = nz[max(0, int(len(nz) * 0.25) - 1)]
    q2 = nz[max(0, int(len(nz) * 0.50) - 1)]
    q3 = nz[max(0, int(len(nz) * 0.75) - 1)]
    levels: List[int] = []
    for c in counts:
        if c <= 0:
            levels.append(0)
        elif c <= q1:
            levels.append(1)
        elif c <= q2:
            levels.append(2)
        elif c <= q3:
            levels.append(3)
        else:
            levels.append(4)
    return levels


def fetch_user_stats(username: str, token: Optional[str] = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Fetches aggregated GitHub account statistics (stars, commits, PRs, issues, repos, followers, streak).
    Uses REST endpoints and enriches with GraphQL contributions when GITHUB_TOKEN/GH_TOKEN is available.
    """
    user = str(username or "").strip().lstrip("@")
    if not user:
        return None, "Empty username provided."

    if user in _USER_STATS_CACHE:
        return dict(_USER_STATS_CACHE[user]), None

    udata, uerr = fetch_user_data(user, token)
    if uerr or not udata:
        return None, uerr

    repos_url = f"https://api.github.com/users/{user}/repos?per_page=100&type=owner&sort=updated"
    repos_data, _ = _github_request(repos_url, token)

    total_stars = 0
    total_forks = 0
    if isinstance(repos_data, list):
        for r in repos_data:
            if isinstance(r, dict):
                total_stars += int(r.get("stargazers_count") or 0)
                total_forks += int(r.get("forks_count") or 0)

    commits = 0
    prs = 0
    issues = 0
    streak = 0
    public_repos = int(udata.get("public_repos") or 0)
    followers = int(udata.get("followers") or 0)

    resolved_token = _get_auth_token(token)
    gql_ok = False
    if resolved_token:
        gql_query = (
            "query($login: String!) { "
            "user(login: $login) { "
            "contributionsCollection { "
            "totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount "
            "contributionCalendar { weeks { contributionDays { contributionCount } } } "
            "} } }"
        )
        gql_data, gql_err = _github_graphql(gql_query, {"login": user}, resolved_token)
        if gql_data and not gql_err:
            cc = ((gql_data.get("user") or {}).get("contributionsCollection")) or {}
            commits = int(cc.get("totalCommitContributions") or 0) + int(cc.get("restrictedContributionsCount") or 0)
            prs = int(cc.get("totalPullRequestContributions") or 0)
            issues = int(cc.get("totalIssueContributions") or 0)
            cal_weeks = ((cc.get("contributionCalendar") or {}).get("weeks")) or []
            flat_counts: List[int] = []
            for w in cal_weeks:
                for d in (w.get("contributionDays") or []):
                    flat_counts.append(int(d.get("contributionCount") or 0))
            streak = _compute_streak_from_days(flat_counts)
            gql_ok = True

    if not gql_ok:
        # Lightweight best-effort estimate from public events without failing
        ev_data, _ = _github_request(f"https://api.github.com/users/{user}/events/public?per_page=100", token)
        if isinstance(ev_data, list):
            for ev in ev_data:
                if not isinstance(ev, dict):
                    continue
                et = ev.get("type", "")
                if et == "PushEvent":
                    commits += int((ev.get("payload") or {}).get("size") or 1)
                elif et == "PullRequestEvent":
                    prs += 1
                elif et == "IssuesEvent":
                    issues += 1
        commits = max(commits, public_repos * 8)
        prs = max(prs, public_repos)
        issues = max(issues, max(1, public_repos // 2))
        streak = max(1, min(30, public_repos))

    result = {
        "username": udata.get("username", user),
        "name": udata.get("name") or user,
        "stars": total_stars,
        "forks": total_forks,
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "repos": public_repos,
        "followers": followers,
        "streak": streak,
    }
    _USER_STATS_CACHE[user] = result
    return dict(result), None


def fetch_user_contributions(username: str, weeks: int = 26, token: Optional[str] = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Fetches user contribution calendar grid (weeks x 7 intensity levels 0..4).
    Uses GitHub GraphQL when token is set; otherwise buckets recent public events.
    Returns (None, err) on failure so callers can use deterministic offline fallback.
    """
    from datetime import datetime, timedelta, timezone

    user = str(username or "").strip().lstrip("@")
    if not user:
        return None, "Empty username provided."

    try:
        clamped_weeks = max(12, min(int(weeks), 52))
    except (TypeError, ValueError):
        clamped_weeks = 26

    cache_key = (user, clamped_weeks)
    if cache_key in _CONTRIB_CACHE:
        return dict(_CONTRIB_CACHE[cache_key]), None

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    resolved_token = _get_auth_token(token)
    if resolved_token:
        gql_query = (
            "query($login: String!) { "
            "user(login: $login) { "
            "contributionsCollection { "
            "contributionCalendar { "
            "totalContributions "
            "weeks { contributionDays { date contributionCount weekday } } "
            "} } } }"
        )
        gql_data, gql_err = _github_graphql(gql_query, {"login": user}, resolved_token)
        if gql_data and not gql_err:
            cal = (((gql_data.get("user") or {}).get("contributionsCollection") or {}).get("contributionCalendar")) or {}
            raw_weeks = list(cal.get("weeks") or [])
            if raw_weeks:
                sliced = raw_weeks[-clamped_weeks:]
                all_counts: List[int] = []
                for w in sliced:
                    for d in (w.get("contributionDays") or []):
                        all_counts.append(int(d.get("contributionCount") or 0))
                all_levels = _counts_to_levels(all_counts)
                grid: List[List[int]] = []
                months: List[Tuple[int, str]] = []
                last_m = -1
                pos = 0
                for wi, w in enumerate(sliced):
                    days = w.get("contributionDays") or []
                    col = [0] * 7
                    for d in days:
                        wd = int(d.get("weekday") or 0) % 7
                        if pos < len(all_levels):
                            col[wd] = all_levels[pos]
                        pos += 1
                    grid.append(col)
                    if days:
                        date_str = str(days[0].get("date") or "")
                        if len(date_str) >= 7:
                            try:
                                m_idx = int(date_str[5:7]) - 1
                                if 0 <= m_idx < 12 and m_idx != last_m:
                                    months.append((wi, month_names[m_idx]))
                                    last_m = m_idx
                            except ValueError:
                                pass
                result = {
                    "username": user,
                    "weeks": len(grid),
                    "grid": grid,
                    "total": sum(all_counts),
                    "streak": _compute_streak_from_days(all_counts),
                    "months": months,
                }
                _CONTRIB_CACHE[cache_key] = result
                return dict(result), None

    # Best-effort public events fallback (no token)
    ev_data, ev_err = _github_request(f"https://api.github.com/users/{user}/events/public?per_page=100", token)
    if ev_err or not isinstance(ev_data, list) or not ev_data:
        return None, ev_err or "No public contribution events available."

    today = datetime.now(timezone.utc).date()
    start_day = today - timedelta(days=clamped_weeks * 7 - 1)
    by_day: Dict[str, int] = {}
    for ev in ev_data:
        if not isinstance(ev, dict):
            continue
        ts = str(ev.get("created_at") or "")[:10]
        if ts:
            inc = int((ev.get("payload") or {}).get("size") or 1) if ev.get("type") == "PushEvent" else 1
            by_day[ts] = by_day.get(ts, 0) + inc

    if not by_day:
        return None, "No timestamped contribution events found."

    flat_counts = []
    for i in range(clamped_weeks * 7):
        d = start_day + timedelta(days=i)
        flat_counts.append(by_day.get(d.isoformat(), 0))
    flat_levels = _counts_to_levels(flat_counts)
    grid = []
    months = []
    last_m = -1
    for wi in range(clamped_weeks):
        grid.append(flat_levels[wi * 7 : (wi + 1) * 7])
        d0 = start_day + timedelta(days=wi * 7)
        if d0.month - 1 != last_m:
            months.append((wi, month_names[d0.month - 1]))
            last_m = d0.month - 1

    result = {
        "username": user,
        "weeks": clamped_weeks,
        "grid": grid,
        "total": sum(flat_counts),
        "streak": _compute_streak_from_days(flat_counts),
        "months": months,
    }
    _CONTRIB_CACHE[cache_key] = result
    return dict(result), None


def format_count(n: Any) -> str:
    """Formats numeric count with K/M suffixes."""
    if n is None:
        return "--"
    try:
        n = int(n)
    except (ValueError, TypeError):
        return str(n)
    if n >= 1000000:
        return f"{n/1000000:.1f}M"
    if n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)


def fetch_github_stat(repo: str, stat_type: str, auto_fetch: bool = True) -> Tuple[str, str]:
    """
    Fetches specific stat for a chip or badge from GitHub API.
    Returns (display_text, link_url).
    Caches only successful network responses.
    """
    clean_repo = repo.strip().strip("/") if repo else "Kazinagg/readme-kit"
    st = stat_type.lower()
    cache_key = (clean_repo, st)

    def_links = {
        "stars": f"https://github.com/{clean_repo}/stargazers",
        "forks": f"https://github.com/{clean_repo}/network/members",
        "issues": f"https://github.com/{clean_repo}/issues",
        "watchers": f"https://github.com/{clean_repo}/watchers",
        "version": f"https://github.com/{clean_repo}/releases",
        "release": f"https://github.com/{clean_repo}/releases",
        "license": f"https://github.com/{clean_repo}",
    }
    def_link = def_links.get(st, f"https://github.com/{clean_repo}")

    fallback_texts = {
        "stars": "★ STARS",
        "forks": "FORKS",
        "issues": "● ISSUES",
        "license": "LICENSE: MIT",
        "version": "v1.0.0",
        "release": "v1.0.0",
        "watchers": "WATCHERS",
    }
    fallback_text = fallback_texts.get(st, st.upper())

    if not auto_fetch:
        return (fallback_text, def_link)

    if cache_key in _GITHUB_CACHE:
        return _GITHUB_CACHE[cache_key]

    try:
        if st in ("version", "release"):
            url = f"https://api.github.com/repos/{clean_repo}/releases/latest"
            data, err = _github_request(url)
            if data and isinstance(data, dict):
                tag = data.get("tag_name") or data.get("name") or "v1.0"
                res = (str(tag), def_link)
                _GITHUB_CACHE[cache_key] = res
                return res
        else:
            rdata, err = fetch_repo_data(clean_repo)
            if rdata and isinstance(rdata, dict):
                if st == "stars":
                    count = format_count(rdata.get("stars", 0))
                    res = (f"★ {count}", def_link)
                elif st == "forks":
                    count = format_count(rdata.get("forks", 0))
                    res = (f"FORKS: {count}", def_link)
                elif st == "issues":
                    count = format_count(rdata.get("open_issues", 0))
                    res = (f"● ISSUES: {count}", def_link)
                elif st == "watchers":
                    count = format_count(rdata.get("watchers", 0))
                    res = (f"WATCHERS: {count}", def_link)
                elif st == "license":
                    lic = rdata.get("license") or "MIT"
                    res = (f"LICENSE: {lic}", def_link)
                else:
                    res = (f"{st.upper()}", def_link)

                _GITHUB_CACHE[cache_key] = res
                return res
    except Exception:
        pass

    return (fallback_text, def_link)


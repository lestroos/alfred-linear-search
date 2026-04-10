#!/usr/bin/env python3
"""
Linear issue search for Alfred.
Keyword: lin
Usage:
  lin {query}            — search all teams
  lin PLAT {query}       — search within team PLAT
  lin PLAT               — show recent PLAT issues

Env vars (set in Alfred workflow Environment Variables):
  LINEAR_API_KEY  — your Linear personal API key
"""

import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.environ.get("LINEAR_API_KEY", "").strip()
raw = " ".join(sys.argv[1:]).strip() if len(sys.argv) > 1 else ""

# Detect optional team prefix e.g. "PLAT deploy" or "PLAT" alone
team_key = None
query = raw
parts = raw.split(None, 1)
if parts and parts[0].isupper() and parts[0].isalpha():
    team_key = parts[0]
    query = parts[1] if len(parts) > 1 else ""

if not raw:
    print(
        json.dumps(
            {"items": [{"title": "Type to search Linear issues…", "valid": False}]}
        )
    )
    sys.exit(0)

GQL = """
query SearchIssues($filter: IssueFilter) {
  issues(filter: $filter, first: 25, orderBy: updatedAt) {
    nodes {
      identifier
      title
      url
      state { name }
    }
  }
}
"""

try:
    if not API_KEY:
        raise ValueError(
            "LINEAR_API_KEY not set — add it in the workflow's Environment Variables"
        )

    # Build filter
    text_filter = (
        {
            "or": [
                {"title": {"containsIgnoreCase": query}},
                {"description": {"containsIgnoreCase": query}},
            ]
        }
        if query
        else None
    )

    team_filter = {"team": {"key": {"eqIgnoreCase": team_key}}} if team_key else None

    if text_filter and team_filter:
        issue_filter = {"and": [team_filter, text_filter]}
    elif team_filter:
        issue_filter = team_filter
    else:
        issue_filter = text_filter

    variables = {"filter": issue_filter}

    payload = json.dumps({"query": GQL, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.linear.app/graphql",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": API_KEY},
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read())

    if "errors" in data:
        raise RuntimeError(data["errors"][0].get("message", "GraphQL error"))

    issues = data["data"]["issues"]["nodes"]

    items = [
        {
            "uid": issue["identifier"],
            "title": f"{issue['identifier']}  {issue['title']}",
            "subtitle": issue["state"]["name"],
            "arg": issue["url"],
        }
        for issue in issues
    ] or [{"title": "No issues found", "valid": False}]

except urllib.error.HTTPError as e:
    items = [
        {"title": f"HTTP {e.code}", "subtitle": e.read().decode()[:120], "valid": False}
    ]
except Exception as e:
    items = [{"title": "Error", "subtitle": str(e), "valid": False}]

print(json.dumps({"items": items}))

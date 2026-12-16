#!/usr/bin/env python3
"""
GitHub Squares Profile Generator — Editorial Edition for Rizki Slamet Aryanto (@Rizkislametaryanto2402070)
Generates hand-crafted animated Dark & Light mode SVGs with real vector tech logos,
floating contribution-square pixel portrait, and live GitHub GraphQL API auto-sync.
"""

import json
import math
import os
import random
import urllib.error
import urllib.request
from datetime import datetime
from html import escape
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
ASSETS_DIR = ROOT / "assets"

# Arctic Cobalt Editorial Palette — harmonizes naturally with native GitHub Dark (#0d1117) & Light (#ffffff)
THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card": "#131619",
        "card_inner": "#1b1e22",
        "border": "#2a2d31",
        "divider": "#222629",
        "text": "#edf0f3",
        "muted": "#848b94",
        "dim": "#525860",
        "empty": "#1e2226",
        "accent": "#d4d9df",
        "accent_strong": "#9ca3af",
        "levels": ["#1e2226", "#3a3f45", "#686f77", "#a7aeb6", "#edf0f3"],
        "badge_bg": "#1a1d21",
        "badge_border": "#2f3337",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#f8f9fa",
        "card_inner": "#ffffff",
        "border": "#d8dce0",
        "divider": "#e6e9ec",
        "text": "#1c1f22",
        "muted": "#5c636b",
        "dim": "#8c939b",
        "empty": "#ebedf0",
        "accent": "#222629",
        "accent_strong": "#4d535a",
        "levels": ["#ebedf0", "#cfd4da", "#8c939b", "#4d535a", "#222629"],
        "badge_bg": "#ffffff",
        "badge_border": "#d0d5db",
    },
}

LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Rust": "#dea584",
    "PHP": "#4F5D95",
    "Shell": "#89e051",
    "Tauri": "#24c8db",
    "Django": "#2ba977",
    "SVG": "#ff9900",
    "Actions": "#2563eb",
    "Security": "#60a5fa",
    "Other": "#8b949e",
}

PIXEL_FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def tech_logo_svg(tech_id: str, theme_name: str) -> str:
    """Authentic crisp 28x28 vector brand logos (centered in 0..28 coordinate box)."""
    mono = "#e6edf3" if theme_name == "dark" else "#1f2328"
    logos = {
        "javascript": (
            '<rect x="2" y="2" width="24" height="24" rx="4" fill="#f7df1e"/>'
            '<path d="M12.2 20.6c0 1.6-.9 2.4-2.4 2.4-1.1 0-1.9-.5-2.3-1.3l1.4-.9c.2.5.6.8 1 .8.5 0 .8-.2.8-1V14h1.5v6.6zm6.5 2.4c-1.5 0-2.6-.7-3.1-1.7l1.4-.8c.4.6.9 1 1.7 1 .8 0 1.2-.3 1.2-.8 0-.6-.5-.8-1.4-1.2l-.6-.2c-1.4-.6-2.2-1.3-2.2-2.7 0-1.4 1.1-2.5 2.7-2.5 1.2 0 2.1.4 2.7 1.5l-1.3.8c-.3-.6-.7-.8-1.3-.8-.6 0-1 .4-1 .8 0 .5.4.8 1.2 1.1l.6.2c1.6.7 2.5 1.4 2.5 2.9 0 1.6-1.3 2.4-3.1 2.4z" fill="#111827"/>'
        ),
        "typescript": (
            '<rect x="2" y="2" width="24" height="24" rx="4" fill="#3178c6"/>'
            '<path d="M7 14h6.4v1.5h-2.4v7.3H9.3v-7.3H7V14zm10.6 9c-1.4 0-2.5-.6-3-1.6l1.3-.8c.4.6.9 1 1.7 1 .7 0 1.2-.3 1.2-.8 0-.5-.4-.8-1.4-1.2l-.5-.2c-1.3-.5-2.1-1.2-2.1-2.6 0-1.4 1.1-2.4 2.7-2.4 1.2 0 2 .4 2.6 1.4l-1.3.8c-.3-.5-.7-.8-1.3-.8-.6 0-1 .3-1 .8 0 .5.4.7 1.2 1.1l.5.2c1.6.6 2.4 1.3 2.4 2.8 0 1.6-1.2 2.3-3 2.3z" fill="#ffffff"/>'
        ),
        "python": (
            '<path d="M13.9 3c-4.7 0-4.4 2-4.4 2v2.1h4.5v.7H7.7S4.5 7.4 4.5 12.2s2.8 4.6 2.8 4.6h1.7v-2.2s-.1-2.8 2.8-2.8h4.8s2.7 0 2.7-2.6V5.7S19.7 3 13.9 3zm-2.6 1.6a.9.9 0 1 1 0 1.8.9.9 0 0 1 0-1.8z" fill="#3776ab"/>'
            '<path d="M14.1 25c4.7 0 4.4-2 4.4-2v-2.1H14v-.7h6.3s3.2.4 3.2-4.4-2.8-4.6-2.8-4.6H19v2.2s.1 2.8-2.8 2.8h-4.8s-2.7 0-2.7 2.6v3.5S8.3 25 14.1 25zm2.6-1.6a.9.9 0 1 1 0-1.8.9.9 0 0 1 0 1.8z" fill="#ffd343"/>'
        ),
        "html5": (
            '<path d="M4.5 3l1.7 19.3L14 24.5l7.8-2.2L23.5 3h-19z" fill="#e34f26"/>'
            '<path d="M14 4.8v17.9l6.3-1.8 1.4-16.1H14z" fill="#ef652a"/>'
            '<path d="M14 11.2H9.6l-.3-2.6H14V6.2H6.7l.7 7.4H14v-2.4zm0 6.5l-2.9-.8-.2-2H8.4l.4 4 5.2 1.4v-2.6z" fill="#ebebeb"/>'
            '<path d="M14 11.2v2.4h3.2l-.3 3.3-2.9.8v2.6l5.2-1.4.7-7.7H14zm0-5v2.4h6.4l.2-2.4H14z" fill="#ffffff"/>'
        ),
        "css3": (
            '<path d="M4.5 3l1.7 19.3L14 24.5l7.8-2.2L23.5 3h-19z" fill="#1572b6"/>'
            '<path d="M14 4.8v17.9l6.3-1.8 1.4-16.1H14z" fill="#33a9dc"/>'
            '<path d="M14 11.2H9.4l-.2-2.4H14V6.4H6.8l.7 7.2H14v-2.4zm0 6.5l-2.9-.8-.2-2H8.5l.4 4 5.1 1.4v-2.6z" fill="#ebebeb"/>'
            '<path d="M14 11.2v2.4h3.1l-.3 3.3-2.8.8v2.6l5.1-1.4.7-7.7H14zm0-4.8v2.4h6.3l.2-2.4H14z" fill="#ffffff"/>'
        ),
        "react": (
            '<circle cx="14" cy="14" r="2.2" fill="#61dafb"/>'
            '<ellipse cx="14" cy="14" rx="10.5" ry="4.1" fill="none" stroke="#61dafb" stroke-width="1.35"/>'
            '<ellipse cx="14" cy="14" rx="10.5" ry="4.1" fill="none" stroke="#61dafb" stroke-width="1.35" transform="rotate(60 14 14)"/>'
            '<ellipse cx="14" cy="14" rx="10.5" ry="4.1" fill="none" stroke="#61dafb" stroke-width="1.35" transform="rotate(120 14 14)"/>'
        ),
        "tailwind": (
            '<path d="M14 7.5c-3.1 0-5 1.5-5.8 4.6 1.2-1.5 2.5-2.1 4-1.7.9.2 1.5.9 2.2 1.6 1.1 1.1 2.4 2.4 5.2 2.4 3.1 0 5-1.5 5.8-4.6-1.2 1.5-2.5 2.1-4 1.7-.9-.2-1.5-.9-2.2-1.6C18.1 8.8 16.8 7.5 14 7.5zm-5.6 6.7c-3.1 0-5 1.5-5.8 4.6 1.2-1.5 2.5-2.1 4-1.7.9.2 1.5.9 2.2 1.6 1.1 1.1 2.4 2.4 5.2 2.4 3.1 0 5-1.5 5.8-4.6-1.2 1.5-2.5 2.1-4 1.7-.9-.2-1.5-.9-2.2-1.6-1.1-1.1-2.4-2.4-5.2-2.4z" fill="#38bdf8"/>'
        ),
        "vite": (
            '<path d="M24.5 6.2L14.6 24c-.3.5-1 .5-1.3 0L3.5 6.2c-.3-.6.2-1.2.8-1.1l9.7 1.7 9.7-1.7c.6-.1 1.1.5.8 1.1z" fill="#646cff"/>'
            '<path d="M18.6 3.5l-7.2 1.4-.4 6.6 2.9-.7-.6 4.7 2.2-.5-1.6 6.5 6.2-11.2-3 .7 1.5-7.5z" fill="#ffca28"/>'
        ),
        "django": (
            '<rect x="3" y="3" width="22" height="22" rx="4.5" fill="#0c4b33"/>'
            '<path d="M12.2 7.5h2.5v11.6c-1.3.3-2.3.4-3.3.4-3.1 0-4.7-1.4-4.7-4.1 0-2.6 1.7-4.3 4.4-4.3.4 0 .7 0 1.1.1V7.5zm0 5.6c-.3-.1-.6-.1-.9-.1-1.3 0-2.1.8-2.1 2.3 0 1.4.7 2.2 2.1 2.2.3 0 .6 0 .9-.1v-4.3zm4.3-1.9h2.5v5.8c0 2-.1 3-.6 3.8-.5.8-1.2 1.3-2.4 1.8l-2.3-1.1c1.1-.5 1.7-.9 2-1.5.3-.6.4-1.3.4-3v-5.8zm0-3.7h2.5v2.3h-2.5V7.5z" fill="#ffffff"/>'
        ),
        "nodejs": (
            '<path d="M14 2.8l9.6 5.6v11.2L14 25.2 4.4 19.6V8.4L14 2.8z" fill="none" stroke="#5fa04e" stroke-width="2.1" stroke-linejoin="round"/>'
            '<path d="M14 7.5l5.6 3.2v6.5L14 20.5l-5.6-3.3v-6.5L14 7.5z" fill="#5fa04e" opacity="0.22"/>'
            '<circle cx="14" cy="14" r="2.6" fill="#5fa04e"/>'
        ),
        "tauri": (
            '<circle cx="10.2" cy="10.2" r="2.2" fill="#ffc131"/>'
            '<circle cx="17.8" cy="17.8" r="2.2" fill="#24c8db"/>'
            '<path d="M10.2 5.2a5 5 0 0 1 5 5h-2.1a2.9 2.9 0 0 0-5.8 0 2.9 2.9 0 0 0 1.4 2.5l-1.1 1.8A5 5 0 0 1 10.2 5.2z" fill="#ffc131"/>'
            '<path d="M17.8 22.8a5 5 0 0 1-5-5h2.1a2.9 2.9 0 0 0 5.8 0 2.9 2.9 0 0 0-1.4-2.5l1.1-1.8a5 5 0 0 1-2.6 9.3z" fill="#24c8db"/>'
        ),
        "rust": (
            f'<circle cx="14" cy="14" r="7.5" fill="none" stroke="{mono}" stroke-width="2" stroke-dasharray="3.2 2.1"/>'
            f'<circle cx="14" cy="14" r="4.2" fill="none" stroke="#dea584" stroke-width="1.8"/>'
            f'<circle cx="14" cy="14" r="1.5" fill="#dea584"/>'
        ),
        "mysql": (
            '<ellipse cx="14" cy="7.5" rx="8.5" ry="3.2" fill="none" stroke="#4479a1" stroke-width="1.8"/>'
            '<path d="M5.5 7.5v13c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2v-13" fill="none" stroke="#4479a1" stroke-width="1.8"/>'
            '<path d="M5.5 14c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2" fill="none" stroke="#f29111" stroke-width="1.6"/>'
        ),
        "git": (
            '<rect x="5" y="5" width="18" height="18" rx="3.2" transform="rotate(45 14 14)" fill="#f05032"/>'
            '<circle cx="11.2" cy="10.2" r="1.7" fill="#ffffff"/>'
            '<circle cx="11.2" cy="18.2" r="1.7" fill="#ffffff"/>'
            '<circle cx="17.2" cy="14.2" r="1.7" fill="#ffffff"/>'
            '<path d="M11.2 10.2v8M11.2 10.2l6 4" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round"/>'
        ),
        "figma": (
            '<path d="M10.5 3.5h3.5v7h-3.5a3.5 3.5 0 0 1 0-7z" fill="#f24e1e"/>'
            '<path d="M14 3.5h3.5a3.5 3.5 0 0 1 0 7H14v-7z" fill="#ff7262"/>'
            '<path d="M10.5 10.5H14v7h-3.5a3.5 3.5 0 0 1 0-7z" fill="#a259ff"/>'
            '<circle cx="17.5" cy="14" r="3.5" fill="#1abcfe"/>'
            '<path d="M10.5 17.5H14V21a3.5 3.5 0 1 1-3.5-3.5z" fill="#0acf83"/>'
        ),
        "linux": (
            f'<rect x="3.5" y="5" width="21" height="18" rx="3.5" fill="none" stroke="{mono}" stroke-width="1.7"/>'
            '<path d="M8 11l3.5 3-3.5 3" fill="none" stroke="#eab308" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="13.5" y1="17" x2="19.5" y2="17" stroke="{mono}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    }
    return logos.get(tech_id, f'<rect x="6" y="6" width="16" height="16" rx="4" fill="{mono}"/>')


def fetch_github_data(username: str, token: str | None, fallback_projects: list) -> dict:
    """Fetch real GitHub metrics via GraphQL API if GITHUB_TOKEN is available."""
    if not token:
        return build_preview_data(fallback_projects)

    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            description
            url
            stargazerCount
            languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        pinnedItems(first: 4, types: REPOSITORY) {
          nodes {
            ... on Repository {
              name
              description
              url
              languages(first: 3, orderBy: {field: SIZE, direction: DESC}) {
                nodes { name }
              }
            }
          }
        }
        pullRequests { totalCount }
        issues { totalCount }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "sky-github-squares-generator",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        user = payload.get("data", {}).get("user")
        if not user:
            return build_preview_data(fallback_projects)

        repos_data = user["repositories"]
        repo_nodes = repos_data["nodes"]
        total_stars = sum(r.get("stargazerCount", 0) for r in repo_nodes)
        total_repos = repos_data.get("totalCount", len(repo_nodes))

        lang_sizes = {}
        for r in repo_nodes:
            for edge in r.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                lang_sizes[lname] = lang_sizes.get(lname, 0) + edge["size"]

        total_size = sum(lang_sizes.values()) or 1
        top_langs = sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)[:5]
        languages = [{"name": k, "pct": round((v / total_size) * 100, 1)} for k, v in top_langs]
        if not languages:
            languages = [
                {"name": "JavaScript", "pct": 38.0},
                {"name": "Python", "pct": 28.0},
                {"name": "HTML", "pct": 16.0},
                {"name": "CSS", "pct": 11.0},
                {"name": "TypeScript", "pct": 7.0},
            ]

        cc = user["contributionsCollection"]
        cal = cc["contributionCalendar"]
        weeks = cal["weeks"]
        days_flat = [d for w in weeks for d in w["contributionDays"]]

        longest = running = 0
        for d in days_flat:
            if d["contributionCount"] > 0:
                running += 1
                longest = max(longest, running)
            else:
                running = 0

        current = 0
        for d in reversed(days_flat):
            if d["contributionCount"] > 0:
                current += 1
            elif current == 0:
                continue
            else:
                break

        level_map = {
            "NONE": 0,
            "FIRST_QUARTILE": 1,
            "SECOND_QUARTILE": 2,
            "THIRD_QUARTILE": 3,
            "FOURTH_QUARTILE": 4,
        }
        grid = []
        for w in weeks[-52:]:
            col = [level_map.get(d["contributionLevel"], 0) for d in w["contributionDays"]]
            while len(col) < 7:
                col.append(0)
            grid.append(col)

        pinned = user.get("pinnedItems", {}).get("nodes", [])
        projects = []
        source_repos = pinned if pinned else repo_nodes[:4]
        for r in source_repos[:4]:
            langs_raw = r.get("languages", {})
            if "nodes" in langs_raw:
                lnames = [n["name"] for n in langs_raw["nodes"]]
            else:
                lnames = [e["node"]["name"] for e in langs_raw.get("edges", [])[:3]]
            projects.append({
                "name": r["name"],
                "description": r.get("description") or "Public repository on GitHub.",
                "languages": lnames or ["Code"],
                "url": r["url"],
            })
        if not projects:
            projects = fallback_projects

        return {
            "is_live": True,
            "stats": {
                "commits": cc.get("totalCommitContributions", 0) + cc.get("restrictedContributionsCount", 0),
                "prs": user["pullRequests"]["totalCount"],
                "issues": user["issues"]["totalCount"],
                "stars": total_stars,
                "repos": total_repos,
            },
            "languages": languages,
            "streak": {
                "total": cal.get("totalContributions", 0),
                "current": current,
                "longest": longest,
                "grid": grid,
            },
            "projects": projects,
            "updated_at": datetime.utcnow().strftime("%Y-%m-%d"),
        }
    except Exception as exc:
        print(f"[warn] GitHub API fetch failed ({exc}), using preview data.")
        return build_preview_data(fallback_projects)


def build_preview_data(fallback_projects: list) -> dict:
    """Deterministic initial preview dataset before first GitHub Actions sync."""
    rng = random.Random(2402070)
    grid = []
    for w in range(52):
        col = []
        for d in range(7):
            base = rng.random()
            if w > 36:
                base += 0.2
            if base < 0.36:
                lvl = 0
            elif base < 0.60:
                lvl = 1
            elif base < 0.79:
                lvl = 2
            elif base < 0.92:
                lvl = 3
            else:
                lvl = 4
            col.append(lvl)
        grid.append(col)

    return {
        "is_live": False,
        "stats": {
            "commits": 384,
            "prs": 24,
            "issues": 18,
            "stars": 36,
            "repos": 22,
        },
        "languages": [
            {"name": "JavaScript", "pct": 38.4},
            {"name": "Python", "pct": 27.6},
            {"name": "HTML", "pct": 16.2},
            {"name": "CSS", "pct": 11.3},
            {"name": "TypeScript", "pct": 6.5},
        ],
        "streak": {
            "total": 428,
            "current": 14,
            "longest": 31,
            "grid": grid,
        },
        "projects": fallback_projects,
        "updated_at": datetime.utcnow().strftime("%Y-%m-%d"),
    }


def extract_portrait_grid(img_path: Path, size: int = 38) -> list[list[int]]:
    """Convert uploaded studio portrait into a sharp 38x38 contribution-square mosaic."""
    if not img_path.exists():
        return [[0] * size for _ in range(size)]

    img = Image.open(img_path).convert("RGB")
    w, h = img.size

    side = int(min(w, h) * 0.57)
    cx = w // 2
    cy = int(h * 0.42)
    left = max(0, cx - side // 2)
    top = max(0, cy - side // 2)
    crop = img.crop((left, top, min(w, left + side), min(h, top + side)))

    gray = ImageOps.grayscale(crop)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.58)
    gray = ImageEnhance.Sharpness(gray).enhance(2.1)
    small = gray.resize((size, size), Image.Resampling.LANCZOS)

    grid = []
    for y in range(size):
        row = []
        for x in range(size):
            val = small.getpixel((x, y))
            dx = (x - (size - 1) / 2) / (size / 2)
            dy = (y - (size - 1) / 2) / (size / 2)
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 0.97 and val < 95:
                val = int(val * 0.25)

            if val < 35:
                lvl = 0
            elif val < 104:
                lvl = 1
            elif val < 156:
                lvl = 2
            elif val < 206:
                lvl = 3
            else:
                lvl = 4
            row.append(lvl)
        grid.append(row)
    return grid


def render_banner(cfg: dict, theme_name: str, portrait_grid: list[list[int]]) -> str:
    t = THEMES[theme_name]
    W, H = 850, 244
    rng = random.Random(204)

    # Floating 38x38 portrait directly on obsidian canvas (no boxy frame!)
    px_size = 4.1
    px_gap = 0.85
    step = px_size + px_gap
    ox, oy = 30, 28
    portrait_rects = []
    for r, row in enumerate(portrait_grid):
        for c, lvl in enumerate(row):
            if lvl == 0:
                continue
            x = ox + c * step
            y = oy + r * step
            fill = t["levels"][lvl]
            delay = round(0.05 + ((r + c) / 74.0) * 1.15 + rng.uniform(0, 0.22), 2)
            portrait_rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{px_size}" height="{px_size}" rx="1.1" '
                f'fill="{fill}" class="sq" style="animation-delay:{delay}s"/>'
            )

    # Subtle ambient contribution squares in top-right negative space
    ambient_rects = []
    for _ in range(34):
        ax = 500 + rng.randint(0, 31) * 10
        ay = 22 + rng.randint(0, 12) * 10
        alvl = rng.choice([1, 1, 2])
        delay = round(rng.uniform(0.2, 3.0), 2)
        ambient_rects.append(
            f'<rect x="{ax}" y="{ay}" width="7" height="7" rx="1.5" '
            f'fill="{t["levels"][alvl]}" opacity="0.2" class="amb" style="animation-delay:{delay}s"/>'
        )

    # Big pixel-block title ("SKY")
    title = cfg["display_name"].upper()
    tx_start = 256
    ty_start = 36
    cell = 9.5
    gap = 2.0
    title_rects = []
    cur_x = tx_start
    for ch in title:
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        cols = len(glyph[0])
        for r, line in enumerate(glyph):
            for c, bit in enumerate(line):
                if bit == "1":
                    x = cur_x + c * (cell + gap)
                    y = ty_start + r * (cell + gap)
                    fill = t["levels"][4] if r < 2 else (t["levels"][3] if r < 5 else t["levels"][2])
                    delay = round(0.16 + ((cur_x - tx_start) / 260.0) * 0.65 + r * 0.045, 2)
                    title_rects.append(
                        f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                        f'fill="{fill}" class="sq" style="animation-delay:{delay}s"/>'
                    )
        cur_x += (cols + 1) * (cell + gap)

    subtitle = escape(cfg.get("subtitle_name", "").upper())
    tagline = escape(cfg["tagline"])
    meta = escape(f'{cfg["location"]} · @{cfg["username"]}')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)} {subtitle}">
  <style>
    @keyframes sqCycle {{
      0% {{ opacity: 0; transform: scale(0.35); }}
      11% {{ opacity: 1; transform: scale(1); }}
      83% {{ opacity: 1; transform: scale(1); }}
      94% {{ opacity: 0; transform: scale(0.45); }}
      100% {{ opacity: 0; transform: scale(0.35); }}
    }}
    @keyframes fadeCycle {{
      0%, 8% {{ opacity: 0; transform: translateY(4px); }}
      18%, 83% {{ opacity: 1; transform: translateY(0); }}
      94%, 100% {{ opacity: 0; transform: translateY(-2px); }}
    }}
    @keyframes ambPulse {{
      0%, 100% {{ opacity: 0.06; }}
      50% {{ opacity: 0.28; }}
    }}
    .sq {{ transform-box: fill-box; transform-origin: center; opacity: 0; animation: sqCycle 10s cubic-bezier(.22,.9,.36,1) infinite; }}
    .amb {{ animation: ambPulse 4.6s ease-in-out infinite; }}
    .meta {{ opacity: 0; animation: fadeCycle 10s ease-out infinite; animation-delay: 0.75s; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  {"".join(ambient_rects)}
  {"".join(portrait_rects)}
  {"".join(title_rects)}
  <g class="meta">
    <rect x="256" y="141" width="22" height="2.5" rx="1.2" fill="{t['accent']}"/>
    <text x="288" y="146" fill="{t['accent']}" font-size="13" font-weight="700" letter-spacing="3.6">{subtitle}</text>
    <text x="256" y="179" fill="{t['text']}" font-size="12.5" font-weight="500">{tagline}</text>
    <text x="256" y="203" fill="{t['muted']}" font-size="11">{meta}</text>
  </g>
</svg>'''


def render_about(cfg: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    commits = cfg["about_commits"]
    W = 850
    row_h = 34
    H = 66 + len(commits) * row_h + 14

    rows_svg = []
    for i, c in enumerate(commits):
        y = 76 + i * row_h
        delay = round(0.14 + i * 0.15, 2)
        line_svg = ""
        if i < len(commits) - 1:
            line_svg = f'<line x1="32" y1="{y+5}" x2="32" y2="{y+row_h-5}" stroke="{t["accent_strong"]}" stroke-width="1.8" opacity="0.55"/>'
        ref_html = ""
        msg_x = 112
        if c.get("ref"):
            ref_html = f'<text x="112" y="{y+4}" fill="{t["accent"]}" font-size="11.5" font-weight="700">{escape(c["ref"])}</text>'
            msg_x = 222
        rows_svg.append(f'''
  <g class="row" style="animation-delay:{delay}s">
    {line_svg}
    <rect x="27.5" y="{y-4.5}" width="9" height="9" rx="2.2" fill="{t["levels"][4] if i == 0 else t["levels"][3]}"/>
    <text x="50" y="{y+4}" fill="{t["accent_strong"]}" font-size="11.8" font-weight="600">{escape(c["hash"])}</text>
    {ref_html}
    <text x="{msg_x}" y="{y+4}" fill="{t["text"]}" font-size="12.2">{escape(c["message"])}</text>
    <text x="{W-26}" y="{y+4}" fill="{t["muted"]}" font-size="11" text-anchor="end">{escape(c["date"])}</text>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About git log">
  <style>
    @keyframes rowIn {{
      0% {{ opacity: 0; transform: translateX(-7px); }}
      14%, 84% {{ opacity: 1; transform: translateX(0); }}
      96%, 100% {{ opacity: 0; transform: translateX(-3px); }}
    }}
    .row {{ opacity: 0; animation: rowIn 10.5s ease-out infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="24" y="21" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="41" y="29.5" fill="{t['text']}" font-size="13" font-weight="700">about</text>
  <text x="95" y="29.5" fill="{t['muted']}" font-size="11.5">git log --graph</text>
  <line x1="24" y1="45" x2="{W-24}" y2="45" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(rows_svg)}
</svg>'''


def render_stack(cfg: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    stack = cfg["stack"][:16]
    W = 850
    cols = 8
    rows = math.ceil(len(stack) / cols)
    H = 66 + rows * 76 + 14

    items_svg = []
    cell_w = 96
    cell_h = 68
    gap_x = 4
    gap_y = 8
    start_x = 26
    start_y = 58

    for idx, item in enumerate(stack):
        r = idx // cols
        c = idx % cols
        x = start_x + c * (cell_w + gap_x)
        y = start_y + r * (cell_h + gap_y)
        delay = round(0.08 + idx * 0.07, 2)
        logo = tech_logo_svg(item["id"], theme_name)
        items_svg.append(f'''
  <g class="item" style="animation-delay:{delay}s">
    <g transform="translate({x+34}, {y+8})">{logo}</g>
    <text x="{x+48}" y="{y+53}" fill="{t['muted']}" font-size="10.5" font-weight="600" text-anchor="middle">{escape(item['name'])}</text>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech Stack">
  <style>
    @keyframes popIn {{
      0% {{ opacity: 0; transform: translateY(5px) scale(0.88); }}
      12%, 85% {{ opacity: 1; transform: translateY(0) scale(1); }}
      96%, 100% {{ opacity: 0; transform: translateY(2px) scale(0.92); }}
    }}
    .item {{ transform-box: fill-box; transform-origin: center; opacity: 0; animation: popIn 10.5s cubic-bezier(.22,.9,.36,1) infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="24" y="21" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="41" y="29.5" fill="{t['text']}" font-size="13" font-weight="700">stack</text>
  <text x="95" y="29.5" fill="{t['muted']}" font-size="11.5">ls ~/stack | wc -l</text>
  <text x="230" y="29.5" fill="{t['accent']}" font-size="11.5" font-weight="700">{len(stack)}</text>
  <line x1="24" y1="45" x2="{W-24}" y2="45" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(items_svg)}
</svg>'''


def render_stats_langs(data: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 850, 244
    stats = data["stats"]
    langs = data["languages"]

    metrics = [
        ("commits", stats["commits"]),
        ("PRs", stats["prs"]),
        ("issues", stats["issues"]),
        ("stars", stats["stars"]),
        ("repos", stats["repos"]),
    ]
    max_val = max((m[1] for m in metrics), default=1) or 1
    bars_svg = []
    base_y = 202
    bar_cols = 4
    sq = 7
    gap = 2
    max_rows = 11

    for idx, (label, val) in enumerate(metrics):
        bx = 34 + idx * 78
        ratio = (math.log1p(val) / math.log1p(max_val)) if max_val > 0 else 0
        filled_rows = max(2, min(max_rows, int(round(ratio * max_rows))))
        for r in range(max_rows):
            for c in range(bar_cols):
                x = bx + c * (sq + gap)
                y = base_y - (r + 1) * (sq + gap)
                if r < filled_rows:
                    lvl = 4 if r >= filled_rows - 2 else (3 if r >= filled_rows // 2 else 2)
                    fill = t["levels"][lvl]
                    delay = round(0.12 + idx * 0.12 + r * 0.045, 2)
                    bars_svg.append(
                        f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="1.5" '
                        f'fill="{fill}" class="sq" style="animation-delay:{delay}s"/>'
                    )
                else:
                    bars_svg.append(
                        f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="1.5" fill="{t["empty"]}" opacity="0.55"/>'
                    )
        num_y = base_y - filled_rows * (sq + gap) - 8
        bars_svg.append(
            f'<text x="{bx + 17}" y="{num_y}" fill="{t["text"]}" font-size="11.8" font-weight="700" text-anchor="middle">{val:,}</text>'
        )
        bars_svg.append(
            f'<text x="{bx + 17}" y="222" fill="{t["muted"]}" font-size="10.8" text-anchor="middle">{label}</text>'
        )

    palette_cycle = [t["levels"][4], t["levels"][3], t["levels"][2], t["levels"][1], t["muted"]]
    counts = []
    rem = 100
    for i, lg in enumerate(langs[:5]):
        if i == len(langs[:5]) - 1:
            cnt = max(0, rem)
        else:
            cnt = max(1, int(round(lg["pct"])))
            cnt = min(cnt, rem)
            rem -= cnt
        counts.append((lg["name"], lg["pct"], palette_cycle[i % len(palette_cycle)], cnt))

    flat_colors = []
    for _, _, col, cnt in counts:
        flat_colors.extend([col] * cnt)
    while len(flat_colors) < 100:
        flat_colors.append(t["empty"])

    waffle_cells = []
    wx0, wy0 = 466, 68
    wsq = 11
    wgap = 3
    for idx in range(100):
        r = idx // 10
        c = idx % 10
        x = wx0 + c * (wsq + wgap)
        y = wy0 + r * (wsq + wgap)
        delay = round(0.1 + (r + c) * 0.042, 2)
        waffle_cells.append(
            f'<rect x="{x}" y="{y}" width="{wsq}" height="{wsq}" rx="2" '
            f'fill="{flat_colors[idx]}" class="sq" style="animation-delay:{delay}s"/>'
        )

    legend_svg = []
    for i, (lname, pct, col, _) in enumerate(counts):
        ly = 82 + i * 28
        legend_svg.append(f'''
    <rect x="628" y="{ly-9}" width="9" height="9" rx="2" fill="{col}"/>
    <text x="645" y="{ly}" fill="{t['text']}" font-size="11.8" font-weight="600">{escape(lname)}</text>
    <text x="822" y="{ly}" fill="{t['muted']}" font-size="11.2" text-anchor="end">{pct:.1f}%</text>''')

    sync_note = "live" if data["is_live"] else "preview"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub Stats and Languages">
  <style>
    @keyframes sqUp {{
      0% {{ opacity: 0; transform: scale(0.35); }}
      14%, 84% {{ opacity: 1; transform: scale(1); }}
      96%, 100% {{ opacity: 0; transform: scale(0.45); }}
    }}
    .sq {{ transform-box: fill-box; transform-origin: center; opacity: 0; animation: sqUp 10s cubic-bezier(.22,.9,.36,1) infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="424" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="20" y="20" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="37" y="28.5" fill="{t['text']}" font-size="13" font-weight="700">stats</text>
  <text x="404" y="28.5" fill="{t['muted']}" font-size="10.2" text-anchor="end">{sync_note}</text>
  <line x1="20" y1="44" x2="404" y2="44" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(bars_svg)}

  <rect x="440.5" y="0.5" width="409" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="462" y="20" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="479" y="28.5" fill="{t['text']}" font-size="13" font-weight="700">languages</text>
  <line x1="462" y1="44" x2="828" y2="44" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(waffle_cells)}
  {"".join(legend_svg)}
</svg>'''


def render_streak(data: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 850, 198
    st = data["streak"]
    grid = st["grid"]

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    gx0, gy0 = 52, 74
    cell = 9
    gap = 2.5
    step = cell + gap

    month_labels = []
    for idx, m in enumerate(months):
        mx = gx0 + int(idx * (52 / 12)) * step
        month_labels.append(f'<text x="{mx:.1f}" y="64" fill="{t["muted"]}" font-size="9.8">{m}</text>')

    day_labels = [
        f'<text x="24" y="{gy0 + 1*step + 8:.1f}" fill="{t["muted"]}" font-size="9.5">Mon</text>',
        f'<text x="24" y="{gy0 + 3*step + 8:.1f}" fill="{t["muted"]}" font-size="9.5">Wed</text>',
        f'<text x="24" y="{gy0 + 5*step + 8:.1f}" fill="{t["muted"]}" font-size="9.5">Fri</text>',
    ]

    # Organic traveling highlight wave across weeks
    cells_svg = []
    for w_idx, col in enumerate(grid[:52]):
        for d_idx, lvl in enumerate(col[:7]):
            x = gx0 + w_idx * step
            y = gy0 + d_idx * step
            fill = t["levels"][lvl]
            delay = round(0.08 + (w_idx / 52.0) * 2.2 + d_idx * 0.03, 2)
            if lvl > 0:
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{fill}" class="hc" style="animation-delay:{delay}s"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" fill="{fill}"/>'
                )

    rx = 682
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution Streak">
  <style>
    @keyframes heatPulse {{
      0%, 100% {{ opacity: 0.72; filter: brightness(1); }}
      14% {{ opacity: 1; filter: brightness(1.45); }}
      30% {{ opacity: 0.92; filter: brightness(1); }}
    }}
    .hc {{ animation: heatPulse 6.5s ease-in-out infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="24" y="20" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="41" y="28.5" fill="{t['text']}" font-size="13" font-weight="700">streak</text>
  <line x1="24" y1="44" x2="{W-24}" y2="44" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(month_labels)}
  {"".join(day_labels)}
  {"".join(cells_svg)}

  <line x1="664" y1="58" x2="664" y2="{H-20}" stroke="{t['divider']}" stroke-width="1"/>
  <text x="{rx}" y="78" fill="{t['accent']}" font-size="20" font-weight="800">{st['total']:,}</text>
  <text x="{rx}" y="94" fill="{t['muted']}" font-size="10.2">total contributions</text>

  <text x="{rx}" y="126" fill="{t['text']}" font-size="15.5" font-weight="700">{st['current']} days</text>
  <text x="{rx}" y="141" fill="{t['muted']}" font-size="10.2">current streak</text>

  <text x="{rx}" y="170" fill="{t['text']}" font-size="15.5" font-weight="700">{st['longest']} days</text>
  <text x="{rx}" y="185" fill="{t['muted']}" font-size="10.2">longest streak</text>
</svg>'''


def wrap_text(text: str, max_chars: int = 46) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:2]


def render_projects(data: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    projects = data["projects"][:4]
    W, H = 850, 272

    cards_svg = []
    cw, ch = 392, 94
    positions = [(24, 58), (434, 58), (24, 164), (434, 164)]

    for idx, p in enumerate(projects):
        x, y = positions[idx]
        delay = round(0.14 + idx * 0.14, 2)
        desc_lines = wrap_text(p.get("description", ""), 47)
        desc_svg = ""
        for li, line in enumerate(desc_lines):
            desc_svg += f'<text x="{x+16}" y="{y+48+li*15}" fill="{t["muted"]}" font-size="10.8">{escape(line)}</text>'

        langs_svg = []
        lx = x + 16
        for lg in p.get("languages", [])[:3]:
            col = LANG_COLORS.get(lg, t["accent"])
            langs_svg.append(
                f'<circle cx="{lx+4}" cy="{y+79}" r="3.4" fill="{col}"/>'
                f'<text x="{lx+12}" y="{y+83}" fill="{t["text"]}" font-size="10.4">{escape(lg)}</text>'
            )
            lx += 20 + len(lg) * 7.1

        # Authentic GitHub repo book icon
        repo_icon = (
            f'<path d="M{x+16} {y+15.5}a1.5 1.5 0 0 1 1.5-1.5h7a1 1 0 0 1 1 1v9.5a1 1 0 0 1-1 1h-7a1.5 1.5 0 0 1-1.5-1.5v-8.5zm1.5 7.5a.5.5 0 0 0 0 1h6.5v-1h-6.5z" '
            f'fill="none" stroke="{t["muted"]}" stroke-width="1.25"/>'
        )

        cards_svg.append(f'''
  <g class="card" style="animation-delay:{delay}s">
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="{t['card_inner']}" stroke="{t['border']}"/>
    {repo_icon}
    <text x="{x+32}" y="{y+24}" fill="{t['accent']}" font-size="12.6" font-weight="700">{escape(p['name'])}</text>
    <rect x="{x+cw-64}" y="{y+12}" width="48" height="18" rx="9" fill="{t['card']}" stroke="{t['border']}"/>
    <text x="{x+cw-40}" y="{y+24}" fill="{t['muted']}" font-size="9.4" text-anchor="middle">Public</text>
    {desc_svg}
    {"".join(langs_svg)}
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pinned Projects">
  <style>
    @keyframes cardIn {{
      0% {{ opacity: 0; transform: translateY(5px); }}
      14%, 85% {{ opacity: 1; transform: translateY(0); }}
      96%, 100% {{ opacity: 0; transform: translateY(2px); }}
    }}
    .card {{ opacity: 0; animation: cardIn 10.5s ease-out infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="24" y="20" width="9" height="9" rx="2" fill="{t['accent']}"/>
  <text x="41" y="28.5" fill="{t['text']}" font-size="13" font-weight="700">projects</text>
  <text x="116" y="28.5" fill="{t['muted']}" font-size="11.5">gh repo list --pinned</text>
  <line x1="24" y1="44" x2="{W-24}" y2="44" stroke="{t['divider']}" stroke-width="1"/>
  {"".join(cards_svg)}
</svg>'''


def render_social_badge(item: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 160, 44
    icons = {
        "github": '<path d="M22 14a8 8 0 0 0-2.53 15.59c.4.07.55-.17.55-.38v-1.35c-2.22.48-2.69-1.07-2.69-1.07-.36-.92-.89-1.17-.89-1.17-.73-.5.05-.49.05-.49.8.06 1.23.82 1.23.82.71 1.22 1.87.87 2.33.66.07-.52.28-.87.5-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.65 7.65 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.2c0 .21.14.46.55.38A8 8 0 0 0 22 14z" fill="currentColor"/>',
        "email": '<path d="M14 16h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H14a1 1 0 0 1-1-1V17a1 1 0 0 1 1-1zm8 6.5L30 17H14l8 5.5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "fliphtml5": '<path d="M15 15h10l5 5v9H15V15zm9 0v6h6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "linkedin": '<rect x="14" y="14" width="16" height="16" rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/><text x="22" y="26" fill="currentColor" font-size="10" font-weight="800" text-anchor="middle">in</text>',
        "instagram": '<rect x="14" y="14" width="16" height="16" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="22" cy="22" r="3.5" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="26.5" cy="17.5" r="1" fill="currentColor"/>',
    }
    icon = icons.get(item["id"], '<rect x="16" y="16" width="12" height="12" rx="2.5" fill="currentColor"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(item['label'])}">
  <style>
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="9" fill="{t['badge_bg']}" stroke="{t['badge_border']}"/>
  <g style="color:{t['accent']}">{icon}</g>
  <text x="42" y="26" fill="{t['text']}" font-size="12.2" font-weight="600">{escape(item['label'])}</text>
</svg>'''


def render_footer(data: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 850, 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="git push origin main">
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cur {{ animation: blink 1.1s steps(1) infinite; }}
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
  <rect x="24" y="16" width="8" height="8" rx="1.8" fill="{t['accent']}"/>
  <text x="40" y="24" fill="{t['accent']}" font-size="12" font-weight="700">git push origin main</text>
  <rect x="192" y="14" width="6" height="12" rx="1" fill="{t['accent']}" class="cur"/>
  <text x="24" y="47" fill="{t['muted']}" font-size="11.2">Writing objects: 100% (48/48), done.</text>
  <text x="{W-24}" y="47" fill="{t['muted']}" font-size="11.2" text-anchor="end">Everything up-to-date · {escape(data['updated_at'])}</text>
</svg>'''


def main():
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    token = os.environ.get("GITHUB_TOKEN")
    data = fetch_github_data(cfg["username"], token, cfg["fallback_projects"])
    portrait_grid = extract_portrait_grid(ROOT / cfg["portrait_path"], size=38)

    for theme in ("dark", "light"):
        (ASSETS_DIR / f"banner-{theme}.svg").write_text(
            render_banner(cfg, theme, portrait_grid), encoding="utf-8"
        )
        (ASSETS_DIR / f"about-{theme}.svg").write_text(
            render_about(cfg, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"stack-{theme}.svg").write_text(
            render_stack(cfg, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"stats-langs-{theme}.svg").write_text(
            render_stats_langs(data, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"streak-{theme}.svg").write_text(
            render_streak(data, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"projects-{theme}.svg").write_text(
            render_projects(data, theme), encoding="utf-8"
        )
        for item in cfg["socials"]:
            (ASSETS_DIR / f"social-{item['id']}-{theme}.svg").write_text(
                render_social_badge(item, theme), encoding="utf-8"
            )
        (ASSETS_DIR / f"footer-{theme}.svg").write_text(
            render_footer(data, theme), encoding="utf-8"
        )

    print(f"Generated editorial dark & light SVGs in {ASSETS_DIR} (live={data['is_live']})")


if __name__ == "__main__":
    main()

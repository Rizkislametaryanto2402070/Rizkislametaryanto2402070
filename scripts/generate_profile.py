#!/usr/bin/env python3
"""
GitHub Primer-Native Profile Generator — Full-Color Vector + Live Auto-Sync Edition
for Rizki Slamet Aryanto (@Rizkislametaryanto2402070)

Features:
1. Full-color vector portrait (<path> contours) preserving natural skin, hair, suit & shirt colors.
2. Recent Activity / Focus auto-synced from the 4 most recently pushed repositories & latest commits.
3. Languages & Activity 100% synced from GitHub GraphQL API.
4. Tools & Technologies auto-detected from repository languages, topics & manifests (+ optional extra_tools).
5. Subtle, lightweight one-shot professional entrance animation (forwards, zero continuous CPU loop).
"""

import json
import math
import os
import urllib.request
from datetime import datetime
from html import escape
from pathlib import Path
import base64
import io
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
ASSETS_DIR = ROOT / "assets"

THEMES = {
    "dark": {
        "canvas": "#0d1117",
        "subtle": "#161b22",
        "border": "#30363d",
        "border_muted": "#21262d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "link": "#58a6ff",
        "topic_bg": "#121d2f",
        "topic_border": "#1f3a5f",
        "green": "#3fb950",
        "btn_bg": "#21262d",
        "btn_border": "#30363d",
        "portrait_bg": "#161b22",
    },
    "light": {
        "canvas": "#ffffff",
        "subtle": "#f6f8fa",
        "border": "#d0d7de",
        "border_muted": "#d8dee4",
        "text": "#1f2328",
        "muted": "#656d76",
        "link": "#0969da",
        "topic_bg": "#ddf4ff",
        "topic_border": "#b6e3ff",
        "green": "#1a7f37",
        "btn_bg": "#f6f8fa",
        "btn_border": "#d0d7de",
        "portrait_bg": "#161b22",
    },
}

LINGUIST_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "PHP": "#4F5D95",
    "Rust": "#dea584",
    "Shell": "#89e051",
    "SCSS": "#c6538c",
    "Vue": "#41b883",
    "Java": "#b07219",
    "C++": "#f34b7d",
    "C": "#555555",
    "Go": "#00ADD8",
    "Other": "#8b949e",
}

TOOL_LABELS = {
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "python": "Python",
    "php": "PHP",
    "html5": "HTML5",
    "css3": "CSS3",
    "react": "React",
    "tailwind": "Tailwind",
    "vite": "Vite",
    "django": "Django",
    "nodejs": "Node.js",
    "tauri": "Tauri",
    "rust": "Rust",
    "mysql": "MySQL",
    "git": "Git",
    "figma": "Figma",
    "shell": "Shell",
    "vue": "Vue",
}

# Map GitHub language / topic / dependency keywords -> tool IDs
KEYWORD_TO_TOOL = {
    "javascript": "javascript",
    "typescript": "typescript",
    "python": "python",
    "php": "php",
    "html": "html5",
    "html5": "html5",
    "css": "css3",
    "css3": "css3",
    "scss": "css3",
    "react": "react",
    "tailwindcss": "tailwind",
    "tailwind": "tailwind",
    "vite": "vite",
    "django": "django",
    "node": "nodejs",
    "nodejs": "nodejs",
    "express": "nodejs",
    "tauri": "tauri",
    "@tauri-apps/api": "tauri",
    "rust": "rust",
    "mysql": "mysql",
    "git": "git",
    "figma": "figma",
    "vue": "vue",
    "shell": "shell",
}

UI_FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'
MONO_FONT = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'


def build_portrait_data_uri(img_path: Path, out_px: int = 280) -> str:
    """Crop & optimize the original studio portrait as a crisp base64 JPEG data URI (zero distortion)."""
    if not img_path.exists():
        return ""
    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    side = int(min(w, h) * 0.68)
    cx = w // 2
    cy = int(h * 0.46)
    left = max(0, cx - side // 2)
    top = max(0, cy - side // 2)
    crop = img.crop((left, top, min(w, left + side), min(h, top + side)))
    crop = crop.resize((out_px, out_px), Image.Resampling.LANCZOS)
    crop = ImageEnhance.Sharpness(crop).enhance(1.12)
    buf = io.BytesIO()
    crop.save(buf, format="JPEG", quality=90, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def tech_logo_svg(tech_id: str, theme_name: str) -> str:
    """Crisp vector brand logos."""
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
        "php": (
            '<ellipse cx="14" cy="14" rx="12" ry="7.2" fill="#777bb4"/>'
            '<text x="14" y="17.2" fill="#ffffff" font-size="8.6" font-weight="800" text-anchor="middle" font-style="italic">php</text>'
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
            '<circle cx="14" cy="14" r="4.2" fill="none" stroke="#dea584" stroke-width="1.8"/>'
            '<circle cx="14" cy="14" r="1.5" fill="#dea584"/>'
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
        "vue": '<path d="M3 5h5l6 10.5L20 5h5L14 24 3 5z" fill="#41b883"/><path d="M8.5 5h4L14 7.8 15.5 5h4L14 15 8.5 5z" fill="#35495e"/>',
        "shell": f'<rect x="3.5" y="5" width="21" height="18" rx="3.5" fill="none" stroke="{mono}" stroke-width="1.7"/><path d="M8 11l3.5 3-3.5 3" fill="none" stroke="#89e051" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/><line x1="13.5" y1="17" x2="19.5" y2="17" stroke="{mono}" stroke-width="1.9" stroke-linecap="round"/>',
    }
    return logos.get(tech_id, f'<rect x="6" y="6" width="16" height="16" rx="4" fill="{mono}"/>')


def format_rel_date(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d")
    except Exception:
        return "recent"


def fetch_github_data(cfg: dict, token: str | None) -> dict:
    """Fetch live recent repositories, latest commits, stats, languages & detected tools."""
    if not token:
        return build_preview_data(cfg)

    username = cfg["username"]
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            description
            pushedAt
            stargazerCount
            repositoryTopics(first: 8) {
              nodes { topic { name } }
            }
            languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
            pkgJson: object(expression: "HEAD:package.json") {
              ... on Blob { text }
            }
            cargoToml: object(expression: "HEAD:Cargo.toml") {
              ... on Blob { text }
            }
            reqTxt: object(expression: "HEAD:requirements.txt") {
              ... on Blob { text }
            }
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 1) {
                    nodes {
                      messageHeadline
                      committedDate
                    }
                  }
                }
              }
            }
          }
        }
        pullRequests { totalCount }
        contributionsCollection {
          contributionCalendar {
            totalContributions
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
            "User-Agent": "rizki-github-primer-profile",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        user = payload.get("data", {}).get("user")
        if not user:
            return build_preview_data(cfg)

        repos_data = user["repositories"]
        repo_nodes = repos_data["nodes"]
        total_stars = sum(r.get("stargazerCount", 0) for r in repo_nodes)
        total_repos = repos_data.get("totalCount", len(repo_nodes))

        # 1. Languages & auto-detected tools from repos + topics + manifests
        lang_sizes = {}
        lang_colors = {}
        detected_tools: list[str] = []

        def add_tool(tid: str):
            if tid in TOOL_LABELS and tid not in detected_tools:
                detected_tools.append(tid)

        for r in repo_nodes:
            for edge in r.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                lang_sizes[lname] = lang_sizes.get(lname, 0) + edge["size"]
                if edge["node"].get("color"):
                    lang_colors[lname] = edge["node"]["color"]
                mapped = KEYWORD_TO_TOOL.get(lname.lower())
                if mapped:
                    add_tool(mapped)

            for tn in r.get("repositoryTopics", {}).get("nodes", []):
                tname = tn["topic"]["name"].lower()
                if tname in KEYWORD_TO_TOOL:
                    add_tool(KEYWORD_TO_TOOL[tname])

            # Inspect manifests on recent repos
            for blob_key in ("pkgJson", "cargoToml", "reqTxt"):
                blob = r.get(blob_key)
                if blob and blob.get("text"):
                    txt = blob["text"].lower()
                    for kw, tid in KEYWORD_TO_TOOL.items():
                        if kw in txt:
                            add_tool(tid)

        for extra in cfg.get("extra_tools", []):
            add_tool(extra.lower())

        total_size = sum(lang_sizes.values()) or 1
        top_langs = sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)[:6]
        languages = [
            {
                "name": k,
                "pct": round((v / total_size) * 100, 1),
                "color": lang_colors.get(k, LINGUIST_COLORS.get(k, "#8b949e")),
            }
            for k, v in top_langs
        ]
        if not languages:
            languages = build_preview_data(cfg)["languages"]

        # 2. Recent Focus = top 4 non-profile repos ordered by PUSHED_AT + latest commit message
        focus_items = []
        for r in repo_nodes:
            if r["name"].lower() == username.lower():
                continue
            hist = (
                (r.get("defaultBranchRef") or {})
                .get("target", {})
                .get("history", {})
                .get("nodes", [])
            )
            commit_msg = hist[0]["messageHeadline"] if hist else ""
            detail = commit_msg or r.get("description") or "Active repository on GitHub"
            if len(detail) > 58:
                detail = detail[:55].rstrip() + "..."
            tag = format_rel_date(hist[0]["committedDate"] if hist else r.get("pushedAt", ""))
            focus_items.append({
                "title": r["name"],
                "detail": detail,
                "tag": tag,
            })
            if len(focus_items) >= 4:
                break

        if not focus_items:
            focus_items = cfg.get("fallback_focus", [])

        return {
            "is_live": True,
            "stats": {
                "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
                "repos": total_repos,
                "stars": total_stars,
                "prs": user["pullRequests"]["totalCount"],
            },
            "languages": languages,
            "focus_items": focus_items,
            "tools": detected_tools[:16] if detected_tools else cfg.get("fallback_stack", []),
            "updated_at": datetime.utcnow().strftime("%b %d, %Y"),
        }
    except Exception as exc:
        print(f"[warn] GitHub API fetch failed ({exc}), using preview data.")
        return build_preview_data(cfg)


def build_preview_data(cfg: dict) -> dict:
    return {
        "is_live": False,
        "stats": {
            "contributions": 66,
            "repos": 10,
            "stars": 7,
            "prs": 4,
        },
        "languages": [
            {"name": "JavaScript", "pct": 44.2, "color": "#f1e05a"},
            {"name": "Python", "pct": 24.8, "color": "#3572A5"},
            {"name": "HTML", "pct": 12.6, "color": "#e34c26"},
            {"name": "CSS", "pct": 9.4, "color": "#563d7c"},
            {"name": "PHP", "pct": 5.6, "color": "#4F5D95"},
            {"name": "Rust", "pct": 3.4, "color": "#dea584"},
        ],
        "focus_items": cfg.get("fallback_focus", []),
        "tools": cfg.get("fallback_stack", []),
        "updated_at": datetime.utcnow().strftime("%b %d, %Y"),
    }


def render_header(cfg: dict, theme_name: str, portrait_uri: str) -> str:
    t = THEMES[theme_name]
    W, H = 850, 212

    portrait_img = f'<image href="{portrait_uri}" x="0" y="0" width="140" height="140" preserveAspectRatio="xMidYMid slice"/>' if portrait_uri else ""

    topics_svg = []
    tx = 186
    for topic in cfg["topics"]:
        tw = len(topic) * 6.8 + 20
        topics_svg.append(
            f'<rect x="{tx:.1f}" y="160" width="{tw:.1f}" height="22" rx="11" fill="{t["topic_bg"]}" stroke="{t["topic_border"]}"/>'
            f'<text x="{tx + tw/2:.1f}" y="174.5" fill="{t["link"]}" font-size="11.2" font-weight="500" text-anchor="middle">{escape(topic)}</text>'
        )
        tx += tw + 8

    name = escape(cfg["full_name"])
    badge = escape(cfg["role_badge"])
    handle_loc = escape(f'@{cfg["username"]}  ·  {cfg["location"]}')
    b1 = escape(cfg["bio_line_1"])
    b2 = escape(cfg["bio_line_2"])
    status = escape(cfg["status"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name}">
  <style>
    @keyframes enterCard {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes enterPortrait {{
      from {{ opacity: 0; transform: scale(0.96); }}
      to {{ opacity: 1; transform: scale(1); }}
    }}
    .anim-card {{ animation: enterCard 0.55s cubic-bezier(.22,.9,.36,1) both; }}
    .anim-portrait {{ transform-box: fill-box; transform-origin: center; animation: enterPortrait 0.65s cubic-bezier(.22,.9,.36,1) 0.1s both; }}
    .anim-meta {{ animation: enterCard 0.55s cubic-bezier(.22,.9,.36,1) 0.18s both; }}
    .ui {{ font-family: {UI_FONT}; }}
    .mono {{ font-family: {MONO_FONT}; }}
  </style>
  <defs>
    <clipPath id="portraitClip">
      <rect x="0" y="0" width="140" height="140" rx="6"/>
    </clipPath>
  </defs>

  <g class="anim-card">
    <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="6" fill="{t['canvas']}" stroke="{t['border']}"/>
    <path d="M6 0.5 H{W-6} A5.5 5.5 0 0 1 {W-0.5} 6 V35 H0.5 V6 A5.5 5.5 0 0 1 6 0.5 Z" fill="{t['subtle']}" stroke="{t['border']}"/>
    <line x1="0.5" y1="35" x2="{W-0.5}" y2="35" stroke="{t['border']}"/>

    <path d="M18 11.5A1.5 1.5 0 0 1 19.5 10h7a1 1 0 0 1 1 1v10.5a1 1 0 0 1-1 1h-7A1.5 1.5 0 0 1 18 21v-9.5zm1.5 8.5a.5.5 0 0 0 0 1h6.5v-1h-6.5z" fill="none" stroke="{t['muted']}" stroke-width="1.3"/>
    <text x="35" y="21.5" fill="{t['muted']}" font-size="12" class="mono">{escape(cfg['username'])} / <tspan fill="{t['text']}" font-weight="600">README.md</tspan></text>
    <circle cx="{W-154}" cy="17.5" r="3.5" fill="{t['green']}"/>
    <text x="{W-144}" y="21.5" fill="{t['muted']}" font-size="11.5" class="ui">{status}</text>

    <g transform="translate(22, 52)">
      <g class="anim-portrait">
        <rect x="0" y="0" width="140" height="140" rx="6" fill="{t['portrait_bg']}"/>
        <g clip-path="url(#portraitClip)">
          {portrait_img}
        </g>
        <rect x="0.5" y="0.5" width="139" height="139" rx="5.5" fill="none" stroke="{t['border']}"/>
      </g>
    </g>

    <g class="anim-meta">
      <text x="186" y="77" fill="{t['text']}" font-size="22" font-weight="600" class="ui">{name}</text>
      <rect x="424" y="59" width="102" height="22" rx="11" fill="{t['subtle']}" stroke="{t['border']}"/>
      <text x="475" y="73.5" fill="{t['muted']}" font-size="11" font-weight="500" text-anchor="middle" class="ui">{badge}</text>
      <text x="186" y="99" fill="{t['muted']}" font-size="12.5" class="mono">{handle_loc}</text>
      <text x="186" y="126" fill="{t['text']}" font-size="13.5" class="ui">{b1}</text>
      <text x="186" y="145" fill="{t['text']}" font-size="13.5" class="ui">{b2}</text>
      <g class="ui">{"".join(topics_svg)}</g>
    </g>
  </g>
</svg>'''


def render_overview(data: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 850, 250
    left_w = 486
    right_x = 502
    right_w = W - right_x

    items = data["focus_items"][:4]
    focus_svg = []
    for idx, item in enumerate(items):
        y = 58 + idx * 46
        delay = 0.25 + idx * 0.08
        line = ""
        if idx < len(items) - 1:
            line = f'<line x1="26" y1="{y+12}" x2="26" y2="{y+42}" stroke="{t["border"]}" stroke-width="1.5"/>'
        focus_svg.append(f'''
    <g style="animation: enterItem 0.45s cubic-bezier(.22,.9,.36,1) {delay:.2f}s both;">
      {line}
      <circle cx="26" cy="{y+4}" r="4" fill="{t['canvas']}" stroke="{t['muted']}" stroke-width="1.6"/>
      <text x="42" y="{y+8}" fill="{t['link']}" font-size="13.2" font-weight="600" class="ui">{escape(item['title'])}</text>
      <rect x="{left_w-66}" y="{y-5}" width="50" height="19" rx="9.5" fill="{t['subtle']}" stroke="{t['border']}"/>
      <text x="{left_w-41}" y="{y+8}" fill="{t['muted']}" font-size="10.2" text-anchor="middle" class="mono">{escape(item['tag'])}</text>
      <text x="42" y="{y+25}" fill="{t['muted']}" font-size="11.8" class="ui">{escape(item['detail'])}</text>
    </g>''')

    st = data["stats"]
    kpi_items = [
        ("Contributions", f"{st['contributions']:,}"),
        ("Public Repos", f"{st['repos']:,}"),
        ("Total Stars", f"{st['stars']:,}"),
        ("Pull Requests", f"{st['prs']:,}"),
    ]
    kpi_svg = []
    for idx, (label, val) in enumerate(kpi_items):
        col = idx % 2
        row = idx // 2
        kx = right_x + 18 + col * 162
        ky = 62 + row * 40
        kpi_svg.append(
            f'<text x="{kx}" y="{ky}" fill="{t["text"]}" font-size="16" font-weight="600" class="ui">{val}</text>'
            f'<text x="{kx}" y="{ky+15}" fill="{t["muted"]}" font-size="11.2" class="ui">{label}</text>'
        )

    langs = data["languages"][:6]
    bar_x, bar_y, bar_w, bar_h = right_x + 18, 148, right_w - 36, 8
    total_pct = sum(l["pct"] for l in langs) or 100.0
    bar_segs = []
    cur_x = bar_x
    for idx, lg in enumerate(langs):
        seg_w = (lg["pct"] / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(0, (bar_x + bar_w) - cur_x)
        gap = 1.5 if idx < len(langs) - 1 else 0
        w_draw = max(1.0, seg_w - gap)
        bar_segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{w_draw:.1f}" height="{bar_h}" fill="{lg["color"]}"/>')
        cur_x += seg_w

    legend_svg = []
    for idx, lg in enumerate(langs[:6]):
        col = idx % 2
        row = idx // 2
        lx = right_x + 18 + col * 162
        ly = 176 + row * 21
        legend_svg.append(
            f'<circle cx="{lx+4}" cy="{ly-3.5}" r="4" fill="{lg["color"]}"/>'
            f'<text x="{lx+14}" y="{ly}" fill="{t["text"]}" font-size="11.8" font-weight="600" class="ui">{escape(lg["name"])}</text>'
            f'<text x="{lx+146}" y="{ly}" fill="{t["muted"]}" font-size="11.2" text-anchor="end" class="ui">{lg["pct"]:.1f}%</text>'
        )

    sync_label = "Synced" if data["is_live"] else "Overview"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Recent Activity and Languages">
  <style>
    @keyframes enterPanel {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes enterItem {{
      from {{ opacity: 0; transform: translateX(-4px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
    .panel-l {{ animation: enterPanel 0.55s cubic-bezier(.22,.9,.36,1) 0.16s both; }}
    .panel-r {{ animation: enterPanel 0.55s cubic-bezier(.22,.9,.36,1) 0.24s both; }}
    .ui {{ font-family: {UI_FONT}; }}
    .mono {{ font-family: {MONO_FONT}; }}
  </style>
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/>
    </clipPath>
  </defs>

  <g class="panel-l">
    <rect x="0.5" y="0.5" width="{left_w-1}" height="{H-1}" rx="6" fill="{t['canvas']}" stroke="{t['border']}"/>
    <path d="M6 0.5 H{left_w-6} A5.5 5.5 0 0 1 {left_w-0.5} 6 V35 H0.5 V6 A5.5 5.5 0 0 1 6 0.5 Z" fill="{t['subtle']}" stroke="{t['border']}"/>
    <line x1="0.5" y1="35" x2="{left_w-0.5}" y2="35" stroke="{t['border']}"/>
    <text x="18" y="22" fill="{t['text']}" font-size="12.5" font-weight="600" class="ui">Recent Activity &amp; Focus</text>
    <text x="{left_w-18}" y="22" fill="{t['muted']}" font-size="11" text-anchor="end" class="mono">latest pushes</text>
    {"".join(focus_svg)}
  </g>

  <g class="panel-r">
    <rect x="{right_x+0.5}" y="0.5" width="{right_w-1}" height="{H-1}" rx="6" fill="{t['canvas']}" stroke="{t['border']}"/>
    <path d="M{right_x+6} 0.5 H{W-6} A5.5 5.5 0 0 1 {W-0.5} 6 V35 H{right_x+0.5} V6 A5.5 5.5 0 0 1 {right_x+6} 0.5 Z" fill="{t['subtle']}" stroke="{t['border']}"/>
    <line x1="{right_x+0.5}" y1="35" x2="{W-0.5}" y2="35" stroke="{t['border']}"/>
    <text x="{right_x+18}" y="22" fill="{t['text']}" font-size="12.5" font-weight="600" class="ui">Languages &amp; Activity</text>
    <text x="{W-18}" y="22" fill="{t['muted']}" font-size="11" text-anchor="end" class="ui">{sync_label} · {escape(data['updated_at'])}</text>
    {"".join(kpi_svg)}
    <line x1="{right_x+18}" y1="132" x2="{W-18}" y2="132" stroke="{t['border_muted']}"/>
    <g clip-path="url(#langBarClip)">{"".join(bar_segs)}</g>
    {"".join(legend_svg)}
  </g>
</svg>'''


def render_stack(tools: list[str], theme_name: str) -> str:
    t = THEMES[theme_name]
    tools = tools[:16]
    W = 850
    cols = 8
    rows = max(1, math.ceil(len(tools) / cols))
    H = 54 + rows * 46 + 8

    items_svg = []
    cell_w = 100
    start_x = 25
    start_y = 50
    row_h = 44

    for idx, tid in enumerate(tools):
        r = idx // cols
        c = idx % cols
        x = start_x + c * cell_w
        y = start_y + r * row_h
        logo = tech_logo_svg(tid, theme_name)
        label = TOOL_LABELS.get(tid, tid.title())
        items_svg.append(
            f'<g transform="translate({x}, {y})">'
            f'<g transform="scale(0.72)">{logo}</g>'
            f'<text x="26" y="14" fill="{t["text"]}" font-size="11.5" font-weight="500" class="ui">{escape(label)}</text>'
            f'</g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tools and Technologies">
  <style>
    @keyframes enterStack {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    .stack-wrap {{ animation: enterStack 0.55s cubic-bezier(.22,.9,.36,1) 0.34s both; }}
    .ui {{ font-family: {UI_FONT}; }}
    .mono {{ font-family: {MONO_FONT}; }}
  </style>
  <g class="stack-wrap">
    <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="6" fill="{t['canvas']}" stroke="{t['border']}"/>
    <path d="M6 0.5 H{W-6} A5.5 5.5 0 0 1 {W-0.5} 6 V35 H0.5 V6 A5.5 5.5 0 0 1 6 0.5 Z" fill="{t['subtle']}" stroke="{t['border']}"/>
    <line x1="0.5" y1="35" x2="{W-0.5}" y2="35" stroke="{t['border']}"/>
    <text x="18" y="22" fill="{t['text']}" font-size="12.5" font-weight="600" class="ui">Tools &amp; Technologies</text>
    <text x="{W-18}" y="22" fill="{t['muted']}" font-size="11" text-anchor="end" class="mono">{len(tools)} detected</text>
    {"".join(items_svg)}
  </g>
</svg>'''


def render_social_badge(item: dict, theme_name: str, idx: int) -> str:
    t = THEMES[theme_name]
    W, H = 148, 34
    delay = 0.42 + idx * 0.05
    icons = {
        "github": '<path d="M20 9.5a7.5 7.5 0 0 0-2.37 14.62c.38.07.52-.16.52-.36v-1.26c-2.09.45-2.53-1-2.53-1-.34-.86-.83-1.1-.83-1.1-.68-.47.05-.46.05-.46.75.05 1.15.77 1.15.77.67 1.15 1.76.82 2.19.62.07-.49.26-.82.47-1-1.67-.19-3.42-.84-3.42-3.71 0-.82.29-1.49.77-2.02-.08-.19-.34-.96.07-1.99 0 0 .63-.2 2.06.77a7.17 7.17 0 0 1 3.76 0c1.43-.97 2.06-.77 2.06-.77.41 1.03.15 1.8.07 1.99.48.53.77 1.2.77 2.02 0 2.88-1.75 3.52-3.43 3.71.27.23.51.68.51 1.38v2.06c0 .2.14.43.52.36A7.5 7.5 0 0 0 20 9.5z" fill="currentColor"/>',
        "email": '<path d="M13 11.5h14a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H13a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1zm7 5.8L27 12.5H13l7 4.8z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>',
        "fliphtml5": '<path d="M14 10.5h8.5l4.5 4.5v8.5H14v-13zm8 0v5h5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>',
        "linkedin": '<rect x="13" y="10" width="14" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.4"/><text x="20" y="20.5" fill="currentColor" font-size="9" font-weight="700" text-anchor="middle">in</text>',
        "instagram": '<rect x="13" y="10" width="14" height="14" rx="4" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="20" cy="17" r="3" fill="none" stroke="currentColor" stroke-width="1.35"/><circle cx="23.8" cy="13.2" r="0.85" fill="currentColor"/>',
    }
    icon = icons.get(item["id"], '<circle cx="20" cy="17" r="4" fill="currentColor"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(item['label'])}">
  <style>
    @keyframes enterBtn {{
      from {{ opacity: 0; transform: translateY(4px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    .btn {{ animation: enterBtn 0.4s cubic-bezier(.22,.9,.36,1) {delay:.2f}s both; }}
    .ui {{ font-family: {UI_FONT}; }}
  </style>
  <g class="btn">
    <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="6" fill="{t['btn_bg']}" stroke="{t['btn_border']}"/>
    <g style="color:{t['muted']}">{icon}</g>
    <text x="38" y="21.2" fill="{t['text']}" font-size="12" font-weight="600" class="ui">{escape(item['label'])}</text>
  </g>
</svg>'''


def main():
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for f in ASSETS_DIR.glob("*.svg"):
        f.unlink()

    token = os.environ.get("GITHUB_TOKEN")
    data = fetch_github_data(cfg, token)
    portrait_uri = build_portrait_data_uri(ROOT / cfg["portrait_path"], out_px=280)

    for theme in ("dark", "light"):
        (ASSETS_DIR / f"header-{theme}.svg").write_text(
            render_header(cfg, theme, portrait_uri), encoding="utf-8"
        )
        (ASSETS_DIR / f"overview-{theme}.svg").write_text(
            render_overview(data, theme), encoding="utf-8"
        )
        (ASSETS_DIR / f"stack-{theme}.svg").write_text(
            render_stack(data["tools"], theme), encoding="utf-8"
        )
        for idx, item in enumerate(cfg["socials"]):
            (ASSETS_DIR / f"social-{item['id']}-{theme}.svg").write_text(
                render_social_badge(item, theme, idx), encoding="utf-8"
            )

    print(f"Generated full-color vector Primer SVGs in {ASSETS_DIR} (live={data['is_live']}, portrait=studio_jpg, tools={len(data['tools'])})")


if __name__ == "__main__":
    main()

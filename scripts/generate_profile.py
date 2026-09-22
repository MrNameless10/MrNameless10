#!/usr/bin/env python3
"""Generate the visual parts of the profile README from data and public APIs."""

from __future__ import annotations

import html
import json
import os
import pathlib
import textwrap
import urllib.error
import urllib.request


ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "generated"
PROFILE_PATH = ROOT / "profile.json"
GITHUB_API = "https://api.github.com"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def read_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def request_json(url: str) -> object:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-generator"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(GITHUB_API):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def github_user(username: str) -> dict:
    try:
        result = request_json(f"{GITHUB_API}/users/{username}")
        return result if isinstance(result, dict) else {}
    except (OSError, urllib.error.URLError, ValueError):
        return {}


def write_svg(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")


def terminal_svg(profile: dict, github: dict) -> str:
    repos = github.get("public_repos", "29")
    followers = github.get("followers", "60")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="330" viewBox="0 0 900 330" role="img">
  <defs><linearGradient id="line" x1="0" x2="1"><stop stop-color="#9945ff"/><stop offset="1" stop-color="#14f195"/></linearGradient></defs>
  <rect width="900" height="330" rx="16" fill="#0d1117"/><rect x="1" y="1" width="898" height="328" rx="15" fill="none" stroke="#30363d"/>
  <rect width="900" height="5" rx="3" fill="url(#line)"/>
  <g font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace">
    <circle cx="28" cy="30" r="6" fill="#ff5f56"/><circle cx="49" cy="30" r="6" fill="#ffbd2e"/><circle cx="70" cy="30" r="6" fill="#27c93f"/>
    <text x="450" y="35" fill="#6e7681" font-size="13" text-anchor="middle">miguel@github: ~</text>
    <text x="28" y="79" fill="#14f195" font-size="15">miguel@github</text><text x="150" y="79" fill="#8b949e" font-size="15">:</text><text x="159" y="79" fill="#58a6ff" font-size="15">~</text><text x="177" y="79" fill="#f0f6fc" font-size="15">$ whoami</text>
    <text x="28" y="116" fill="#f0f6fc" font-size="25" font-weight="700">{esc(profile['name'])}</text>
    <text x="28" y="146" fill="#8b949e" font-size="15">Computer Science student · systems engineer · product builder</text>
    <text x="28" y="191" fill="#14f195" font-size="15">miguel@github</text><text x="150" y="191" fill="#8b949e" font-size="15">:</text><text x="159" y="191" fill="#58a6ff" font-size="15">~</text><text x="177" y="191" fill="#f0f6fc" font-size="15">$ status --short</text>
    <text x="28" y="226" fill="#f0f6fc" font-size="14">● building across hardware, Android and product engineering</text>
    <text x="28" y="254" fill="#f0f6fc" font-size="14">● shipping systems that connect software to real-world problems</text>
    <text x="28" y="296" fill="#6e7681" font-size="13">PUBLIC_REPOS {esc(repos)}   FOLLOWERS {esc(followers)}   LOCATION {esc(profile['location']).upper()}</text>
    <rect x="840" y="282" width="10" height="18" fill="#14f195"><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></rect>
  </g>
</svg>'''


def project_cards_svg(projects: list[dict]) -> str:
    entries = []
    for index, project in enumerate(projects[:8]):
        column = index % 2
        row = index // 2
        x = 34 + column * 450
        y = 66 + row * 142
        status_color = "#14f195" if project["status"] in {"SHIPPING", "ACTIVE", "LIVE", "PUBLIC", "OPEN SOURCE"} else "#a371f7"
        description_lines = textwrap.wrap(
            project["description"], width=49, break_long_words=False
        )[:2]
        description = "".join(
            f'<tspan x="54" dy="{0 if line_index == 0 else 17}">{esc(line)}</tspan>'
            for line_index, line in enumerate(description_lines)
        )
        clip_id = "left" if column == 0 else "right"
        entries.append(f'''
    <g transform="translate({x} {y})" clip-path="url(#{clip_id})">
      <text x="0" y="23" fill="#30363d" font-size="28" font-weight="700">{index + 1:02d}</text>
      <text x="54" y="12" fill="#6e7681" font-size="9" letter-spacing="1.1">{esc(project['kind'])}</text>
      <text x="54" y="38" fill="#f0f6fc" font-size="19" font-weight="650">{esc(project['name'])}</text>
      <circle cx="338" cy="8" r="3" fill="{status_color}"/>
      <text x="347" y="12" fill="{status_color}" font-size="9">{esc(project['status'])}</text>
      <text x="54" y="65" fill="#8b949e" font-size="11">{description}</text>
      <text x="54" y="109" fill="#58a6ff" font-size="10">{esc(project['stack'])}</text>
      <line x1="0" y1="128" x2="394" y2="128" stroke="#21262d"/>
    </g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="660" viewBox="0 0 900 660" role="img">
  <defs>
    <clipPath id="left"><rect x="0" y="-18" width="396" height="150"/></clipPath>
    <clipPath id="right"><rect x="0" y="-18" width="396" height="150"/></clipPath>
    <linearGradient id="projectAccent" x1="0" x2="1"><stop stop-color="#9945ff"/><stop offset="1" stop-color="#14f195"/></linearGradient>
  </defs>
  <rect width="900" height="660" fill="#0d1117"/>
  <text x="34" y="34" fill="#8b949e" font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace" font-size="11" letter-spacing="1.4">SELECTED WORK / 08</text>
  <rect x="34" y="47" width="832" height="2" fill="url(#projectAccent)"/>
  <line x1="450" y1="66" x2="450" y2="620" stroke="#161b22"/>
  <g font-family="ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace">{''.join(entries)}</g>
</svg>'''


def main() -> None:
    profile = read_json(PROFILE_PATH)
    github = github_user(profile["username"])
    write_svg("terminal.svg", terminal_svg(profile, github))
    write_svg("projects.svg", project_cards_svg(profile["projects"]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate organization profile README and dark/light SVG banner for amoretzttiz-lzc."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ORG = "amoretzttiz-lzc"
ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
ASSETS = ROOT / "assets"

KNOWN_INFO: dict[str, tuple[str, str]] = {
    "calends-lazycat": ("Calends", "自托管订阅账本与续费提醒"),
    "sub-store-lazycat": ("Sub Store", "高级代理订阅转换与管理工具"),
    "changedetection-lazycat": ("changedetection.io", "网页内容变更监控与历史对比"),
    "readeck-lazycat": ("Readeck", "开源稍后阅读与网页永久归档"),
    "ignis-lazycat": ("Ignis", "Obsidian 自托管 Web 工作台"),
    "dstatus-lazycat": ("DStatus", "服务器监控与运维面板（OCI 摘要锁定）"),
    "bichon-lazycat": ("Bichon", "Rust 轻量级 IMAP 邮箱归档与全文检索"),
    "rsshub-lazycat": ("RSSHub", "万物皆可 RSS 订阅源生成器（内置 Redis 与 Browserless）"),
    "mitra-lazycat": ("Mitra", "一体化日历与任务规划（OCI 摘要锁定）"),
}

THEMES = {
    "dark": {
        "card1": "#161b22",
        "card2": "#1a2433",
        "border": "#30363d",
        "pill": "#0d1117",
        "fg": "#f0f6fc",
        "fg2": "#c9d1d9",
        "muted": "#8b949e",
        "blue": "#58a6ff",
        "green": "#3fb950",
    },
    "light": {
        "card1": "#f6f8fa",
        "card2": "#eef3fa",
        "border": "#d0d7de",
        "pill": "#ffffff",
        "fg": "#1f2328",
        "fg2": "#24292f",
        "muted": "#57606a",
        "blue": "#0969da",
        "green": "#1a7f37",
    },
}


def api_get(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "amoretzttiz-lzc-catalog/1.0",
    }
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_packages() -> list[dict[str, str]]:
    repos = api_get(f"https://api.github.com/orgs/{ORG}/repos?type=public&per_page=100")
    assert isinstance(repos, list)
    out: list[dict[str, str]] = []
    for r in repos:
        name = r.get("name", "")
        if not name or name.startswith(".") or r.get("archived"):
            continue
        ver = "—"
        rel_url = f"https://github.com/{ORG}/{name}/releases"
        pub_date = (r.get("pushed_at") or "")[:10]
        try:
            rel = api_get(f"https://api.github.com/repos/{ORG}/{name}/releases/latest")
            if isinstance(rel, dict) and rel.get("tag_name"):
                ver = str(rel["tag_name"])
                rel_url = str(rel.get("html_url") or rel_url)
                pub_date = (rel.get("published_at") or pub_date)[:10]
        except urllib.error.HTTPError:
            pass
        display, desc = KNOWN_INFO.get(name, (name.replace("-lazycat", "").title(), r.get("description") or "Automated LazyCat LPK package"))
        out.append(
            {
                "repo": name,
                "display": display,
                "desc": desc,
                "version": ver,
                "rel_url": rel_url,
                "pub_date": pub_date,
            }
        )
    order = list(KNOWN_INFO.keys())
    out.sort(key=lambda x: (order.index(x["repo"]) if x["repo"] in order else 999, x["repo"]))
    return out


def render_banner(mode: str, count: int, synced: str) -> str:
    t = THEMES[mode]
    return f'''<svg viewBox="0 0 840 132" width="840" height="132" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{ORG}">
  <defs>
    <linearGradient id="ob-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card1']}"/>
      <stop offset="100%" stop-color="{t['card2']}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="839" height="131" rx="16" fill="url(#ob-{mode})" stroke="{t['border']}" stroke-width="1"/>
  <rect x="24" y="20" width="170" height="22" rx="11" fill="{t['pill']}" stroke="{t['border']}"/>
  <circle cx="37" cy="31" r="3.5" fill="{t['green']}"/>
  <text x="48" y="35" fill="{t['fg2']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">{count} PACKAGES · CI AUTO</text>
  <text x="24" y="76" fill="{t['fg']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="26" font-weight="700" letter-spacing="-0.4">{ORG}</text>
  <text x="24" y="102" fill="{t['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="13">Automated LazyCat LPK v2 packaging repositories · Daily upstream OCI tracking &amp; SHA256 verified Releases</text>
  <text x="816" y="34" text-anchor="end" fill="{t['muted']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">Synced {html.escape(synced)} UTC</text>
</svg>
'''


def render_readme(pkgs: list[dict[str, str]], synced: str) -> str:
    rows = "\n".join(
        f"| **{p['display']}** | [{p['repo']}](https://github.com/{ORG}/{p['repo']}) | [`{p['version']}`]({p['rel_url']}) | {p['pub_date']} | {p['desc']} |"
        for p in pkgs
    )
    return f'''<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{ORG}/.github/main/assets/org-banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/{ORG}/.github/main/assets/org-banner-light.svg">
    <img width="100%" alt="{ORG}" src="https://raw.githubusercontent.com/{ORG}/.github/main/assets/org-banner-light.svg">
  </picture>
</p>

### Automated Package Catalog

| Application | Repository | Latest Release | Updated | Summary |
| :--- | :--- | :--- | :--- | :--- |
{rows}

---

<p align="center">
  <samp>
    Open-source packaging shells only · No private credentials or personal domains · Maintained by <a href="https://github.com/Amoretzttiz">@Amoretzttiz</a> · Auto-updated {synced} UTC
  </samp>
</p>
'''


def main() -> None:
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    pkgs = fetch_packages()
    synced = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    for mode in ("dark", "light"):
        (ASSETS / f"org-banner-{mode}.svg").write_text(
            render_banner(mode, len(pkgs), synced), encoding="utf-8"
        )
    (PROFILE_DIR / "README.md").write_text(render_readme(pkgs, synced), encoding="utf-8")
    print(f"Generated org catalog for {len(pkgs)} packages (synced {synced} UTC)")


if __name__ == "__main__":
    main()

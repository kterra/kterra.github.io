#!/usr/bin/env python3
"""Explicit Python static site generator for Kizzy Terra's personal site."""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
BLOG_DIR = ROOT / "content" / "blog"
STATIC_DIR = ROOT / "static"
OUT_DIR = ROOT / "docs"

ICONS = {
    "file": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    "linkedin": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>',
    "youtube": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22.54 6.42a2.78 2.78 0 0 0-1.94-2C18.88 4 12 4 12 4s-6.88 0-8.6.46a2.78 2.78 0 0 0-1.94 2A29 29 0 0 0 1 11.75a29 29 0 0 0 .46 5.33A2.78 2.78 0 0 0 3.4 19c1.72.46 8.6.46 8.6.46s6.88 0 8.6-.46a2.78 2.78 0 0 0 1.94-2 29 29 0 0 0 .46-5.25 29 29 0 0 0-.46-5.33z"/><polygon points="9.75 15.02 15.5 11.75 9.75 8.48 9.75 15.02"/></svg>',
    "globe": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "book": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    "mail": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>',
    "pin": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "building": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2" ry="2"/><line x1="9" y1="22" x2="9" y2="18"/><line x1="15" y1="22" x2="15" y2="18"/><line x1="8" y1="6" x2="8" y2="6.01"/><line x1="16" y1="6" x2="16" y2="6.01"/><line x1="12" y1="6" x2="12" y2="6.01"/><line x1="8" y1="10" x2="8" y2="10.01"/><line x1="16" y1="10" x2="16" y2="10.01"/><line x1="12" y1="10" x2="12" y2="10.01"/><line x1="8" y1="14" x2="8" y2="14.01"/><line x1="16" y1="14" x2="16" y2="14.01"/><line x1="12" y1="14" x2="12" y2="14.01"/></svg>',
}


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def inline_md(text: str) -> str:
    """Convert basic inline markdown (**bold**, *italic*, `code`, [label](url))."""
    s = esc(text)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', s)
    return s


def markdown_to_html(md_text: str) -> str:
    """Minimal, deterministic Markdown-to-HTML converter using Python stdlib."""
    lines = md_text.strip().splitlines()
    blocks: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    quote_lines: list[str] = []

    def flush_paragraph():
        if paragraph:
            blocks.append(f"<p>{inline_md(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_list():
        if list_items:
            items_html = "\n".join(f"  <li>{inline_md(item)}</li>" for item in list_items)
            blocks.append(f"<ul>\n{items_html}\n</ul>")
            list_items.clear()

    def flush_quote():
        if quote_lines:
            blocks.append(f"<blockquote><p>{inline_md(' '.join(quote_lines))}</p></blockquote>")
            quote_lines.clear()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            flush_list()
            flush_quote()
            continue
        if stripped.startswith("## "):
            flush_paragraph()
            flush_list()
            flush_quote()
            blocks.append(f"<h2>{inline_md(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            flush_paragraph()
            flush_list()
            flush_quote()
            blocks.append(f"<h3>{inline_md(stripped[4:])}</h3>")
        elif stripped.startswith("- "):
            flush_paragraph()
            flush_quote()
            list_items.append(stripped[2:])
        elif stripped.startswith("> "):
            flush_paragraph()
            flush_list()
            quote_lines.append(stripped[2:])
        else:
            flush_list()
            flush_quote()
            paragraph.append(stripped)

    flush_paragraph()
    flush_list()
    flush_quote()
    return "\n".join(blocks)


def parse_blog_posts() -> list[dict]:
    posts = []
    if not BLOG_DIR.exists():
        return posts
    for path in sorted(BLOG_DIR.glob("*.md"), reverse=True):
        raw = path.read_text(encoding="utf-8")
        meta = {"slug": path.stem, "tags": [], "lang": "EN", "read_time": "3 min read"}
        body = raw
        if raw.startswith("---"):
            parts = raw.split("---", 2)
            if len(parts) == 3:
                frontmatter, body = parts[1], parts[2]
                for line in frontmatter.strip().splitlines():
                    if ":" not in line:
                        continue
                    key, val = line.split(":", 1)
                    key = key.strip()
                    val = val.strip()
                    if key == "tags":
                        meta["tags"] = [t.strip() for t in val.split(",") if t.strip()]
                    else:
                        meta[key] = val
        meta["html"] = markdown_to_html(body)
        posts.append(meta)
    posts.sort(key=lambda p: str(p.get("date", "")), reverse=True)
    return posts


def render_shell(site: dict, active_id: str, page_title: str, page_desc: str, content_html: str) -> str:
    nav_items = []
    for item in site["nav"]:
        cls = "nav-link is-active" if item["id"] == active_id else "nav-link"
        nav_items.append(f'<li><a class="{cls}" href="{esc(item["href"])}">{esc(item["label"])}</a></li>')
    nav_html = "\n          ".join(nav_items)

    footer_links = []
    for link in site["footer_links"]:
        href = link["href"]
        attrs = ' target="_blank" rel="noopener noreferrer"' if href.startswith("http") else ""
        footer_links.append(f'<a href="{esc(href)}"{attrs}>{esc(link["label"])}</a>')
    footer_links_html = "\n        ".join(footer_links)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(page_desc)}">
  <meta name="author" content="{esc(site['author'])}">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(page_desc)}">
  <meta property="og:type" content="website">
  <link rel="alternate" type="application/rss+xml" title="{esc(site['title'])} RSS Feed" href="/feed.xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="nav-brand" href="/">
        <span>{esc(site['title'])}</span>
        <span class="brand-badge">{esc(site['brand_badge'])}</span>
      </a>
      <div class="nav-right">
        <ul class="nav-menu" id="nav-menu">
          {nav_html}
        </ul>
        <div class="nav-actions">
          <button type="button" class="icon-btn" id="theme-toggle-btn" aria-label="Toggle color theme">
            <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
            <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
          </button>
          <button type="button" class="icon-btn nav-toggle-btn" id="nav-toggle-btn" aria-label="Toggle navigation menu" aria-expanded="false">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
          </button>
        </div>
      </div>
    </div>
  </header>

  <main>
    <div class="container">
{content_html}
    </div>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <div>&copy; 2026 {esc(site['author'])} &bull; All rights reserved.</div>
        <div class="footer-note">{esc(site['footer_note'])}</div>
      </div>
      <div class="footer-links">
        {footer_links_html}
      </div>
    </div>
  </footer>
  <script src="/static/js/main.js"></script>
</body>
</html>
"""


def render_timeline_items(items: list[dict]) -> str:
    blocks = []
    for item in items:
        cat = esc(item.get("category", "milestone"))
        label = esc(item.get("category_label", "Update"))
        title = esc(item["title"])
        url = item.get("url")
        if url:
            attrs = ' target="_blank" rel="noopener noreferrer"' if url.startswith("http") else ""
            title_html = f'<a href="{esc(url)}"{attrs}>{title}</a>'
        else:
            title_html = title
        blocks.append(
            f"""<article class="timeline-item">
  <span class="timeline-node" aria-hidden="true"></span>
  <div class="timeline-meta">
    <span class="timeline-date">{esc(item['date'])}</span>
    <span class="category-pill pill-{cat}">{label}</span>
  </div>
  <h3 class="timeline-title">{title_html}</h3>
  <p class="timeline-desc">{esc(item['description'])}</p>
</article>"""
        )
    return "\n".join(blocks)


def build_home(site: dict, news: list[dict]) -> str:
    hero = site["hero"]
    links_html = []
    for link in hero["links"]:
        icon = ICONS.get(link.get("icon", "globe"), "")
        attrs = ' target="_blank" rel="noopener noreferrer"' if link.get("external") else ""
        links_html.append(
            f'<a class="pill-btn" href="{esc(link["href"])}"{attrs}>{icon}<span>{esc(link["label"])}</span></a>'
        )

    bio_html = "\n".join(f"<p>{p}</p>" for p in site["bio_paragraphs"])
    interests_html = "\n".join(
        f'<li><strong>{esc(r["title"])}:</strong> {esc(r["description"])}</li>'
        for r in site["research_interests"]
    )
    latest_news = render_timeline_items(news[:4])

    return f"""<section class="hero-section">
  <div class="hero-avatar">
    <img src="{esc(hero['avatar'])}" alt="{esc(hero['avatar_alt'])}">
  </div>
  <div class="hero-info">
    <h1>{esc(hero['name'])}</h1>
    <div class="hero-tagline">{esc(hero['tagline'])}</div>
    <div class="hero-meta">
      <span class="hero-meta-item">{ICONS['building']}<span>{esc(hero['affiliation'])}</span></span>
      <span class="hero-meta-item">{ICONS['pin']}<span>{esc(hero['location'])}</span></span>
    </div>
    <div class="hero-links">
      {' '.join(links_html)}
    </div>
  </div>
</section>

<section class="bio-content">
  {bio_html}
  <h3>Research Interests</h3>
  <ul class="interest-list">
    {interests_html}
  </ul>
  <h3>Science Communication &amp; Outreach</h3>
  <p>{site['outreach']}</p>
</section>

<section class="home-news-section">
  <div class="section-header">
    <h2>Latest Updates</h2>
    <a class="view-all-link" href="/news/">All updates &rarr;</a>
  </div>
  <div class="timeline">
    {latest_news}
  </div>
</section>"""


def build_publications(publications: list[dict]) -> str:
    by_year: dict[int, list[dict]] = {}
    for pub in publications:
        by_year.setdefault(int(pub["year"]), []).append(pub)

    sections = []
    idx = 0
    for year in sorted(by_year.keys(), reverse=True):
        cards = []
        for pub in by_year[year]:
            idx += 1
            authors_html = ", ".join(
                f'<span class="author-me">{esc(a["name"])}</span>' if a.get("me") else esc(a["name"])
                for a in pub["authors"]
            )
            award_html = f'<span class="award-badge">{esc(pub["award"])}</span>' if pub.get("award") else ""
            links = []
            for link in pub.get("links", []):
                href = link["href"]
                if href == "#":
                    links.append(f'<span class="btn-sm is-muted">{esc(link["label"])}</span>')
                else:
                    links.append(
                        f'<a class="btn-sm" href="{esc(href)}" target="_blank" rel="noopener noreferrer">{esc(link["label"])} &nearr;</a>'
                    )
            bib_id = f"bib-{idx}"
            bib_code_id = f"bib-code-{idx}"
            links.append(
                f'<button type="button" class="btn-sm" data-bibtex-toggle="{bib_id}" aria-expanded="false">BibTeX</button>'
            )
            cards.append(
                f"""<article class="pub-card">
  <div class="pub-badges">
    <span class="venue-badge">{esc(pub['venue'])}</span>
    {award_html}
  </div>
  <h2 class="pub-title">{esc(pub['title'])}</h2>
  <div class="pub-authors">{authors_html}</div>
  <p class="pub-abstract">{esc(pub['abstract'])}</p>
  <div class="pub-actions">{' '.join(links)}</div>
  <div class="bibtex-drawer" id="{bib_id}">
    <div class="bibtex-header">
      <span>BibTeX</span>
      <button type="button" class="btn-sm" data-copy-target="{bib_code_id}">Copy</button>
    </div>
    <pre id="{bib_code_id}">{esc(pub['bibtex'])}</pre>
  </div>
</article>"""
            )
        sections.append(
            f"""<section class="year-group">
  <h2 class="year-heading">{year}</h2>
  <div class="pub-list">
    {''.join(cards)}
  </div>
</section>"""
        )

    return f"""<div class="page-header">
  <h1>Publications &amp; Preprints</h1>
  <p class="page-subtitle">Peer-reviewed articles, doctoral technical reports, book chapters, and graduate thesis.</p>
  <p class="page-subtitle"><em>Note: Earlier academic works were published under previous family names: Kizzy F. T. F. Paz (2021) and Kizzy F. T. F. Reis (2017).</em></p>
</div>
{''.join(sections)}"""


def build_teaching(teaching: list[dict]) -> str:
    by_year: dict[int, list[dict]] = {}
    for item in teaching:
        by_year.setdefault(int(item["year"]), []).append(item)

    sections = []
    for year in sorted(by_year.keys(), reverse=True):
        cards = []
        for item in by_year[year]:
            cards.append(
                f"""<article class="teaching-card">
  <div class="teaching-top">
    <h2 class="teaching-title">{esc(item['title'])}</h2>
    <span class="teaching-period">{esc(item['period'])}</span>
  </div>
  <div class="teaching-meta">
    <span>{esc(item['role'])}</span> &middot; <span class="teaching-inst">{esc(item['institution'])}</span>
  </div>
  <p class="teaching-desc">{esc(item['description'])}</p>
</article>"""
            )
        sections.append(
            f"""<section class="year-group">
  <h2 class="year-heading">{year}</h2>
  <div class="teaching-list">
    {''.join(cards)}
  </div>
</section>"""
        )

    return f"""<div class="page-header">
  <h1>Teaching &amp; Mentorship</h1>
  <p class="page-subtitle">Undergraduate Computer Science faculty, Data Journalism MBA courses, and inclusive tech bootcamps.</p>
</div>
{''.join(sections)}"""


def month_key(date: str) -> tuple[int, int]:
    """Sort key for dates such as "Jun 2026" or "2024"."""
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    parts = date.split()
    return int(parts[-1]), months.index(parts[0]) + 1 if len(parts) == 2 else 0


def build_media(media: list[dict]) -> str:
    sections = []
    for key, heading in (
        ("press", "Press"),
        ("youtube", "YouTube Guest Appearances"),
        ("other", "Panels, Podcasts &amp; Video Interviews"),
    ):
        cards = []
        items = [item for item in media if item["section"] == key]
        for item in sorted(items, key=lambda i: month_key(i["date"]), reverse=True):
            dur = f'<span class="media-duration">{esc(item["duration"])}</span>' if item.get("duration") else ""
            summary = f'<p class="media-summary">{esc(item["summary"])}</p>' if item.get("summary") else ""
            links = item.get("links") or ([{"label": "Open resource", "url": item["url"]}] if item.get("url") else [])
            link_html = " &nbsp; ".join(
                f'<a class="media-link" href="{esc(l["url"])}" target="_blank" rel="noopener noreferrer">{esc(l["label"])} &nearr;</a>'
                for l in links
            )
            link_html = f"<div>{link_html}</div>" if len(links) > 1 else link_html
            cards.append(
                f"""<article class="media-card">
  <div class="media-top-badges">
    <span class="media-type-badge">{esc(item['type'])}</span>
    {dur}
  </div>
  <div class="media-source">{esc(item['source'])} &middot; {esc(item['date'])}</div>
  <h3 class="media-title">{esc(item['title'])}</h3>
  {summary}
  {link_html}
</article>"""
            )
        sections.append(
            f"""<section class="year-group">
  <h2 class="year-heading">{heading}</h2>
  <div class="media-grid">
    {''.join(cards)}
  </div>
</section>"""
        )
    return f"""<div class="page-header">
  <h1>Media, Panels &amp; Interviews</h1>
  <p class="page-subtitle">Selected policy panels, researcher interviews, press features, and podcasts.</p>
</div>
{''.join(sections)}"""


def build_talks(talks: list[dict]) -> str:
    sections = []
    for key, heading in (("policy", "Policy Panels"), ("talk", "Talks &amp; Keynotes")):
        cards = []
        items = [item for item in talks if item["section"] == key]
        for item in sorted(items, key=lambda i: i["year"], reverse=True):
            meta = " &middot; ".join(
                f"<span>{esc(v)}</span>" for v in (item["event"], item["location"]) if v
            )
            video = (
                f' <a class="media-link" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">Video &nearr;</a>'
                if item.get("url")
                else ""
            )
            cards.append(
                f"""<article class="teaching-card">
  <div class="teaching-top">
    <h3 class="teaching-title">{esc(item['title'])}</h3>
    <span class="teaching-period">{esc(item['date'])}</span>
  </div>
  <div class="teaching-meta">
    {meta}{video}
  </div>
</article>"""
            )
        sections.append(
            f"""<section class="year-group">
  <h2 class="year-heading">{heading}</h2>
  <div class="teaching-list">
    {''.join(cards)}
  </div>
</section>"""
        )
    return f"""<div class="page-header">
  <h1>Talks &amp; Policy Panels</h1>
  <p class="page-subtitle">Invited talks, keynotes, and public policy panels.</p>
</div>
{''.join(sections)}"""


def build_blog_index(posts: list[dict]) -> str:
    cards = []
    for post in posts:
        tags_html = "".join(f'<span class="tag-pill">#{esc(t)}</span>' for t in post.get("tags", []))
        href = f"/blog/{post['slug']}/"
        cards.append(
            f"""<article class="blog-card">
  <div class="blog-meta">
    <span>{esc(post.get('date', ''))}</span>
    <span class="mono-pill">{esc(post.get('read_time', ''))}</span>
    <span class="mono-pill">{esc(post.get('lang', 'EN'))}</span>
  </div>
  <h2 class="blog-card-title"><a href="{esc(href)}">{esc(post.get('title', post['slug']))}</a></h2>
  <p class="blog-summary">{esc(post.get('summary', ''))}</p>
  <div class="tag-row">{tags_html}</div>
</article>"""
        )
    return f"""<div class="page-header">
  <h1>Blog</h1>
  <p class="page-subtitle">Research notes on algorithmic auditing, search observability, and AI in society.</p>
</div>
<div class="blog-list">
  {''.join(cards)}
</div>"""


def build_blog_post(post: dict) -> str:
    tags_html = "".join(f'<span class="tag-pill">#{esc(t)}</span>' for t in post.get("tags", []))
    return f"""<article class="prose-article">
  <div class="page-header">
    <div class="blog-meta">
      <a href="/blog/">&larr; Back to blog</a>
      <span>&middot;</span>
      <span>{esc(post.get('date', ''))}</span>
      <span class="mono-pill">{esc(post.get('read_time', ''))}</span>
      <span class="mono-pill">{esc(post.get('lang', 'EN'))}</span>
    </div>
    <h1>{esc(post.get('title', post['slug']))}</h1>
    <div class="tag-row">{tags_html}</div>
  </div>
  <div class="prose-body">
    {post['html']}
  </div>
</article>"""


def build_news(news: list[dict]) -> str:
    return f"""<div class="page-header">
  <h1>News &amp; Milestones</h1>
  <p class="page-subtitle">Recent academic milestones, policy panels, awards, and career updates.</p>
</div>
<div class="timeline">
  {render_timeline_items(news)}
</div>"""


def write_page(rel_path: str, content: str) -> None:
    target = OUT_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build_sitemap(site: dict, posts: list[dict]) -> str:
    base = site["site_url"].rstrip("/")
    urls = ["/", "/publications/", "/teaching/", "/talks/", "/media/", "/blog/", "/news/"] + [
        f"/blog/{p['slug']}/" for p in posts
    ]
    entries = "\n".join(f"  <url><loc>{esc(base + u)}</loc></url>" for u in urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def build_rss(site: dict, posts: list[dict]) -> str:
    base = site["site_url"].rstrip("/")
    now_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    items = []
    for p in posts:
        link = f"{base}/blog/{p['slug']}/"
        items.append(
            f"""  <item>
    <title>{esc(p.get('title', p['slug']))}</title>
    <link>{esc(link)}</link>
    <guid>{esc(link)}</guid>
    <description>{esc(p.get('summary', ''))}</description>
  </item>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>{esc(site['title'])}</title>
  <link>{esc(base + '/')}</link>
  <description>{esc(site['description'])}</description>
  <lastBuildDate>{now_rfc}</lastBuildDate>
{''.join(items)}
</channel>
</rss>
"""


def main() -> None:
    site = load_json("site.json")
    publications = load_json("publications.json")
    teaching = load_json("teaching.json")
    media = load_json("media.json")
    talks = load_json("talks.json")
    news = load_json("news.json")
    posts = parse_blog_posts()

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copytree(STATIC_DIR, OUT_DIR / "static")
    (OUT_DIR / ".nojekyll").write_text("", encoding="utf-8")

    write_page(
        "index.html",
        render_shell(site, "about", f"{site['title']} — Researcher & Educator", site["description"], build_home(site, news)),
    )
    write_page(
        "publications/index.html",
        render_shell(site, "publications", f"Publications — {site['title']}", site["description"], build_publications(publications)),
    )
    write_page(
        "teaching/index.html",
        render_shell(site, "teaching", f"Teaching — {site['title']}", site["description"], build_teaching(teaching)),
    )
    write_page(
        "talks/index.html",
        render_shell(site, "talks", f"Talks & Policy Panels — {site['title']}", site["description"], build_talks(talks)),
    )
    write_page(
        "media/index.html",
        render_shell(site, "media", f"Media & Panels — {site['title']}", site["description"], build_media(media)),
    )
    write_page(
        "blog/index.html",
        render_shell(site, "blog", f"Blog — {site['title']}", site["description"], build_blog_index(posts)),
    )
    for post in posts:
        write_page(
            f"blog/{post['slug']}/index.html",
            render_shell(
                site,
                "blog",
                f"{post.get('title', post['slug'])} — {site['title']}",
                post.get("summary", site["description"]),
                build_blog_post(post),
            ),
        )
    write_page(
        "news/index.html",
        render_shell(site, "news", f"News — {site['title']}", site["description"], build_news(news)),
    )
    write_page("sitemap.xml", build_sitemap(site, posts))
    write_page("feed.xml", build_rss(site, posts))
    print(f"Built site into {OUT_DIR} ({len(posts)} blog post(s)).")


if __name__ == "__main__":
    main()

"""Build a static, JavaScript-optional blog. Requires Python 3.11+ and Markdown."""
from __future__ import annotations

from datetime import date, datetime, timezone
from html import escape
from pathlib import Path
import re
import tomllib
from urllib.parse import quote
import xml.etree.ElementTree as ET

import markdown

ROOT = Path(__file__).resolve().parents[1]
CONFIG = tomllib.loads((ROOT / "content/site.toml").read_text(encoding="utf-8-sig"))
BASE = CONFIG["url"].rstrip("/")
CALENDAR = '<svg aria-hidden="true" viewBox="0 0 16 16"><rect x="2" y="3.5" width="12" height="10" rx="1"/><path d="M5 1.5v4M11 1.5v4M2 7h12"/></svg>'
FOLDER = '<svg aria-hidden="true" viewBox="0 0 16 16"><path d="M1.5 4h5l1.5 2h6.5v7h-13zM1.5 4V2.5H6L7.5 4H13v2"/></svg>'
CLOCK = '<svg aria-hidden="true" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/><path d="M8 4v4l2.5 1.5"/></svg>'


def e(value: object) -> str:
    return escape(str(value), quote=True)


def load_posts() -> list[dict]:
    posts = []
    seen = set()
    for path in sorted((ROOT / "content").glob("*.md")):
        if path.name.startswith("_"):
            continue
        source = path.read_text(encoding="utf-8-sig")
        parts = source.split("+++", 2)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError(f"{path.name}: expected +++ TOML front matter +++")
        meta = tomllib.loads(parts[1])
        if meta.get("draft", False):
            continue
        slug = meta["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen:
            raise ValueError(f"Invalid or duplicate slug: {slug}")
        seen.add(slug)
        if not meta["title"].strip():
            raise ValueError(f"{path.name}: title is empty")
        meta["date"] = date.fromisoformat(str(meta["date"]))
        if meta.get("updated"):
            meta["updated"] = date.fromisoformat(str(meta["updated"]))
        meta.setdefault("category", "随笔")
        meta.setdefault("tags", [])
        meta.setdefault("summary", "")
        html = markdown.markdown(parts[2].strip(), extensions=["extra", "sane_lists"], output_format="html")
        html = html.replace("<table>", '<div class="table-scroll" role="region" aria-label="文章表格" tabindex="0"><table>').replace("</table>", "</table></div>")
        meta["html"] = html
        length = len(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", html)))
        meta["minutes"] = max(1, round(length / 350))
        meta["path"] = f"posts/{slug}/"
        posts.append(meta)
    return sorted(posts, key=lambda item: (item["date"], item["slug"]), reverse=True)


def shell(title: str, description: str, content: str, page_path: str, assets: str) -> str:
    canonical = f"{BASE}/{page_path}"
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#142c52">
  <title>{e(title)} · {e(CONFIG['title'])}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{e(CONFIG['author'])}">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:locale" content="zh_CN">
  <meta property="og:type" content="{'article' if page_path.startswith('posts/') else 'website'}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:site_name" content="{e(CONFIG['title'])}">
  <meta property="og:url" content="{e(canonical)}">
  <link rel="icon" type="image/svg+xml" href="{assets}/favicon.svg">
  <link rel="alternate" type="application/rss+xml" title="{e(CONFIG['title'])}" href="{e(BASE)}/feed.xml">
  <link rel="stylesheet" href="{assets}/style.css">
  <script defer src="{assets}/blog.js"></script>
</head>
<body>
  <a class="skip-link" href="#main-content">跳至正文</a>
  <div class="reading-progress" aria-hidden="true"></div>
  <main id="main-content" class="paper" tabindex="-1">
{content}
  </main>
  <footer class="site-footer">
    <p class="footer-links"><a href="{e(BASE)}/archive/">所有文章</a><span class="footer-separator" aria-hidden="true">·</span><a href="{e(CONFIG['home'])}">个人主页</a><span class="footer-separator" aria-hidden="true">·</span><a href="{e(BASE)}/feed.xml">RSS</a></p>
    <p>© {date.today().year} {e(CONFIG['author'])}</p>
  </footer>
  <button class="back-top" type="button" aria-label="返回顶部" title="返回顶部">
    <svg aria-hidden="true" viewBox="0 0 20 20"><path d="M4 12l6-6 6 6M10 6v11M4 3h12"/></svg>
  </button>
</body>
</html>
'''


def render_post(post: dict, posts: list[dict]) -> str:
    stamp = post["date"].isoformat()
    updated = ""
    if post.get("updated") and post["updated"] != post["date"]:
        changed = post["updated"].isoformat()
        updated = f'<span class="meta-item">更新于 <time datetime="{changed}">{changed}</time></span>'
    tags = "".join(f'<a class="tag" href="{BASE}/archive/#tag-{quote(tag)}">{e(tag)}</a>' for tag in post["tags"])
    index = posts.index(post)
    if index + 1 < len(posts):
        previous = posts[index + 1]
        next_link = f'<a href="{BASE}/{previous["path"]}">下一篇：{e(previous["title"])}</a>'
    elif index > 0:
        previous = posts[index - 1]
        next_link = f'<a href="{BASE}/{previous["path"]}">上一篇：{e(previous["title"])}</a>'
    else:
        next_link = f'<a href="{e(CONFIG["home"])}">个人主页 ↗</a>'
    return f'''    <article aria-labelledby="post-title">
      <header class="post-header">
        <h1 id="post-title" class="post-title">{e(post['title'])}</h1>
        <div class="post-meta" aria-label="文章信息">
          <span class="meta-item">{CALENDAR}发表于 <time datetime="{stamp}">{stamp}</time></span>
          {updated}
          <span class="meta-item">{FOLDER}{e(post['category'])}</span>
          <span class="meta-item">{CLOCK}约 {post['minutes']} 分钟</span>
        </div>
      </header>
      <div class="post-body">
{post['html']}
      </div>
      <footer class="post-end">
        <div class="end-mark" aria-hidden="true"></div>
        <div class="post-tags" aria-label="文章标签">{tags}</div>
      </footer>
      <nav class="post-nav" aria-label="文章导航"><a href="{BASE}/archive/">← 所有文章</a>{next_link}</nav>
    </article>'''


def archive_entries(posts: list[dict]) -> str:
    return '<ul class="archive-list">' + "".join(
        f'<li class="archive-entry"><time datetime="{p["date"]}">{p["date"].strftime("%m-%d")}</time><a href="{BASE}/{p["path"]}">{e(p["title"])}</a><p>{e(p["summary"])}</p></li>'
        for p in posts
    ) + "</ul>"


def render_archive(posts: list[dict]) -> str:
    content = f'<header class="post-header"><h1 class="post-title">所有文章</h1><p class="post-meta">{e(CONFIG["description"])}</p></header><p class="archive-intro">共 {len(posts)} 篇文章，慢慢写，慢慢读。</p>'
    for year in sorted({p["date"].year for p in posts}, reverse=True):
        content += f'<section aria-labelledby="year-{year}"><h2 class="archive-year" id="year-{year}">{year}</h2>{archive_entries([p for p in posts if p["date"].year == year])}</section>'
    tags = sorted({tag for p in posts for tag in p["tags"]})
    for tag in tags:
        content += f'<section aria-labelledby="tag-{e(tag)}"><h2 class="archive-year" id="tag-{e(tag)}"># {e(tag)}</h2>{archive_entries([p for p in posts if tag in p["tags"]])}</section>'
    content += f'<nav class="post-nav" aria-label="返回导航"><a href="{BASE}/">← 返回博客</a><a href="{e(CONFIG["home"])}">个人主页 ↗</a></nav>'
    return content


def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def build() -> None:
    posts = load_posts()
    if not posts:
        raise ValueError("At least one published post is required.")
    for post in posts:
        write_page(ROOT / post["path"] / "index.html", shell(post["title"], post["summary"], render_post(post, posts), post["path"], "../../assets"))
    latest = posts[0]
    write_page(ROOT / "index.html", shell(latest["title"], latest["summary"], render_post(latest, posts), latest["path"], "assets"))
    write_page(ROOT / "archive/index.html", shell("所有文章", CONFIG["description"], render_archive(posts), "archive/", "../assets"))
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    for tag, text in [("title", CONFIG["title"]), ("link", BASE + "/"), ("description", CONFIG["description"]), ("language", "zh-CN")]:
        ET.SubElement(channel, tag).text = text
    for post in posts:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = post["title"]
        ET.SubElement(item, "link").text = f'{BASE}/{post["path"]}'
        ET.SubElement(item, "guid", isPermaLink="true").text = f'{BASE}/{post["path"]}'
        ET.SubElement(item, "description").text = post["summary"]
        dt = datetime.combine(post["date"], datetime.min.time(), tzinfo=timezone.utc)
        ET.SubElement(item, "pubDate").text = dt.strftime("%a, %d %b %Y %H:%M:%S +0000")
    ET.ElementTree(rss).write(ROOT / "feed.xml", encoding="utf-8", xml_declaration=True)
    print(f"Built {len(posts)} post(s), homepage, archive, and RSS feed.")


if __name__ == "__main__":
    build()

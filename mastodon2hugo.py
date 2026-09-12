#!/usr/bin/env python3
import json
import re
import html
from pathlib import Path
from urllib import request, parse
from datetime import datetime

INSTANCE = "https://mastodon.gamedev.place"
ACCOUNT = "phlowrient"
OUT_DIR = Path("content/en/posts")

def fetch_json(url: str):
    with request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def slugify(text: str) -> str:
    text = html.unescape(text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text or "mastodon-post"

def clean_text(html_text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html_text)
    text = html.unescape(text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"#\w+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def first_title(text: str, fallback: str) -> str:
    cleaned = clean_text(text)
    if not cleaned:
        return fallback
    title = cleaned[:80].strip()
    if len(cleaned) > 80:
        title = title.rstrip(" .,:;!?")
        title += "..."
    return title

def write_post(status: dict):
    text = status.get("content", "")
    plain = clean_text(text)
    title = first_title(text, f"Mastodon post {status['id']}")
    slug = slugify(title)

    post_dir = OUT_DIR / slug
    post_dir.mkdir(parents=True, exist_ok=True)
    post_file = post_dir / "index.md"

    created = status.get("created_at", "")
    try:
        dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
        date_str = dt.isoformat(timespec="seconds")
    except Exception:
        date_str = created

    summary = plain[:180].strip()
    if len(plain) > 180:
        summary = summary.rstrip(" .,:;!?") + "..."

    body_lines = []
    if plain:
        body_lines.append(plain)
        body_lines.append("")

    media_items = status.get("media_attachments", []) or []
    for media in media_items:
        mtype = media.get("type")
        url = media.get("url")
        if not url:
            continue

        if mtype == "image":
            body_lines.append(f"![{title}]({url})")
            body_lines.append("")
        elif mtype in {"video", "gifv"}:
            preview = media.get("preview_url") or url
            body_lines.append(f"Video preview: [{preview}]({preview})")
            body_lines.append("")
            body_lines.append(f"Original: [{url}]({url})")
            body_lines.append("")

    body_lines.append("Original Mastodon post:")
    body_lines.append("")
    body_lines.append(f"- [@phlowrient on Mastodon]({status.get('url', '#')})")
    body = "\n".join(body_lines).strip() + "\n"

    front_matter = f"""---
title: "{title}"
date: {date_str}
summary: "{summary}"
showReadingTime: false
---
\n{body}
"""

    post_file.write_text(front_matter, encoding="utf-8")
    print(f"Created: {post_file}")

def main():
    account = fetch_json(f"{INSTANCE}/api/v1/accounts/lookup?acct={ACCOUNT}")
    account_id = account["id"]

    statuses = fetch_json(
        f"{INSTANCE}/api/v1/accounts/{account_id}/statuses?limit=40&exclude_replies=true&exclude_reblogs=true"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for status in statuses:
        if status.get("in_reply_to_id") is not None:
            continue
        media = status.get("media_attachments") or []
        if not media:
            continue
        write_post(status)

if __name__ == "__main__":
    main()
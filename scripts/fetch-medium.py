#!/usr/bin/env python3
"""Fetch Saket Gupta's Medium posts (@saket0x07) into blog.json.

Usage: python3 scripts/fetch-medium.py
Fetches https://medium.com/@saket0x07/feed (public RSS, no auth), extracts
title, link, date, read-time estimate, excerpt and hero image per post, and
writes evidence/blog.json. The Blog section is generated from that JSON by
scripts/update-content.py at build time, so this file is the source of truth.
"""
import html, json, re, sys, urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED_URL = 'https://medium.com/@saket0x07/feed'
OUT = ROOT / 'evidence/blog.json'

def main():
    req = urllib.request.Request(FEED_URL, headers={'User-Agent': 'Mozilla/5.0'})
    xml = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
    items = re.findall(r'<item>(.*?)</item>', xml, re.S)
    posts = []
    for it in items:
        def grab(pat):
            m = re.search(pat, it, re.S)
            return html.unescape(m.group(1)).strip() if m else ''
        title = re.sub(r'<!\[CDATA\[|\]\]>', '', grab(r'<title>(.*?)</title>'))
        link = grab(r'<link>(.*?)</link>')
        if not link:
            continue
        link = link.split('?source=')[0]
        pub = grab(r'<pubDate>(.*?)</pubDate>')
        try:
            dt = parsedate_to_datetime(pub)
            date = dt.strftime('%b %d, %Y')
            iso = dt.astimezone(timezone.utc).strftime('%Y-%m-%d')
        except Exception:
            date, iso = pub, ''
        content = grab(r'<content:encoded>(.*?)</content:encoded>')
        text = re.sub(r'<[^>]+>', ' ', content)
        text = html.unescape(re.sub(r'\s+', ' ', text)).strip()
        words = len(text.split())
        read_min = max(1, round(words / 200))
        excerpt = text[:170] + ('…' if len(text) > 170 else '')
        img_m = re.search(r'<img[^>]+src="([^"]+)"', content)
        image = img_m.group(1) if img_m else ''
        posts.append({
            'title': title,
            'link': link,
            'date': date,
            'iso': iso,
            'read': f'{read_min} min read',
            'excerpt': excerpt,
            'image': image,
        })
    OUT.write_text(json.dumps({'handle': '@saket0x07', 'profile': 'https://medium.com/@saket0x07',
                                'posts': posts}, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'wrote {OUT} ({len(posts)} posts)')

if __name__ == '__main__':
    main()

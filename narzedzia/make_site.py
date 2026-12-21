#!/usr/bin/env python3
"""Builds feed.xml (RSS for Spotify, Apple, YouTube) and index.html from odcinki.json.

Usage: python3 narzedzia/make_site.py   (run from the repository root)
"""
import json
import os
from datetime import datetime
from email.utils import format_datetime
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, 'odcinki.json'), encoding='utf-8'))
P = data['podcast']
BASE = P['base_url']
eps = sorted(data['episodes'], key=lambda e: e['date'], reverse=True)


def hms(sec):
    sec = int(round(sec))
    return f'{sec // 3600:d}:{sec % 3600 // 60:02d}:{sec % 60:02d}' if sec >= 3600 else f'{sec // 60:d}:{sec % 60:02d}'


def ep_title(e):
    return f"{e['category']}: {e['title']}"


def ep_html(e):
    items = ''.join(f'<li><a href="{escape(u)}">{escape(t)}</a></li>' for t, u in e['sources'])
    return (f"<p>{escape(e['summary'])}</p><p><strong>Źródła:</strong></p><ul>{items}</ul>"
            f"<p>Odcinek przygotowała sztuczna inteligencja, głos jest syntetyczny.</p>")


def cdata(s):
    return '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'


# ---------- feed.xml ----------
cats = ''
for main, sub in P['categories']:
    cats += f'    <itunes:category text="{escape(main)}"><itunes:category text="{escape(sub)}"/></itunes:category>\n'
owner = ''
if P.get('owner_email'):
    owner = (f"    <itunes:owner><itunes:name>{escape(P['owner_name'])}</itunes:name>"
             f"<itunes:email>{escape(P['owner_email'])}</itunes:email></itunes:owner>\n")
items = ''
for e in eps:
    d = datetime.fromisoformat(e['date'])
    url = BASE + e['file']
    items += f"""    <item>
      <title>{escape(ep_title(e))}</title>
      <description>{cdata(ep_html(e))}</description>
      <content:encoded>{cdata(ep_html(e))}</content:encoded>
      <itunes:summary>{escape(e['summary'])}</itunes:summary>
      <enclosure url="{escape(url)}" length="{e['bytes']}" type="audio/mpeg"/>
      <guid isPermaLink="false">echo-tygodnia-{escape(e['id'])}</guid>
      <pubDate>{format_datetime(d)}</pubDate>
      <itunes:duration>{int(round(e['duration']))}</itunes:duration>
      <itunes:episode>{e['number']}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>false</itunes:explicit>
      <link>{escape(BASE)}#{escape(e['id'])}</link>
    </item>
"""
last = format_datetime(datetime.fromisoformat(eps[0]['date'])) if eps else ''
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(P['title'])}</title>
    <link>{escape(BASE)}</link>
    <atom:link href="{escape(BASE)}feed.xml" rel="self" type="application/rss+xml"/>
    <language>{P['language']}</language>
    <description>{escape(P['description'])}</description>
    <itunes:summary>{escape(P['description'])}</itunes:summary>
    <itunes:author>{escape(P['author'])}</itunes:author>
{owner}    <itunes:image href="{escape(BASE + P['cover'])}"/>
    <image><url>{escape(BASE + P['cover'])}</url><title>{escape(P['title'])}</title><link>{escape(BASE)}</link></image>
{cats}    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <lastBuildDate>{last}</lastBuildDate>
{items}  </channel>
</rss>
"""
open(os.path.join(ROOT, 'feed.xml'), 'w', encoding='utf-8').write(feed)

# ---------- index.html ----------
MONTHS = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia',
          'września', 'października', 'listopada', 'grudnia']
cards = ''
for e in eps:
    d = datetime.fromisoformat(e['date'])
    src = ''.join(f'<li><a href="{escape(u)}" rel="noopener">{escape(t)}</a></li>' for t, u in e['sources'])
    cards += f"""<article id="{escape(e['id'])}">
  <p class="meta"><span class="tag">{escape(e['category'])}</span> {d.day} {MONTHS[d.month - 1]} {d.year} · {hms(e['duration'])}</p>
  <h2>{escape(e['title'])}</h2>
  <p>{escape(e['summary'])}</p>
  <audio controls preload="none" src="{escape(e['file'])}"></audio>
  <details><summary>Źródła</summary><ul>{src}</ul></details>
</article>
"""
page = f"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(P['title'])} – podcast</title>
<meta name="description" content="{escape(P['description'])}">
<link rel="alternate" type="application/rss+xml" title="{escape(P['title'])}" href="feed.xml">
<link rel="icon" href="avatar.jpg">
<style>
@font-face{{font-family:Barlow;font-weight:500;src:url(fonty/b500.woff2) format('woff2')}}
@font-face{{font-family:Barlow;font-weight:500;src:url(fonty/b500x.woff2) format('woff2');unicode-range:U+0100-024F}}
@font-face{{font-family:Barlow;font-weight:800;src:url(fonty/b800.woff2) format('woff2')}}
@font-face{{font-family:Barlow;font-weight:800;src:url(fonty/b800x.woff2) format('woff2');unicode-range:U+0100-024F}}
:root{{--bg:#0F1B2D;--card:#15263F;--lime:#C8F25A;--text:#F4F1EA;--muted:#A9B4C6;--coral:#FF6B57}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:500 18px/1.5 Barlow,system-ui,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:40px 20px 80px}}
header{{display:flex;gap:28px;align-items:center;flex-wrap:wrap;margin-bottom:40px}}
header img{{width:200px;height:200px;border-radius:16px}}
h1{{font-weight:800;font-size:56px;line-height:1;margin:0 0 12px}} h1 span{{color:var(--lime)}}
header p{{margin:0 0 14px;color:var(--muted);max-width:480px}}
.rss{{display:inline-block;background:var(--lime);color:var(--bg);font-weight:800;padding:8px 16px;border-radius:10px;text-decoration:none}}
article{{background:var(--card);border-radius:16px;padding:22px 24px;margin:0 0 18px}}
article h2{{font-weight:800;font-size:28px;line-height:1.15;margin:4px 0 8px}}
.meta{{margin:0;color:var(--muted);font-size:15px}}
.tag{{background:var(--coral);color:var(--bg);font-weight:800;border-radius:6px;padding:2px 8px;margin-right:6px}}
audio{{width:100%;margin:8px 0}}
details{{color:var(--muted);font-size:15px}} summary{{cursor:pointer}}
a{{color:var(--lime)}}
footer{{color:var(--muted);font-size:14px;margin-top:40px}}
</style>
</head>
<body>
<main>
<header>
  <img src="cover.jpg" alt="Okładka podcastu Echo Tygodnia">
  <div>
    <h1><span>Echo</span> Tygodnia</h1>
    <p>{escape(P['description'])}</p>
    <a class="rss" href="feed.xml">Kanał RSS</a>
  </div>
</header>
{cards}<footer>Odcinki przygotowuje sztuczna inteligencja, głos jest syntetyczny.</footer>
</main>
</body>
</html>
"""
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print(f'feed.xml + index.html: {len(eps)} odcinków')

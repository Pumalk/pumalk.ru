#!/usr/bin/env python3
"""Generate a public-ready copy locally; never publishes or uploads."""
import argparse
import html
import json
from pathlib import Path
import shutil
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('base_url', help='Public HTTPS site root, including an optional repository path')
parser.add_argument('--ready', action='store_true', help='Confirm the legal texts and public content have been reviewed')
args = parser.parse_args()
p = urlsplit(args.base_url)
if not args.ready:
    parser.error('Review documents and replace placeholders before passing --ready.')
if p.scheme != 'https' or not p.hostname or p.username or p.password or p.query or p.fragment:
    parser.error('Provide a plain public HTTPS URL with no credentials, query or fragment.')
if not p.hostname.isascii() or p.hostname in ('localhost','example.com') or any(c in args.base_url for c in ('<','>','"',' ',chr(10),chr(92))):
    parser.error('Provide an actual ASCII HTTPS deployment URL.')
source = Path(__file__).resolve().parents[1]
dist = source / 'dist'
if dist.exists():
    parser.error('dist already exists; move it before building again.')
base = args.base_url.rstrip('/') + '/'
dist.mkdir()
for name in ('assets','docs'):
    shutil.copytree(source/name, dist/name)
for name in ('index.html','.nojekyll'):
    shutil.copy2(source/name,dist/name)
pages = ['', 'docs/privacy.html','docs/consent.html','docs/cookies.html','docs/terms.html']
for suffix in pages:
    path = dist / (suffix or 'index.html')
    url = html.escape(base+suffix, quote=True)
    metadata = f'<link rel="canonical" href="{url}">'
    if not suffix:
        site = json.dumps({'@context':'https://schema.org','@type':'WebSite','name':'pumalk','url':base,'inLanguage':'ru'},ensure_ascii=False)
        site = site.replace('<',chr(92)+'u003c')
        image = html.escape(base+'assets/social.png',quote=True)
        metadata += f'\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{image}">\n<meta property="og:image:alt" content="pumalk — разработка сайтов">\n<script type="application/ld+json">{site}</script>'
    src = path.read_text(encoding='utf-8')
    path.write_text(src.replace('<meta name="robots" content="noindex, nofollow">',f'<meta name="robots" content="index, follow">\n{metadata}'),encoding='utf-8')
(dist/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n',encoding='utf-8')
(dist/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+escape(base+page)+'</loc></url>\n' for page in pages)+'</urlset>\n',encoding='utf-8')
print('Prepared local dist/; no deployment performed.')

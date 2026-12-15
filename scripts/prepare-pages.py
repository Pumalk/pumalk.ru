#!/usr/bin/env python3
"""Build a public release into dist/ without deploying, with explicit launch approval."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('base_url', help='Official HTTPS deployment address, including any path prefix')
parser.add_argument('--ready', action='store_true', help='Confirm the actual deployment and review are authorized')
args = parser.parse_args()
p = urlsplit(args.base_url)
if not args.ready:
    parser.error('Review and approve the public deployment before passing --ready.')
if p.scheme != 'https' or not p.hostname or p.username or p.password or p.query or p.fragment:
    parser.error('Provide a plain public HTTPS URL with no credentials, query or fragment.')
if not p.hostname.isascii() or p.hostname in ('localhost','example.com') or p.hostname.endswith('.github.io') or any(c in args.base_url for c in ('<','>','"',' ',chr(10),chr(92))):
    parser.error('Provide the official HTTPS address, not the GitHub Pages preview.')
if not re.fullmatch(r'[A-Za-z0-9:/._%~\-]+', args.base_url):
    parser.error('Use a normalized ASCII URL with no unsafe characters.')
source = Path(__file__).resolve().parents[1]
dist = source / 'dist'
if dist.exists():
    parser.error('dist already exists; move it before building again.')
base = args.base_url.rstrip('/') + '/'
tag = '<meta name="robots" content="noindex, nofollow">'
home = (source/'index.html').read_text(encoding='utf-8')
if home.count(tag) != 1 or any(x in home for x in ('rel="canonical"', 'property="og:url"', 'application/ld+json')):
    parser.error('Unexpected SEO metadata on source homepage.')
demo = source/'demo-cafe.html'
if tag not in demo.read_text(encoding='utf-8'):
    parser.error('The fictional cafe demo must be marked noindex.')
for pth in (source/'docs').glob('*.html'):
    if tag not in pth.read_text(encoding='utf-8'):
        parser.error('Public build expects draft documents marked noindex.')
meta_url = html.escape(base, quote=True)
meta_img = html.escape(base+'assets/social.png', quote=True)
business = {'@type':'Person','@id':base+'#pumalk','name':'pumalk','url':base}
schema = {
    '@context':'https://schema.org','@graph':[
        business,
        {'@type':'WebSite','@id':base+'#website','url':base,'name':'pumalk','inLanguage':'ru','publisher':{'@id':business['@id']}},
        {'@type':'Service','@id':base+'#cafe-service','name':'Разработка сайтов для кафе и ресторанов',
         'description':'Мобильное меню с ценами, часы работы, маршрут и звонок.',
         'areaServed':{'@type':'City','name':'Улан-Удэ'},'url':base+'#cafe','provider':{'@id':business['@id']}},
        {'@type':'Service','@id':base+'#landing-service','name':'Разработка лендингов с формой заявки',
         'description':'Адаптивные лендинги с коротким брифом для заявок.',
         'url':base+'#offer','provider':{'@id':business['@id']}},
        {'@type':'ItemList','@id':base+'#portfolio','name':'Портфолио pumalk','itemListElement':[
            {'@type':'ListItem','position':1,'name':'Vibe Travel 03','url':'https://pumalk.github.io/vibe-travel-03/'},
            {'@type':'ListItem','position':2,'name':'Природный код Байкала','url':'https://pumalk.github.io/baikal_code/'},
        ]},
    ]
}
json_ld=json.dumps(schema,ensure_ascii=False).replace('<',chr(92)+'u003c')
metadata = f'''<meta name="robots" content="index, follow">
  <link rel="canonical" href="{meta_url}">
  <meta property="og:url" content="{meta_url}">
  <meta property="og:image" content="{meta_img}">
  <meta property="og:image:alt" content="pumalk — разработка сайтов">
  <script type="application/ld+json">{json_ld}</script>'''
dist.mkdir()
for name in ('assets','docs'):
    shutil.copytree(source/name, dist/name)
shutil.copy2(source/'.nojekyll',dist/'.nojekyll')
shutil.copy2(demo, dist/demo.name)
(dist/'index.html').write_text(home.replace(tag,metadata,1),encoding='utf-8')
for file, template, url in [('robots.txt','robots.template.txt',base),('sitemap.xml','sitemap.template.xml',escape(base))]:
    text=(source/'seo'/template).read_text(encoding='utf-8')
    assert text.count('@@SITE_URL@@')==1
    (dist/file).write_text(text.replace('@@SITE_URL@@',url),encoding='utf-8')
print('Prepared dist/ for the supplied official URL. Nothing was deployed.')

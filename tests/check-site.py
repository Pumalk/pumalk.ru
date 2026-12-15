from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1]
portfolio_links = {
    'https://pumalk.github.io/vibe-travel-03/', 'https://github.com/Pumalk/vibe-travel-03',
    'https://pumalk.github.io/baikal_code/', 'https://github.com/Pumalk/baikal_code',
}
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

for file in [root/'index.html', root/'demo-cafe.html', *sorted((root/'docs').glob('*.html'))]:
    page = Page()
    page.feed(file.read_text())
    ids = [a['id'] for _,a in page.tags if 'id' in a]
    assert len(set(ids)) == len(ids), file
    assert sum(t=='h1' for t,_ in page.tags) == 1, file
    assert any(a.get('name')=='robots' and 'noindex' in a.get('content','') for _,a in page.tags)
    for tag,a in page.tags:
        for key in ('href','src'):
            if key not in a:
                continue
            link = urlsplit(a[key])
            if link.scheme == 'mailto':
                assert tag == 'a' and key == 'href' and file.name == 'index.html', (file, a[key])
                assert link.path == 'lebedevkirill290@mail.ru', (file, a[key])
                continue
            if link.scheme or link.netloc:
                assert tag == 'a' and key == 'href' and file.name == 'index.html' and a[key] in portfolio_links, (file, a[key])
                continue
            if link.path:
                assert (file.parent/unquote(link.path)).is_file(), (file,a[key])
            if not link.path and link.fragment:
                assert link.fragment in ids, (file,a[key])
        if tag=='form':
            assert not any(attr in a for attr in ('action','method')), file
        if tag=='fieldset':
            assert 'disabled' in a, file
        if tag=='input' and a.get('type')=='checkbox':
            assert 'checked' not in a, file

locs = [e.text for e in ET.parse(root/'seo/sitemap.template.xml').getroot().iter() if e.tag.endswith('}loc')]
assert locs == ['@@SITE_URL@@']
assert 'Sitemap:' not in (root/'robots.txt').read_text()
assert 'Sitemap: @@SITE_URL@@sitemap.xml' in (root/'seo/robots.template.txt').read_text()
for file in [root/'index.html', root/'demo-cafe.html', *root.glob('assets/*.js'), *root.glob('docs/*.html')]:
    content = file.read_text()
    assert not re.search(r'[0-9]{7,}:[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN .*PRIVATE KEY-----',content)
demo = (root/'demo-cafe.html').read_text()
assert demo.count('class="price"') == 6
assert demo.count('<details>') == 2
assert 'tel:' not in demo and '<form' not in demo and '<script' not in demo
assert 'href="demo-cafe.html"' in (root/'index.html').read_text()
print('HTML structure, local links, inactive form, draft indexing and sitemap validated.')

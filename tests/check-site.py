from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

for file in [root/'index.html', *sorted((root/'docs').glob('*.html'))]:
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
            assert not link.scheme and not link.netloc, (file,a[key])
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

locs = [e.text for e in ET.parse(root/'sitemap.xml').getroot().iter() if e.tag.endswith('}loc')]
assert len(locs) == 5
for loc in locs:
    path = urlsplit(loc).path.lstrip('/') or 'index.html'
    assert (root/path).is_file()
for file in [root/'index.html', *root.glob('assets/*.js'), *root.glob('docs/*.html')]:
    content = file.read_text()
    assert not re.search(r'[0-9]{7,}:[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN .*PRIVATE KEY-----',content)
print('HTML structure, local links, inactive form, draft indexing and sitemap validated.')

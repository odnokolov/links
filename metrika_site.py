"""Install the optional counter on canonical pages, excluding redirects."""
from pathlib import Path
from hashlib import sha256
import re

def install(links, base):
    counter = Path('site/metrika-id.txt').read_text().strip()
    if counter and not re.fullmatch('[1-9][0-9]{0,14}', counter):
        raise ValueError('Expected a numeric Metrika counter ID')
    asset = 'assets/metrika.js'
    version = sha256(Path('dist', asset).read_bytes()).hexdigest()[:12]
    for url in links:
        route = url.removeprefix(base)
        page = Path('dist', route, 'index.html')
        source = page.read_text()
        html = re.sub(r'<script defer data-ym-id="\d+" src="[^"]*assets/metrika.js[^"]*"></script>', '', source)
        if counter:
            src = '../' * route.count('/') + asset + '?v=' + version
            tag = f'<script defer data-ym-id="{counter}" src="{src}"></script>'
            assert html.count('</head>') == 1, page
            html = html.replace('</head>', tag + '</head>')
        if html != source:
            page.write_text(html)

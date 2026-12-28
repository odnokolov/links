"""Run after build.py to validate the public output without network access."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from xml.etree import ElementTree
import json,re
base='https://odnokolov.com/'
root=Path('dist')
pages={base+str(p.relative_to(root))[:-10]:p for p in root.rglob('index.html')}
locs=[n.text for n in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
aliases=json.loads(Path('site/short.json').read_text())
redirects={base+k+'/':urljoin(base,v) for k,v in aliases.items()}
for key in [*aliases,'links']:
    assert (root/'qr'/(key+'.png')).read_bytes().startswith(b'\x89PNG')
assert sorted(set(pages)-set(redirects))==sorted(locs),set(pages)^set(locs)
assert base+'sitemap.xml' in (root/'robots.txt').read_text()
class Parser(HTMLParser):
    def handle_starttag(self,t,a):
        tags.append((t,dict(a)))
refs=[]
ids={}
for url,p in pages.items():
    text=p.read_text()
    assert 'odnokolov.github.io' not in text
    tags=[]
    Parser().feed(text)
    assert sum(t=='h1' for t,a in tags)==1,p
    if url in redirects:
        target=redirects[url]
        assert any(a.get('name')=='robots' and a.get('content')=='noindex' for t,a in tags)
        assert any(a.get('http-equiv')=='refresh' and urljoin(url,a['content'].split('url=')[1])==target for t,a in tags)
        assert any(t=='a' and urljoin(url,a['href'])==target for t,a in tags)
        assert not target.startswith(base) or target in locs
        continue
    assert [a['href'] for t,a in tags if a.get('rel')=='canonical']==[url],p
    assert [a['content'] for t,a in tags if a.get('property')=='og:url']==[url],p
    assert any(a.get('name')=='description' and a.get('content') for t,a in tags)
    schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',text,re.S)[1])
    assert schema['url']==url
    ids[url]={a['id'] for t,a in tags if 'id' in a}
    for t,a in tags:
        for k in ['href','src','poster']:
            if k in a:refs.append((url,urljoin(url,a[k])))
        if a.get('property')=='og:image': refs.append((url,a['content']))
for src,ref in refs:
    if ref.startswith(base):
        dest=ref.split('#')[0].split('?')[0]
        if dest in pages:
            if '#' in ref:assert urlsplit(ref).fragment in ids[dest],(src,ref)
        else: assert (root/dest[len(base):]).is_file(),(src,ref)
for e in json.loads(Path('episodes.json').read_text()):
    if not e['id']:continue
    body=pages[base+'podcasts/'+e['slug']+'/'].read_text()
    assert 'embed/'+e['id'] in body
    assert ('music.yandex.ru' in body.split('</head>')[1])==(e['slug']=='khovanskiy')
    hrs,mins,secs=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',e['duration']).groups('0')
    duration=int(hrs)*3600+int(mins)*60+int(secs)
    for stamp,_ in e['chapters']:
        stamp_sec=sum(int(n)*60**i for i,n in enumerate(reversed(stamp.split(':'))))
        assert stamp_sec<duration and f'&amp;t={stamp_sec}s"' in body,(e['slug'],stamp)
print(len(pages),'pages;',len(refs),'references;',sum(ref.startswith(base) for _,ref in refs),'local references verified')

# Every published answer must remain addressable from the knowledge index.
knowledge = pages[base+'knowledge/'].read_text()
expected = [f"../podcasts/{e['slug']}/#part-{i}"
            for e in json.loads(Path('episodes.json').read_text()) if e['id']
            for i in range(1,len(e['qa'])//2+1)]
assert sorted(re.findall(r'href="(\.\./podcasts/[^"]+/#part-\d+)"',knowledge)) == sorted(expected)
for url in locs:
    assert not re.search(r'<meta[^>]+noindex',pages[url].read_text(),re.I),url
print(len(expected),'knowledge links verified;',len(locs),'canonical URLs')
from urllib.robotparser import RobotFileParser
policy = RobotFileParser()
policy.parse((root/'robots.txt').read_text().splitlines())
for bot in ('Googlebot','YandexBot','Bingbot','OAI-SearchBot','ChatGPT-User','PerplexityBot'):
    for address in locs:
        assert policy.can_fetch(bot,address),(bot,address)
print('robots.txt allows search access to all sitemap pages')

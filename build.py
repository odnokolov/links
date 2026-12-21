"""Rebuild static podcast pages from the editorial catalogue (Python 3)."""
from pathlib import Path
import json,re,html
from datetime import datetime
h=html.escape
root=Path('dist/podcasts')
base='https://odnokolov.github.io/links/'
url=base+'podcasts/'
data=json.loads(Path('episodes.json').read_text())
assert len({x['slug'] for x in data})==len(data)
def thumb(x):
    return 'https://i.ytimg.com/vi/'+x['id']+'/maxresdefault.jpg' if x['id'] else url+x['slug']+'/sumo.webp'
def label(x):
    if not x['id']: return 'Видео готовится'
    d=datetime.fromisoformat(x['date'].replace('Z','+00:00'))
    return d.strftime('%d.%m.%Y')+' · '+x['duration'][2:].replace('M',' мин ').replace('S',' с')
def card(x,p=''):
    pic=thumb(x) if x['id'] else p+x['slug']+'/sumo.webp'
    return f"""<a class="card" href="{p}{x['slug']}/"><img loading="lazy" src="{pic}" alt=""><small>{x['topic']} · {label(x)}</small><b>{h(x['title'])}</b>{h(x['guest'])}</a>"""
def page(path,title,desc,pic,body,schema):
    p='../' if path else ''
    dest=root/path
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'index.html').write_text(f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)} | Технологии в деле</title><link rel="canonical" href="{url+path}">
<meta name="description" content="{h(desc)}"><meta property="og:image" content="{pic}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{url+path}">
<link rel="icon" href="{p}../favicon.svg"><link rel="stylesheet" href="{p}style.css">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','&lt;')}</script></head>
<body><header><a href="{p}../"><i>▮▮▮</i> Технологии в деле</a><a href="{p or './'}">Все выпуски</a></header>
<main>{body}</main><footer><a href="{p}../">Илья Одноколов</a><a href="https://t.me/ilyaodnokolov">Telegram ↗</a></footer></body></html>""")
author=dict(name='Илья Одноколов',url=base,**{'@type':'Person'})
for x in data:
    slug=x['slug']
    assert re.fullmatch('[a-z0-9-]+',slug) and len(x['qa'])%2==0
    vid=x['id']
    title=h(x['title'])
    name=h(x['guest'])
    path=slug+'/'
    intro=h(x['intro'])
    schema={'@context':'https://schema.org','@type':'Article','headline':x['title'],'author':author,'description':x['intro'],'image':thumb(x),'url':url+path}
    if name!=author['name']:
        schema['mentions']={'@type':'Organization' if name.startswith('Команда') else 'Person','name':x['guest']}
    if vid:
        assert re.fullmatch('[a-zA-Z0-9_-]{11}',vid)
        watch='https://www.youtube.com/watch?v='+vid
        embed='https://www.youtube-nocookie.com/embed/'+vid
        schema['video']={'@type':'VideoObject','name':x['title'],'thumbnailUrl':thumb(x),'uploadDate':x['date'],'duration':x['duration'],'embedUrl':embed,'description':x['intro']}
        media=f'<iframe title="{title}" src="{embed}" allow="fullscreen; picture-in-picture; encrypted-media" allowfullscreen></iframe>'
        action=f'<a class="btn" href="{watch}">▶ Смотреть на YouTube</a>'
        if slug=='khovanskiy':
            action=f'<div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px"><a class="btn" href="https://youtu.be/{vid}">▶ Смотреть видео</a><a href="#story">Читать разбор ↓</a></div>'
    else:
        assert (root/path/'sumo.webp').is_file()
        media='<img src="sumo.webp" alt="Иллюстрация к выпуску о робосумо. Синий и чёрный роботы на ринге">'
        action='<a class="btn" href="#story">Читать разбор ↓</a>'
    body=f"""<section class="hero"><div><small>{x['topic']} · {label(x)}</small><h1>{title}</h1><strong>{name}</strong><p>{intro}</p>{action}</div>{media}</section>"""
    article=''
    moments=x.get('moments',['']*(len(x['qa'])//2))
    assert len(moments)*2==len(x['qa'])
    for i,(q,a) in enumerate(zip(x['qa'][::2],x['qa'][1::2])):
        article+=f'<section id="part-{i+1}"><h2>{h(q)}</h2>'
        article+=''.join(f'<p>{h(para)}</p>' for para in a.split('\n\n'))
        stamp=moments[i]
        if stamp and vid:
            assert stamp in dict(x['chapters']), (slug,stamp)
            m,s=map(int,stamp.split(':'))
            article+=f'<a class="moment" href="{watch}&amp;t={m*60+s}s">▶ {stamp} · Смотреть фрагмент</a>'
        article+='</section>'
    schema['inLanguage']='ru'
    schema['articleBody']='\n\n'.join(x['qa'])
    schema['mainEntityOfPage']=url+path
    if slug=='khovanskiy':
        article+='<p><a href="https://robofinist.ru/event/robot/view/id/7535">Наш с Антоном Кобаком проект Mech_Arm на первом «РобоФинисте» ↗</a></p>'
        article+='<a href="https://robofinist.ru/festival">Сайт фестиваля «РобоФинист» ↗</a>'
    aside=''
    if x['chapters'] and vid:
        aside='<aside><small>Главы на YouTube</small>'
        last=-1
        for stamp,text in x['chapters']:
            m,s=map(int,stamp.split(':'))
            sec=m*60+s
            assert sec>last and s<60
            last=sec
            aside+=f'<a href="{watch}&amp;t={sec}s"><time>{stamp}</time>{h(text)}</a>'
        aside+='</aside>'
    body+=f'<section id="story"><article>{article}</article>{aside}</section>'
    # Give readers an onward route by subject, then fall back to the same category.
    related={
        'khovanskiy':['robofinist','filippov','kobak'],
        'filippov':['khovanskiy','robofinist','what-is-a-robot'],
        'humanoid-robots':['china','podkapaev','what-is-a-robot'],
        'gaiduk':['podkapaev','sidorenko','vyborov'],
        'korolkov':['humanoid-robots','vyborov','kobak'],
        'kobak':['vyborov','sidorenko','balatskiy'],
        'vyborov':['sidorenko','kobak','gaiduk'],
        'china':['humanoid-robots','gaiduk','balatskiy'],
        'madcheese':['robofinist','khovanskiy','filippov'],
        'what-is-a-robot':['humanoid-robots','filippov','china'],
        'robofinist':['khovanskiy','madcheese','filippov'],
        'balatskiy':['podkapaev','vyborov','korolkov'],
        'sidorenko':['vyborov','kobak','gaiduk'],
        'podkapaev':['balatskiy','gaiduk','humanoid-robots']
    }.get(slug,[])
    other=sorted((y for y in data if y!=x),key=lambda y:related.index(y['slug']) if y['slug'] in related else 3+int(y['topic']!=x['topic']))
    body+='<h2>Смотрите также</h2><div class="grid">'+''.join(card(y,'../') for y in other[:3])+'</div>'
    page(path,x['title']+' — '+x['guest'],x['intro'],thumb(x),body,schema)
body='<small>Илья Одноколов / Видеоподкаст</small><h1>Технологии в деле</h1><p>Разговоры с инженерами, предпринимателями и преподавателями. Репортажи с заводов, выставок и соревнований.</p>'
for topic in dict.fromkeys(x['topic'] for x in data):
    body+=f'<section><h2>{topic}</h2><div class="grid">'+''.join(card(x) for x in data if x['topic']==topic)+'</div></section>'
page('','Все выпуски подкаста','Илья Одноколов о робототехнике, образовании и бизнесе. Видео, главы и разборы.',thumb(data[0]),body,{'@context':'https://schema.org','@type':'CollectionPage','name':'Технологии в деле','author':author,'url':url})
links=[base,base+'hypothesis-week/',url]+[url+x['slug']+'/' for x in data]
Path('dist/sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+u+'</loc></url>\n' for u in links)+'</urlset>')

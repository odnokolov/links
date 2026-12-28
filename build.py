"""Rebuild static podcast pages from the editorial catalogue (Python 3)."""
from pathlib import Path
from knowledge import build_knowledge, SECTIONS, GUIDE
from site_pages import generate, preview
import json,re,html
from datetime import datetime
h=html.escape
root=Path('dist/podcasts')
base='https://odnokolov.com/'
url=base+'podcasts/'
data=json.loads(Path('episodes.json').read_text())
assert len({x['slug'] for x in data})==len(data)
album='https://music.yandex.ru/album/45726570'
audio=f'<a class="audio" href="{album}">Подкаст на Яндекс Музыке ↗</a>'
photos={'khovanskiy':'assets/khovanskiy.jpg','china':'assets/china.jpg','korolkov':'hypothesis-week/assets/episode-still.jpg'}
def thumb(x):
    if x['slug'] in photos: return base+photos[x['slug']]
    return 'https://i.ytimg.com/vi/'+x['id']+'/maxresdefault.jpg' if x['id'] else url+x['slug']+'/sumo.webp'
def seconds(stamp):
    fields=list(map(int,stamp.split(':')))
    assert len(fields) in (2,3) and all(0<=v<60 for v in fields[1:])
    return sum(v*60**i for i,v in enumerate(reversed(fields)))
def label(x):
    if not x['id']: return 'Видео готовится'
    d=datetime.fromisoformat(x['date'].replace('Z','+00:00'))
    return d.strftime('%d.%m.%Y')+' · '+x['duration'][2:].replace('H',' ч ').replace('M',' мин ').replace('S',' с')
def card(x,p=''):
    pic=thumb(x) if x['id'] else p+x['slug']+'/sumo.webp'
    if pic.startswith(base): pic=p+'../'+pic[len(base):]
    return f"""<a class="card" href="{p}{x['slug']}/"><img loading="lazy" src="{pic}" alt=""><small>{x['topic']} · {label(x)}</small><b>{h(x['title'])}</b>{h(x['guest'])}</a>"""
topics=json.loads(Path('site/topics.json').read_text())
short=json.loads(Path('site/short.json').read_text())
def chips(prefix,slug=None):
    return '<nav class="chips" aria-label="Темы">'+''.join(
        f'<a href="{prefix}topics/{key}/">{h(t["title"])}</a>'
        for key,t in topics.items() if not slug or slug in t['episodes'])+'</nav>'

def page(path,title,desc,pic,body,schema,section='podcasts/'):
    route=section+path
    p='../'*route.count('/')
    dest=Path('dist')/route
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'index.html').write_text(f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)} | Технологии в деле</title><link rel="canonical" href="{base+route}">
<meta property="og:type" content="{'article' if schema.get('@type')=='Article' else 'website'}"><meta property="og:locale" content="ru_RU"><meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{h(desc)}"><meta property="og:image" content="{pic}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{base+route}">
<link rel="icon" href="{p}favicon.svg"><link rel="stylesheet" href="{p}podcasts/style.css">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','&lt;')}</script>{preview}</head>
<body><header><a href="{p}"><i>▮▮▮</i> Технологии в деле</a><a href="{p}podcasts/">Все выпуски</a></header>
<main>{body}</main><footer><a href="{p}">Илья Одноколов</a><a href="{p}knowledge/">База знаний</a><a href="{p}topics/">Темы</a><a href="{p}links/">Все ссылки</a></footer></body></html>""")
author={'@type':'Person','@id':base+'#person','name':'Илья Одноколов','url':base,'sameAs':['https://vc.ru/odnokolov','https://t.me/ilyaodnokolov','https://www.youtube.com/channel/UCBYttGIWOsYk2M9QT9qRi2g']}
series={'@type':'PodcastSeries','@id':url+'#series','name':'Технологии в деле','url':url,'author':author,'inLanguage':'ru','sameAs':[album]}
episodes=[]
for x in data:
    slug=x['slug']
    assert re.fullmatch('[a-z0-9-]+',slug) and len(x['qa'])%2==0
    vid=x['id']
    title=h(x['title'])
    name=h(x['guest'])
    path=slug+'/'
    intro=h(x['intro'])
    schema={'@context':'https://schema.org','@type':'Article','headline':x['title'],'author':author,'description':x['intro'],'image':thumb(x),'url':url+path}
    if x.get('participants'):
        schema['mentions']=[{'@type':'Person','name':n} for n in x['participants']]
    elif name!=author['name']:
        schema['mentions']={'@type':'Organization' if name.startswith('Команда') else 'Person','name':x['guest']}
    if vid:
        assert re.fullmatch('[a-zA-Z0-9_-]{11}',vid)
        watch='https://www.youtube.com/watch?v='+vid
        embed='https://www.youtube-nocookie.com/embed/'+vid
        schema['video']={'@type':'VideoObject','name':x['title'],'thumbnailUrl':thumb(x),'uploadDate':x['date'],'duration':x['duration'],'embedUrl':embed,'description':x['intro']}
        media=f'<iframe title="{title}" src="{embed}" allow="fullscreen; picture-in-picture; encrypted-media" allowfullscreen></iframe>'
        listen=audio if slug=='khovanskiy' else ''
        action=f'<div class="actions"><a class="btn" href="{watch}">▶ Смотреть на YouTube</a>{listen}<a href="#story">Читать разбор ↓</a></div>'
        episode={'@type':'PodcastEpisode','@id':url+path+'#episode','url':url+path,'name':x['title'],'datePublished':x['date'],'timeRequired':x['duration'],'partOfSeries':series,'description':x['intro'],'associatedMedia':schema['video']}
        schema['about']=episode
        episodes.append({'@type':'ListItem','position':len(episodes)+1,'url':url+path,'name':x['title']})
    else:
        assert (root/path/'sumo.webp').is_file()
        media='<img src="sumo.webp" alt="'+h(x.get('imageAlt',x['title']))+'">'
        action='<a class="btn" href="#story">Читать разбор ↓</a>'
    body=f"""<section class="hero"><div><small>{x['topic']} · {label(x)}</small><h1>{title}</h1><strong>{name}</strong><p>{intro}</p>{action}</div>{media}</section>"""
    body+=chips('../../',slug)
    body+='<details><summary>Вопросы выпуска</summary>'+''.join(
        f'<a class="listing" href="#part-{i}">{h(q)}</a>' for i,q in enumerate(x['qa'][::2],1))+'</details>'
    article=''
    moments=x.get('moments',['']*(len(x['qa'])//2))
    assert len(moments)*2==len(x['qa'])
    for i,(q,a) in enumerate(zip(x['qa'][::2],x['qa'][1::2])):
        article+=f'<section id="part-{i+1}"><h2>{h(q)}</h2>'
        article+=''.join(f'<p>{h(para)}</p>' for para in a.split('\n\n'))
        stamp=moments[i]
        if stamp and vid:
            assert stamp in dict(x['chapters']), (slug,stamp)
            sec=seconds(stamp)
            article+=f'<a class="moment" href="{watch}&amp;t={sec}s">▶ {stamp} · Смотреть фрагмент</a>'
        article+='</section>'
    schema['inLanguage']='ru'
    schema['articleBody']='\n\n'.join(x['qa'])
    schema['mainEntityOfPage']=url+path
    if slug=='khovanskiy':
        article+='<p><a href="https://robofinist.ru/event/robot/view/id/7535">Наш с Антоном Кобаком проект Mech_Arm на первом «РобоФинисте» ↗</a></p>'
        article+='<a href="https://robofinist.ru/festival">Сайт фестиваля «РобоФинист» ↗</a>'
    if slug=='korolkov':
        article+='<p><a href="../../hypothesis-week/">Практикум «Как проверить рабочую идею за неделю» →</a></p>'
    if x.get('sources'):
        article+='<h2>Запись эфира и материалы</h2>'
        for text,src in x['sources']:
            article+=f'<p><a href="{h(src)}">{h(text)} ↗</a></p>'
    aside=''
    if x['chapters'] and vid:
        aside='<aside><small>Главы на YouTube</small>'
        last=-1
        for stamp,text in x['chapters']:
            sec=seconds(stamp)
            assert sec>last
            last=sec
            aside+=f'<a href="{watch}&amp;t={sec}s"><time>{stamp}</time>{h(text)}</a>'
        aside+='</aside>'
    body+=f'<section id="story"><article>{article}</article>{aside}</section>'
    # Give readers an onward route by subject, then fall back to the same category.
    related={
        'robots-2026':['humanoid-robots','gaiduk','filippov'],
        'khovanskiy':['robofinist','filippov','kobak'],
        'filippov':['khovanskiy','robofinist','what-is-a-robot'],
        'humanoid-robots':['robots-2026','china','podkapaev'],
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
    if any(entry[0]==slug for entry in SECTIONS):
        body+=f'<section class="guide"><small>Практикум</small><h2><a href="../../knowledge/robot-shift/">{GUIDE} →</a></h2></section>'
    body+='<h2>Смотрите также</h2><div class="grid">'+''.join(card(y,'../') for y in other[:3])+'</div>'
    page(path,x['title']+' — '+x['guest'],x['intro'],thumb(x),body,schema)
body='<small>Илья Одноколов / Видеоподкаст</small><h1>Технологии в деле</h1><p>Разговоры с инженерами, предпринимателями и преподавателями. Репортажи с заводов, выставок и соревнований.</p>'
index=[{k:x.get(k) for k in ('slug','title','guest','topic','id','intro','qa','chapters','moments')} for x in data]
for e in index:
    e['tags']=[t['title'] for t in topics.values() if e['slug'] in t['episodes']]
publications=json.loads(Path('site/media.json').read_text())
payload=json.dumps(dict(items=index,media=publications),ensure_ascii=False).replace('<',r'\u003c')
body+=f"""<div class="actions">{audio}<a href="../knowledge/">База знаний →</a><a href="../topics/">Все темы →</a></div>
{chips('../')}
<div id="lookup" hidden><label for="search">Поиск по выпускам и публикациям</label>
<input type="search" id="search" placeholder="Например, гуманоиды или ИИ" autocomplete="off">
<p role="status" id="count"></p></div><div id="results"></div>
<script id="index" type="application/json">{payload}</script>
<script defer src="search.js"></script><div id="catalogue">"""
for topic in dict.fromkeys(x['topic'] for x in data):
    body+=f'<section><h2>{topic}</h2><div class="grid">'+''.join(card(x) for x in data if x['topic']==topic)+'</div></section>'
body+='</div>'
page('','Все выпуски подкаста','Илья Одноколов о робототехнике, образовании и бизнесе. Видео, главы и разборы.',thumb(data[0]),body,{'@context':'https://schema.org','@type':'CollectionPage','name':'Технологии в деле','author':author,'url':url,'about':series,'mainEntity':{'@type':'ItemList','itemListElement':episodes}})
generate(base,data,author,photos,series)
links=[base,base+'media/',base+'hypothesis-week/',url]+[url+x['slug']+'/' for x in data]
def collection(route,title,desc,content,items):
    links.append(base+route)
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':base+route,
            'mainEntity':{'@type':'ItemList','itemListElement':[
                {'@type':'ListItem','position':i,'url':dest} for i,dest in enumerate(items,1)]}}
    page(route,title,desc,base+'assets/ilya.jpg',f'<small>Илья Одноколов</small><h1>{h(title)}</h1><p>{h(desc)}</p>'+content,schema,'')

by_slug={e['slug']:e for e in data}
by_url={m['url']:m for m in publications}
def row(link,title,label):
    return f'<a class="listing" href="{h(link)}"><span>{h(title)}</span><em>{h(label)} ↗</em></a>'
overview=''
for key,t in topics.items():
    overview+=row(key+'/',t['title'],f"Выпусков · {len(t['episodes'])}")
    content='<a href="../">← Все темы</a><h2>Выпуски</h2><div class="grid">'
    for slug in t['episodes']:
        content+=card(by_slug[slug],'../../podcasts/')
    content+='</div><h2>Публикации и выступления</h2>'
    for link in t['media']:
        m=by_url[link]
        content+=row(link,m['title'],m['source'])
    collection('topics/'+key+'/',t['title'],t['desc'],content,[url+slug+'/' for slug in t['episodes']]+t['media'])
collection('topics/','Темы подкаста','Выпуски, статьи и выступления Ильи Одноколова по темам.',overview,[base+'topics/'+key+'/' for key in topics])

for key,target in short.items():
    assert re.fullmatch('[a-z0-9-]+',key)
    external=target.startswith('https://')
    assert external or base+target in links
    dest=Path('dist')/key
    dest.mkdir(exist_ok=True)
    href=h(target if external else '../'+target)
    canonical=h(target if external else base+target)
    local='' if external else f'''<script>if(location.protocol==='file:')location.replace("{href}index.html")</script>'''
    (dest/'index.html').write_text(f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<link rel="canonical" href="{canonical}">{local}<meta http-equiv="refresh" content="0;url={href}">
<title>Перейти · Технологии в деле</title><link rel="stylesheet" href="../podcasts/style.css"></head>
<body><main><h1>Технологии в деле</h1><a href="{href}">Перейти →</a></main></body></html>""")
links.append(base+'links/')
build_knowledge(data,base,author,page,links,seconds)
Path('dist/sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+u+'</loc></url>\n' for u in links)+'</urlset>')

# Local production sheet, excluded from the public Pages artifact.
names={'tg':'Telegram','yt':'YouTube','audio':'Яндекс Музыка','links':'Все площадки'}
sheet=[]
for key,target in [*short.items(),('links','links/')]:
    title=names.get(key) or by_slug[target.split('/')[1]]['title']
    sheet.append(f"""<a class="card" href="dist/qr/{key}.png" download="odnokolov-{key}.png">
<img style="aspect-ratio:1;max-width:210px;border-radius:0" src="dist/qr/{key}.png" alt="QR {key}">
<small>odnokolov.com/{key}/</small><b>{h(title)}</b>Скачать PNG ↓</a>""")
Path('QR.html').write_text(f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>QR · Технологии в деле</title>
<link rel="stylesheet" href="dist/podcasts/style.css"></head><body><main><h1>QR-коды выпусков и площадок</h1>
<p>Перед монтажом проверьте переход с телефона после публикации сайта. Сохраните белое поле вокруг кода.</p>
<div class="grid">{''.join(sheet)}</div></main></body></html>""")

from metrika_site import install
install(links, base)

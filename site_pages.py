"""Static profile and media archive. Templates and assets are self-contained."""
from pathlib import Path
from html import escape as h
import json
from hashlib import sha256

# Allow opening the generated HTML directly without a local web server.
preview = """<script>
if (location.protocol === 'file:') {
  document.addEventListener('DOMContentLoaded', () => {
    for (const link of document.links) {
      const url = new URL(link.href, location.href)
      if (url.protocol === 'file:' && url.pathname.endsWith('/')) {
        url.pathname += 'index.html'
        link.href = url.href
      }
    }
  })
}
</script>"""

def template(name,**values):
    s=Path('site',name+'.html').read_text()
    for key,value in values.items():
        s=s.replace('@'+key,str(value))
    return s

def generate(base,data,author,photos,series):
    media=json.loads(Path('site/media.json').read_text())
    assert len({m['url'] for m in media})==len(media)
    css_version=sha256(Path('dist/assets/main.css').read_bytes()).hexdigest()[:12]
    def write(path,title,description,body,schema):
        root='../' if path else './'
        nav=template('nav',root=root)
        if path: nav+='</header>'
        footer=template('footer',root=root)
        dest=Path('dist',path)
        dest.mkdir(exist_ok=True)
        schema['@context']='https://schema.org'
        schema['url']=base+path
        payload=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
        (dest/'index.html').write_text(f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)}</title><meta name="description" content="{h(description)}">
<link rel="canonical" href="{base+path}"><meta property="og:url" content="{base+path}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(description)}">
<meta property="og:image" content="{base}assets/ilya.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.svg"><link rel="stylesheet" href="{root}assets/main.css?v={css_version}">
<script type="application/ld+json">{payload}</script><script defer src="{root}assets/main.js"></script>{preview}</head>
<body class="{'archive' if path else 'homepage'}">{nav}{body}{footer}</body></html>""")

    cards=[]
    for slug,pic in photos.items():
        x=next(e for e in data if e['slug']==slug)
        duration=x['duration'][2:-1].split('M')
        cards.append(f"""<a class="card" href="podcasts/{slug}/"><span class="thumb">
<img loading="lazy" src="{pic}" alt=""><span class="play"></span><span class="time">{duration[0]}:{duration[1].zfill(2)}</span></span>
<span class="meta">{h(x['guest'])} · {h(x['topic'])}</span><strong>{h(x['title'])}</strong></a>""")
    selected=[]
    for title,topic in [('Купить робота недостаточно','Внедрение роботов'),('Большие перемены','Гуманоиды'),('Видение цифровых двойников','Цифровые двойники')]:
        e=next(row for row in media if row['title'].startswith(title))
        selected.append(f"""<a class="entry" href="{h(e['url'])}"><small>{topic}</small><div><b>{h(e['title'])}</b><span>{h(e['source'])} · {e['date']}</span></div><i class="arrow">↗</i></a>""")
    short=json.loads(Path('site/short.json').read_text())
    channels=[]
    icons=[]
    profiles=[]
    for name,key,image,subtitle in json.loads(Path('site/social.json').read_text()):
        url=short.get(key,key)
        assert url.startswith('https://') and url not in profiles
        profiles.append(url)
        label=h(name)
        icons.append(f'<a href="{h(url)}" title="{label}" aria-label="{label}"><img src="{image}" width="32" height="32" alt=""></a>')
        star='*' if name=='Instagram' else ''
        channels.append(f'<a href="{h(url)}"><img src="../{image}" width="38" height="38" alt=""><span>{label}{star}<small>{h(subtitle)}</small></span><i aria-hidden="true">↗</i></a>')
    write('links/','Илья Одноколов — все соцсети и выпуски подкаста','Где смотреть и слушать «Технологии в деле», читать статьи и следить за новыми выпусками.',
          template('links',channels=''.join(channels)),{'@type':'CollectionPage','mainEntity':{'@type':'ItemList','itemListElement':[
              {'@type':'ListItem','position':i,'url':url} for i,url in enumerate([base+'podcasts/',*profiles,base+'media/'],1)]}})
    home=template('home',icons=''.join(icons),count=len(data),total=len(media),cards=''.join(cards),selected=''.join(selected))
    person=dict(author,image=base+'assets/ilya.jpg',knowsAbout=['Промышленная робототехника','Искусственный интеллект','Цифровые двойники'])
    write('','Илья Одноколов — робототехника и искусственный интеллект','Илья Одноколов о внедрении роботов на производстве. Подкаст «Технологии в деле», авторские статьи и выступления.',home,{'@type':'ProfilePage','mainEntity':person,'about':series})
    years=''.join(f'<option>{y}</option>' for y in sorted({m['date'][-4:] for m in media},reverse=True))
    cats='<button value="">Все</button>'+''.join(f'<button value="{c}">{c}</button>' for c in ['Статьи','Исследования','Эфиры','Мероприятия','В СМИ'])
    entries=[]
    for m in media:
        assert m['url'].startswith('https://')
        role=' · '.join(filter(None,[m['category'],m['role']]))
        entries.append(f"""<a class="entry" data-year="{m['date'][-4:]}" data-category="{h(m['category'])}" href="{h(m['url'])}" target="_blank" rel="noopener noreferrer">
<small><strong>{h(m['source'])}</strong> {h(m['date'])}</small>
<div><b>{h(m['title'])}</b><span>{h(role)}</span></div><i class="arrow">↗</i></a>""")
    archive=template('media',years=years,cats=cats,entries='\n'.join(entries))
    write('media/','Публикации и выступления — Илья Одноколов','Авторские статьи, исследования, конференции и комментарии Ильи Одноколова в СМИ о робототехнике, ИИ и промышленности.',archive,{'@type':'CollectionPage','name':'Публикации и выступления','about':author})
    Path('dist/robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n')

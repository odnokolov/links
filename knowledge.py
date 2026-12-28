"""Static reader index, plus editorial guides linked to the episode catalogue."""
from html import escape as h
from pathlib import Path

GUIDE = 'Как проверить складского робота за одну смену?'
PATH = 'knowledge/robot-shift/'
SECTIONS = [
    ('robots-2026', '17:01', 'Где прерывается доставка?',
     'Допустим, робот выполняет восемь независимых действий. Каждое получается с первой попытки в 95 случаях из 100. Георгий Клушин предложил перемножить эти вероятности. Получится 0,95⁸ ≈ 66%. Пример показывает, как часто вся цепочка пройдёт без повтора при таких условиях. Для прогноза по конкретному складу нужны замеры.',
     'В журнале отметьте, на каком шаге возникла ошибка и что было дальше. Робот сам поправил захват, оператор переставил коробку или доставка сорвалась? Сохраните все три исхода отдельно.'),
    ('humanoid-robots', '17:37', 'Что менять по ходу смены?',
     'Сначала дайте роботу обычное задание. Затем в пределах согласованных условий испытания сдвиньте коробку на полке. В следующем задании займите место выгрузки. Меняйте по одному условию, чтобы понять причину задержки.',
     'Для каждой заявки запишите время выдачи, время доставки, количество повторных попыток и вмешательств. Если оператор дал новую команду, это всё ещё одна заявка. Иначе повторные попытки исказят результат.'),
    ('podkapaev', '08:42', 'Кто подтверждает результат?',
     'В разговоре с Данаром Подкапаевым обсуждали робота-обходчика. Проверка заканчивается, когда сотрудник получил показание и понимает, к какой точке оно относится. Этот же принцип можно перенести на склад.',
     'До старта договоритесь с принимающим сотрудником, как он подтвердит правильность груза, место и время доставки. Если робот положил коробку рядом с нужным лотком, в отчёте должна остаться причина отказа в приёмке.')
]


def build_knowledge(data, base, author, page, links, seconds):
    by_slug = {e['slug']: e for e in data}
    desc = 'Как измерить долю доставок без помощи оператора, учесть повторы и посчитать стоимость принятой доставки.'
    article = ['<article><a href="../">← База знаний</a>', f'<h1>{GUIDE}</h1>',
               '<small>Илья Одноколов · Практикум</small>',
               '<p>Выберите один маршрут от полки до лотка. За смену посчитайте, сколько заявок склад принял без помощи оператора и сколько стоила каждая принятая доставка. Одной смены хватит для первой проверки на этом маршруте. Для оценки сезонных нагрузок испытание придётся повторить.</p>']
    refs = []
    for slug, stamp, title, first, second in SECTIONS:
        e = by_slug[slug]
        part = e['moments'].index(stamp) + 1
        ref = f'podcasts/{slug}/#part-{part}'
        refs.append(base + ref)
        article.append(f'<section><h2>{title}</h2><p>{first}</p><p>{second}</p>'
                       f'<a href="../../{ref}">{h(e["title"])}</a> · '
                       f'<a class="moment" href="https://www.youtube.com/watch?v={e["id"]}&amp;t={seconds(stamp)}s">▶ {stamp}</a></section>')
    article.append('''<h2>Как прочитать отчёт за смену?</h2>
<p>Условный пример. Из 100 заявок склад принял 90 доставок. В 12 из них помог оператор. Остальные 10 заявок остались невыполненными. За смену на работу робота и команды потратили 9 000 ₽.</p>
<ul><li>Склад принял 90 из 100 доставок, то есть 90%.</li>
<li>Без помощи человека завершены 90 − 12 = 78 заявок из 100, то есть 78%.</li>
<li>Одна принятая доставка обошлась в 9 000 ₽ / 90 = 100 ₽. В сумму вошли затраты и на неудачные попытки.</li></ul>
<p>Если нужна работа без оператора, сравните 78% с порогом, о котором договорились до испытания. Для сравнения с колёсной платформой сохраните тот же маршрут, набор заявок и правила учёта затрат.</p>
<a class="btn" href="../">Другие вопросы о роботах →</a></article>''')
    pic = base+'assets/ilya.jpg'
    page(PATH, GUIDE, desc, pic, '<div id="story">'+''.join(article)+'</div>',
         {'@context':'https://schema.org','@type':'Article','headline':GUIDE,'url':base+PATH,
          'description':desc,'inLanguage':'ru','author':author,'citation':refs,'image':pic}, '')
    links.extend([base+'knowledge/', base+PATH])
    groups = {}
    items = []
    for e in data:
        if not e['id']:
            continue
        group = groups.setdefault(e['topic'], [])
        for i, question in enumerate(e['qa'][::2], 1):
            ref = f"podcasts/{e['slug']}/#part-{i}"
            items.append({'@type':'ListItem','position':len(items)+1,'name':question,'url':base+ref})
            guest = e['guest']
            group.append(f'<a class="listing" data-topic="{h(e['topic'])}" href="../{ref}"><span>{h(question)}</span><em>{h(guest)} ↗</em></a>')
    body = f'''<small>Технологии в деле · {len(items)} вопросов</small><h1>База знаний</h1>
    <section class="guide"><small>Практикум · Роботизация склада</small>
    <h2><a href="robot-shift/">{GUIDE} →</a></h2><p>{desc}</p></section>
    <div id="lookup" hidden><label for="search">Поиск по вопросам и участникам</label>
    <input id="search" type="search" placeholder="Например, вентилятор или Филиппов">
    <p id="count" role="status"></p></div>
    <nav class="chips" aria-label="Разделы базы знаний">'''
    body += ''.join(f'<a href="#group-{i}">{h(t)}</a>' for i,t in enumerate(groups))+'</nav>'
    for i,(topic,rows) in enumerate(groups.items()):
        body += f'<section class="questions" id="group-{i}"><h2>{h(topic)}</h2>{"".join(rows)}</section>'
    body += '<script defer src="filter.js"></script>'
    page('knowledge/', 'База знаний', 'Вопросы о робототехнике, образовании и бизнесе. Ответы с примерами и фрагментами выпусков «Технологии в деле».', pic, body,
         {'@context':'https://schema.org','@type':'CollectionPage','name':'База знаний','url':base+'knowledge/',
          'mainEntity':{'@type':'ItemList','itemListElement':items}}, '')

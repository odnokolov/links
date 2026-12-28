(() => {
  const $ = id => document.getElementById(id)
  const {items,media} = JSON.parse($('index').textContent)
  const input = $('search')
  const results = $('results')
  const words = s => s.toLowerCase().replaceAll('ё','е').match(/[а-яa-z0-9]+/g) || []
  const stem = w => w.length < 5 ? w : w.replace(/(ическими|ических|ический|ными|ного|ных|ный|ные|ной|ная|ое|ую|ам|ом|ов|ах|ые|ий|ая|ы|и|а|у|е|я)$/,'')
  function el(parent,tag,text,href){
    const node=document.createElement(tag)
    node.textContent=text
    if(href) node.href=href
    parent.append(node)
    return node
  }
  function search(){
    const query=words(input.value).map(stem)
    const terms=query.includes('гуманоид') ? query.filter(q=>q!=='робот') : query
    const match=s=>{
      const tokens=words(s)
      return terms.every(q=>tokens.some(w=>q.length<3?w===q:w.startsWith(q)))
    }
    results.replaceChildren()
    $('catalogue').hidden=!!terms.length
    $('count').textContent=''
    if(!terms.length)return
    let n=0, clips=0
    const hits=items.map(e=>{
      const parts=[], chapters=e.chapters.filter(([time,title])=>match(title))
      for(let i=0;i<e.qa.length;i+=2){
        if(match(e.qa[i]+' '+e.qa[i+1]))parts.push(i/2)
      }
      const main=match([e.title,e.guest,e.topic,e.intro,...e.tags].join(' '))
      return {e,parts,chapters,score:chapters.length*3+parts.length*2+Number(main)}
    }).filter(x=>x.score).sort((a,b)=>b.score-a.score)
    for(const {e,parts,chapters} of hits){
      n++
      const block=el(results,'section','')
      const path=e.slug+(location.protocol==='file:'?'/index.html':'/')
      el(block,'small',e.guest)
      el(el(block,'h2',''),'a',e.title,path)
      if(!parts.length&&!chapters.length)el(block,'p',e.intro)
      const times=new Map(chapters)
      for(const i of parts){
        el(block,'a','Читать · '+e.qa[2*i],path+'#part-'+(i+1))
        const body=e.qa[2*i+1]
        const sentence=body.split(/(?<=[.!?])\s+/).find(match)||body
        el(block,'p',sentence.length>240?sentence.slice(0,237)+'…':sentence)
        const stamp=e.moments?.[i]
        if(stamp)times.set(stamp,new Map(e.chapters).get(stamp))
      }
      if(!e.id)continue
      const seconds=t=>t.split(':').reduce((n,v)=>n*60+Number(v),0)
      for(const [stamp,title] of [...times].sort((a,b)=>seconds(a[0])-seconds(b[0]))){
        clips++
        el(block,'a','▶ '+stamp+' · '+title+' ↗','https://www.youtube.com/watch?v='+e.id+'&t='+seconds(stamp)+'s')
      }
    }
    const pubs=media.filter(m=>match(m.title+' '+m.source))
    if(pubs.length)el(results,'h2','Публикации и выступления')
    for(const m of pubs)el(results,'a',m.title+' · '+m.source+' ↗',m.url)
    $('count').textContent=n+pubs.length?'Выпусков — '+n+' · Фрагментов — '+clips+' · Публикаций — '+pubs.length:'Совпадений нет. Попробуйте другую тему или фамилию гостя.'
  }
  $('lookup').hidden=false
  input.addEventListener('input',search)
  window.addEventListener('pageshow',search)
  search()
})()

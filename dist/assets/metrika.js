(() => {
  const id = Number(document.currentScript.dataset.ymId)
  if (location.origin !== 'https://odnokolov.com' || !Number.isSafeInteger(id) || id <= 0) return
  const key = 'td-analytics-v1'
  const read = () => { try { return localStorage.getItem(key) } catch { return null } }
  let enabled = false
  const goals = new Map([
    ['t.me','telegram'], ['youtube.com','youtube'], ['youtu.be','youtube'],
    ['music.yandex.ru','yandex_music'], ['vkvideo.ru','vk_video'],
    ['vc.ru','vc'], ['set.ki','setka'], ['setka.ru','setka'], ['instagram.com','instagram']
  ])
  function track(event) {
    if (event.defaultPrevented || (event.type === 'auxclick' && event.button !== 1)) return
    const a = event.target.closest('a[href]')
    if (!a) return
    const url = new URL(a.href, location.href)
    if (url.protocol !== 'https:') return
    const name = goals.get(url.hostname.replace(/^www\./,'')) ||
      (url.origin === location.origin && { '/tg/':'telegram','/yt/':'youtube','/audio/':'yandex_music' }[url.pathname])
    if (!name) return
    const source = a.closest('.socialbar') ? 'home_icons' : a.closest('footer') ? 'footer' :
      a.closest('.channels') ? 'links' : a.closest('aside') ? 'chapter' : 'content'
    window.ym(id, 'reachGoal', 'out_' + name, {placement:source, page:location.pathname})
  }
  function start() {
    if (enabled) return
    enabled = true
    window.ym = window.ym || function(){ (window.ym.a = window.ym.a || []).push(arguments) }
    window.ym.l = Date.now()
    const tag = document.createElement('script')
    tag.async = true
    tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + id
    document.head.append(tag)
    window.ym(id,'init',{webvisor:false,clickmap:false,trackLinks:true,accurateTrackBounce:true})
    document.addEventListener('click',track)
    document.addEventListener('auxclick',track)
  }
  const panel = document.createElement('div')
  panel.setAttribute('role','region')
  panel.setAttribute('aria-label','Настройки аналитики')
  panel.style.cssText = 'position:fixed;bottom:12px;left:50%;transform:translateX(-50%);z-index:1000;width:min(92vw,540px);box-sizing:border-box;padding:16px;border:1px solid #525256;border-radius:16px;color:white;background:#18181b;font:14px/1.45 system-ui;box-shadow:0 6px 24px #0005'
  panel.textContent = 'Разрешить Яндекс Метрике использовать cookie для подсчёта посещений и переходов по ссылкам? Выбор можно изменить внизу страницы.'
  const row = document.createElement('div')
  row.style.cssText = 'display:flex;gap:10px;margin-top:12px'
  panel.append(row)
  for (const [label,value] of [['Разрешить','yes'],['Отклонить','no']]) {
    const button = document.createElement('button')
    button.textContent = label
    button.style.cssText = 'cursor:pointer;flex:1;background:#ffd000;color:#111;border:0;border-radius:20px;padding:10px;font:600 14px system-ui'
    button.onclick = () => {
      try { localStorage.setItem(key,value) } catch {}
      panel.hidden = true
      if (value === 'yes') start()
      else if (enabled) location.reload()
    }
    row.append(button)
  }
  const settings = document.createElement('button')
  settings.textContent = 'Настройки аналитики'
  settings.style.cssText = 'display:block;margin:10px auto 24px;background:transparent;color:inherit;font:13px system-ui;border:none;text-decoration:underline;cursor:pointer'
  settings.onclick = () => { panel.hidden = false; row.firstChild.focus() }
  panel.hidden = ['yes','no'].includes(read())
  document.body.append(settings,panel)
  if (read() === 'yes') start()
  window.addEventListener('storage', e => {
    if (e.key === key && enabled && read() !== 'yes') location.reload()
  })
})()

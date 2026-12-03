"""部品「タブを横に並べた1枚」（2026-12-03 作成）
3か月後データ（mitsuki.py）を入れて、作品一覧・本文・人物・世界観・ネタ帳の一覧を撮り、横に並べた1枚にする。
明るい・暗いの2段。先回り点検表 #8（タブのそろい）・#4（出ている物の数）・#14 を見るため。

使い方：python3 docs/kaizen/tools/narabe.py [アプリのhtml] [出力.png]
出るもの：出力.png（既定 /tmp/narabe.png）と、画面ごとの「出ている物の数」（ボタン・札・印）
"""
import asyncio, sys, os, json
from playwright.async_api import async_playwright
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mitsuki import data

HTML = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/narabe.png'
W, H = 360, 740
SHOTS = [('作品一覧', '#/'), ('本文', '#/w/w3m/body'), ('人物', '#/w/w3m/chars'), ('世界観', '#/w/w3m/world'), ('ネタ帳', '#/w/w3m/ideas')]
COUNT = """(()=>{const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0&&getComputedStyle(e).visibility!=='hidden'};
 const b=[...document.querySelectorAll('button')].filter(vis).length;
 const t=[...document.querySelectorAll('.tag,.chip,.dot,.cmark')].filter(vis).length;
 const small={};[...document.querySelectorAll('body *')].filter(e=>vis(e)&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())).forEach(e=>{const f=parseFloat(getComputedStyle(e).fontSize);if(f<13){const k=f+'px';(small[k]=small[k]||[]).length<3&&small[k].push(e.textContent.trim().slice(0,8))}});
 return {ボタン:b, 印や札:t, 横はみ出し: document.documentElement.scrollWidth>innerWidth, '13px未満の字':small}})()"""


async def main():
  d = data(); rows = []; counts = {}
  async with async_playwright() as p:
    br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for theme in ('light', 'dark'):
      ctx = await br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True, is_mobile=True, color_scheme=theme)
      pg = await ctx.new_page()
      await pg.route('http://app.test/**', lambda r: r.fulfill(body=HTML, content_type='text/html') if r.request.url.split('#')[0].endswith('/') else r.fulfill(status=404, body=''))
      await pg.goto('http://app.test/'); await pg.wait_for_timeout(300)
      await pg.evaluate("""d=>new Promise(res=>{const r=indexedDB.open('shosetsu-kobo',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(d,'data');t.oncomplete=()=>res()}})""", d)
      await pg.evaluate("localStorage.setItem('kobo-room','v99')")
      await pg.reload(); await pg.wait_for_timeout(800)
      row = []
      for name, h in SHOTS:
        await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(500)
        f = f'/tmp/narabe_{theme}_{name}.png'
        await pg.screenshot(path=f); row.append(f)
        counts[f'{theme} {name}'] = await pg.evaluate(COUNT)
      rows.append(row); await ctx.close()
    await br.close()
  img = Image.new('RGB', (W * len(SHOTS) + 8 * (len(SHOTS) - 1), H * 2 + 8), (128, 128, 128))
  for y, row in enumerate(rows):
    for x, f in enumerate(row):
      img.paste(Image.open(f), (x * (W + 8), y * (H + 8)))
  img.save(OUT)
  print(OUT)
  for k, v in counts.items(): print(k, json.dumps(v, ensure_ascii=False))

asyncio.run(main())

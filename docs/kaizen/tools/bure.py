"""部品「見た目のブレ点検」（2026-12-02 作成）
使い方：python3 docs/kaizen/tools/bure.py   （Playwright・/usr/bin/google-chrome）
見るもの：
 A. 選ぶ窓（人物タグ・分類・絞り込み〈本文・世界観・ネタ〉・話/ネタのタグ）で、1つ押す前と後で、ほかのボタンの位置が動かないか
 B. 一覧の行の高さが、印（タグ・分類）が多くても長い名前でもそろっているか
 C. 人物の印に色が出ているか（白以外の人物の印が、背景だけの丸になっていないか）
 D. 1つの物について選ぶ窓（色など）が、画面の半分より小さく、対象の行が隠れず見えているか（何を変えているか分かるか）
 E. （2026-12-02）画面をまたいだ不ぞろい：同じ人物・世界観の項目・分類の印が、どの画面でも同じ形・同じ色か（AIの目が苦手な所なので機械で測る）
 F. （2026-12-02）付いていないチェック欄に ✓ が見えていないか（暗い画面で見えていた）
 G. （2026-12-02）選ぶ窓（押してもその場で切り替わる窓）の「完了」が、なぞらなくても見えているか
 H. （2026-12-02 v36・2026-12-03 書く画面も）画面が横にはみ出していないか（はみ出すとスマホが縮めて表示し、窓の位置がずれる。長い件数の行で起きた）
結果：NG が1つでもあれば終わりで「NG」と出る。スクショは /tmp/bure_*.png
"""
import asyncio, sys, json
from playwright.async_api import async_playwright
HTML = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
COL = ['#8a3b2e','#c0763a','#4f7d3a','#3a5f9a','#6b4a9a','#9a4a7a']
names = ['悠真','詩織','青葉','アルス','ベルナ','カイル','ディーナ','エルザ','ファルコ','長い名前のとても長い人物']
chars = [{'id':f'p{i}','name':n,'role':'主人公' if i == 0 else '仲間','color':COL[i % 6],'body':'設定'} for i, n in enumerate(names)]
worlds = [{'id':f'x{i}','title':t,'body':'中身'*30,'cat':c,'color':'','tags':tg} for i,(t,c,tg) in enumerate([
  ('魔力とは','魔力',[]),('','',['p0','p1','p2','p3','p4']),('ニシンの塩漬けのマリネと長い名前の食べ物','食べ物、地名、組織',['p1']),
  ('宗教と王様','宗教',['p9']),('家づくり','',[]),('単位、距離','',[]),('【世界に存在する魔法】','魔法',[]),('詩織は軽い宗教','宗教',['p1'])])]
eps = [{'id':f'e{i}','title':f'第{i+1}話','body':'本文'*100,'tags':(['p0','p1','p2','x0','x1','x3'] if i == 0 else ['p0']),'updatedAt':1} for i in range(8)]
ideas = [{'id':f'i{i}','text':'ネタ'+str(i),'tags':['p0','p1','p2','p3'] if i == 0 else [],'used':False,'epIds':[],'createdAt':1} for i in range(5)]
DATA = {'app':'shosetsu-kobo','version':4,'whiteWorld':1,'works':[{'id':'w1','title':'ブレ点検','createdAt':1,'updatedAt':1,
  'chapters':[{'id':'c1','title':'第1章','episodes':eps}],'synopsis':'','worldItems':worlds,'ideas':ideas,'characters':chars,'epGoal':5000,'catColors':{'宗教':'#3a5f9a','地名':'#4f7d3a'}}]}
ng = []
async def pos(pg):
  return await pg.evaluate("[...document.querySelectorAll('.sheet button')].filter(b=>!b.hidden).map(b=>{const r=b.getBoundingClientRect();return [b.textContent.trim().slice(-6),Math.round(r.top)]})")
async def sheet_test(pg, name, opener):
  await opener(); await pg.wait_for_timeout(250)
  if not await pg.locator('.sheet').count(): ng.append(f'A {name}: 窓が開かない'); return
  before = await pos(pg); await pg.screenshot(path=f'/tmp/bure_{name}_1.png')
  th = 'dark' if name.endswith('dark') else 'light'
  await collect(pg, name, th); await phantom_test(pg, name); await done_test(pg, name)
  # 2つ目・3つ目の選ぶ項目を続けて押す
  for k in (1, 2):
    btn = pg.locator('.sheet button:not(.keep)').nth(k)
    if not await btn.count(): break
    await btn.click(); await pg.wait_for_timeout(200)
    if not await pg.locator('.sheet').count(): ng.append(f'A {name}: 押したら窓が閉じた'); return
    after = await pos(pg)
    moved = [f'{a[0]} {a[1]}→{b[1]}' for a, b in zip(before, after) if a[1] != b[1]]
    if len(before) != len(after): ng.append(f'A {name}: 押したらボタンの数が変わった {len(before)}→{len(after)}')
    elif moved: ng.append(f'A {name}: 押したら位置が動いた {moved[:3]}')
  await pg.screenshot(path=f'/tmp/bure_{name}_2.png')
  await pg.keyboard.press('Escape'); await pg.evaluate("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
async def rows_test(pg, name, sel):
  hs = await pg.evaluate(f"[...document.querySelectorAll('{sel}')].map(r=>Math.round(r.getBoundingClientRect().height))")
  if hs:
    one = [h for h in hs]; lo = min(one)
    big = [h for h in one if h > lo + 26]   # 印の段1つ分（約24px）までは許す
    if big: ng.append(f'B {name}: 行の高さがそろっていない {sorted(set(hs))}')
async def color_test(pg, name, sel):
  bad = await pg.evaluate(f"[...document.querySelectorAll('{sel}')].filter(d=>getComputedStyle(d).boxShadow!=='none'&&!d.getAttribute('style').includes('#')).length")
  total = await pg.evaluate(f"document.querySelectorAll('{sel}').length")
  if total == 0: ng.append(f'C {name}: 色の印が1つも無い')
  elif bad: ng.append(f'C {name}: 色の無い印 {bad}/{total}')
async def target_test(pg, name, row_sel, opener, size=True):
  await opener(); await pg.wait_for_timeout(300)
  r = await pg.evaluate(f"""(()=>{{const s=document.querySelector('.sheet');const row=document.querySelector('{row_sel}');if(!s||!row)return null;
    const a=s.getBoundingClientRect(),b=row.getBoundingClientRect();const top=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);
    return {{h:a.height,vh:innerHeight,cover:b.bottom>a.top,onTop:row.contains(top)||(row.classList.contains('editing')&&+getComputedStyle(row).zIndex>28),title:s.querySelector('h3')?.textContent||''}}}})()""")
  await pg.screenshot(path=f'/tmp/bure_{name}.png')
  if not r: ng.append(f'D {name}: 窓か対象の行が無い')
  else:
    if size and r['h'] > r['vh'] * 0.5: ng.append(f"D {name}: 窓が大きすぎる {round(r['h'])}/{r['vh']}")
    if r['cover'] or not r['onTop']: ng.append(f'D {name}: 対象の行が窓や影に隠れている')
  await pg.evaluate("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove());document.querySelectorAll('.editing').forEach(x=>x.classList.remove('editing'))")
MARKS_JS = r"""(scr)=>{const out=[];const clean=t=>(t||'').replace(/（[^）]*）/g,'').replace(/\s+/g,' ').trim();
  document.querySelectorAll('.dot,.cmark').forEach(el=>{ if(el.closest('.cgrid'))return; const r=el.getBoundingClientRect(); if(!r.width)return;
    let name=''; const cd=el.closest('.cdot'); if(cd){const row=cd.closest('.row'); name=row?.querySelector('.t')?.textContent;} else if(el.classList.contains('cmark')) name=el.dataset.cm; else { const n=el.nextElementSibling; name=n?n.textContent:el.parentElement.textContent; }
    if(el.closest('#colBtn')) name=document.getElementById('ttl')?.value||'';
    name=clean(name); if(!name)return;
    const shape=el.classList.contains('cmark')?'分類':(el.classList.contains('sq')?'四角':'丸');
    let col; if(shape==='分類'){const sv=el.querySelector('svg'); col=getComputedStyle(sv).fill;} else {const cs=getComputedStyle(el); col=cs.boxShadow!=='none'&&cs.boxShadow.includes('inset')?'白':cs.backgroundColor;}
    out.push([name,shape,col,scr]);}); return out;}"""
marks = {}
async def collect(pg, scr, theme):
  for name, shape, col, s in await pg.evaluate(MARKS_JS, scr):
    marks.setdefault((theme, name), set()).add((shape, col, s))
def marks_test():
  for (theme, name), vs in marks.items():
    kinds = {(a, b) for a, b, _ in vs}
    if len(kinds) > 1:
      ng.append(f'E 「{name}」({theme})の印が画面で違う：' + ' ／ '.join(sorted({f'{a}{b}＠{s}' for a, b, s in vs}))[:300])
async def phantom_test(pg, name):
  bad = await pg.evaluate("[...document.querySelectorAll('.chk:not(.on)')].filter(c=>{const s=getComputedStyle(c);return c.textContent.trim()&&s.color!=='rgba(0, 0, 0, 0)'&&s.color!=='transparent'}).length")
  if bad: ng.append(f'F {name}: 付いていないチェック欄に ✓ が見える {bad}個')
async def done_test(pg, name):
  r = await pg.evaluate("(()=>{const s=document.querySelector('.sheet');if(!s)return null;const d=[...s.querySelectorAll('button')].find(b=>b.textContent.trim()==='完了'||b.classList.contains('done'));if(!d)return 'none';const a=s.getBoundingClientRect(),b=d.getBoundingClientRect();return b.bottom<=a.bottom+1&&b.top>=a.top?'ok':'hidden'})()")
  if r == 'none': ng.append(f'G {name}: 選ぶ窓に「完了」が無い')
  elif r == 'hidden': ng.append(f'G {name}: 「完了」がなぞらないと見えない')
async def wide_test(pg, name):
  r = await pg.evaluate("(()=>{const W=document.documentElement.clientWidth;const bad=[...document.querySelectorAll('body *')].filter(e=>!e.closest('.lbar,.bulkbar,.sheet-bg,.tabs,.chips,.qon-s,.m,.frow,.foot,.symbar,.vview')&&e.getBoundingClientRect().right>W+1);return [innerWidth,W,bad.slice(0,3).map(e=>e.tagName+'.'+(e.className.baseVal??e.className)+':'+(e.textContent||'').trim().slice(0,12))]})()")
  if r[0] > r[1] + 1 or r[2]: ng.append(f'H {name}: 画面が横にはみ出している {r}')
async def longpress(pg, sel):
  await pg.locator(sel).scroll_into_view_if_needed(); await pg.wait_for_timeout(150)
  bb = await pg.locator(sel).bounding_box(); cdp = await pg.context.new_cdp_session(pg)
  x, y = bb['x'] + bb['width']/2, bb['y'] + bb['height']/2
  await cdp.send('Input.dispatchTouchEvent', {'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); await pg.wait_for_timeout(650)
  await cdp.send('Input.dispatchTouchEvent', {'type':'touchEnd','touchPoints':[]})
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for theme in ['light', 'dark']:
      c = await b.new_context(viewport={'width':360,'height':740}, has_touch=True, is_mobile=True, color_scheme=theme)
      pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
      await pg.route('http://app.test/**', lambda r: r.fulfill(body=HTML, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body=''))
      await pg.goto('http://app.test/'); await pg.wait_for_timeout(300)
      await pg.evaluate("""d=>new Promise(res=>{const r=indexedDB.open('shosetsu-kobo',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(d,'data');t.oncomplete=()=>res()}})""", DATA)
      await pg.evaluate("localStorage.setItem('kobo-room','v99')"); await pg.reload(); await pg.wait_for_timeout(800)
      go = lambda h: pg.evaluate("h=>location.hash=h", h)
      await go('#/w/w1/world'); await pg.wait_for_timeout(400)
      await pg.screenshot(path=f'/tmp/bure_world_{theme}.png', full_page=True)
      await wide_test(pg, '世界観_'+theme); await rows_test(pg, f'世界観の行({theme})', '#xlist .row'); await color_test(pg, f'世界観の人物の印({theme})', '#xlist .m .dot')
      await collect(pg, '世界観の一覧', theme)
      async def mv_sel(xid):   # v50：行の「移動」ボタンをなくした → 選ぶ → その行 → 下の「移動」
        await pg.evaluate('typeof endBulk==="function"&&endBulk()'); await pg.wait_for_timeout(100); await pg.click('#lbSel'); await pg.wait_for_timeout(150); await pg.click(f'#xlist .row[data-id="{xid}"]'); await pg.click('#bmv')
      await target_test(pg, f'移動_世界観_{theme}', '#xlist .row[data-id="x4"]', lambda: mv_sel('x4'), size=False)
      await target_test(pg, f'移動_世界観の下の行_{theme}', '#xlist .row[data-id="x7"]', lambda: mv_sel('x7'), size=False)
      # 2026-12-02 v35：行の 👤🏷 をやめ、下の帯へ。窓は「選ぶ」→ 人物／分類（まとめて）と、項目の画面から
      async def bulk_open(btn):
        await pg.evaluate('typeof endBulk==="function"&&endBulk()'); await pg.wait_for_timeout(100)
        await pg.click('#lbSel'); await pg.wait_for_timeout(200)
        await pg.locator('#xlist .row[data-id="x1"]').click(); await pg.locator('#xlist .row[data-id="x2"]').click(); await pg.click(btn)
      await sheet_test(pg, f'人物タグ_{theme}', lambda: bulk_open('#bppl'))
      await pg.evaluate("endBulk()"); await go('#/w/w1/body'); await go('#/w/w1/world'); await pg.wait_for_timeout(400)
      await sheet_test(pg, f'分類_{theme}', lambda: bulk_open('#bcat'))
      await pg.evaluate("endBulk()"); await go('#/w/w1/body'); await go('#/w/w1/world'); await pg.wait_for_timeout(400)
      await collect(pg, '分類の札（上）', theme)
      await pg.click('#lbSort'); await pg.wait_for_timeout(250); await collect(pg, '並びの窓', theme)
      await pg.evaluate("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
      if await pg.locator('#lbCat').count():
        await pg.click('#lbCat'); await pg.wait_for_timeout(250); await collect(pg, '分類の窓（下の帯）', theme)
      else: ng.append(f'E 分類の入口（下の帯）が無い({theme})')
      await pg.evaluate("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
      await go('#/x/w1/x1'); await pg.wait_for_timeout(300)
      await sheet_test(pg, f'項目の人物タグ_{theme}', lambda: pg.click('#pplBtn'))
      await sheet_test(pg, f'項目の分類_{theme}', lambda: pg.click('#catBtn'))
      await go('#/x/w1/x2'); await pg.wait_for_timeout(400); await collect(pg, '世界観の項目の画面', theme)
      await go('#/w/w1/body'); await pg.wait_for_timeout(400)
      await wide_test(pg, '話_'+theme); await rows_test(pg, f'話の行({theme})', '.ep, [data-ep]'); await collect(pg, '本文の一覧', theme)
      await sheet_test(pg, f'本文の絞り込み_{theme}', lambda: pg.click('#qFilt'))
      await pg.evaluate("Object.keys(filters).forEach(k=>delete filters[k]); route(true)"); await pg.wait_for_timeout(300)
      # v36：本文の行の 🏷 をやめた → 選ぶ → 下の「タグ」（まとめて）
      async def ep_bulk():
        await pg.click('#lbSel'); await pg.wait_for_timeout(200); await pg.locator('#chaps .row').nth(0).click(); await pg.click('#btg')
      await sheet_test(pg, f'話のタグ_{theme}', ep_bulk)
      await pg.evaluate("endBulk()"); await go('#/w/w1/world'); await pg.wait_for_timeout(300)
      await sheet_test(pg, f'世界観の絞り込み_{theme}', lambda: pg.click('#qFilt'))
      await go('#/e/w1/e1'); await pg.wait_for_timeout(300)
      await sheet_test(pg, f'書く画面のタグ_{theme}', lambda: pg.click('#tagBtn'))
      await go('#/w/w1/ideas'); await pg.wait_for_timeout(400)
      await wide_test(pg, 'ネタ_'+theme); await rows_test(pg, f'ネタの行({theme})', '#ilist .row')
      await sheet_test(pg, f'ネタの絞り込み_{theme}', lambda: pg.click('#qFilt')); await collect(pg, 'ネタ帳', theme)
      await go('#/w/w1/chars'); await pg.wait_for_timeout(400)
      await wide_test(pg, '人物_'+theme); await rows_test(pg, f'人物の行({theme})', '#clist .row'); await collect(pg, '人物の一覧', theme)
      await go('#/e/w1/e1'); await pg.wait_for_timeout(400); await collect(pg, '書く画面', theme)
      # v38：書く画面の下の帯（目標字数つき）で画面ごと横にはみ出していた（.foot は wide_test の外なので、ページ全体の幅で見る）
      sw = await pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
      if sw[0] > sw[1]: ng.append(f'H 書く画面_{theme}: 下の帯で画面が横にはみ出している {sw}')
      # v49：作品の中を置きかえる窓：横にはみ出さない・下の「置きかえる」ボタンがなぞらずに見える・付いていない ✓ が無い
      await go('#/w/w1/body'); await pg.wait_for_timeout(300)
      await pg.evaluate("workFind(findWork('w1'), {mode:'rep', q:'本文'})"); await pg.fill('#wr', '長い置きかえの言葉です'); await pg.wait_for_timeout(300)
      r = await pg.evaluate("(()=>{const b=document.querySelector('#wgo').getBoundingClientRect();return [document.documentElement.scrollWidth, document.documentElement.clientWidth, b.bottom<=innerHeight && b.top>0]})()")
      if r[0] > r[1]: ng.append(f'H 置きかえる窓_{theme}: 横にはみ出している {r}')
      if not r[2]: ng.append(f'G 置きかえる窓_{theme}: 「置きかえる」ボタンがなぞらないと見えない')
      await pg.evaluate("document.querySelector('.sheet-bg').remove()")
      if errs: ng.append(f'エラー({theme}): {errs[:2]}')
    await b.close()
  marks_test()
  if '-v' in sys.argv: [print(k, sorted(v)) for k, v in marks.items() if any(a == '分類' for a, _, _ in v)]
  print('\n'.join(ng) if ng else 'OK：ブレ・色・行の高さに問題なし'); print('NG' if ng else 'OK')
asyncio.run(main())

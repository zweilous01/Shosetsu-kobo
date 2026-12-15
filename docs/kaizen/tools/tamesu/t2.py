import sys; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  br=p.chromium.launch(); pg,e=z.open_page(br,'index.html'); pg.set_default_timeout(3000); ev=pg.evaluate
  def ok(n,c): print('OK ' if c else 'NG ',n)
  before=ev("JSON.stringify(data.works)")
  z.C0(pg); pg.wait_for_timeout(300)
  a,b=ev("[findWork('w3m').characters[0].id,findWork('w3m').characters[3].id]")
  eps=ev("b=>allEpisodes(findWork('w3m')).filter(x=>x.e.tags.includes(b)).map(x=>x.e.id)",b)
  ev("id=>{const w=findWork('w3m');w.tline.cols.push({id:'zz',name:'',char:id});w.tline.rows[0].cells.zz='逃げる'}",b); before=ev("JSON.stringify(data.works)")
  pg.locator('#edMenu').click(); pg.locator('.sheet button',has_text='まとめる').click(); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/kobo_M1.png')
  nm=ev("b=>cName(charOf(findWork('w3m'),b))",b); pg.locator('.sheet button',has_text=nm).first.click(); pg.wait_for_timeout(150); pg.screenshot(path='/tmp/kobo_M2.png'); pg.locator('#askOk').click(); pg.wait_for_timeout(400); pg.screenshot(path='/tmp/kobo_M3.png')
  ok('相手は消えた', not ev("b=>!!charOf(findWork('w3m'),b)",b)); ok('話のタグ', ev("([a,eps])=>eps.every(i=>{const t=findEp(findWork('w3m'),i).e.tags;return t.filter(x=>x===a).length===1})",[a,eps]))
  ok('残りに相手のidが無い（ゴミ箱の外）', ev("b=>!JSON.stringify(data.works).includes(JSON.stringify(b))",b)); ok('ゴミ箱', ev("b=>data.trash[0].item.id===b",b)); ok('年表', '逃げる' in ev("JSON.stringify(findWork('w3m').tline)"))
  print(ev("a=>charOf(findWork('w3m'),a)",a)); print(ev("findWork('w3m').rels.map(r=>r.label)"))
  pg.locator('#undoBtn').click(); pg.wait_for_timeout(300)
  import re
  strip=lambda s: re.sub(r'"updatedAt":\d+','',s)
  ok('↶ で元どおり', strip(ev("JSON.stringify(data.works)"))==strip(before)); ok('ゴミ箱も', ev("(data.trash||[]).length")==0)
  z.X0(pg); pg.wait_for_timeout(300); pg.locator('#edMenu').click(); pg.locator('.sheet button',has_text='まとめる').click(); pg.screenshot(path='/tmp/kobo_M5.png'); pg.locator('.sheet h4').nth(1).click(); pg.locator('.sheet button:not(.keep):visible').nth(1).click(); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('世界観', ev("data.trash[0].kind")=='world'); pg.screenshot(path='/tmp/kobo_M4.png')
  print(e)

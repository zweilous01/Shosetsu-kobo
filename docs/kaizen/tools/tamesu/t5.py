import sys; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z
from playwright.sync_api import sync_playwright
def ok(n,c): print('OK ' if c else 'NG ',n)
with sync_playwright() as p:
  br=p.chromium.launch(); pg,e=z.open_page(br,'index.html'); ev=pg.evaluate; cdp=pg.context.new_cdp_session(pg)
  def T(k,x=None,y=None): cdp.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if x is None else [{'x':x,'y':y}]})
  def drag(x,y,y2,hold=600,x2=None):
    T('touchStart',x,y); pg.wait_for_timeout(hold)
    for i in range(1,13): T('touchMove',x+((x2 or x)-x)*i/12,y+(y2-y)*i/12); pg.wait_for_timeout(16)
    pg.wait_for_timeout(120); T('touchEnd'); pg.wait_for_timeout(500)
  C="findWork('w3m').chapters[0].episodes.map(e=>e.title).slice(0,4).join()"
  z.T('body')(pg); pg.wait_for_timeout(400); print(ev(C)); R=lambda s,i: pg.locator(s).nth(i).bounding_box()
  a,b=R('.eps .row',0),R('.eps .row',2); drag(200,a['y']+30,b['y']+50); ok('話の並べ替え', ev(C).startswith('第2話,第3話,第1話')); pg.locator('#undoBtn').click(); pg.wait_for_timeout(200); ok('↶', ev(C).startswith('第1話'))
  z.T('chars')(pg); pg.wait_for_timeout(400); ok('長押しの説明が消えた', '長押し' not in pg.locator('.hint').last.inner_text())
  h=pg.locator('#clist .fhd'); n=h.count()
  for i in range(n): h=pg.locator('#clist .fhd').nth(i); h.click(); pg.wait_for_timeout(80)
  F="findWork('w3m').folders.chars.join()"; print(ev(F)); a,b=R('#clist .fhd',1),R('#clist .fhd',3); drag(120,a['y']+20,b['y']+40); print(ev(F)); pg.screenshot(path='/tmp/kobo_D1.png')
  # 横スワイプでタブ
  drag(300,500,505,20,60); ok('スワイプで世界観', '/world' in pg.url)
  # 選ぶ→余白でも選べる→やめる
  pg.locator('#xlist .bchk').first.click(); b=R('#xlist .row',2); pg.touchscreen.tap(330,b['y']+b['height']-3); pg.wait_for_timeout(150); ok('選ぶ2件', pg.locator('#bn').inner_text()=='2件'); pg.locator('#bend').click()
  # 章を消す→ゴミ箱→もどす
  z.T('body')(pg); pg.wait_for_timeout(300); pg.locator('#lbChap').click(); pg.locator('[data-rm]').nth(7).click(); pg.locator('[data-rm]').nth(7).click(); pg.wait_for_timeout(200); ok('章を消す', ev("findWork('w3m').chapters.length")==7); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  z.go("'#/'")(pg); pg.wait_for_timeout(300); pg.locator('#lbTrash').click(); pg.screenshot(path='/tmp/kobo_D2.png'); pg.locator('.sheet button').first.click(); pg.locator('.sheet button').first.click(); pg.wait_for_timeout(300); ok('もどす', ev("findWork('w3m').chapters.length")==8)
  # 作品全体の置きかえ
  z.T('body')(pg); pg.wait_for_timeout(200); pg.locator('#wfind').click(); pg.fill('#wq','悠真'); pg.locator('[data-m=rep]').click(); pg.fill('#wr','湊'); pg.locator('#wgo').click(); pg.locator('#wgo').click(); pg.wait_for_timeout(500); ok('置きかえ', ev("!JSON.stringify(findWork('w3m')).includes('悠真')")); pg.locator('#undoBtn').click(); pg.wait_for_timeout(300); ok('↶', ev("JSON.stringify(findWork('w3m')).includes('悠真')"))
  print(e)
  for th in ['sepia']:
    ev("prefs.theme='sepia';savePrefs()")
    for n,s in [('S1',z.T('body')),('S2',z.E0),('S3',z.T('chars'))]: s(pg); pg.wait_for_timeout(400); pg.screenshot(path=f'/tmp/kobo_{n}.png'); print(n,ev(z.CHECK).get('うすい字'))
  pg,e=z.open_page(br,'index.html',w=1100,h=700)
  for n,s in [('W1',z.T('body')),('W2',z.E0)]: s(pg); pg.wait_for_timeout(400); pg.screenshot(path=f'/tmp/kobo_{n}.png')

import sys; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z
from playwright.sync_api import sync_playwright
def ok(n,c): print('OK ' if c else 'NG ',n)
with sync_playwright() as p:
  br=p.chromium.launch(); pg,e=z.open_page(br,'index.html'); ev=pg.evaluate; pg.set_default_timeout(3000); s=lambda n:pg.screenshot(path=f'/tmp/kobo_8{n}.png')
  z.E0(pg); pg.wait_for_timeout(400); n0=ev("findWork('w3m').ideas.length"); pg.locator('#ideaBtn').click(); pg.wait_for_timeout(200); s('a'); pg.locator('.sheet button',has_text='書き留める').click(); s('b'); pg.fill('#askIn','手紙が途切れている\n二行目'); pg.locator('#askOk').click(); pg.wait_for_timeout(300)
  ok('ネタが入る・本文のまま', ev("findWork('w3m').ideas.length")==n0+1 and '/e/' in pg.url); ok('数', pg.locator('#ideaBtn b').inner_text()=='3'); s('c')
  pg.locator('#ideaBtn').click(); pg.locator('.sheet button',has_text='手紙が').click(); pg.wait_for_timeout(300); ok('参照窓にネタ', '手紙が' in pg.locator('#refWin .rwbody').inner_text()); s('d')
  pg.locator('#rwMore').click(); pg.locator('.sheet button',has_text='開いて直す').click(); pg.wait_for_timeout(300); ok('ネタの画面へ', '/i/' in pg.url); pg.locator('#back').click(); pg.wait_for_timeout(300); ok('← で話へ戻る', '/e/' in pg.url); pg.locator('#rwX').click()
  # 空でやめる
  pg.locator('#ideaBtn').click(); pg.locator('.sheet button',has_text='書き留める').click(); pg.locator('#askOk').click(); pg.wait_for_timeout(150); ok('空なら入らない', ev("findWork('w3m').ideas.length")==n0+1)
  # 縦書き：途中から
  ev("(()=>{const b=document.getElementById('body');b.setSelectionRange(700,700)})()"); pg.locator('#tateBtn').click(); pg.wait_for_timeout(300); s('e'); ok('縦書きは今の所から', ev("(()=>{const c=document.querySelector('#vcur').getBoundingClientRect();return c.right>200&&c.right<=361})()")); pg.locator('#vclose').click(); pg.wait_for_timeout(300)
  # 見直し
  ev("(()=>{const b=document.getElementById('body');b.value=b.value.replace(/。$/m,'。')+'\\n「閉じない';b.dispatchEvent(new Event('input'))})()"); pg.locator('#edMenu').click(); pg.locator('.sheet button',has_text='見直し').click(); pg.locator('.sheet button',has_text='閉じていない').last.click(); pg.wait_for_timeout(200)
  ok('見直しの場所が見える', ev("(()=>{const b=document.getElementById('body');const t=caretTop(b,b.selectionStart)-b.scrollTop;return t>=0&&t<b.clientHeight})()")); s('f')
  # さがす：言葉を覚える
  z.T('body')(pg); pg.wait_for_timeout(300); pg.locator('#wfind').click(); pg.fill('#wq','騎士団'); pg.wait_for_timeout(200); s('g'); pg.locator('#wres button').first.click(); pg.wait_for_timeout(400); ok('開く', '/w/' not in pg.url); z.T('body')(pg); pg.wait_for_timeout(300); pg.locator('#wfind').click(); pg.wait_for_timeout(200); ok('打ち直さない', pg.input_value('#wq')=='騎士団')
  print(e)

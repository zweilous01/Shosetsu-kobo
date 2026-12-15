import sys; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z
from playwright.sync_api import sync_playwright
def ok(n,c): print('OK ' if c else 'NG ',n)
with sync_playwright() as p:
  br=p.chromium.launch(); pg,e=z.open_page(br,'index.html'); ev=pg.evaluate; pg.set_default_timeout(3000); X=lambda: ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  for nm,s,m in [('一覧',z.go("'#/'"),'#menu'),('作品',z.T('chars'),'#wmenu'),('書く',z.E0,'#edMenu')]:
    s(pg); pg.wait_for_timeout(400); pg.locator(m).click(); pg.locator('.sheet button',has_text='気になる').click(); pg.wait_for_timeout(200); n=pg.locator('.bugrow').count(); pg.fill('#bugT','ためし'+nm); pg.locator('#bugAdd').click(); pg.wait_for_timeout(200); ok('🐞 '+nm, pg.locator('.bugrow').count()==n+1); pg.screenshot(path=f'/tmp/kobo_U{nm}.png'); pg.locator('#bugClose').click(); pg.wait_for_timeout(100); ok('閉じる', pg.locator('.sheet').count()==0)
  z.go("'#/'")(pg); pg.wait_for_timeout(300); pg.locator('#menu').click(); pg.locator('.sheet button',has_text='使い方').click(); pg.fill('.sheet input','傍点'); pg.wait_for_timeout(200); ok('使い方でさがす', pg.locator('.hit:visible').count()==1); X()
  pg.locator('#gear').click(); pg.locator('.sheet button',has_text='文字の大きさ').click(); pg.locator('.sheet button',has_text='大（').first.click(); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/kobo_U設定.png'); ok('文字の大きさ', ev("prefs.fs")==19); X()
  pg.locator('#gear').click(); pg.locator('.sheet button',has_text='使う機能').click(); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/kobo_U機能.png'); b=ev("fon('tate')"); pg.locator('.sheet button',has_text='縦書き').first.click(); pg.wait_for_timeout(300); ok('使う機能', ev("fon('tate')")!=b and pg.locator('.sheet').count()==1); X()
  # 置きかえ 1か所ずつ・話の中から
  z.E0(pg); pg.wait_for_timeout(400); pg.locator('#findBtn').click(); pg.fill('#fq','悠真'); pg.locator('#fwork').click(); pg.wait_for_timeout(300); ok('話の中から作品全体へ', pg.locator('#wr').is_visible()); pg.fill('#wr','湊'); pg.locator('[data-all="0"]').click(); ok('全部はずす', pg.locator('#wgo').is_disabled()); X()
  # 世界観：並び・色・フォルダ・人物
  z.T('world')(pg); pg.wait_for_timeout(300); pg.locator('#lbSort').click(); pg.locator('.sheet button',has_text='分類ごと').click(); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/kobo_U分類順.png')
  pg.locator('#lbCat').click(); pg.locator('.sheet button').first.click(); pg.locator('.sheet button',has_text='色を変える').click(); pg.wait_for_timeout(200); pg.locator('.cgrid button').nth(3).click(); pg.wait_for_timeout(200); ok('分類の色→窓に戻る', pg.locator('.sheet').count()==1); X()
  z.go("'#/k/w3m'")(pg); pg.wait_for_timeout(300); pg.locator('#kPpl').click(); pg.locator('.sheet button',has_text='全部はずす').click(); pg.wait_for_timeout(200); ok('くらべる：はずす', ev("document.querySelectorAll('.sheet').length")==1); pg.screenshot(path='/tmp/kobo_Uくらべ.png')
  print(e)

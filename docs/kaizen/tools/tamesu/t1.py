import sys; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  br=p.chromium.launch(); pg,e=z.open_page(br,'index.html'); pg.set_default_timeout(3000); k=[0]
  dl=[]; pg.on('dialog',lambda d:(dl.append(d.message),d.dismiss()))
  def s(n): pg.wait_for_timeout(250); pg.screenshot(path=f'/tmp/kobo_T{n}.png')
  ev=pg.evaluate
  def ok(n,c): print('OK ' if c else 'NG ',n)
  # 行の余白を押す
  z.T('chars')(pg); pg.wait_for_timeout(300); b=pg.locator('#clist .row').nth(1).bounding_box(); pg.touchscreen.tap(b['x']+200,b['y']+b['height']-4); pg.wait_for_timeout(300); ok('行の下の余白で開く', '#/c/' in pg.url)
  # 章の名前
  z.T('body')(pg); pg.wait_for_timeout(300); pg.locator('[data-cren]').first.click(); s('1章名'); pg.fill('#askIn','第一章　召喚'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
  ok('章の名前', ev("findWork('w3m').chapters[0].title")=='第一章　召喚'); pg.locator('#undoBtn').click(); pg.wait_for_timeout(200); ok('↶', ev("findWork('w3m').chapters[0].title")=='第1章')
  # やめる・外
  pg.locator('[data-cren]').first.click(); pg.locator('#askNo').click(); pg.wait_for_timeout(100); ok('やめる', pg.locator('.askbg').count()==0)
  # フォルダの色が名前についていく
  ev("fColSet(findWork('w3m'),'chars','敵対陣営','#c0563a')"); z.T('chars')(pg); pg.wait_for_timeout(300); pg.locator('[data-fren="敵対陣営"]').click(); pg.fill('#askIn','魔王軍'); pg.locator('#askOk').click(); pg.wait_for_timeout(200)
  ok('フォルダの色', ev("fCol(findWork('w3m'),'chars','魔王軍')")=='#c0563a' and ev("fCol(findWork('w3m'),'chars','敵対陣営')")=='')
  # フォルダの窓から 新しいフォルダ
  pg.locator('#lbFld').click(); pg.locator('.sheet button',has_text='新しいフォルダ').click(); pg.fill('#askIn','新組'); pg.locator('#askOk').click(); s('2フォルダ'); ok('新フォルダ', '新組' in ev("findWork('w3m').folders.chars")); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  # 選ぶ→移動→新しいフォルダ
  pg.locator('#clist .bchk').first.click(); pg.locator('#bmv').click(); pg.locator('.sheet button',has_text='新しいフォルダを作って').click(); pg.fill('#askIn','新組2'); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('まとめて移動', ev("findWork('w3m').characters.filter(c=>c.folder==='新組2').length")==1)
  # 世界観：分類を新しく
  z.X0(pg); pg.wait_for_timeout(300); pg.locator('#catBtn').click(); s('3分類'); pg.locator('.sheet button',has_text='新しい分類').click(); pg.fill('#askIn','神話'); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('分類', '神話' in ev("findWork('w3m').worldItems[1].cat")); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  # 目標
  z.T('body')(pg); pg.wait_for_timeout(300); pg.locator('#goalBtn').click(); pg.locator('.sheet button',has_text='数字を入れる').click(); pg.fill('#askIn','１千'); pg.locator('#askOk').click(); pg.wait_for_timeout(200); ok('目標', ev("findWork('w3m').epGoal")==1000); s('4目標')
  # タグの窓から作る
  z.E0(pg); pg.wait_for_timeout(400); pg.locator('#tagBtn').click(); s('5タグ'); pg.locator('#mkC').click(); pg.fill('#askIn','テスト子'); pg.locator('#askOk').click(); pg.wait_for_timeout(400); ok('タグから人物', ev("findWork('w3m').characters.some(c=>c.name==='テスト子')")); s('6タグ後'); pg.locator('#done').click()
  ok('下の帯のタグ数', pg.locator('#tagBtn b').inner_text()=='4')
  # 付箋
  pg.locator('#edMenu').click(); s('7メニュー'); pg.locator('.sheet button',has_text='付箋').click(); pg.locator('.sheet button',has_text='書き直す').click(); s('8付箋'); pg.fill('#askIn','次は森へ'); pg.locator('#askOk').click(); pg.wait_for_timeout(200); ok('付箋', ev("findWork('w3m').fusen.text")=='次は森へ')
  # 資料→前の話
  pg.locator('#refBtn').click(); s('9資料'); pg.locator('.sheet button',has_text='前の話').first.click(); s('A前の話'); ok('前の話', pg.locator('#refWin').count()==1); pg.locator('#rwNext').click(); pg.wait_for_timeout(200); ok('次へ（今の話はとばす）', '第3話' in pg.locator('#rwSel').inner_text()); s('B次の話'); pg.locator('#rwSel').click(); s('C窓の▾'); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  pg.reload(); pg.wait_for_timeout(700); s('D開き直し'); ev("rwClose(findWork('w3m'))")
  # プロフィールの欄・関係・囲み・列・プロット
  z.C0(pg); pg.wait_for_timeout(300); pg.locator('#pfAdd').click(); pg.locator('.sheet button',has_text='新しい欄の名前').click(); s('E欄'); pg.fill('#askIn','弱点'); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('欄', ev("profKeys(findWork('w3m'),'chars').includes('弱点')"))
  pg.locator('#pfAdd').click(); pg.locator('.sheet button',has_text='新しい欄の名前').click(); pg.locator('#askNo').click(); pg.wait_for_timeout(300); ok('やめると窓に戻る', pg.locator('.sheet').count()==1); s('F欄やめ'); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  z.syn('plot')(pg); z.T('synopsis')(pg); pg.wait_for_timeout(300); pg.locator('#pSel').click(); pg.locator('.sheet button',has_text='新しいプロットを作る').click(); s('G型'); pg.locator('.sheet button',has_text='1枚').first.click(); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('プロット', ev("findWork('w3m').plots.length")==3)
  z.syn('tl')(pg); pg.locator('[data-v=tl]').click(); pg.locator('#tlAddC').click(); pg.locator('.sheet button',has_text='自分で名前').click(); pg.fill('#askIn','天気'); pg.locator('#askOk').click(); pg.wait_for_timeout(300); ok('列', ev("findWork('w3m').tline.cols.some(c=>c.name==='天気')"))
  ev("void relGroupNew(findWork('w3m'))"); pg.wait_for_timeout(100); pg.fill('#askIn','家族'); pg.locator('#askOk').click(); pg.wait_for_timeout(200); ok('囲み', ev("findWork('w3m').relGroups.some(g=>g.name==='家族')")); ev("document.querySelectorAll('.sheet-bg').forEach(x=>x.remove())")
  # ◁ で閉じる
  z.T('body')(pg); pg.wait_for_timeout(200); pg.locator('[data-cren]').first.click(); ev("location.hash='#/'"); pg.wait_for_timeout(300); ok('画面を移ると閉じる', pg.locator('.askbg').count()==0)
  ev("void askYes('戻しますか？\\n今のデータは置き換わります','戻す')"); s('H確かめ'); pg.locator('#askNo').click()
  ev("helpSheet()"); s('I使い方'); pg.fill('.sheet input','るび'); s('J使い方さがす')
  print('窓',dl,'エラー',e)

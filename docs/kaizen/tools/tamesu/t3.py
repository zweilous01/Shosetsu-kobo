import sys,json; sys.path.insert(0,'docs/kaizen/tools'); sys.argv=['x']
import zenbu as z
from yaku import seed
from playwright.sync_api import sync_playwright
H=sys.argv[1] if len(sys.argv)>1 else 'index.html'
def ok(n,c): print('OK ' if c else 'NG ',n)
with sync_playwright() as p:
  br=p.chromium.launch()
  # 古い形（v4の初め・欄なし）
  d=seed(); pg,e=z.open_page(br,H,d=d); ev=pg.evaluate; pg.set_default_timeout(3000)
  ok('古いデータ：話', ev("allEpisodes(findWork('w1')).length")==20); ok('本文そのまま', ev("findWork('w1').chapters[0].episodes[0].body")==d['works'][0]['chapters'][0]['episodes'][0]['body'])
  # バックアップ
  with pg.expect_download() as dl: ev("exportBackup()")
  f='/tmp/kobo_bk.json'; dl.value.save_as(f); b=json.load(open(f)); ok('書き出し', len(b['works'])>=1)
  ev("findWork('w1').title='ちがう題';save()")
  pg.evaluate("location.hash='#/'"); pg.wait_for_timeout(300)
  pg.set_input_files('#importFile', f); pg.wait_for_selector('#askNo'); pg.screenshot(path='/tmp/kobo_I1.png'); pg.locator('#askNo').click(); pg.wait_for_timeout(200); ok('やめる', ev("findWork('w1').title")=='ちがう題')
  pg.set_input_files('#importFile', f); pg.wait_for_selector('#askOk'); pg.locator('#askOk').click(); pg.wait_for_timeout(600); ok('読み込み', ev("findWork('w1').title")=='勇者になんてなりたくなかった')
  open('/tmp/kobo_bad.json','w').write('xx'); pg.set_input_files('#importFile','/tmp/kobo_bad.json'); pg.wait_for_selector('.ask'); pg.screenshot(path='/tmp/kobo_I2.png'); ok('こわれたファイル', pg.locator('#askOk').count()==0); pg.locator('#askNo').click()
  pg.locator('#lbBk').click(); pg.locator('.sheet button',has_text='控えに戻す').click(); pg.wait_for_timeout(300); pg.locator('.sheet button').first.click(); pg.locator('#askOk').click(); pg.wait_for_timeout(500); ok('控えに戻す', ev("findWork('w1').title")=='ちがう題')
  # 書く → 保存 → 開き直し
  pg.evaluate("location.hash='#/e/w1/e19'"); pg.wait_for_timeout(400); pg.locator('#body').tap(); pg.keyboard.insert_text('新しい一文。'); ok('字数', pg.locator('#cnt').inner_text()=='6'); pg.wait_for_timeout(900); pg.reload(); pg.wait_for_timeout(700); ok('開き直しても残る', pg.locator('#body').input_value()=='新しい一文。')
  # 使う機能を隠す
  for k in ['neta','find','ref','tate','goal']: ev("k=>{prefs.off=prefs.off||{};prefs.off[k]=true;savePrefs()}",k)
  ev("route(true)"); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/kobo_I3.png'); print('エラー',e)
  # 何も無い状態
  pg,e=z.open_page(br,H,d={'app':'shosetsu-kobo','version':4,'whiteWorld':1,'works':[]}); pg.screenshot(path='/tmp/kobo_I4.png'); pg.locator('#addWork').click(); pg.wait_for_timeout(400); pg.screenshot(path='/tmp/kobo_I5.png')
  for t in ['synopsis','chars','world','ideas']:
    pg.locator(f'[data-tab={t}]').click(); pg.wait_for_timeout(350); pg.screenshot(path=f'/tmp/kobo_I6{t}.png')
  print('エラー',e)

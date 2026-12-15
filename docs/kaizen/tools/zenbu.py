"""部品「全部の画面」（2026-12-15 作成）
3か月後データで、一覧だけでなく 書く画面・参照窓・プロット・年表・くらべる・相関図・主な窓 まで撮り、
5枚ずつ横に並べた1枚にする。前の版と今の版を見くらべる・「この画面はあとで」を無くすため。

使い方：python3 docs/kaizen/tools/zenbu.py [アプリのhtml] [出力フォルダ] [light|dark] [幅x高さ] [名前の一部（省くと全部）]
出るもの：出力フォルダ/名前.png・narabe-1.png…・画面ごとの点検（横はみ出し・12px未満の字・小さい押す所・うすい字）とコンソールのエラー
"""
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mitsuki import data

HTML = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/zenbu'
THEME = sys.argv[3] if len(sys.argv) > 3 else 'light'
W, H = map(int, (sys.argv[4] if len(sys.argv) > 4 else '360x740').split('x'))
ONLY = sys.argv[5] if len(sys.argv) > 5 else ''
os.makedirs(OUT, exist_ok=True)

def seed():
  d = data(); w = next(x for x in d['works'] if x['id'] == 'w3m')
  P = [w['characters'][i]['id'] for i in (0, 3, 4, 6, 7)]
  w['synopsis'] = '勇者になりたくない高校生が、異世界で勇者にされてしまう話。\n断り続けるうちに、断れない理由が増えていく。'
  w['plots'] = [{'id': 'pl1', 'title': '序破急プロット', 'type': 'johakyu', 'mode': 'page', 'secs': [
    {'id': 's1', 'name': '序', 'text': '召喚された悠真が「やりたくない」と言いながら、王都で居場所を見つける。\n\n・召喚の間。白い床、焦げたにおい。\n・剣が勝手に光る。周りは歓声。悠真だけが青ざめる。\n・詩織とは引き離される。' * 2, 'cards': []},
    {'id': 's2', 'name': '破', 'text': '北の森。逃げることも守ることも選べずに失敗する。' * 6, 'cards': [{'id': 'k1', 'text': 'アルスが肩を裂かれる'}]},
    {'id': 's3', 'name': '急', 'text': '', 'cards': []}]},
    {'id': 'pl2', 'title': '第1章', 'type': 'kishou', 'mode': 'card', 'secs': [{'id': 't%d' % i, 'name': n, 'text': '', 'cards': [{'id': 'tc%d' % i, 'text': '場面のカード。王都の市場で黒いパンを買う'}] if i < 2 else []} for i, n in enumerate('起承転結')]}]
  w['tline'] = {'cols': [{'id': 'a', 'name': 'ストーリー'}, {'id': 'b', 'name': '伏線'}, {'id': 'c', 'name': '', 'char': P[0]}],
    'rows': [{'id': 'r%d' % i, 'when': t, 'cells': {'a': a, 'b': b, 'c': 'ついて行く'}} for i, (t, a, b) in enumerate([('1年 春', '召喚の儀式が行われる', '神官長の目が笑っていない'), ('1年 夏', '北の森へ向かう。四人で出発', ''), ('1年 冬', '森で失敗する', '前の六人の手記')])]}
  w['rels'] = [{'id': 'q%d' % i, 'a': P[a], 'b': P[b], 'label': l, 'dir': dr, 'color': c} for i, (a, b, l, dr, c) in enumerate([(0, 1, '幼なじみ', 'both', '#3fa86a'), (0, 2, '仲間', 'both', '#3a7fd0'), (3, 0, '敵', 'one', '#e2572b'), (1, 4, '師弟', 'both', '#3a7fd0')])]
  for k, (i, h) in enumerate([(0, '172cm'), (3, '158cm'), (4, '181')]):
    w['characters'][i]['prof'] = [['年齢', str(16 + k)], ['身長', h], ['性格', 'まっすぐで、困っている人を放っておけない']]
  w['fusen'] = {'text': '次は勇者に断らせる', 'at': 1700000000000}
  t = '悠真は空を見上げた。「なんで俺が」と言いかけて、やめた。\n　石畳はまだ濡れていて、朝の鐘が遠くで鳴っている。｜王都《ルミナ》の朝は早い。\n「……行くのか」\n　アルスの声は、思ったより静かだった。\n'
  for c in w['chapters'][:1]:
    for e in c['episodes'][:3]: e['body'] = t * 12
  return d

EP = "findWork('w3m').chapters[0].episodes"
go = lambda h: (lambda p: p.evaluate(f"location.hash={h}"))
tap = lambda s: (lambda p: p.locator(s).first.click())
wait = lambda n: (lambda p: p.wait_for_timeout(n))
syn = lambda v: (lambda p: p.evaluate("v=>localStorage.setItem('kobo-synview',JSON.stringify({w3m:v}))", v))
E0 = go(f"'#/e/w3m/'+{EP}[1].id")
C0 = go("'#/c/w3m/'+findWork('w3m').characters[0].id"); X0 = go("'#/x/w3m/'+findWork('w3m').worldItems[1].id"); I0 = go("'#/i/w3m/'+findWork('w3m').ideas[3].id")
T = lambda t: go(f"'#/w/w3m/{t}'")
SHOTS = [
  ('01作品一覧', [go("'#/'")]), ('02作品一覧を選ぶ', [go("'#/'"), tap('.bchk >> nth=1')]), ('03設定', [go("'#/'"), tap('#gear')]), ('04ホームのメニュー', [go("'#/'"), tap('#menu')]), ('05バックアップ', [go("'#/'"), tap('#lbBk')]),
  ('06本文', [T('body')]), ('07本文を選ぶ', [T('body'), tap('#pane .bchk')]), ('08本文の絞り込み', [T('body'), tap('#qFilt')]), ('09作品のメニュー', [T('body'), tap('#wmenu')]), ('10章の編集', [T('body'), tap('#lbChap')]),
  ('11あらすじ', [syn('syn'), T('synopsis')]), ('12プロット', [syn('plot'), T('synopsis')]), ('13プロットの窓', [syn('plot'), T('synopsis'), tap('#pSel')]), ('14年表', [syn('tl'), T('synopsis')]), ('15作品の中をさがす', [T('body'), tap('#wfind'), lambda p: p.fill('#wq', '悠真')]),
  ('16人物', [T('chars')]), ('17人物を選ぶ', [T('chars'), tap('#pane .bchk')]), ('18フォルダの編集', [T('chars'), tap('#lbFld')]), ('19くらべる', [go("'#/k/w3m'")]), ('20相関図', [go("'#/r/w3m'")]),
  ('21世界観', [T('world')]), ('22世界観の絞り込み', [T('world'), tap('#qFilt')]), ('23分類の編集', [T('world'), tap('#lbCat')]), ('24ネタ帳', [T('ideas')]), ('25ゴミ箱', [go("'#/'"), tap('#lbTrash')]),
  ('26書く画面', [E0]), ('27書く画面のメニュー', [E0, tap('#edMenu')]), ('28字数の窓', [E0, tap('#cntBtn')]), ('29タグの窓', [E0, tap('#tagBtn')]), ('30資料の窓', [E0, tap('#refBtn')]),
  ('31参照窓', [E0, lambda p: p.evaluate("rwOpen(findWork('w3m'),'pl1')")]), ('32参照窓を固定', [E0, lambda p: p.evaluate("rwLoad().dock=true;rwOpen(findWork('w3m'),'pl1')")]), ('33本文の中をさがす', [lambda p: p.evaluate("rwLoad().dock=false;rwClose(findWork('w3m'))"), E0, tap('#findBtn'), lambda p: p.fill('#fq', '悠真')]), ('34縦書き', [E0, tap('#tateBtn')]), ('35話を分ける', [E0, tap('#edMenu'), lambda p: p.locator('.sheet button', has_text='分ける').first.click()]),
  ('36人物の画面', [C0]), ('37世界観の画面', [X0]), ('38ネタの画面', [I0]), ('39色の窓', [C0, tap('#colBtn')]), ('40欄を足す', [C0, tap('.profadd')]),
]
CHECK = """(()=>{const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0&&getComputedStyle(e).visibility!=='hidden'};
 const out={};if(document.documentElement.scrollWidth>innerWidth)out.横はみ出し=document.documentElement.scrollWidth;
 const s=new Set(),c=new Set();const rgb=v=>{const m=v.match(/[\\d.]+/g);return m?m.map(Number):[0,0,0,0]};const lum=a=>{const f=a.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
 const bgOf=e=>{for(;e;e=e.parentElement){const b=rgb(getComputedStyle(e).backgroundColor);if(b.length<4||b[3]>.9)return b}return [255,255,255]};
 [...document.querySelectorAll('body *')].filter(e=>vis(e)&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())).forEach(e=>{const st=getComputedStyle(e),f=parseFloat(st.fontSize);if(f<12)s.add(f+':'+e.textContent.trim().slice(0,8));
  const a=lum(rgb(st.color)),b=lum(bgOf(e)),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(r<4.4&&!e.closest('[disabled],.off,.chk,mark,.rmap'))c.add(r.toFixed(1)+':'+e.textContent.trim().slice(0,10))});
 const t=new Set();document.querySelectorAll('button').forEach(b=>{if(!vis(b))return;const r=b.getBoundingClientRect();if(r.height<36||r.width<32)t.add(Math.round(r.width)+'x'+Math.round(r.height)+':'+(b.textContent.trim().slice(0,8)||b.getAttribute('aria-label')||b.id))});
 if(s.size)out.小さい字=[...s].slice(0,6);if(c.size)out.うすい字=[...c].slice(0,8);if(t.size)out.小さい押す所=[...t].slice(0,8);return out})()"""

def open_page(br, html, theme=THEME, w=W, h=H, d=None, dsf=1):
  """ほかの試しからも使う：3か月後データ入りのアプリを開いたページを返す（errs＝出たエラー）"""
  ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=True, is_mobile=True, color_scheme=theme, locale='ja-JP', timezone_id='Asia/Tokyo')
  pg = ctx.new_page(); errs = []
  pg.on('pageerror', lambda e: errs.append(str(e)))
  yomi = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'yomimono.json')
  def serve(r):
    u = r.request.url.split('#')[0].split('?')[0]
    if u.endswith('yomimono.json'): r.fulfill(path=yomi, content_type='application/json')
    elif u.endswith('/'): r.fulfill(body=open(html, encoding='utf-8').read(), content_type='text/html')
    else: r.fulfill(status=404, body='')
  pg.route('http://app.test/**', serve)
  pg.goto('http://app.test/'); pg.wait_for_timeout(300)
  pg.evaluate("""d=>new Promise(res=>{const r=indexedDB.open('shosetsu-kobo',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(d,'data');t.oncomplete=()=>res()}})""", d or seed())
  pg.evaluate("localStorage.clear();localStorage.setItem('kobo-room',ROOM_VER)")
  pg.goto('about:blank'); pg.goto('http://app.test/'); pg.wait_for_timeout(700)
  return pg, errs

def main():
  with sync_playwright() as p:
    br = p.chromium.launch(); pg, errs = open_page(br, HTML); files = []
    pg.set_default_timeout(4000)
    for name, steps in SHOTS:
      if ONLY and ONLY not in name: continue
      try:
        pg.evaluate("document.querySelectorAll('.sheet-bg,.vview').forEach(x=>x.remove());endAll()"); pg.evaluate("location.hash='#/w/none'"); pg.wait_for_timeout(80)
        for s in steps: s(pg); pg.wait_for_timeout(260)
        pg.wait_for_timeout(200)
        f = f'{OUT}/{name}.png'; pg.screenshot(path=f); files.append(f)
        c = pg.evaluate(CHECK)
        if c: print(name, json.dumps(c, ensure_ascii=False))
      except Exception as e: print('NG', name, str(e).split('\n')[0][:160])
    br.close()
  if errs: print('エラー', errs[:5])
  for n in range(0, len(files), 5):
    g = files[n:n + 5]; im = Image.new('RGB', (W * len(g) + 8 * (len(g) - 1), H), (128, 128, 128))
    for i, f in enumerate(g): im.paste(Image.open(f), (i * (W + 8), 0))
    im.save(f'{OUT}/narabe-{n // 5 + 1}.png')

if __name__ == '__main__': main()

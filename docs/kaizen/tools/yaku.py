"""部品「使う人役」の道具（2026-12-02 作成）
使う人役（別の担当）が、コードを見ずにスクショだけでアプリを操作するための道具。
1回呼ぶごとに、それまでの操作を最初からやり直してから新しい操作を1つ足し、スクショを1枚撮る。

使い方：
  python3 yaku.py <へや> start [アプリのhtml] [light|dark] [3m]  … 最初から（作品一覧の画面）。html を省くと今の index.html
                                                  room を付けると確認部屋も作る（手順どおりに試すとき）
                                                  3m を付けると「3か月後データ」（mitsuki.py。人物40・世界観60・話80・ネタ120）で始める（2026-12-03）
  python3 yaku.py <へや> tap X Y               … (X,Y) を押す（スクショの左上が 0,0。幅360×高さ740）
  python3 yaku.py <へや> long X Y              … (X,Y) を長押し（約0.7秒）
  python3 yaku.py <へや> type 文字             … いま入力中の欄に文字を打つ
  python3 yaku.py <へや> swipe X1 Y1 X2 Y2     … 指でなぞる（スクロール・横スワイプ）
  python3 yaku.py <へや> back                  … スマホの戻る（◁）
  python3 yaku.py <へや> answer 文字           … 次に出る入力の窓（「名前を入れて」など）に、この文字で答える
  python3 yaku.py <へや> undo                  … 自分の最後の操作を取り消す（押し間違えたとき）
  python3 yaku.py <へや> show                  … 何もせず、今の画面をもう一度撮る
出るもの：<へや>/shot-N.png（Read で見る）と、出たお知らせ・入力の窓の文字
"""
import asyncio, sys, json, os, re
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mitsuki import data as mitsuki_data
W, H = 360, 740

def seed():
  COL = ['#8a3b2e', '#3a5f9a', '#4f7d3a', '#6b4a9a', '', '#c0763a', '', '#9a4a7a', '', '#2f7a78']
  ppl = [('悠真', '主人公', '勇者に選ばれた高校生。勇者になりたくない。口癖は「なんで俺が」'),
         ('詩織', 'ヒロイン', '悠真の幼なじみ。一緒に召喚された。教会に保護される'),
         ('青葉', '仲間', '弓使い。無口'), ('アルス', '王子', '第二王子。悠真を利用しようとする'),
         ('ベルナ', '騎士団長', '王都の騎士団長。厳しいが面倒見がいい'), ('', '', '北の森に住む魔女。名前はまだ決めていない'),
         ('カイル', '敵の幹部', '魔王軍の幹部。元は人間'), ('ディーナ', '商人', '旅の商人。情報屋も兼ねる'),
         ('エルザ', '教会の聖女', '詩織を保護する。裏がある'), ('ファルコ', '魔王', '最後の敵（仮）')]
  chars = [{'id': f'p{i}', 'name': n, 'role': r, 'color': COL[i], 'body': b} for i, (n, r, b) in enumerate(ppl)]
  wd = [('王都ルミナ', '地名', '大陸の中央の都。城と教会がある', ['p3', 'p4']),
        ('', '', '魔力は血に宿る。召喚された者は魔力が多い。悠真は特に多いが本人は知らない', ['p0']),
        ('北の森', '地名', '魔女が住む。入ると方角が分からなくなる', ['p5']),
        ('聖光教会', '宗教、組織', '大陸で一番大きい宗教。勇者召喚を行う', ['p8', 'p1']),
        ('騎士団', '組織', '王都を守る。団長はベルナ', ['p4']),
        ('', '', '詩織は教会で治癒の魔法を覚える。エルザは何かを隠している', ['p1', 'p8']),
        ('魔王軍', '組織', '北の果てから攻めてくる', ['p6', 'p9']),
        ('通貨', '', '金貨・銀貨・銅貨。銀貨10枚で金貨1枚', []),
        ('勇者の剣', '道具', '選ばれた者しか抜けない。悠真は抜けてしまった', ['p0']),
        ('古い神', '宗教', '教会より前に信じられていた神。魔女はこちらを信じる', ['p5']),
        ('港町セイル', '地名', 'ディーナの店がある', ['p7']),
        ('召喚の儀式', '魔法', '百年に一度。代わりに何かを失う', [])]
  worlds = [{'id': f'x{i}', 'title': t, 'cat': c, 'color': '', 'body': b, 'tags': tg} for i, (t, c, b, tg) in enumerate(wd)]
  chs = []
  n = 0
  for ci, ct in enumerate(['第1章　召喚', '第2章　王都', '第3章　北へ']):
    eps = []
    for k in range(7 if ci < 2 else 6):
      n += 1
      tags = [['p0', 'p1'], ['p0', 'x0'], ['p0', 'p3'], ['p1', 'p8', 'x3'], ['p0', 'p4', 'x4'], ['p0', 'p2']][n % 6]
      eps.append({'id': f'e{n}', 'title': f'第{n}話', 'body': ('悠真は空を見上げた。「なんで俺が」と言いかけて、やめた。' * 40) if n < 19 else '', 'tags': tags, 'updatedAt': 1700000000000 + n})
    chs.append({'id': f'c{ci}', 'title': ct, 'episodes': eps})
  ideas = [{'id': f'i{k}', 'text': t, 'tags': tg, 'used': k in (2, 5), 'epIds': ['e3'] if k == 0 else [], 'createdAt': 1700000000000 + k}
           for k, (t, tg) in enumerate([('終盤でアルスが悠真をかばう', ['p3', 'p0']), ('詩織の治癒魔法に代償がある', ['p1']), ('通貨の話を市場の場面で出す', ['x7']),
                                        ('魔女の名前を決める', ['p5']), ('勇者の剣が喋る？', ['x8']), ('第1話の冒頭を雨にする', []), ('カイルの過去編', ['p6']),
                                        ('ベルナと悠真の稽古', ['p4', 'p0']), ('教会の地下に古い神の像', ['x3', 'x9']), ('ディーナが裏切る？', ['p7']),
                                        ('青葉の弓の由来', ['p2']), ('召喚で失ったもの＝悠真の記憶', ['x11', 'p0']), ('港町で休む話', ['x10']),
                                        ('エルザの正体', ['p8']), ('ラストは悠真が剣を捨てる', ['p0', 'x8'])])]
  return {'app': 'shosetsu-kobo', 'version': 4, 'whiteWorld': 1, 'lastBackupAt': int(__import__('time').time()*1000) - 3600000,
          'works': [{'id': 'w1', 'title': '勇者になんてなりたくなかった', 'createdAt': 1, 'updatedAt': 2, 'chapters': chs, 'synopsis': '勇者になりたくない高校生が、異世界で勇者にされてしまう話。',
                     'worldItems': worlds, 'ideas': ideas, 'characters': chars, 'epGoal': 0}]}

async def run(room, acts, html_path):
  html = open(html_path, encoding='utf-8').read()
  m = re.search(r"ROOM_VER = '([^']+)'", html)
  room_ver = m.group(1) if m else 'v0'
  notes = []
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    theme = acts[0].get('theme', 'light') if acts else 'light'
    big = bool(acts and acts[0].get('big'))
    c = await b.new_context(viewport={'width': W, 'height': H}, has_touch=True, is_mobile=True, color_scheme=theme, device_scale_factor=1, locale='ja-JP')
    pg = await c.new_page()
    await pg.route('http://app.test/**', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url.split('#')[0].endswith('/') else (r.fulfill(path=os.path.join(HERE, '..', '..', '..', 'yomimono.json'), content_type='application/json') if 'yomimono.json' in r.request.url else r.fulfill(status=404, body='')))
    if not (acts and acts[0].get('room')):   # room を付けると確認部屋を作らせる（確認部屋の手順どおりに試すとき・2026-12-03）
      await pg.add_init_script(f"try{{localStorage.setItem('kobo-room','{room_ver}');localStorage.setItem('kobo-room-v','{room_ver}')}}catch(e){{}}")
    answers = []
    cur = {'dlg': None, 'changed': False}
    async def on_dialog(d):
      msg = d.message
      if d.type == 'prompt' or d.type == 'confirm':
        if answers:
          a = answers.pop(0); cur['dlg'] = f'入力の窓「{msg}」に「{a}」と答えました'; await d.accept(a)
        else:
          cur['dlg'] = f'入力の窓が出ました：「{msg}」（答えるには answer 文字 のあと、もう一度同じ所を押す。今回は「キャンセル」しました）'; await d.dismiss()
      else:
        cur['dlg'] = f'お知らせの窓：「{msg}」'; await d.accept()
    pg.on('dialog', lambda d: asyncio.ensure_future(on_dialog(d)))
    await pg.goto('http://app.test/')
    await pg.wait_for_timeout(300)
    await pg.evaluate("""d=>new Promise(res=>{const r=indexedDB.open('shosetsu-kobo',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(d,'data');t.oncomplete=()=>res()}})""", mitsuki_data() if big else seed())
    await pg.evaluate("localStorage.removeItem('kobo-last-spot')")
    if acts and acts[0].get('room'): await pg.evaluate("localStorage.removeItem('kobo-room')")   # データを入れ直したので、確認部屋を作り直させる
    await pg.goto('http://app.test/#/'); await pg.reload(); await pg.wait_for_timeout(700)
    cdp = await c.new_cdp_session(pg)
    async def touch(x, y, hold):
      await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
      await pg.wait_for_timeout(hold)
      await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    for i, a in enumerate(acts[1:]):
      cur['dlg'] = None
      k = a['k']
      if k == 'tap':
        await touch(a['x'], a['y'], 60)
      elif k == 'long':
        await touch(a['x'], a['y'], 750)
      elif k == 'type':
        await pg.keyboard.insert_text(a['t'])
      elif k == 'swipe':
        x1, y1, x2, y2 = a['p']
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x1, 'y': y1}]})
        for s in range(1, 11):
          await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x1 + (x2 - x1) * s / 10, 'y': y1 + (y2 - y1) * s / 10}]})
          await pg.wait_for_timeout(16)
        await pg.wait_for_timeout(120)   # 指を止めてから離す（はじく動き＝慣性スクロールを出さない）
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await pg.wait_for_timeout(300)
        # 2026-12-02：やり直すたびにスクロールの止まる位置が数十pxずれ、使う人役が見た画面と違う行を押していた。
        # 1回目に止まった位置を覚えておき、やり直しでは同じ位置にそろえる
        st = await pg.evaluate("[scrollY,(document.querySelector('.sheet')||{}).scrollTop||0]")
        if 'st' in a: await pg.evaluate("s=>{scrollTo(0,s[0]);const q=document.querySelector('.sheet');if(q)q.scrollTop=s[1]}", a['st'])
        else: a['st'] = st; cur['changed'] = True
      elif k == 'back':
        await pg.evaluate('history.back()')
      elif k == 'answer':
        answers.append(a['t'])
      await pg.wait_for_timeout(450)
      if i == len(acts) - 2 and cur['dlg']: notes.append(cur['dlg'])
    toast = await pg.evaluate("[...document.querySelectorAll('.toast')].map(t=>t.textContent).join(' / ')")
    if toast: notes.append(f'画面の下のお知らせ：「{toast}」')
    n = len([f for f in os.listdir(room) if f.startswith('shot-')]) + 1
    path = os.path.join(room, f'shot-{n}.png')
    await pg.screenshot(path=path)
    await b.close()
  if cur['changed']: json.dump(acts, open(os.path.join(room, 'actions.json'), 'w'), ensure_ascii=False)
  return path, notes

def main():
  room, cmd, *rest = sys.argv[1:]
  os.makedirs(room, exist_ok=True)
  af = os.path.join(room, 'actions.json')
  acts = json.load(open(af)) if os.path.exists(af) and cmd != 'start' else []
  if cmd == 'start':
    html = os.path.abspath(rest[0]) if rest else os.path.abspath(os.path.join(HERE, '..', '..', '..', 'index.html'))
    theme = 'dark' if 'dark' in rest else 'light'
    for f in os.listdir(room):
      if f.startswith('shot-'): os.remove(os.path.join(room, f))
    acts = [{'k': 'start', 'html': html, 'theme': theme, 'big': '3m' in rest, 'room': 'room' in rest}]
  elif not acts:
    print('先に start してください'); return
  elif cmd in ('tap', 'long'):
    acts.append({'k': cmd, 'x': float(rest[0]), 'y': float(rest[1])})
  elif cmd == 'type' or cmd == 'answer':
    acts.append({'k': cmd, 't': ' '.join(rest)})
  elif cmd == 'swipe':
    acts.append({'k': 'swipe', 'p': [float(v) for v in rest[:4]]})
  elif cmd == 'back':
    acts.append({'k': 'back'})
  elif cmd == 'undo':
    if len(acts) > 1: acts.pop()
  elif cmd == 'show':
    pass
  else:
    print('知らない操作です：', cmd); return
  json.dump(acts, open(af, 'w'), ensure_ascii=False)
  path, notes = asyncio.run(run(room, acts, acts[0]['html']))
  print(path)
  for n in notes: print(n)

if __name__ == '__main__':
  main()

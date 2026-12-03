"""部品「相関図の重なり点検」（2026-12-03 作成・点検表 #35）
ジヘッドさんの本物の形（13人・関係9・囲み3。2026-12-03 19:29 のスクショ）と、3か月後の形（人物40から24人・関係30・囲み5）で
相関図の「見る」「編集」を撮り、札・丸・囲みの名前・線の重なりを数える。

使い方：python3 docs/kaizen/tools/sokan.py [アプリのhtml] [出力のフォルダ]
出るもの：<フォルダ>/sokan_<形>_<幅>_<明暗>_<見る|編集>.png と、重なりの数（NG が0になるまで公開しない）
  札×札＝札どうしが重なる／札×丸＝札が人の丸にかかる／札×名＝札が囲みの名前にかかる／札×枠＝札が囲みの線にかかる
  札×線＝札の上をほかの関係の線が通る／線×丸＝線がほかの人の丸の近く（8px 以内）を通る／線×名＝線が囲みの名前の上を通る
  遠い札＝札の四角が自分の線から 14px より離れている（どの線の札か分からない）
"""
import asyncio, sys, os, json
from playwright.async_api import async_playwright

HTML = open(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.html') else 'index.html', encoding='utf-8').read() if os.path.exists(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.html') else 'index.html') else ''
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sokan'
os.makedirs(OUT, exist_ok=True)

# 前の版（マス 104×116・余白18）での置き場所
def px(c, r): return [18 + c * 104 + 52, 18 + r * 116 + 58]

def honmono():
  P = [('k1', '幹部B-1', '', 0, 0), ('k2', '幹部B-2', '', 1, 0), ('ak', '悪人', '', 2, 0), ('kc', '幹部C', '', 1, 1), ('ms', '魔族指揮官', '', 2, 1),
       ('ss', '佐々木啓太', '', 0, 2), ('yu', '悠真', '#d04848', 1, 2), ('ky', '完成勇者', '', 2, 2), ('ao', '青葉', '#4f7d3a', 1, 3), ('si', '詩織', '#3a5f9a', 2, 3),
       ('mz', '水野帆波', '#4f7d3a', 0, 4), ('yk', '雪代湊', '', 1, 4), ('hi', '日和', '', 2, 4)]
  chars = [{'id': i, 'name': n, 'role': '', 'color': c, 'body': '', 'folder': ''} for i, n, c, _, _ in P]
  pos = {i: px(cc, rr) for i, _, _, cc, rr in P}
  G = [{'id': 'g1', 'name': '敵対陣営', 'color': '#e2572b', 'members': ['k1', 'k2', 'ak', 'kc', 'ms']},
       {'id': 'g2', 'name': '主人公陣営', 'color': '#3a6fd0', 'members': ['ss', 'yu', 'ky', 'ao', 'si']},
       {'id': 'g3', 'name': '主人公側モブ', 'color': '#e3a21a', 'members': ['mz', 'yk', 'hi']}]
  R = [('kc', 'yu', '師弟', '#e3a21a'), ('yu', 'ky', '憧れ', '#e6789f'), ('ss', 'yu', '元仲間', '#3fa7b0'), ('yu', 'ao', '親友', '#e3a21a'),
       ('yu', 'si', '恋人', '#e6789f'), ('ao', 'si', '仲間', '#3a6fd0'), ('mz', 'ao', '恋人', '#e6789f'), ('yk', 'si', '兄弟', '#e3a21a'), ('hi', 'si', '幼なじみ', '#4f9a3a')]
  rels = [{'id': f'r{k}', 'a': a, 'b': b, 'label': l, 'dir': 'both', 'color': c} for k, (a, b, l, c) in enumerate(R)]
  return chars, pos, G, rels

def ookii():
  import random
  random.seed(7)
  names = ['悠真', '詩織', '青葉', 'アルス', 'ベルナ', 'カイル', 'ディーナ', 'エルザ', 'ファルコ', 'ミナ', 'ルーク', 'セレス', 'ガロウ', 'ノエル', 'リリ',
           'オルガ', '佐々木啓太', '水野帆波', '雪代湊', '日和', 'ヴィクトル', 'シオン', 'マルタ', '魔族指揮官']
  COL = ['#d04848', '#3a5f9a', '#4f7d3a', '', '#c0763a', '', '#9a4a7a', '', '#2f7a78', '']
  chars = [{'id': f'c{i}', 'name': n, 'role': '', 'color': COL[i % 10], 'body': '', 'folder': ''} for i, n in enumerate(names)]
  ids = [c['id'] for c in chars]
  G = [{'id': 'g1', 'name': '主人公陣営', 'color': '#3a6fd0', 'members': ids[0:5]}, {'id': 'g2', 'name': '王都', 'color': '#4f9a3a', 'members': ids[3:9]},
       {'id': 'g3', 'name': '魔王軍', 'color': '#e2572b', 'members': ids[9:14]}, {'id': 'g4', 'name': '教会', 'color': '#8a5ad0', 'members': ids[14:18]},
       {'id': 'g5', 'name': 'モブ', 'color': '#e3a21a', 'members': ids[18:24]}]
  L = ['恋人', '片思い', '親友', '幼なじみ', '仲間', '兄弟', '師弟', 'ライバル', '敵', '元恋人', '恩人', '憧れ', '主従', '家族']
  CC = {'恋人': '#e6789f', '片思い': '#e6789f', '憧れ': '#e6789f', '元恋人': '#3fa7b0', '敵': '#e2572b', 'ライバル': '', '兄弟': '#e3a21a', '家族': '#e3a21a',
        '親友': '#4f9a3a', '幼なじみ': '#4f9a3a', '仲間': '#3a6fd0', '師弟': '#3a6fd0', '主従': '#3a6fd0', '恩人': ''}
  seen = set(); rels = []
  while len(rels) < 30:
    a, b = random.sample(ids[:20] if len(rels) < 22 else ids, 2)
    k = tuple(sorted((a, b)))
    if k in seen and len(rels) % 7: continue
    seen.add(k); l = random.choice(L)
    rels.append({'id': f'r{len(rels)}', 'a': a, 'b': b, 'label': l, 'dir': random.choice(['both', 'both', 'one']), 'color': CC[l]})
  return chars, {}, G, rels

def data(kind):
  chars, pos, G, rels = honmono() if kind == 'honmono' else ookii()
  w = {'id': 'wr', 'title': '勇者になんてなりたくなかった', 'createdAt': 1, 'updatedAt': 2, 'chapters': [], 'synopsis': '', 'worldItems': [], 'ideas': [],
       'characters': chars, 'epGoal': 0, 'catColors': {}, 'folders': {'chars': [], 'world': [], 'ideas': []},
       'rels': rels, 'relPos': pos, 'relGroups': G}
  if pos: w.update({'relGrid': 1, 'relPack': 1})
  return {'app': 'shosetsu-kobo', 'version': 4, 'whiteWorld': 1, 'works': [w], 'lastBackupAt': 0}

MEASURE = r"""(()=>{
 const R=e=>e.getBoundingClientRect(), ov=(a,b,m=0)=>a.left<b.right-m&&b.left<a.right-m&&a.top<b.bottom-m&&b.top<a.bottom-m;
 const labs=[...document.querySelectorAll('.rlab')], nodes=[...document.querySelectorAll('.rnode .rc')], names=[...document.querySelectorAll('.rgname')];
 const gps=[...document.querySelectorAll('.rgp')].map(el=>{const n=el.getTotalLength(),m=el.getScreenCTM(),pts=[];for(let i=0;i<=200;i++){const p=el.getPointAtLength(n*i/200);pts.push([p.x*m.a+m.e,p.y*m.d+m.f])}return {pts}});
 const segs=[...document.querySelectorAll('.rsvg [data-rel]')].map(el=>{const n=el.getTotalLength(),m=el.getScreenCTM(),pts=[];for(let i=0;i<=40;i++){const p=el.getPointAtLength(n*i/40);pts.push([p.x*m.a+m.e,p.y*m.d+m.f])}return {rel:el.dataset.rel,a:el.dataset.a,b:el.dataset.b,pts}});
 const out={'札×札':[],'札×丸':[],'札×名':[],'札×枠':[],'札×線':[],'線×丸':[],'線×名':[],'遠い札':[]};
 const T=e=>e.textContent.trim().slice(0,6);
 labs.forEach((l,i)=>{const a=R(l);
  labs.slice(i+1).forEach(m=>{if(ov(a,R(m),1))out['札×札'].push(T(l)+'/'+T(m))});
  nodes.forEach(n=>{const b=R(n),cx=(b.left+b.right)/2,cy=(b.top+b.bottom)/2,r=b.width/2,dx=Math.max(a.left-cx,0,cx-a.right),dy=Math.max(a.top-cy,0,cy-a.bottom);if(Math.hypot(dx,dy)<r-1)out['札×丸'].push(T(l)+'/'+T(n))});
  names.forEach(n=>{if(ov(a,R(n),1))out['札×名'].push(T(l)+'/'+T(n))});
  gps.forEach(g=>{if(g.pts.some(p=>p[0]>a.left+2&&p[0]<a.right-2&&p[1]>a.top+2&&p[1]<a.bottom-2))out['札×枠'].push(T(l))});
  segs.forEach(s=>{if(s.rel!==l.dataset.rel&&s.pts.some(p=>p[0]>a.left+2&&p[0]<a.right-2&&p[1]>a.top+2&&p[1]<a.bottom-2))out['札×線'].push(T(l))});
  const own=segs.filter(s=>s.rel===l.dataset.rel).flatMap(s=>s.pts);
  if(own.length){const d=Math.min(...own.map(p=>Math.hypot(Math.max(a.left-p[0],0,p[0]-a.right),Math.max(a.top-p[1],0,p[1]-a.bottom))));if(d>14&&!l.dataset.lead)out['遠い札'].push(T(l)+' '+Math.round(d)+'px')}
 });
 const nodeById={};document.querySelectorAll('.rnode').forEach(n=>nodeById[n.dataset.id]=R(n.querySelector('.rc')));
 segs.forEach(s=>{Object.entries(nodeById).forEach(([id,b])=>{if(id===s.a||id===s.b)return;const cx=(b.left+b.right)/2,cy=(b.top+b.bottom)/2,r=b.width/2;if(s.pts.some(p=>Math.hypot(p[0]-cx,p[1]-cy)<r+8))out['線×丸'].push(s.rel)});
  names.forEach(n=>{const b=R(n);if(s.pts.some(p=>p[0]>b.left&&p[0]<b.right&&p[1]>b.top&&p[1]<b.bottom))out['線×名'].push(s.rel+'/'+T(n))})});
 const small=[...document.querySelectorAll('.rlab,.rnode b,.rgname')].map(e=>parseFloat(getComputedStyle(e).fontSize)*(R(e).width/(e.offsetWidth||1))).filter(f=>f<12.5).length;
 out['見た目12.5px未満の字']=small; out['横はみ出し']=document.documentElement.scrollWidth>innerWidth;
 return out})()"""

async def main():
  html = HTML; total = 0
  async with async_playwright() as p:
    br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for kind in ('honmono', 'ookii'):
      for (W, H) in ((360, 740), (390, 780)):
        for theme in ('light', 'dark'):
          ctx = await br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, has_touch=True, is_mobile=True, color_scheme=theme)
          pg = await ctx.new_page(); errs = []
          pg.on('pageerror', lambda e: errs.append(str(e)))
          await pg.route('http://app.test/**', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url.split('#')[0].endswith('/') else r.fulfill(status=404, body=''))
          await pg.goto('http://app.test/'); await pg.wait_for_timeout(300)
          await pg.evaluate("""d=>new Promise(res=>{const r=indexedDB.open('shosetsu-kobo',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(d,'data');t.oncomplete=()=>res()}})""", data(kind))
          await pg.evaluate("localStorage.setItem('kobo-room','v99');localStorage.setItem('kobo-room-v','v99');localStorage.setItem('kobo-relview','map')")
          await pg.reload(); await pg.wait_for_timeout(700)
          await pg.evaluate("location.hash='#/r/wr'"); await pg.wait_for_timeout(700)
          for mode in ('見る', '編集'):
            if mode == '編集':
              b = await pg.query_selector('#rmode')
              if b: await b.click(); await pg.wait_for_timeout(500)
            m = await pg.evaluate(MEASURE)
            n = sum(len(v) for k, v in m.items() if isinstance(v, list))
            if theme == 'light': total += n
            f = f'{OUT}/sokan_{kind}_{W}_{theme}_{mode}.png'
            await pg.screenshot(path=f, full_page=False)
            # 図の全体（スクロールした先も）
            await pg.evaluate("(()=>{const m=document.getElementById('rmap');if(m){m.style.bottom='auto';m.style.height=m.scrollHeight+'px'}})()")
            await pg.set_viewport_size({'width': W, 'height': max(H, await pg.evaluate("(document.getElementById('rmap')?.scrollHeight||0)+120"))})
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f.replace('.png', '_zentai.png'))
            await pg.set_viewport_size({'width': W, 'height': H})
            await pg.evaluate("(()=>{const m=document.getElementById('rmap');if(m){m.style.bottom='';m.style.height=''}})()")
            if theme == 'light' or errs:
              print(kind, W, theme, mode, 'NG数', n, json.dumps({k: v for k, v in m.items() if v}, ensure_ascii=False), ('エラー ' + ' / '.join(errs)) if errs else '')
          await ctx.close()
    await br.close()
  print('合計（明るい）', total)

if __name__ == "__main__": asyncio.run(main())

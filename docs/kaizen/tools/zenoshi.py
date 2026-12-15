"""部品「全部のボタンを押す」（2026-12-15 作成）
zenbu.py の画面ごとに、見えているボタンを1つずつ押して、エラー・スマホの窓（prompt など）が出ないか見る。
1つ押すたびにデータを元に戻す。時間がかかる（約10分）ので、共通部品（窓の開き方・下の帯）を変えた回だけ。
使い方：python3 docs/kaizen/tools/zenoshi.py [画面の名前の一部]"""
import sys, os
A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zenbu as z
from playwright.sync_api import sync_playwright
VIS = "[...document.querySelectorAll('button,summary,th[data-col],.sfh,.pcard,label.cfree')].filter(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom>0&&r.top<innerHeight&&!b.disabled&&!(b.closest('.sheet-bg,.sheet.inl,.vview')?false:document.querySelector('.sheet-bg:not(.inlbg),.vview'))})"
def main():
  n = 0
  with sync_playwright() as p:
    br = p.chromium.launch(); pg, errs = z.open_page(br, 'index.html'); pg.set_default_timeout(3000); dl = []
    pg.on('dialog', lambda d: (dl.append(d.message), d.dismiss()))
    pg.evaluate("window.__d=JSON.stringify(data);window.__p={...prefs};window.open=()=>null;window.print=()=>{};HTMLAnchorElement.prototype.click=()=>{}")
    def reset(steps):
      pg.evaluate("()=>{document.querySelectorAll('.sheet-bg,.vview,.printview,.askbg').forEach(x=>x.remove());endAll();data=JSON.parse(window.__d);undoStack=[];redoStack=[];['kobo-refwin','kobo-fold','kobo-sfold','kobo-cmp'].forEach(k=>localStorage.removeItem(k));Object.keys(filters).forEach(k=>delete filters[k]);Object.keys(charSel).forEach(k=>delete charSel[k]);Object.keys(worldView).forEach(k=>delete worldView[k]);hideUsed=false;prefs={...window.__p};rwS=null;relMode='view';location.hash='#/w/none'}"); pg.wait_for_timeout(40)
      for s in steps: s(pg); pg.wait_for_timeout(120)
    for name, steps in z.SHOTS:
      if A and A[0] not in name: continue
      try: reset(steps); m = pg.evaluate(VIS + '.length')
      except Exception as e: print('NG 開けない', name, str(e)[:100]); continue
      for i in range(min(m, 45)):
        try:
          if i: reset(steps)
          a = len(errs); b = len(dl)
          lab = pg.evaluate("i=>{const b=" + VIS + "[i];if(!b)return '';const t=(b.textContent.trim()||b.getAttribute('aria-label')||b.id).slice(0,24);b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));b.click();return t}", i); pg.wait_for_timeout(90); n += 1
          if len(errs) > a: print('NG', name, '｜', lab, '｜', errs[-1][:160])
          if len(dl) > b: print('NG スマホの窓', name, lab, dl[-1][:60])
          w = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
          if w[0] > w[1] + 1: print('NG 横はみ出し', name, '｜', lab, w)
        except Exception as e: print('NG 止まった', name, i, str(e).split('\n')[0][:120])
  print('押した数', n, '・エラー', len(errs))
main()

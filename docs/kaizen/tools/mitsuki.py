"""部品「3か月後データ」を作る道具（2026-12-03 作成）
ジヘッドさんがこのまま3か月書いたときの量と散らかり方のデータを作る（sakimawari.md の「3か月後データ」）。
- 人物40（フォルダ5つ＋フォルダなし。名前が空で設定だけの人3。色8色と白）
- 世界観60（名前なしで中身から書いた項目・人物の話が混ざった項目・分類が2つ以上・分類なし・空2）
- 章8・話80（タグ5つ以上の話・タグなしの話・空の話2）
- ネタ120（フォルダなし半分・使った30・題の無い長いネタ・人物タグ付き・空2）
- 分類12（色付き・色なし）
毎回同じ物ができる（乱数の種を決めてある）。

使い方：
  python3 docs/kaizen/tools/mitsuki.py                 … /tmp/mitsuki.json に書く（アプリの「バックアップを読み込む」で読める形）
  python3 docs/kaizen/tools/mitsuki.py 出力先.json
ほかの道具から：  from mitsuki import data   →  data() が保存データ（dict）を返す
"""
import json, random, sys

COL = ['#8a3b2e', '#c0763a', '#b59a2a', '#4f7d3a', '#2f7a78', '#3a5f9a', '#6b4a9a', '#9a4a7a', '']
CAT_COL = ['#c0563a', '#d99a2b', '#a89a2a', '#6f9a3a', '#3f9aa8', '#5a8ad0', '#8a6ad0', '#d06a9a', '', '', '', '']
CATS = ['地名', '組織', '宗教', '魔法', '道具', '食べ物', '歴史', '種族', '暮らし', '単位', '言葉', '考え中']
F_CH = ['主人公陣営', '敵対陣営', '主人公側モブ', '中立モブ', '敵対モブ']
F_W = ['根底（世界のしくみ）', '表層（暮らし・文化）', '調べもの・考え中']
F_I = ['場面のかけら', 'テーマ', '依頼']
SEI = ['悠', '詩', '青', 'アル', 'ベル', 'カイ', 'ディ', 'エル', 'ファル', 'ミラ', 'ロウ', 'セレ', 'ノア', 'リオ', 'ガル', 'ユナ', 'ハル', 'キリ', 'ソラ', 'レン']
MEI = ['真', '織', '葉', 'ス', 'ナ', 'ル', 'ーナ', 'ザ', 'コ', 'ベル', 'ド', 'ネ', 'ン', 'ト', 'フ']
ROLE = ['主人公', 'ヒロイン', '仲間', '王子', '騎士', '商人', '魔女', '聖女', '幹部', '兵士', '村人', '宿の主人', '', '']
BUN = ['召喚された者は魔力が多い。本人は知らない。', '北の森は方角が分からなくなる。', '教会は勇者召喚を行う。裏がある。',
       '銀貨10枚で金貨1枚。', '騎士団は王都を守る。', '魔王軍は北の果てから攻めてくる。', 'この国では春に祭りがある。',
       '詩織は教会で治癒の魔法を覚える。', '悠真は剣が苦手。でも抜けてしまった。', '言葉は通じるが、文字は読めない。',
       '昔、勇者が魔王と相打ちになった記録がある。', 'パンは黒くて固い。白いパンは貴族だけ。']


def data(seed=3):
  r = random.Random(seed)
  ids = iter(range(100000))
  nid = lambda p: f'{p}{next(ids)}'
  catColors = {c: CAT_COL[i] for i, c in enumerate(CATS) if CAT_COL[i]}

  chars = []
  for i in range(40):
    name = '' if i in (7, 21, 33) else (r.choice(SEI) + r.choice(MEI) + ('・' + r.choice(SEI) + r.choice(MEI) + 'ルト' if i == 5 else ''))
    folder = '' if i % 4 == 3 else F_CH[i % 5]
    chars.append({'id': nid('p'), 'name': name, 'role': r.choice(ROLE), 'color': COL[i % 9],
                  'body': ('名前はまだ決めていない。' if not name else '') + r.choice(BUN) + r.choice(BUN), 'folder': folder})
  pids = [c['id'] for c in chars]

  worlds = []
  for i in range(60):
    kind = i % 6
    if i in (11, 47):
      title, body, cat = '', '', ''                                   # 空の項目
    elif kind == 0:
      title, body, cat = '', r.choice(BUN) + r.choice(BUN) * 3, ''      # 名前なしで中身から
    elif kind == 1:
      title, body, cat = f'{r.choice(CATS)}のこと{i}', r.choice(BUN), '、'.join(r.sample(CATS, 2))   # 分類2つ以上
    elif kind == 2:
      c = chars[i % 40]['name'] or '魔女'
      title, body, cat = f'{c}の過去', f'{c}は昔、' + r.choice(BUN) + '（人物の話が混ざっている）', ''
    elif kind == 3:
      title, body, cat = f'【{r.choice(CATS)}】とても長い名前の項目　その{i}　メモ', r.choice(BUN) * 5, r.choice(CATS)
    else:
      title, body, cat = f'{r.choice(CATS)}{i}', r.choice(BUN) * 2, r.choice(CATS) if kind == 4 else ''
    tags = r.sample(pids, r.choice([0, 0, 1, 2, 6])) if body else []
    worlds.append({'id': nid('x'), 'title': title, 'body': body, 'cat': cat, 'color': '', 'tags': tags,
                   'folder': '' if i % 3 == 0 else F_W[i % 3]})
  xids = [x['id'] for x in worlds if x['body']]

  chapters, eps_all = [], []
  for c in range(8):
    eps = []
    for k in range(10):
      n = c * 10 + k + 1
      empty = n in (40, 80)
      tags = [] if (n % 7 == 0 or empty) else r.sample(pids, 6 if n % 5 == 0 else r.randint(1, 3)) + (r.sample(xids, 2) if n % 3 == 0 else [])
      ep = {'id': nid('e'), 'title': f'第{n}話' + ('　とても長い題名の話で行がはみ出すか見る' if n == 13 else ''),
            'body': '' if empty else ('「なんで俺が」\n　' + r.choice(BUN) * 20 + '\n') * 3, 'tags': tags, 'updatedAt': 1700000000000 + n}
      eps.append(ep); eps_all.append(ep)
    chapters.append({'id': nid('c'), 'title': f'第{c+1}章', 'episodes': eps})

  ideas = []
  for i in range(120):
    if i in (17, 99):
      text = ''
    elif i % 5 == 0:
      text = '題なし　' + r.choice(BUN) * 6                                  # 題の無い長いネタ
    else:
      text = f'ネタ{i}：' + r.choice(BUN)
    ideas.append({'id': nid('i'), 'text': text, 'tags': r.sample(pids, r.choice([0, 0, 1, 3, 5])) if text else [],
                  'used': i % 4 == 1, 'epIds': [eps_all[i % 80]['id']] if i % 4 == 1 else [],
                  'createdAt': 1700000000000 + i, 'folder': '' if i % 2 == 0 else F_I[i % 3]})

  w = {'id': 'w3m', 'title': '勇者になんてなりたくなかった（3か月後データ）', 'createdAt': 1, 'updatedAt': 2,
       'chapters': chapters, 'synopsis': '勇者に選ばれた高校生・悠真が、勇者になりたくないまま旅をする。',
       'worldItems': worlds, 'ideas': ideas, 'characters': chars, 'epGoal': 5000, 'catColors': catColors,
       'folders': {'chars': list(F_CH), 'world': list(F_W), 'ideas': list(F_I)}}
  small = {'id': 'w3s', 'title': '短編（下書き）', 'createdAt': 1, 'updatedAt': 1,
           'chapters': [{'id': 'cs', 'title': '第1章', 'episodes': [{'id': 'es', 'title': '第1話', 'body': '', 'tags': [], 'updatedAt': 1}]}],
           'synopsis': '', 'worldItems': [], 'ideas': [], 'characters': [], 'epGoal': 0, 'catColors': {},
           'folders': {'chars': list(F_CH), 'world': list(F_W), 'ideas': list(F_I)}}
  return {'app': 'shosetsu-kobo', 'version': 4, 'whiteWorld': 1, 'works': [w, small], 'lastBackupAt': None}


if __name__ == '__main__':
  out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/mitsuki.json'
  d = data()
  json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
  w = d['works'][0]
  print(out, '人物', len(w['characters']), '世界観', len(w['worldItems']), '章', len(w['chapters']),
        '話', sum(len(c['episodes']) for c in w['chapters']), 'ネタ', len(w['ideas']), '分類', len(CATS))

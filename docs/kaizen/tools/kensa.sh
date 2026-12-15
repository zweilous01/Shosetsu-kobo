#!/bin/sh
# 公開の前の点検をまとめて回す（2026-12-04 作成）。NG が1つでもあれば公開しない
# 1. 文法（同じ名前の const が2つ・カッコの閉じ忘れ）→ アプリ全体が動かなくなるのを防ぐ
cd "$(dirname "$0")/../../.."
node -e "const h=require('fs').readFileSync('index.html','utf8');let ng=0;(h.match(/<script>([\s\S]*?)<\/script>/g)||[]).forEach((s,i)=>{try{new Function(s.replace(/<\/?script>/g,''))}catch(e){ng=1;console.log('NG 文法',i,e.message)}});if(!ng)console.log('OK 文法')" || exit 1
# 2. 見た目のブレ（bure.py）  3. 相関図を触った回は sokan.py も
python3 docs/kaizen/tools/bure.py 2>&1 | grep -v "waiting\|retrying\|element is" | tail -3
# 4. 操作の試し（2026-12-15 作成）：名前の窓・参照窓・まとめる・古いデータ・バックアップ・並べ替え・置きかえ・窓の中身（🐞・使い方）。NG とエラーだけ出す
#    「窓をページの中へ移した（v58.1）あと、作品全体の置きかえが10日動いていなかった」を、次は公開の前に見つけるため
for f in t1 t2 t3 t5 t7 t8; do timeout 170 python3 docs/kaizen/tools/tamesu/$f.py > /tmp/kobo_$f.txt 2>&1 || echo "NG $f が途中で止まった"; grep -E "^NG|Error|Cannot" /tmp/kobo_$f.txt; echo "試し $f：OK $(grep -c '^OK' /tmp/kobo_$f.txt)件"; done

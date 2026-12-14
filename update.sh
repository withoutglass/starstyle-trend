#!/bin/zsh
# 페이지를 다시 만들고, 저장소가 연결돼 있으면 올린다. launchd가 월·목 아침에 실행.
cd "${0:A:h}" || exit 1
/usr/bin/python3 build.py || exit 1
if git remote get-url origin >/dev/null 2>&1; then
  git add data.enc
  git diff --cached --quiet || { git commit -q -m "갱신 $(date +%F)" && git push -q; }
fi

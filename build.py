#!/usr/bin/env python3
"""스타스타일 MSN 인기 콘텐츠 데이터(data.enc)를 만든다. 외부 파트너 공유용.

조회수 숫자와 CP 이름은 싣지 않는다. 순위와 조회 구간만 담는다.
저장소가 공개라서 JSON을 .password 의 비밀번호로 암호화해 올린다.
index.html 이 브라우저에서 풀어 보여 주고, API로 쓸 때는 README 의 명령으로 푼다.
MSN 토큰은 msn실시간인기글조회api/.msn_token 을 그대로 쓴다.
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "msn실시간인기글조회api"))
from msn_daily_pv import TYPES, fetch  # noqa: E402

BRAND_ID = "AA1bEJdn"  # 스타스타일
DETAIL = "https://assets.msn.com/content/view/v2/Detail/ko-kr/"
KST = timezone(timedelta(hours=9))
SECTIONS = [(3, 20), (7, 50)]  # (최근 N일, 상위 M건)
FORMATS = {"article": ("기사", "news/other/ar-"), "slideshow": ("갤러리", "news/other/ss-"),
           "video": ("동영상", "video/other/vi-")}


def bucket(views: int) -> str:
    for limit, label in ((100_000, "10만 이상"), (50_000, "5만 이상"), (10_000, "1만 이상")):
        if views >= limit:
            return label
    return "1만 미만"


def detail(doc_id: str) -> dict:
    try:
        with urllib.request.urlopen(DETAIL + doc_id, timeout=30) as resp:
            d = json.loads(resp.read())
    except Exception:
        return {}
    images = d.get("imageResources") or []
    thumb = images[0]["url"] if images else ((d.get("thumbnail") or {}).get("image") or {}).get("url", "")
    return {"type": d.get("type", ""), "published": d.get("publishedDateTime", ""), "thumb": thumb}


def top(rows: list[dict], start: date, count: int) -> list[dict]:
    total: dict[str, int] = defaultdict(int)
    title = {}
    for r in rows:
        if r["date"] >= start.isoformat():
            total[r["docID"]] += r["views"]
            title[r["docID"]] = r["title"]
    ranked = sorted(total.items(), key=lambda kv: -kv[1])[:count]
    return [{"id": d, "title": title[d], "views": v} for d, v in ranked]


def items(ranked: list[dict], info: dict[str, dict]) -> list[dict]:
    out = []
    for rank, it in enumerate(ranked, 1):
        meta = info.get(it["id"], {})
        label, path = FORMATS.get(meta.get("type"), FORMATS["article"])
        pub = ""
        if meta.get("published"):
            pub = datetime.fromisoformat(meta["published"].replace("Z", "+00:00")).astimezone(KST).date().isoformat()
        out.append({"rank": rank, "title": it["title"], "url": f"https://www.msn.com/ko-kr/{path}{it['id']}",
                    "format": label, "published": pub, "views": bucket(it["views"]),
                    "thumbnail": meta.get("thumb", "")})
    return out


def encrypt(plain: bytes) -> None:
    subprocess.run(["/usr/bin/openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "600000", "-md", "sha256",
                    "-pass", f"file:{HERE / '.password'}", "-out", str(HERE / "data.enc")],
                   input=plain, check=True)


def main() -> None:
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=max(n for n, _ in SECTIONS) - 1)
    rows = []
    for ct, field in TYPES.values():
        for r in fetch(BRAND_ID, start, end, ct, by_title=True):
            rows.append({"date": str(r.get("date", ""))[:10], "docID": r.get("docID", ""),
                         "title": r.get("title", ""), "views": r.get(field, 0)})

    ranked = [(n, top(rows, end - timedelta(days=n - 1), m)) for n, m in SECTIONS]
    ids = sorted({it["id"] for _, lst in ranked for it in lst})
    with ThreadPoolExecutor(8) as pool:
        info = dict(zip(ids, pool.map(detail, ids)))

    data = {"updated": date.today().isoformat(), "through": end.isoformat(),
            "sections": [{"days": n, "items": items(lst, info)} for n, lst in ranked]}
    encrypt(json.dumps(data, ensure_ascii=False).encode())
    print(f"data.enc 생성: {start} ~ {end}, 콘텐츠 {len(ids)}건")


if __name__ == "__main__":
    main()

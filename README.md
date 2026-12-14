# 스타스타일 인기 콘텐츠

MSN 조회수 기준 스타스타일 상위 콘텐츠. 매주 월·목 갱신.

- 페이지: https://withoutglass.github.io/starstyle-trend/ (비밀번호 필요)
- 데이터: `data.enc` (암호화된 JSON)

## API로 조회

```sh
curl -s https://withoutglass.github.io/starstyle-trend/data.enc \
  | openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -md sha256 -pass pass:비밀번호
```

```json
{
  "updated": "2026-12-14",
  "through": "2026-12-13",
  "sections": [
    {"days": 3, "items": [
      {"rank": 1, "title": "…", "url": "https://www.msn.com/ko-kr/…",
       "format": "기사", "published": "2026-12-11", "views": "10만 이상", "thumbnail": "https://…"}
    ]}
  ]
}
```

`views` 는 구간(10만 이상 / 5만 이상 / 1만 이상 / 1만 미만)만 제공한다.

# starstyle-trend

스타스타일(MSN 브랜드 AA1bEJdn) 인기 콘텐츠를 외부 파트너(넵플리즈/필더무비)에게 공유하는 페이지·API.
공개 GitHub Pages(withoutglass/starstyle-trend)에 암호화된 `data.enc` 만 올리고, `index.html` 이 브라우저에서 복호화한다.

## 실행

- 갱신: `./update.sh` → `/usr/bin/python3 build.py` 로 `data.enc` 생성 후 `data.enc` 만 커밋·푸시.
- 빌드만: `/usr/bin/python3 build.py` (최근 3일 상위 20건, 최근 7일 상위 50건. 어제까지)
- 스케줄: `com.fastview.starstyle-trend.plist` (월·목 09:30, 로그 `update.log`).
  - plist는 폴더에만 있고 launchd에 등록돼 있지 않다(~/Library/LaunchAgents 에 없음). 등록 여부는 사용자에게 묻는다.
- API 조회: README의 curl + openssl 명령.

## 설정·키 위치

- 암호화 비밀번호: `.password` (gitignore. 열지 않는다)
- MSN 토큰: `../msn실시간인기글조회api/.msn_token` (`msn_daily_pv.fetch` 재사용. 열지 않는다)
- 암호화 방식: openssl aes-256-cbc, pbkdf2, iter 600000, sha256. `build.py` 와 `index.html` 이 같아야 한다.

## 주의·금지

- 조회수 숫자와 CP 이름은 싣지 않는다. 순위와 구간(10만 이상/5만 이상/1만 이상/1만 미만)만.
  - Why: 외부 파트너 공유용. 사용자 결정.
- 저장소가 공개다. 평문 JSON·`.password`·토큰을 커밋하지 않는다. 올리는 데이터는 `data.enc` 뿐.
  - Why: 무료 요금제라 비공개 저장소로 Pages를 못 쓴다.
- 갱신 주기는 월·목. 사용자 결정.
- 요청받지 않은 항목·기능을 추가하지 않는다.

## 관련 메모리

- starstyle-trend.md
- msn-daily-insights-api.md
- no-unrequested-additions.md

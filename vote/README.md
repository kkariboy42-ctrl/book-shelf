# 「올해의 미스터리」 독자 투표

- 페이지: https://bookhoster.co.kr/vote/ (`../vote_page.py` 가 굽는다 · 첫 화면 「투표실」도 거기)
- 자료: `2026.json`(기간·후보·서버 주소) · `covers/<알라딘번호>.jpg` · `og.jpg`(공유 그림)
- 서버: `worker/` — Cloudflare Worker `book-shelf-vote` + D1 `book-shelf-vote`. 카톡 봇 서버와 따로다.
- 기간: 2026-12-28 0시 ~ 2027-01-17 24시(한국 시각). 발표 1월 20일. 1월 21일 0시에 브라우저 번호·주소 값을 서버가 지운다(개인정보처리방침의 약속).

## 하는 법
- 집계: `py -3 -X utf8 vote/tally.py`. 중간 순위는 어디에도 내지 않는다.
- 서버 배포: `node C:\Claude\book-qa-bot\worker\node_modules\wrangler\bin\wrangler.js deploy --config vote/worker/wrangler.toml`
  — 후보·기간(`2026.json`)을 바꾸면 **서버와 사이트를 둘 다** 다시 올린다. 비밀 열쇠 `IP_SALT` 는 서버에만 있다(투표 중에 바꾸지 않는다).
- 서버 시험: `node vote/worker/test.mjs <주소> <Origin>` — 표를 실제로 넣으므로 투표가 열린 뒤에는 쓰지 않는다.
- 화면 시험: 내 컴퓨터 미리보기에서만 `?now=2026-12-29T12:00:00%2B09:00` 으로 시각을 바꿔 볼 수 있다.

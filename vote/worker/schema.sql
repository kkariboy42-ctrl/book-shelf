-- 표 한 장 = 브라우저 하나. 다시 투표하면 같은 줄을 고쳐 쓴다.
CREATE TABLE IF NOT EXISTS ballots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  device TEXT UNIQUE,          -- 브라우저가 만든 임의 번호. 발표 뒤 지운다
  picks TEXT NOT NULL,         -- ["알라딘번호", "w:직접 적은 제목", …] 1~3개
  iph TEXT,                    -- 인터넷 주소를 비밀 열쇠와 날짜로 바꾼 값. 원본은 저장하지 않는다. 발표 뒤 지운다
  created TEXT NOT NULL,
  updated TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ballots_iph ON ballots(iph);

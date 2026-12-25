# -*- coding: utf-8 -*-
"""「올해의 미스터리」 집계 — 투표 서버의 표를 읽어 책별로 센다. 읽기만 한다.

    py -3 -X utf8 vote/tally.py

발표(1월 20일) 전에 꼭 한 번 돌려 결과를 저장한다. 1월 21일 0시에 서버가 브라우저 번호와 주소 값을 지우므로
「한 주소에서 몰린 표」는 그 뒤에는 볼 수 없다. 중간 순위는 사이트·게시물 어디에도 내지 않는다.
"""
import collections, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WRANGLER = r"C:\Claude\book-qa-bot\worker\node_modules\wrangler\bin\wrangler.js"
cfg = json.load(open(os.path.join(HERE, "2026.json"), encoding="utf-8"))
r = subprocess.run(["node", WRANGLER, "d1", "execute", "book-shelf-vote", "--remote", "--json", "--config",
                    os.path.join(HERE, "worker", "wrangler.toml"), "--command", "SELECT picks, iph, created FROM ballots"],
                   capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL,
                   env=dict(os.environ, WRANGLER_SEND_METRICS="false", CI="1"))
if r.returncode:
    sys.exit("서버를 못 읽음:\n" + r.stdout[-800:] + r.stderr[-800:])
rows = json.loads(r.stdout[r.stdout.index("["):])[0]["results"]
flat = lambda s: re.sub(r"\s", "", s).lower()
name = {b["id"]: b["t"] for b in cfg["books"]}
back = {flat(b["t"]): b["id"] for b in cfg["books"]}
votes, wrote = collections.Counter(), collections.Counter()
for x in rows:
    for p in {back.get(flat(p[2:]), "w:" + flat(p[2:])) if p.startswith("w:") else p for p in json.loads(x["picks"])}:
        votes[p] += 1
    wrote.update(p[2:] for p in json.loads(x["picks"]) if p.startswith("w:"))
print(f"투표한 분 {len(rows)} · 표 {sum(votes.values())}")
for i, (k, n) in enumerate(votes.most_common(), 1):
    print(f"{i:3d}  {n:4d}  {name.get(k, '[직접] ' + k[2:])}")
if wrote:
    print("\n직접 적은 제목(올해 처음 나온 책인지 확인):", ", ".join(f"{t}({n})" for t, n in wrote.most_common()))
ip = collections.Counter(x["iph"] for x in rows if x["iph"])
print("\n한 주소·하루에 여러 장 나온 곳:", [n for _, n in ip.most_common() if n > 1] or "없음")

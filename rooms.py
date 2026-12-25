# -*- coding: utf-8 -*-
"""첫 화면 「밤의 저택 평면도」의 방들 — static_pages.build 가 구울 때마다 최신 자료로 다시 채운다.

순위실 = ranking_page 의 가장 최근 주, 편집실·사건실 = 가장 최근 월간지(zine/<호>/issue.json).
서재 권수·잠긴 방 권수·「불 켜진 방 하나」(가장 최근에 바뀐 방)는 화면에서 data.js 로 채운다(index.html).
사건실 글은 issue.json 의 "puzzle": {"page": 12, "teaser": "한두 문장"} — 정답은 어디에도 적지 않는다.
구역 이름은 꼭 <section class="proof" id="rooms"> — static_pages._page 가 이 꼴을 다른 페이지에서 걷어 낸다.
투표실 = vote_page.room() — 투표 기간에는 여기만 불을 켠다.
색 규칙: 주황 = 불 켜진 방 하나와 강조, 진홍 = 결말(스포)에만.
"""
import datetime, glob, html, os, re

e = html.escape
SECTION = re.compile(r'\n<section class="proof" id="rooms".*?</section>', re.S)

KEY = ('<svg class="key" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="square" aria-hidden="true">'
       '<path d="M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4M12 15v3"/></svg>')
# 평면도에서 사람은 동그라미다 — 셋 다 똑같이 그린다(누구인지 티 내지 않는다)
THREE = ('<svg class="three" viewBox="0 0 132 40" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
         + "".join(f'<circle cx="{x}" cy="20" r="9"/><path d="M{x-17} 20a17 17 0 0 1 34 0"/>' for x in (20, 66, 112)) + '</svg>')


def door(at):
    return (f'<span class="door r" style="--at:{at}" aria-hidden="true"><svg viewBox="0 0 58 58">'
            '<path d="M58 0H0A58 58 0 0 0 58 58"/></svg></span>')


def _rank_day(label, old):
    """순위실이 이 주로 바뀐 날 — 지난번 구역이 같은 주면 그 날짜를 그대로, 새 주면 오늘."""
    m = re.search(r'href="/ranking/" data-new="([\d-]+)"><h2>순위실</h2><p>(.*?)<br>', old)
    return m.group(1) if m and m.group(2) == e(label) else datetime.date.today().isoformat()


def section(site_dir, old=""):
    """방 구역 HTML. 순위나 월간지 재료를 못 읽으면(드라이브가 안 붙은 때) 지난번 구역을 그대로 돌려준다."""
    import ranking_page, zine_page, vote_page
    weeks, issues = ranking_page.load_weeks(), zine_page._issues()
    if not weeks or not issues:
        print("  ⚠ 첫 화면 방: 순위·월간지 재료를 못 읽어 지난번 것을 그대로 둔다")
        return old
    wk, top, z = weeks[0], weeks[0]["books"][0], issues[0]
    no, cover = z["no"], f'/ranking/covers/{top["item"]}.jpg'
    img = f'<img src="{e(cover)}" alt="">' if os.path.exists(os.path.join(site_dir, cover.lstrip("/"))) else ""
    pages = len(glob.glob(os.path.join(site_dir, "zine", str(no), "p[0-9][0-9].webp")))
    pz = z.get("puzzle") or {}
    pz_to = f'#p{int(pz["page"])}' if pz.get("page") else ""
    teaser = pz.get("teaser") or f'월간 책호스터 {no}호에 직접 지은 추리 퍼즐을 실었습니다'
    return f'''
<section class="proof" id="rooms" aria-label="저택 안내">
  <a class="room lib" style="--i:1" href="#shelf" data-new="shelf"><h2>서재</h2><p>추리·미스터리·호러 <span id="lib-n"></span>권, 별점순으로 꽂았습니다</p><span class="stack" id="lib-stack"></span></a>{vote_page.room()}
  <a class="room vault" style="--i:5" href="/?mark=스포+콘텐츠+있음#shelf"><h2>잠긴 방</h2><p><span id="vault-n"></span><br>다 읽은 분만 들어오십시오</p>{KEY}{door("44%")}</a>
  <a class="room rankroom" style="--i:4" href="/ranking/" data-new="{_rank_day(wk["label"], old)}"><h2>순위실</h2><p>{e(wk["label"])}<br>알라딘 일본 미스터리</p><span class="shot">{img}<span>1위<br>{e(top["short"])}</span></span>{door("30%")}</a>
  <a class="room zineroom" style="--i:3" href="/zine/{no}/" data-new="{e(z.get("date", ""))}"><h2>편집실</h2><p>월간 책호스터<br>{e(z.get("issue_label", ""))} {e(z.get("title", ""))}</p><span class="shot"><img src="/zine/{no}/cover.webp" alt=""><span>{pages}쪽<br>전부 무료</span></span>{door("16%")}</a>
  <a class="room caseroom" style="--i:2" href="/zine/{no}/{pz_to}"><h2>사건실</h2><p>{e(teaser)}</p>{THREE}</a>
  <a class="room botroom followrow" style="--i:3" href="https://pf.kakao.com/_pBhxeX/chat" target="_blank" rel="noopener"><h2>안내인</h2><p>읽고 싶은 분위기를 카톡으로 말하면 책을 골라 드립니다</p></a>
</section>'''

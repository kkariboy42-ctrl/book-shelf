# -*- coding: utf-8 -*-
"""「올해의 미스터리」 독자 투표 페이지(/vote/)를 굽는다 — 자료는 vote/2026.json, 표지는 vote/covers/<알라딘번호>.jpg.

화면은 정적 HTML 한 장이고 표는 따로 둔 서버(vote/worker)로 보낸다. 운영법은 vote/README.md.
첫 화면 「투표실」은 rooms.py 가 room() 으로 넣는다. 끝난 투표는 ROOM_UNTIL 뒤에 첫 화면에서 저절로 빠진다.
"""
import datetime, html, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "vote", "2026.json")
SITE_URL = "https://bookhoster.co.kr"
ROOM_UNTIL = "2027-01-31"   # 발표 뒤 이날까지 첫 화면에 둔다
e = html.escape

CSS = """
.vhall{grid-column:1/7;padding:44px;justify-content:center}
.hero .vhall h1{font-size:clamp(44px,5.6vw,80px)}
.vhall .due{margin:0;font-weight:700;color:var(--lamp);font-size:16px}
.ballot{grid-column:7/13;display:grid;grid-template-columns:repeat(3,1fr);gap:var(--w);min-height:400px}
.win{appearance:none;border:0;margin:0;padding:0;position:relative;background:var(--night);color:var(--muted);font:700 15px/1.45 var(--sans);cursor:default;overflow:hidden;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-end;text-align:left;transition:background-color .5s ease-out}
.win::before,.win::after{content:"";position:absolute;background:#26356f;pointer-events:none}
.win::before{left:50%;top:0;bottom:0;width:4px;margin-left:-2px}.win::after{top:46%;left:0;right:0;height:4px}
.win.on{background:var(--lamp);color:var(--night);cursor:pointer}
.win.on::before,.win.on::after{display:none}
.win img{width:100%;height:auto;max-height:calc(100% - 70px);object-fit:contain;display:block;margin:auto 0 0;padding:14px 14px 0;box-sizing:border-box}
.win span{padding:12px 14px 14px;display:block;min-height:70px;box-sizing:border-box;margin:0 0 auto}
.win .wr{flex:1;display:flex;align-items:center;font:800 26px/1.25 var(--disp);letter-spacing:-.03em;padding:14px;overflow-wrap:anywhere}
@media (prefers-reduced-motion:no-preference){.win.on img,.win.on .wr{animation:on .55s ease-out}@keyframes on{0%{opacity:0;filter:brightness(2.2)}100%{opacity:1;filter:none}}}
.vtools{display:flex;gap:14px 28px;align-items:end;justify-content:space-between;flex-wrap:wrap;margin:56px 0 26px;border-bottom:var(--w) solid var(--wall);padding-bottom:22px}
.vtools h2{font:800 clamp(30px,3.4vw,46px)/1.1 var(--disp);letter-spacing:-.03em;margin:0 0 8px}
.vtools p{margin:0;color:var(--muted);font-size:15px}
.vtools input{font:500 16px var(--sans);width:min(340px,100%);box-sizing:border-box;padding:14px 16px;border:0;border-radius:0;background:var(--ink);color:var(--night);color-scheme:light}
.vtools input::placeholder{color:#525d80}
.cands{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(152px,1fr));gap:18px}
.cands li{display:flex;flex-direction:column}
.cand{appearance:none;border:0;margin:0;flex:1;text-align:left;background:var(--surface);color:var(--ink);padding:10px 10px 14px;cursor:pointer;font:700 15px/1.4 var(--sans);display:flex;flex-direction:column;gap:3px;transition:background-color .3s ease-out,color .2s}
.cand img{width:100%;aspect-ratio:145/212;object-fit:cover;object-position:top;display:block;margin-bottom:9px;background:var(--night)}
.cand small{font-weight:500;font-size:13px;color:var(--ink-2)}
.cand:hover{background:#2a408c}
.cand[aria-pressed=true]{background:var(--lamp);color:var(--night)}
.cand[aria-pressed=true] small{color:#3a1f04}
.rev{font-size:13px;font-weight:600;color:var(--ink-2);padding:9px 10px;text-underline-offset:3px}
.none{grid-column:1/-1;margin:0;padding:28px 0;color:var(--ink-2)}
.write{margin:44px 0 0;background:var(--night);border:var(--w) solid var(--wall);padding:28px;display:grid;grid-template-columns:1fr auto;gap:8px 28px;align-items:center}
.write h3{font:800 22px/1.3 var(--sans);margin:0}.write p{margin:0;color:var(--ink-2);font-size:15px}
.write form{grid-column:2;grid-row:1/3;display:flex;gap:8px}
.write input{font:500 16px var(--sans);padding:14px 16px;border:0;border-radius:0;width:260px;box-sizing:border-box;background:var(--ink);color:var(--night);color-scheme:light}
.write button,.go{font:800 16px var(--sans);border:0;border-radius:0;padding:14px 22px;cursor:pointer;background:var(--lamp);color:var(--night);min-height:48px;white-space:nowrap}
.rules{margin:52px 0 130px;padding:0;list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:28px;color:var(--ink-2);font-size:15px;line-height:1.65}
.rules b{display:block;color:var(--ink);font-size:17px;margin-bottom:4px}
.vbar{position:fixed;z-index:30;left:0;right:0;bottom:0;background:var(--night);border-top:var(--w) solid var(--wall)}
.vbar .wrap{display:flex;align-items:center;gap:18px;padding-top:12px;padding-bottom:calc(12px + env(safe-area-inset-bottom))}
.mini{display:flex;gap:6px}.mini i{width:34px;height:48px;background:#1d2f69;display:block;overflow:hidden}
.mini i.on{background:var(--lamp);padding:3px;box-sizing:border-box}.mini img{width:100%;height:100%;object-fit:cover;display:block}
.vmsg{flex:1;margin:0;font-weight:700;font-size:15px;line-height:1.4}
.go:disabled{background:#35488a;color:#d3daee;cursor:not-allowed}
.done{display:none}
body.voted .vbar,body.voted .vote-only{display:none}
body.voted .done{display:grid;grid-template-columns:320px 1fr;gap:56px;align-items:center;margin:56px 0 90px}
.done img{width:100%;aspect-ratio:9/16;display:block;background:var(--night)}
.done h2{font:800 clamp(32px,4vw,54px)/1.15 var(--disp);letter-spacing:-.03em;margin:0 0 16px}.done p{font-size:17px;line-height:1.7;color:var(--ink-2);margin:0 0 14px;max-width:46ch}
.acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}.go.alt{background:none;color:var(--ink);box-shadow:inset 0 0 0 2px var(--wall)}
@media (max-width:720px){
 .vhall{padding:28px 18px 24px;grid-column:1/-1}.hero .vhall h1{font-size:clamp(44px,14vw,60px)}
 .ballot{grid-column:1/-1;min-height:0;grid-auto-rows:168px}.win{font-size:13px}.win img{padding:8px 8px 0;max-height:124px}.win span{padding:8px 8px 10px;min-height:44px;max-height:44px;overflow:hidden}.win .wr{font-size:18px;padding:8px}
 .vtools{margin:40px 0 18px}.vtools>div,.vtools input{width:100%}
 .cands{grid-template-columns:repeat(3,1fr);gap:8px}.cand{padding:6px 6px 10px;font-size:13px}.cand small{font-size:12px}.rev{padding:9px 6px}
 .write{grid-template-columns:1fr;padding:22px 18px;margin-left:-16px;margin-right:-16px;border-left:0;border-right:0}.write form{grid-column:1;grid-row:auto;margin-top:8px}.write input{width:100%;min-width:0;flex:1}
 .rules{grid-template-columns:1fr;gap:20px;margin-bottom:140px}
 .vbar .wrap{gap:12px}.mini i{width:28px;height:40px}.vmsg{font-size:14px}.go{padding:12px 16px}
 body.voted .done{grid-template-columns:1fr;gap:28px;margin:36px 0 60px}.done img{max-width:260px;margin:auto}
}
.go[hidden],.acts [hidden]{display:none}
@media (prefers-reduced-motion:reduce){.win,.cand{transition:none}}
body.closed .vbar,body.closed .vote-only .write{display:none}
"""

JS = r"""
const V=__DATA__, B=V.books, $=s=>document.querySelector(s), esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LOCAL=/^(127\.0\.0\.1|localhost)$/.test(location.hostname), P=new URLSearchParams(location.search);
const now=()=>LOCAL&&P.get('now')?Date.parse(P.get('now')):Date.now();   // 시각을 바꿔 보는 것은 내 컴퓨터 시험 때만
const API=LOCAL&&P.get('api')||V.api, KEY='vote2026';
const phase=()=>now()<Date.parse(V.opens)?'before':now()<Date.parse(V.closes)?'open':'closed';
const flat=s=>s.normalize('NFC').replace(/\s/g,'').toLowerCase();
let me={}; try{me=JSON.parse(localStorage.getItem(KEY))||{};}catch(e){}
let picks=(me.picks||[]).map(p=>p.id?B.find(b=>b.id===p.id):{t:p.t}).filter(Boolean).slice(0,V.max), busy=false;
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify({...me,picks:picks.map(p=>p.id?{id:p.id}:{t:p.t})}));}catch(e){}};
for(let i=B.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[B[i],B[j]]=[B[j],B[i]];}
const say=m=>$('.vmsg').textContent=m, src=b=>'/vote/covers/'+b.id+'.jpg';
function cands(){const q=flat($('#vq').value);
  const xs=B.filter(b=>flat(b.t+b.a+b.p).includes(q));
  $('.cands').innerHTML=xs.map(b=>`<li><button type="button" class="cand" data-id="${b.id}" aria-pressed="${picks.includes(b)}"><img src="${src(b)}" alt="" loading="lazy">${esc(b.t)}<small>${esc(b.a)}</small></button>${b.s?`<a class="rev" href="/book/${encodeURIComponent(b.s)}/" target="_blank" rel="noopener">서평 읽기</a>`:''}</li>`).join('')||'<li class="none">찾는 책이 후보에 없습니다. 아래에 제목을 직접 적어 주시면 똑같이 한 표로 셉니다.</li>';}
function draw(){
  document.querySelectorAll('.cand').forEach(c=>c.setAttribute('aria-pressed',picks.some(p=>p.id===c.dataset.id)));
  document.querySelectorAll('.win').forEach((w,i)=>{const p=picks[i],k=p?(p.id||'w:'+p.t):'-';if(w.dataset.k===k)return;w.dataset.k=k;w.className='win'+(p?' on':'');w.disabled=!p;
    w.setAttribute('aria-label',p?`${p.t} 빼기`:`${i+1}번째 창, 비어 있음`);
    w.innerHTML=p?(p.id?`<img src="${src(p)}" alt=""><span>${esc(p.t)}</span>`:`<b class="wr">${esc(p.t)}</b><span>직접 적은 책</span>`):'';});
  $('.mini').innerHTML=[0,1,2].map(i=>`<i class="${picks[i]?'on':''}">${picks[i]&&picks[i].id?`<img src="${src(picks[i])}" alt="">`:''}</i>`).join('');
  const ph=phase(), go=$('#go');
  go.disabled=ph!=='open'||!picks.length||busy; go.textContent=busy?'보내는 중':ph==='before'?'28일부터 투표':me.voted?'다시 투표':'투표하기';
  say(ph==='before'&&picks.length?'고른 책을 기억해 두겠습니다':['마음에 남은 책을 눌러 창에 불을 켜 주십시오','두 권 더 고르실 수 있습니다','한 권 더 고르실 수 있습니다','세 권을 모두 고르셨습니다'][picks.length]);}
function toggle(b){const i=picks.indexOf(b);if(i>=0)picks.splice(i,1);else if(picks.length>=V.max){say('세 권까지입니다. 고른 책을 다시 누르면 빠집니다');return false;}else picks.push(b);keep();draw();return true;}
$('.cands').onclick=e=>{const c=e.target.closest('.cand');if(c)toggle(B.find(b=>b.id===c.dataset.id));};
$('.ballot').onclick=e=>{const w=e.target.closest('.win.on');if(w&&!document.body.classList.contains('voted')&&phase()!=='closed')toggle(picks[+w.dataset.i]);};
$('#vq').oninput=cands;
$('.write form').onsubmit=e=>{e.preventDefault();const t=$('#wt').value.replace(/[<>]/g,'').replace(/\s+/g,' ').trim();if(!t)return;
  if(picks.some(p=>flat(p.t)===flat(t))){say('이미 고르신 책입니다');return;} if(toggle(B.find(b=>flat(b.t)===flat(t))||{t}))$('#wt').value='';};
const load=u=>new Promise(r=>{const m=new Image();m.onload=()=>r(m);m.onerror=()=>r(null);m.src=u;});
let blob=null;
async function ticket(){const c=document.createElement('canvas');c.width=1080;c.height=1920;const x=c.getContext('2d');
  try{await Promise.all([document.fonts.load('800 80px Hahmlet','2026 올해의 미스터리'+picks.map(p=>p.t).join('')),document.fonts.load("700 40px Pretendard",'가'),document.fonts.load("800 40px Pretendard",'가')]);}catch(e){}
  x.fillStyle='#080f2b';x.fillRect(0,0,1080,1920);x.fillStyle='#f3f5fc';x.font='800 118px Hahmlet';x.fillText('2026',80,250);x.fillText('올해의 미스터리',80,385);
  x.fillStyle='#ff8f1f';x.font='700 44px Pretendard';x.fillText(['','한','두','세'][picks.length]+' 권의 창에 불을 켰습니다',84,480);
  const g=14,w=(920-g*4)/3,h=560,y=600;x.fillStyle='#dde4f6';x.fillRect(80,y,920,h+g*2);
  for(let i=0;i<3;i++){const X=80+g+i*(w+g),p=picks[i];x.fillStyle=p?'#ff8f1f':'#13214f';x.fillRect(X,y+g,w,h);
    const m=p&&p.id&&await load(src(p));
    if(m){const s=Math.min((w-28)/m.width,(h-28)/m.height);x.drawImage(m,X+(w-m.width*s)/2,y+g+(h-m.height*s)/2,m.width*s,m.height*s);}
    else if(p){x.fillStyle='#080f2b';x.font='800 44px Hahmlet';const ls=[''];for(const q of p.t.split(' ')){const l=ls[ls.length-1];if(l){if(x.measureText(l+' '+q).width>w-44)ls.push('');else ls[ls.length-1]+=' ';}for(const ch of q){if(x.measureText(ls[ls.length-1]+ch).width>w-44)ls.push('');ls[ls.length-1]+=ch;}}ls.forEach((l,k)=>x.fillText(l.trim(),X+22,y+g+h/2+(k-(ls.length-1)/2)*58));}
    else{x.fillStyle='#26356f';x.fillRect(X+w/2-3,y+g,6,h);x.fillRect(X,y+g+h*.46,w,6);}}
  x.fillStyle='#f3f5fc';x.font='800 50px Pretendard';picks.forEach((p,i)=>{let t=p.t;if(x.measureText(t).width>900){while(x.measureText(t+'…').width>900)t=t.slice(0,-1);t+='…';}x.fillText(t,84,1310+i*84);});
  x.fillStyle='#a5b1d6';x.font='600 38px Pretendard';x.fillText('bookhoster.co.kr   @kkariboy42',84,1700);
  blob=await new Promise(r=>c.toBlob(r,'image/png'));$('#tk').src=c.toDataURL('image/png');document.body.dataset.ok=1;}
const NAME='2026_올해의미스터리_내투표.png';
function finish(top){document.body.classList.add('voted');if(top)scrollTo(0,0);ticket();}
$('#go').onclick=async()=>{if(busy||!picks.length)return;busy=true;draw();let code='net';
  try{if(!me.device)me.device=crypto.randomUUID?crypto.randomUUID():[...crypto.getRandomValues(new Uint8Array(16))].map(b=>b.toString(16).padStart(2,'0')).join('');keep();
    const r=await fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({device:me.device,picks:picks.map(p=>p.id?{id:p.id}:{t:p.t})})});code=(await r.json()).code;}catch(e){}
  busy=false;draw();
  if(code==='saved'){me.voted=1;keep();finish(true);}
  else say({closed:'투표가 끝났습니다. 1월 20일에 발표합니다',early:'12월 28일부터 투표하실 수 있습니다',many:'같은 인터넷에서 오늘 투표가 너무 많았습니다. 다른 통신망이나 내일 다시 부탁드립니다'}[code]||'투표를 보내지 못했습니다. 잠시 뒤 다시 눌러 주십시오');};
$('#save').onclick=async()=>{if(!blob)return;const f=new File([blob],NAME,{type:'image/png'});
  try{if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f]});return;}}catch(e){if(e.name==='AbortError')return;}
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=NAME;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),9000);};
$('#again').onclick=()=>{document.body.classList.remove('voted');draw();$('.vote-only').scrollIntoView();};
if(phase()==='closed'){document.body.classList.add('closed');$('#again').hidden=true;$('.due').textContent='투표를 마쳤습니다. 1월 20일(수)에 이 자리에서 발표합니다';}
cands();draw();if(me.voted&&picks.length)finish(false);
"""


def _cfg():
    return json.load(open(CFG, encoding="utf-8"))


def room():
    """첫 화면 「투표실」. 불(주황)은 index.html 이 기간을 보고 켠다."""
    if datetime.date.today().isoformat() > ROOM_UNTIL:
        return ""
    c = _cfg()
    return (f'\n  <a class="room voteroom" style="--i:2" href="/vote/" data-closes="{c["closes"]}"><h2>{e(c["title"])}</h2>'
            '<p><span class="nw">세 권을 골라 창에 불을 켜 주십시오.</span> <span class="nw">12월 28일부터 1월 17일까지,</span> <span class="nw">로그인은 없습니다.</span></p>'
            '<span class="wins" aria-hidden="true"><i></i><i></i><i></i></span></a>')


def build(template, site_dir):
    c = _cfg()
    out = os.path.join(site_dir, "vote")
    os.makedirs(os.path.join(out, "covers"), exist_ok=True)
    for b in c["books"]:
        shutil.copyfile(os.path.join(HERE, "vote", "covers", b["id"] + ".jpg"), os.path.join(out, "covers", b["id"] + ".jpg"))
    shutil.copyfile(os.path.join(HERE, "vote", "og.jpg"), os.path.join(out, "og.jpg"))
    url, n = f"{SITE_URL}/vote/", len(c["books"])
    title = f"{c['title']} 독자 투표 | 책호스터이프로 책장"
    desc = "올해 우리나라에 처음 나온 추리·미스터리·호러에서 마음에 남은 세 권을 골라 주십시오. 12월 28일부터 1월 17일까지, 로그인 없이 투표합니다."

    head = re.sub(r"<script.*?</script>\n?", "", template[:template.index("</head>")], flags=re.S)   # 광고도 뺀다 — 투표 단추를 가리지 않게
    for pat, val in ((r"(<title>).*?(</title>)", title), (r'(<meta name="description" content=")[^"]*(">)', desc),
                     (r'(<link rel="canonical" href=")[^"]*(">)', url), (r'(<meta property="og:url" content=")[^"]*(">)', url),
                     (r'(<meta property="og:title" content=")[^"]*(">)', c["title"]), (r'(<meta property="og:description" content=")[^"]*(">)', desc)):
        head, k = re.subn(pat, lambda m: m.group(1) + e(val) + m.group(2), head, count=1, flags=re.S)
        assert k == 1, pat
    head = re.sub(r'<meta property="og:image" content="[^"]*">\n?', "", head)
    head += f'<meta property="og:image" content="{SITE_URL}/vote/og.jpg">\n<style>{CSS}</style>\n</head>\n<body>\n'
    top = re.search(r'<header class="topbar">.*?</header>', template, re.S).group(0)
    foot = re.search(r"<footer.*?</footer>", template, re.S).group(0).replace('<p id="foot"></p>', "")
    count = template[template.index("// 방문자 수 — 무료 카운터"):]
    count = count[:count.index("</script>")]
    static = "".join(f'<li><b>{e(b["t"])}</b> {e(b["a"])}, {e(b["p"])}</li>' for b in c["books"])   # 스크립트 없이 읽는 검색 로봇용
    wins = "".join(f'<button type="button" class="win" data-i="{i}" disabled></button>' for i in range(c["max"]))
    data = json.dumps(c, ensure_ascii=False).replace("</", "<\\/")
    body = f"""{top}
<section class="hero"><div class="wrap plan"><div class="plan-in"><div class="room vhall"><h1><span class="nw">2026</span> <span class="nw">올해의</span> <span class="nw">미스터리</span></h1>
<p class="sub">올해 우리나라에 처음 나온 추리·미스터리·호러에서 마음에 남은 책을 세 권까지 골라 주십시오. <span class="nw">로그인은 없습니다.</span></p>
<p class="due"><span class="nw">12월 28일(월)부터 1월 17일(일) 밤 12시까지,</span> <span class="nw">1월 20일(수) 발표</span></p></div>
<div class="ballot">{wins}</div></div></div></section>
<main><div class="wrap">
<section class="done"><img id="tk" alt="내가 고른 책이 담긴 투표용지"><div><h2>투표함에 넣었습니다</h2><p>결과는 1월 20일에 이 자리에 겁니다. 다른 분 선택에 끌리지 않도록 그때까지 중간 순위는 보여 드리지 않습니다.</p><p>투표용지를 인스타그램 스토리에 올리고 @kkariboy42를 적어 주시면 찾아가 보겠습니다. 그림을 길게 눌러도 저장됩니다.</p><div class="acts"><button class="go" id="save" type="button">투표용지 저장</button><button class="go alt" id="again" type="button">고른 책 바꾸기</button></div></div></section>
<div class="vote-only"><div class="vtools"><div><h2>후보 {n}권</h2><p>놓인 순서는 열 때마다 바뀝니다</p></div><input id="vq" type="search" placeholder="제목·작가·출판사로 찾기" aria-label="후보 찾기"></div>
<ul class="cands">{static}</ul>
<div class="write"><h3>찾는 책이 없으십니까</h3><p>올해 처음 나온 책이면 직접 적어 주셔도 한 표로 셉니다.</p><form><input id="wt" maxlength="40" placeholder="책 제목" aria-label="직접 적을 책 제목"><button>창에 넣기</button></form></div>
<ul class="rules"><li><b>후보는 이렇게 골랐습니다</b>2026년에 우리나라에서 처음 나온 소설 가운데 이 책장에 서평이 있거나 알라딘 일본 미스터리 주간 순위에 오른 책입니다. 예전 책의 개정판은 뺐습니다.</li><li><b>한 사람이 한 번</b>한 분이 세 권까지 고르실 수 있습니다. 마감 전에는 고른 책을 바꾸실 수 있습니다. 중복 투표를 막으려고 남기는 기록은 <a href="/privacy.html#vote">개인정보처리방침</a>에 적었습니다.</li><li><b>별점과 따로 셉니다</b>운영자의 별점은 결과에 넣지 않습니다. 읽은 분들의 표로만 정합니다.</li></ul></div>
</div></main>
<div class="vbar"><div class="wrap"><div class="mini" aria-hidden="true"></div><p class="vmsg" role="status"></p><button class="go" id="go" type="button" disabled>투표하기</button></div></div>
{foot}
<script>{JS.replace("__DATA__", data)}
{count}</script>
</body>
</html>
"""
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(head + body)
    print(f"  투표 페이지: 후보 {n}권")
    return [(url, "2026-12-25")]

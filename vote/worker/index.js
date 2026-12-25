// 「올해의 미스터리」 투표 서버 — Cloudflare Workers + D1. 카톡 봇 서버와 따로 둔다.
// 받는 것은 POST /vote 하나. 중간 순위를 내주는 주소는 일부러 만들지 않았다(집계는 ../tally.py).
import cfg from "../2026.json";

const IDS = new Set(cfg.books.map(b => b.id));
const PER_IP_DAY = 10;   // 통신사·회사는 여러 사람이 한 주소를 쓴다 — 한 장으로 묶으면 멀쩡한 표가 막힌다
const HOME = "https://bookhoster.co.kr";

function clean(picks) {
  if (!Array.isArray(picks) || picks.length < 1 || picks.length > cfg.max) return null;
  const out = [], seen = new Set();
  for (const p of picks) {
    let v, key;
    if (p && typeof p.id === "string" && IDS.has(p.id)) v = key = p.id;
    else if (p && typeof p.t === "string") {
      const t = p.t.normalize("NFC").replace(/[\p{C}<>]/gu, "").replace(/\s+/g, " ").trim().slice(0, 40);
      if (!t) return null;
      v = "w:" + t; key = "w:" + t.replace(/\s/g, "").toLowerCase();
    } else return null;
    if (seen.has(key)) return null;
    seen.add(key); out.push(v);
  }
  return out;
}

async function ipHash(env, ip, day) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(env.IP_SALT), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(day + "|" + ip)));
  return [...sig.slice(0, 12)].map(b => b.toString(16).padStart(2, "0")).join("");
}

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const ok = origin === HOME || (env.TEST_ORIGIN && origin === env.TEST_ORIGIN);
    const head = { "Access-Control-Allow-Origin": ok ? origin : HOME, "Vary": "Origin", "Cache-Control": "no-store" };
    const say = (status, code) => Response.json({ ok: status === 200, code }, { status, headers: head });

    if (new URL(req.url).pathname !== "/vote") return say(404, "none");
    if (req.method === "OPTIONS")
      return new Response(null, { status: 204, headers: { ...head, "Access-Control-Allow-Methods": "POST", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400" } });
    if (req.method !== "POST") return say(405, "none");
    if (!ok) return say(403, "origin");
    if (!env.IP_SALT) return say(500, "setup");

    const now = Date.now();
    if (now < Date.parse(env.OPENS_AT || cfg.opens)) return say(403, "early");
    if (now >= Date.parse(cfg.closes)) return say(403, "closed");

    let body;
    try {
      const raw = await req.text();
      if (raw.length > 2000) return say(400, "bad");
      body = JSON.parse(raw);
    } catch { return say(400, "bad"); }
    const picks = clean(body?.picks);
    if (!picks || typeof body.device !== "string" || !/^[0-9a-f-]{32,36}$/.test(body.device)) return say(400, "bad");

    const day = new Date(now + 9 * 3600e3).toISOString().slice(0, 10), at = new Date(now).toISOString();
    const iph = await ipHash(env, req.headers.get("CF-Connecting-IP") || "?", day);
    try {
      // 이미 낸 브라우저는 고쳐 쓰고, 새 브라우저는 같은 주소에서 하루 PER_IP_DAY 장까지만
      const r = await env.DB.prepare(
        `INSERT INTO ballots (device, picks, iph, created, updated)
         SELECT ?1, ?2, ?3, ?4, ?4
         WHERE EXISTS (SELECT 1 FROM ballots WHERE device = ?1)
            OR (SELECT COUNT(*) FROM ballots WHERE iph = ?3) < ?5
         ON CONFLICT(device) DO UPDATE SET picks = excluded.picks, updated = excluded.updated`
      ).bind(body.device, JSON.stringify(picks), iph, at, PER_IP_DAY).run();
      return r.meta.changes ? say(200, "saved") : say(429, "many");
    } catch { return say(500, "store"); }
  },

  // 발표 다음 날 0시(한국 시각)에 브라우저 번호와 주소 값을 지운다 — 개인정보처리방침에 적은 약속
  async scheduled(_ev, env) {
    if (Date.now() >= Date.parse(cfg.closes)) await env.DB.prepare("UPDATE ballots SET device = NULL, iph = NULL").run();
  }
};

// K-DRAMA FOREST Cloudflare Worker API (개인정보 ZERO · Turnstile 봇 차단 · 욕설 필터 · 신고 3회 블라인드 · 실시간 조회수)
const BAD_PATTERNS = [
  /시발|씨발|ㅅㅂ|ㅆㅂ|병신|ㅂㅅ|개새끼|새끼|지랄|ㅈㄹ|미친놈|미친년|존나|ㅈㄴ|꺼져|죽어라|쓰레기같/i,
  /\bfuck\b|\bshit\b|\bbitch\b|\basshole\b|\bidiot\b|\bkill yourself\b/i,
  /https?:\/\/|www\.|bit\.ly|t\.me\/|카톡\s*아이디|텔레그램|도박|토토|무료\s*충전/i
];

function corsHeaders(env) {
  return {
    'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN || '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json; charset=utf-8'
  };
}

async function verifyTurnstile(token, secret) {
  if (!secret) return true; // 로컬 개발 시 시크릿 미설정 허용
  if (!token) return false;
  const form = new FormData();
  form.append('secret', secret);
  form.append('response', token);
  const res = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: form });
  const data = await res.json();
  return Boolean(data && data.success);
}

export default {
  async fetch(request, env) {
    const headers = corsHeaders(env);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });

    const url = new URL(request.url);

    // 1. 실시간 방문자 조회수 API (IP·개인정보 미저장)
    if (url.pathname === '/api/visit' && request.method === 'GET') {
      const path = (url.searchParams.get('path') || '/').slice(0, 120);
      await env.DB.prepare('INSERT INTO page_views(path, views) VALUES(?, 1) ON CONFLICT(path) DO UPDATE SET views = views + 1').bind(path).run();
      await env.DB.prepare("INSERT INTO page_views(path, views) VALUES('__SITE_TOTAL__', 1) ON CONFLICT(path) DO UPDATE SET views = views + 1").run();
      const pageRow = await env.DB.prepare('SELECT views FROM page_views WHERE path = ?').bind(path).first();
      const siteRow = await env.DB.prepare("SELECT views FROM page_views WHERE path = '__SITE_TOTAL__'").first();
      return new Response(JSON.stringify({ site: siteRow?.views || 1, page: pageRow?.views || 1 }), { headers });
    }

    // 2. 감상평 목록 조회
    if (url.pathname === '/api/reviews' && request.method === 'GET') {
      const slug = (url.searchParams.get('slug') || '').slice(0, 80);
      const rows = await env.DB.prepare(
        'SELECT id, nick, rating, points, spoiler, body, lang, reports, created_at FROM reviews WHERE slug = ? AND hidden = 0 ORDER BY created_at DESC LIMIT 50'
      ).bind(slug).all();
      return new Response(JSON.stringify({ items: rows.results || [] }), { headers });
    }

    // 3. 감상평 등록 (Turnstile 봇 검증 + 욕설·스팸 서버 이중 차단)
    if (url.pathname === '/api/reviews' && request.method === 'POST') {
      const payload = await request.json().catch(() => ({}));
      if (payload.hp) return new Response(JSON.stringify({ error: 'bot' }), { status: 400, headers });

      const human = await verifyTurnstile(payload.turnstileToken, env.TURNSTILE_SECRET_KEY);
      if (!human) return new Response(JSON.stringify({ error: 'turnstile_failed' }), { status: 403, headers });

      const body = String(payload.text || '').trim();
      if (body.length < 10 || body.length > 300) {
        return new Response(JSON.stringify({ error: 'invalid_length' }), { status: 400, headers });
      }
      if (BAD_PATTERNS.some((rx) => rx.test(body))) {
        return new Response(JSON.stringify({ error: 'abuse_blocked' }), { status: 400, headers });
      }

      const id = 'rev_' + crypto.randomUUID().slice(0, 12);
      const slug = String(payload.slug || '').slice(0, 80);
      const nick = String(payload.nick || 'Anonymous').trim().slice(0, 14);
      const rating = Math.max(1, Math.min(5, parseInt(payload.rating || '5', 10)));
      const points = JSON.stringify((payload.points || []).slice(0, 2));
      const spoiler = payload.spoiler ? 1 : 0;
      const lang = String(payload.lang || 'ko').slice(0, 8);
      const createdAt = new Date().toISOString().slice(0, 10);

      await env.DB.prepare(
        'INSERT INTO reviews(id, slug, nick, rating, points, spoiler, body, lang, created_at) VALUES(?,?,?,?,?,?,?,?,?)'
      ).bind(id, slug, nick, rating, points, spoiler, body, lang, createdAt).run();
      return new Response(JSON.stringify({ ok: true, id }), { status: 201, headers });
    }

    // 4. 감상평 신고 (3회 누적 시 자동 블라인드 — 정보통신망법 제44조의2)
    if (url.pathname === '/api/report' && request.method === 'POST') {
      const payload = await request.json().catch(() => ({}));
      const id = String(payload.id || '').slice(0, 40);
      await env.DB.prepare(
        'UPDATE reviews SET reports = reports + 1, hidden = CASE WHEN reports + 1 >= 3 THEN 1 ELSE hidden END WHERE id = ?'
      ).bind(id).run();
      return new Response(JSON.stringify({ ok: true }), { headers });
    }

    return new Response(JSON.stringify({ error: 'not_found' }), { status: 404, headers });
  }
};

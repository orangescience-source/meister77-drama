#!/usr/bin/env python3
"""K-Drama Archive 정적 사이트 전체 빌더 (홈·카탈로그·시어터·코스·연대기·용어사전·서랍·상세 9블록·search_index·sitemap)."""
import html
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DRAMAS_DIR = DATA_DIR / "dramas"
BASE_URL = "https://drama.meister77.com"


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def title_attrs(titles: dict) -> str:
    en = titles.get("en", titles.get("ko", ""))
    parts = []
    for lang in ("ko", "en", "ja", "es", "ar", "de", "pt", "id", "hi", "zh"):
        val = titles.get(lang) or en
        parts.append(f'data-{lang}="{esc(val)}"')
    return " ".join(parts)


def load_data():
    tax = json.loads((DATA_DIR / "taxonomy.json").read_text(encoding="utf-8"))
    courses = json.loads((DATA_DIR / "courses.json").read_text(encoding="utf-8"))
    glossary = json.loads((DATA_DIR / "glossary.json").read_text(encoding="utf-8"))
    aliases = json.loads((DATA_DIR / "actor_aliases.json").read_text(encoding="utf-8"))
    dramas = []
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        dramas.extend(json.loads(p.read_text(encoding="utf-8")))
    movies_path = DATA_DIR / "movies.json"
    movies = json.loads(movies_path.read_text(encoding="utf-8")) if movies_path.exists() else []
    movies_arch_path = DATA_DIR / "movies_archive.json"
    movies_arch_raw = json.loads(movies_arch_path.read_text(encoding="utf-8")) if movies_arch_path.exists() else {}
    movies_arch_items = movies_arch_raw.get("items", movies_arch_raw if isinstance(movies_arch_raw, list) else [])

    archive_path = DATA_DIR / "archive_all.json"
    archive_raw = json.loads(archive_path.read_text(encoding="utf-8")) if archive_path.exists() else {}
    archive_items = archive_raw.get("items", archive_raw if isinstance(archive_raw, list) else [])
    rank_path = DATA_DIR / "rankings.json"
    rankings = json.loads(rank_path.read_text(encoding="utf-8")) if rank_path.exists() else {}

    creators_set = set()
    yt_total = 0
    for d in dramas:
        cr = d.get("creators") or {}
        for c in (cr.get("writers") or []) + (cr.get("directors") or []) + (cr.get("studios") or []) + (cr.get("cast") or []):
            if c:
                creators_set.add(c)
        yt = d.get("youtube") or {}
        if yt.get("primary", {}).get("id"):
            yt_total += 1
        if yt.get("ost", {}).get("id"):
            yt_total += 1
    for m in movies:
        for c in (m.get("writers") or []) + (m.get("directors") or []) + (m.get("studios") or []) + (m.get("cast") or []):
            if c:
                creators_set.add(c)
        yt = m.get("youtube") or {}
        if yt.get("primary", {}).get("id"):
            yt_total += 1

    stats = {
        "archive_total": len(archive_items) or len(dramas),
        "curated_total": len(dramas),
        "movies_curated": len(movies),
        "movies_archive_total": len(movies_arch_items) or len(movies),
        "yt_total": yt_total,
        "creators_total": len(creators_set),
        "courses_total": len(courses),
        "glossary_total": len(glossary),
        "countries_total": len(rankings.get("countries") or {}) or 10,
        "rankings_week": rankings.get("week", ""),
    }
    return tax, courses, glossary, aliases, dramas, movies, stats


def idx_map(items):
    return {x["id"]: x for x in items}


def render_shell(title: str, desc: str, body: str, active: str = "", json_ld: str = "", breadcrumb=None) -> str:
    nav = [
        ("home", "/", "navHome", "홈"),
        ("forest", "/forest/", "navForest", "드라마 숲"),
        ("catalog", "/catalog/", "navCatalog", "8축 백과"),
        ("archive", "/archive/", "navArchive", "전수 아카이브"),
        ("movies", "/movies/", "navMovies", "한국 영화"),
        ("rankings", "/rankings/", "navRankings", "글로벌 순위"),
        ("creators", "/creators/", "navCreators", "작가·제작사"),
        ("me", "/me/", "navMe", "내 노트"),
    ]
    nav_html = "\n".join(
        f'<a href="{href}" class="{"active" if key == active else ""}" data-i18n="{i18n_k}">{label}</a>'
        for key, href, i18n_k, label in nav
    )
    ld_block = f'<script type="application/ld+json">{json_ld}</script>' if json_ld else ""
    bc_html = ""
    if breadcrumb:
        p_i18n, p_ko, pg_i18n, pg_ko, pg_attrs = breadcrumb
        pg_span = f'<span data-i18n="{pg_i18n}">{esc(pg_ko)}</span>' if pg_i18n else f'<span {pg_attrs}>{esc(pg_ko)}</span>'
        bc_html = (
            '<nav class="breadcrumb" aria-label="Breadcrumb">'
            '<a href="/" data-i18n="bcHome">총괄 홈</a>'
            '<span class="bc-sep">›</span>'
            f'<span data-i18n="{p_i18n}">{esc(p_ko)}</span>'
            '<span class="bc-sep">›</span>'
            f'{pg_span}'
            '</nav>'
        )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="default">
  <meta name="apple-mobile-web-app-title" content="K-DRAMA FOREST">
  <meta name="theme-color" content="#19532b">
  <meta name="google-adsense-account" content="ca-pub-4269780908409241">
  <meta name="msvalidate.01" content="80D90E425A28573FEE6250302565E088" />
  <meta name="naver-site-verification" content="df500ea5c77d34e37aee72dfba20bba70f24d21d" />
  <title>{esc(title)} · K-DRAMA FOREST</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/style.css">
  {ld_block}
  <script src="/assets/i18n-dict.js" defer></script>
  <script src="/assets/i18n.js" defer></script>
  <script src="/assets/yt-lite.js" defer></script>
  <script src="/assets/app.js" defer></script>
  <script src="/assets/journal.js" defer></script>
  <script src="/assets/archive_rankings.js" defer></script>
  <script src="/assets/movies.js" defer></script>
  <script src="/assets/forest.js" defer></script>
  <script src="/assets/personalize.js" defer></script>
  <script src="/assets/creators.js" defer></script>
  <script src="/assets/pwa.js" defer></script>
  <script src="/assets/ads-config.js" defer></script>
  <script src="/assets/copy-guard.js" defer></script>
  <script src="/assets/counter.js" defer></script>
  <script src="/assets/roulette.js" defer></script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a href="/" class="brand" aria-label="K-DRAMA FOREST">
        <span class="brand-wordmark">🌲 K-DRAMA FOREST</span>
      </a>
      <nav class="nav-links" aria-label="Main navigation">
        {nav_html}
      </nav>
      <div style="display:flex;align-items:center;gap:8px">
        <button type="button" class="btn btn-ghost btn-sm" data-install-app data-i18n="btnInstallApp">📱 앱 설치</button>
        <select id="langSelect" class="lang-select" aria-label="Language"></select>
      </div>
    </div>
  </header>
  <main class="container">
    {bc_html}
    {body}
  </main>
  <footer class="site-footer">
    <div class="footer-sitemap">
      <div>
        <div class="footer-col-title" data-i18n="pillar1Title">🌲 탐색 · 전수 아카이브</div>
        <div class="footer-col-links">
          <a href="/forest/" data-i18n="navForest">드라마 숲</a>
          <a href="/catalog/" data-i18n="navCatalog">8축 백과</a>
          <a href="/archive/" data-i18n="navArchive">전수 아카이브</a>
          <a href="/movies/" data-i18n="navMovies">한국 영화</a>
          <a href="/eras/" data-i18n="navEras">연대기</a>
        </div>
      </div>
      <div>
        <div class="footer-col-title" data-i18n="pillar2Title">🌍 트렌드 · 인물 · 영상</div>
        <div class="footer-col-links">
          <a href="/rankings/" data-i18n="navRankings">글로벌 순위</a>
          <a href="/creators/" data-i18n="navCreators">작가·제작사</a>
          <a href="/theater/" data-i18n="navTheater">유튜브 시어터</a>
        </div>
      </div>
      <div>
        <div class="footer-col-title" data-i18n="pillar3Title">📚 큐레이션 · 문화 지식</div>
        <div class="footer-col-links">
          <a href="/courses/" data-i18n="navCourses">정주행 코스</a>
          <a href="/glossary/" data-i18n="navGlossary">용어사전</a>
        </div>
      </div>
      <div>
        <div class="footer-col-title" data-i18n="pillar4Title">📝 내 기록 · 커뮤니티</div>
        <div class="footer-col-links">
          <a href="/me/" data-i18n="navMe">내 노트</a>
          <a href="/legal/" data-i18n="navLegal">저작권·라이선스</a>
          <a href="/terms/" data-i18n="navTerms">이용약관·게시중단</a>
          <a href="/privacy/" data-i18n="navPrivacy">개인정보처리방침</a>
        </div>
      </div>
    </div>
    <p data-i18n="footerNote" style="margin:0 0 8px">K-DRAMA FOREST · 모든 영상은 유튜브 공식 임베드로 재생되며 저작권은 각 권리사에 있습니다.</p>
    <p id="siteVisitCounter" style="margin:0 0 10px;font-size:0.82rem;color:var(--muted);font-weight:700"></p>
    <nav aria-label="Legal links" style="display:flex;justify-content:center;gap:16px;flex-wrap:wrap;font-size:0.84rem">
      <a href="/legal/" class="more-link" data-i18n="navLegal">저작권·라이선스</a>
      <a href="/terms/" class="more-link" data-i18n="navTerms">이용약관·게시중단</a>
      <a href="/privacy/" class="more-link" data-i18n="navPrivacy">개인정보처리방침</a>
      <a href="https://www.youtube.com/t/terms" target="_blank" rel="noopener noreferrer" style="color:var(--muted)">YouTube Terms</a>
      <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer" style="color:var(--muted)">Google Privacy</a>
    </nav>
  </footer>
  <nav class="mobile-tabbar" aria-label="Mobile app navigation">
    <a href="/" class="{"active" if active == "home" else ""}"><span class="tab-ic">🏠</span><span data-i18n="navHome">홈</span></a>
    <a href="/forest/" class="{"active" if active == "forest" else ""}"><span class="tab-ic">🌲</span><span data-i18n="navForest">드라마 숲</span></a>
    <a href="/catalog/" class="{"active" if active == "catalog" else ""}"><span class="tab-ic">📚</span><span data-i18n="navCatalog">8축 백과</span></a>
    <a href="/rankings/" class="{"active" if active == "rankings" else ""}"><span class="tab-ic">🌍</span><span data-i18n="navRankings">글로벌 순위</span></a>
    <a href="/me/" class="{"active" if active == "me" else ""}"><span class="tab-ic">📝</span><span data-i18n="navMe">내 노트</span></a>
  </nav>
</body>
</html>
"""


def card_html(d, maps) -> str:
    mood_id = (d.get("moods") or ["heart_flutter"])[0]
    mood_color = maps["moods"].get(mood_id, {}).get("color", "#f43f5e")
    vid = d["youtube"]["primary"]["id"]
    thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    net_id = d["network"][0]
    net_lbl = maps["networks"].get(net_id, {}).get("ko", net_id.upper())
    tropes = "".join(
        f'<span class="mini-tag" data-ko="#{esc(maps["tropes"][t]["ko"])}" data-en="#{esc(maps["tropes"][t]["en"])}">#{esc(maps["tropes"][t]["ko"])}</span>'
        for t in d["tropes"][:3]
    )
    starter = '<span class="badge badge-starter">★ STARTER</span>' if d.get("starter_pick") else ""
    is_new = '<span class="badge badge-new" data-i18n="badgeNew">🆕 NEW</span>' if d["year"] >= 2025 else ""
    rating_txt = f' · {d["peak_rating_pct"]}%' if d.get("peak_rating_pct") else ""
    return f"""<article class="drama-card">
  <a href="/drama/{d['slug']}/" class="card-media">
    <div class="card-mood-bar" style="background:{mood_color}"></div>
    <img src="{thumb}" alt="{esc(d['titles']['ko'])}" loading="lazy">
    <div class="card-badges">
      <span class="badge">{d['year']}</span>
      {is_new}
      <span class="badge">{esc(net_lbl)}</span>
      {starter}
    </div>
    <span class="card-play-tag" data-i18n="playTrailer">▶ 대표 영상</span>
  </a>
  <div class="card-body">
    <a href="/drama/{d['slug']}/"><h3 class="card-title" {title_attrs(d['titles'])}>{esc(d['titles']['ko'])}</h3></a>
    <div class="card-sub">{esc(d['titles']['en'])} · {d['episodes']}<span data-i18n="episodesUnit">부작</span>{rating_txt}</div>
    <div class="card-tags">{tropes}</div>
    <div class="card-foot">
      <button type="button" class="btn btn-ghost btn-sm" data-drawer-btn="wish" data-slug="{d['slug']}"></button>
      <button type="button" class="btn btn-ghost btn-sm" data-drawer-btn="watched" data-slug="{d['slug']}"></button>
    </div>
  </div>
</article>"""


def trending_chips_html(aliases: dict) -> str:
    chips = []
    for kw in aliases.get("trending_keywords", []):
        href = f'/creators/?name={esc(kw["q"])}' if kw.get("type") == "creator" else f'/catalog/?q={esc(kw["q"])}'
        chips.append(
            f'<a href="{href}" class="chip" style="padding:4px 11px;font-size:0.78rem" data-ko="{esc(kw["label_ko"])}" data-en="{esc(kw["label_en"])}">{esc(kw["label_ko"])}</a>'
        )
    return (
        '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-top:10px">'
        '<span style="font-size:0.78rem;font-weight:800;color:var(--carrot)" data-i18n="trendingLabel">🔥 자주 찾는 배우·키워드:</span>'
        + "".join(chips)
        + "</div>"
    )


def hub_row_html(href: str, icon: str, title_i18n: str, title_ko: str, desc_i18n: str, desc_ko: str, badge: str) -> str:
    return (
        f'<a href="{href}" class="hub-link-row">'
        f'  <div class="hub-link-main">'
        f'    <span class="hub-link-ic">{icon}</span>'
        f'    <div>'
        f'      <div class="hub-link-name" data-i18n="{title_i18n}">{esc(title_ko)}</div>'
        f'      <div class="hub-link-desc" data-i18n="{desc_i18n}">{esc(desc_ko)}</div>'
        f'    </div>'
        f'  </div>'
        f'  <div class="hub-link-right">'
        f'    <span class="hub-count-badge">{esc(badge)}</span>'
        f'    <span class="hub-arrow">→</span>'
        f'  </div>'
        f'</a>'
    )


def movie_card_html(m, maps) -> str:
    vid = m["youtube"]["primary"]["id"]
    thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    genres = "".join(
        f'<span class="mini-tag" data-ko="#{esc(maps["genres"][g]["ko"])}" data-en="#{esc(maps["genres"][g]["en"])}">#{esc(maps["genres"][g]["ko"])}</span>'
        for g in (m.get("genres") or [])[:3] if g in maps["genres"]
    )
    mil = '<span class="badge badge-starter">10M+</span>' if m.get("million_club") else ""
    awd = '<span class="badge">🏆</span>' if m.get("festival_award") else ""
    is_new = '<span class="badge badge-new" data-i18n="badgeNew">🆕 NEW</span>' if m["year"] >= 2025 else ""
    return f"""<article class="drama-card">
  <a href="/movie/{m['slug']}/" class="card-media">
    <img src="{thumb}" alt="{esc(m['titles']['ko'])}" loading="lazy">
    <div class="card-badges">
      <span class="badge">{m['year']}</span>
      {is_new}
      {mil}{awd}
    </div>
    <span class="card-play-tag" data-i18n="playTrailer">▶ 대표 영상</span>
  </a>
  <div class="card-body">
    <a href="/movie/{m['slug']}/"><h3 class="card-title" {title_attrs(m['titles'])}>{esc(m['titles']['ko'])}</h3></a>
    <div class="card-sub">{esc(', '.join(m.get('directors') or []))} · {m['runtime_min']}m · {m['admissions_m']}M</div>
    <div class="card-tags">{genres}</div>
  </div>
</article>"""


def build_home(tax, courses, glossary, dramas, movies, maps, aliases, stats) -> str:
    featured = next((d for d in dramas if d["slug"] == "when-life-gives-you-tangerines-2025"), dramas[-1])
    mood_chips = "".join(
        f'<a href="/catalog/?mood={m["id"]}" class="chip"><span class="mood-dot" style="background:{m["color"]}"></span>'
        f'<span data-ko="{esc(m["ko"])}" data-en="{esc(m["en"])}">{esc(m["ko"])}</span></a>'
        for m in tax["moods"]
    )
    hot_tropes = ["chaebol", "enemies_to_lovers", "time_travel", "mastermind_revenge", "found_family", "rural_village", "palace_intrigue", "survival_game", "bromance", "underdog_rise"]
    trope_chips = "".join(
        f'<a href="/catalog/?trope={t}" class="chip" data-ko="#{esc(maps["tropes"][t]["ko"])}" data-en="#{esc(maps["tropes"][t]["en"])}">#{esc(maps["tropes"][t]["ko"])}</a>'
        for t in hot_tropes
    )
    showcase = [
        next(d for d in dramas if d["slug"] == s)
        for s in [
            "crash-landing-on-you-2019", "goblin-2016", "squid-game-2021",
            "lovely-runner-2024", "reply-1988-2015", "the-glory-2022",
            "jewel-in-the-palace-2003", "sandglass-1995"
        ]
    ]
    cards = "".join(card_html(d, maps) for d in showcase)
    course_cards = "".join(
        f'<a href="/courses/#{c["id"]}" class="block-card" style="margin:0;display:block">'
        f'<h3 style="margin:0 0 6px" data-ko="{esc(c["ko"])}" data-en="{esc(c["en"])}">{esc(c["ko"])}</h3>'
        f'<p style="margin:0;color:var(--muted);font-size:0.88rem" data-ko="{esc(c["desc_ko"])}" data-en="{esc(c["desc_en"])}">{esc(c["desc_ko"])}</p>'
        f'</a>'
        for c in courses[:3]
    )
    glossary_preview = "".join(
        f'<a href="/glossary/" class="block-card" style="margin:0;display:block">'
        f'<div style="font-weight:900;color:var(--carrot);margin-bottom:4px">{esc(g["term"])} <span style="color:var(--muted);font-size:0.82rem;font-weight:600">({esc(g["romanized"])})</span></div>'
        f'<div style="font-weight:700;font-size:0.9rem;margin-bottom:4px">{esc(g["en"])}</div>'
        f'<p style="margin:0;color:var(--muted);font-size:0.83rem" data-ko="{esc(g["desc_ko"])}" data-en="{esc(g["desc_en"])}">{esc(g["desc_ko"])}</p>'
        f'</a>'
        for g in glossary[:4]
    )

    p1_rows = "".join([
        hub_row_html("/forest/", "🌲", "navForest", "드라마 숲", "descForest", "60년 시대 흐름·장르 생태계·거장 계보 한눈에", "60Y"),
        hub_row_html("/catalog/", "📚", "navCatalog", "8축 백과", "descCatalog", "시대·장르·트로프·감정 톤 8축 교차 검색", f"{stats['curated_total']}"),
        hub_row_html("/archive/", "🗄️", "navArchive", "전수 아카이브", "descArchive", "1960년대~최신작 전수 데이터 & 외부 위키·유튜브", f"{stats['archive_total']:,}"),
        hub_row_html("/movies/", "🎬", "navMovies", "한국 영화", "descMovies", "천만 영화·칸/오스카 수상작·전수 영화 아카이브", f"{stats['movies_archive_total']:,}"),
        hub_row_html("/eras/", "🕰️", "navEras", "연대기", "descEras", "90년대부터 2020년대까지 연대별 대표작 흐름", f"{len(tax['eras'])}"),
    ])
    p2_rows = "".join([
        hub_row_html("/rankings/", "🌍", "navRankings", "글로벌 순위", "descRankings", "이번 주 글로벌 10개국 넷플릭스 공식 TV 순위", f"{stats['countries_total']}개국"),
        hub_row_html("/creators/", "🎬", "navCreators", "작가·제작사", "descCreators", "작가·감독·제작사·배우별 모든 참여작 모아보기", f"{stats['creators_total']}+"),
        hub_row_html("/theater/", "📺", "navTheater", "유튜브 시어터", "descTheater", "공식 예고편 & 대표 OST 연속 감상 시어터", f"{stats['yt_total']}"),
    ])
    p3_rows = "".join([
        hub_row_html("/courses/", "🧭", "navCourses", "정주행 코스", "descCourses", "입문자·힐링·스릴러·사극 테마별 정주행 로드맵", f"{stats['courses_total']}"),
        hub_row_html("/glossary/", "📖", "navGlossary", "용어사전", "descGlossary", "재벌·사극·막장 등 K-드라마 핵심 문화 용어 해설", f"{stats['glossary_total']}"),
    ])
    p4_rows = hub_row_html("/me/", "📝", "navMe", "내 노트", "descMe", "OTT 구독 관리·감상 노트·미션·노션 CSV 내보내기", "5 Missions")

    body = f"""
<section class="hero">
  <div>
    <span class="hero-pill" data-i18n="heroPill">🎬 무료 · 무로그인 · 10개국어 · 8축 분류 · 공식 유튜브 대표 영상</span>
    <h1 data-i18n="heroTitle" data-i18n-html="1">한국의 모든 드라마,<br><em>8축 분류와 영상</em>으로 한눈에</h1>
    <p data-i18n="heroDesc">1990년대 국민드라마부터 최신 글로벌 OTT 화제작까지. 시대·장르·K-트로프·감정 톤으로 원하는 작품을 찾고 공식 유튜브 예고편과 OST를 바로 감상하세요.</p>
    <div class="hero-actions">
      <a href="/forest/" class="btn btn-primary" data-i18n="ctaForest">🌲 한국 드라마의 숲 한눈에 보기 →</a>
      <a href="/catalog/" class="btn btn-ghost" data-i18n="ctaCatalog">8축 백과 탐색하기 →</a>
      <a href="/rankings/" class="btn btn-ghost" data-i18n="ctaRankings">🌍 10개국 인기 순위</a>
    </div>
    <form id="homeSearchForm" class="search-bar">
      <input id="homeSearchInput" class="search-input" type="search" data-i18n-placeholder="searchPlaceholder" placeholder="제목(한/영/일) · 배우 · 작가 · 트로프 검색">
      <button type="submit" class="btn btn-primary" data-i18n="searchBtn">검색</button>
    </form>
    {trending_chips_html(aliases)}
  </div>
  <div>
    <div class="yt-lite" data-yt-id="{featured['youtube']['primary']['id']}" data-yt-title="{esc(featured['titles']['ko'])}"></div>
    <div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center;gap:10px">
      <strong><span data-i18n="featuredPrefix">★ 오늘의 추천:</span> <span {title_attrs(featured['titles'])}>{esc(featured['titles']['ko'])}</span> ({featured['year']})</strong>
      <a href="/drama/{featured['slug']}/" class="more-link" data-i18n="openDetail">상세 페이지 보기 →</a>
    </div>
  </div>
</section>

<div class="hub-kpi-bar">
  <a href="/archive/" class="hub-kpi-card">
    <span class="hub-kpi-num">{stats['archive_total']:,}</span>
    <span class="hub-kpi-lbl" data-i18n="forestKpi1">한국 드라마 전수 아카이브 (1960s~현재)</span>
  </a>
  <a href="/catalog/" class="hub-kpi-card">
    <span class="hub-kpi-num">{stats['curated_total']} · 8-Axis</span>
    <span class="hub-kpi-lbl" data-i18n="forestKpi2">다차원 취향 분류 체계</span>
  </a>
  <a href="/theater/" class="hub-kpi-card">
    <span class="hub-kpi-num">{stats['yt_total']}</span>
    <span class="hub-kpi-lbl" data-i18n="kpiYoutube">공식 유튜브 대표 영상 · OST</span>
  </a>
  <a href="/movies/" class="hub-kpi-card">
    <span class="hub-kpi-num">{stats['movies_archive_total']:,}</span>
    <span class="hub-kpi-lbl" data-i18n="kpiMovies">한국 영화 정밀 · 전수 아카이브</span>
  </a>
</div>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="hubTitle">🌲 K-DRAMA FOREST 전체 자료 총괄 지도</h2>
      <p class="section-sub" data-i18n="hubSub">아카이브·순위·인물·영상·용어·내 기록까지 모든 자료를 4대 영역으로 한눈에 이동합니다.</p>
    </div>
  </div>
  <div class="hub-pillars">
    <div class="hub-pillar-card pillar-1">
      <h3 class="hub-pillar-title" data-i18n="pillar1Title">🌲 탐색 · 전수 아카이브</h3>
      <div class="hub-link-list">{p1_rows}</div>
    </div>
    <div class="hub-pillar-card pillar-2">
      <h3 class="hub-pillar-title" data-i18n="pillar2Title">🌍 트렌드 · 인물 · 영상</h3>
      <div class="hub-link-list">{p2_rows}</div>
    </div>
    <div class="hub-pillar-card pillar-3">
      <h3 class="hub-pillar-title" data-i18n="pillar3Title">📚 큐레이션 · 문화 지식</h3>
      <div class="hub-link-list">{p3_rows}</div>
    </div>
    <div class="hub-pillar-card pillar-4">
      <h3 class="hub-pillar-title" data-i18n="pillar4Title">📝 내 기록 · 커뮤니티</h3>
      <div class="hub-link-list">{p4_rows}</div>
    </div>
  </div>
  <h3 style="margin:24px 0 10px;font-size:1.05rem;color:var(--forest)" data-i18n="qsTitle">⚡ 목적별 빠른 시작</h3>
  <div class="quick-start-grid">
    <a href="/catalog/?new=1" class="quick-start-card"><span data-i18n="qsNewDrama">🆕 2025~2026 신작 드라마</span><span>→</span></a>
    <a href="/movies/?new=1" class="quick-start-card"><span data-i18n="qsNewMovie">🎬 2025~2026 최신 한국 영화</span><span>→</span></a>
    <a href="#rouletteBox" class="quick-start-card"><span data-i18n="qsRoulette">🎲 3초 취향 룰렛 돌리기</span><span>→</span></a>
    <a href="/me/" class="quick-start-card"><span data-i18n="qsMyNote">📝 내 OTT 구독·감상 노트</span><span>→</span></a>
  </div>
</section>

<section id="rouletteBox" class="block-card" style="margin-top:24px;background:linear-gradient(135deg,#fffdf7,#fff4d2);border:2px solid var(--sunshine)">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
    <div>
      <h2 style="margin:0 0 4px;font-size:1.25rem" data-i18n="rouletteTitle">🎲 오늘 뭐 보지? 3초 K-드라마 룰렛</h2>
      <p style="margin:0;color:var(--muted);font-size:0.88rem" data-i18n="rouletteSub">내 관심사와 아직 안 본 작품 중에서 지금 볼 드라마 1편을 바로 뽑아드립니다!</p>
    </div>
    <button id="btnSpinRoulette" type="button" class="btn btn-primary" data-i18n="rouletteBtn">🎲 지금 1편 뽑기!</button>
  </div>
  <div id="rouletteResult" style="display:none;margin-top:16px;padding-top:16px;border-top:1.5px dashed var(--border)"></div>
</section>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="secPersonal">✨ 나의 관심 맞춤 K-드라마</h2>
      <p class="section-sub" id="personalRecStatus" data-i18n="prefIdleMsg">좋아하는 감정 톤·장르를 고르거나 드라마를 찜하면 내 취향에 맞게 자동 추천됩니다.</p>
    </div>
    <a href="/forest/" class="more-link" data-i18n="secPersonalLink">🌲 내 취향 숲에서 보기 →</a>
  </div>
  <div id="myInterestBar" class="block-card" style="background:linear-gradient(135deg,#fffdf7,#f3e8cc);border-color:var(--border-warm)"></div>
  <div id="personalRecGrid" class="card-grid"></div>
</section>

<div class="ad-slot" data-ad-slot="home_mid" style="display:none;margin:28px 0"></div>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="secMood">지금 기분에 맞는 드라마</h2>
      <p class="section-sub" data-i18n="secMoodSub">감정 톤을 누르면 바로 해당 분위기의 드라마만 모아 봅니다.</p>
    </div>
  </div>
  <div class="pill-row">{mood_chips}</div>
</section>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="secEras">시대별 대표 명작</h2>
      <p class="section-sub" data-i18n="secErasSub">90년대부터 2020년대까지 한국 드라마의 역사를 한눈에.</p>
    </div>
    <a href="/catalog/" class="more-link" data-i18n="viewAll">전체 보기 →</a>
  </div>
  <div class="card-grid">{cards}</div>
</section>

<section class="section">
  <div class="section-head"><h2 data-i18n="secTropes">글로벌 팬들이 가장 많이 찾는 K-트로프</h2></div>
  <div class="pill-row">{trope_chips}</div>
</section>

<section class="section">
  <div class="section-head">
    <h2 data-i18n="secCourses">큐레이션 정주행 코스</h2>
    <a href="/courses/" class="more-link" data-i18n="viewAll">전체 보기 →</a>
  </div>
  <div class="card-grid">{course_cards}</div>
</section>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="secMoviesHome">🎬 한국 영화 대표 명작 미리보기</h2>
      <p class="section-sub" data-i18n="secMoviesHomeSub">K-드라마와 함께 세계를 뒤흔든 한국 영화(K-FILM) 명작 4선을 먼저 만나보세요.</p>
    </div>
    <a href="/movies/" class="more-link" data-i18n="viewAll">전체 보기 →</a>
  </div>
  <div class="card-grid">{"".join(movie_card_html(m, maps) for m in [next((x for x in movies if x["slug"] == s), None) for s in ["parasite-2019", "oldboy-2003", "train-to-busan-2016", "exhuma-2024"]] if m)}</div>
</section>

<section class="section">
  <div class="section-head">
    <h2 data-i18n="secGlossaryPreview">📖 K-드라마 핵심 문화 용어 미리보기</h2>
    <a href="/glossary/" class="more-link" data-i18n="viewAll">전체 보기 →</a>
  </div>
  <div class="card-grid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">{glossary_preview}</div>
</section>
"""
    return render_shell("한국 드라마 전수 DB", "한국의 모든 드라마를 8축 분류와 공식 유튜브 대표 영상으로 탐색하는 10개국어 글로벌 아카이브", body, active="home")


def build_catalog() -> str:
    body = """
<div class="section-head" style="margin-bottom:20px">
  <div>
    <h1 style="margin:0;font-size:1.7rem" data-i18n="navCatalog">전체 백과</h1>
    <p class="section-sub" id="catalogCount"></p>
  </div>
  <div style="display:flex;gap:10px;align-items:center">
    <select id="fSort" class="filter-select" style="width:auto">
      <option value="popular" data-i18n="sortPopular">추천순</option>
      <option value="newest" data-i18n="sortNewest">최신순</option>
      <option value="oldest" data-i18n="sortOldest">오래된순</option>
      <option value="rating" data-i18n="sortRating">시청률순</option>
    </select>
  </div>
</div>
<div class="catalog-layout">
  <aside class="filter-panel">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <strong data-i18n="filterTitle">8축 상세 필터</strong>
      <button id="fReset" type="button" class="btn btn-ghost btn-sm" data-i18n="resetFilters">필터 초기화</button>
    </div>
    <div class="filter-group">
      <input id="fQuery" class="filter-select" type="text" data-i18n-placeholder="searchPlaceholder" placeholder="제목·배우·작가 검색">
    </div>
    <div class="filter-group"><h4 data-i18n="fEra">1. 시대·연대</h4><select id="fEra" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fNetwork">2. 방송사·플랫폼</h4><select id="fNetwork" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fGenre">3. 대장르</h4><select id="fGenre" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fTrope">4. K-트로프</h4><select id="fTrope" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fMood">5. 감정 톤</h4><select id="fMood" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fSource">6. 원작 유형</h4><select id="fSource" class="filter-select"></select></div>
    <div class="filter-group"><h4 data-i18n="fEnding">7. 결말 타입 (스포일러)</h4><select id="fEnding" class="filter-select"></select></div>
    <div class="filter-group">
      <label style="display:flex;align-items:center;gap:8px;font-size:0.88rem;cursor:pointer;margin-bottom:8px">
        <input id="fNewOnly" type="checkbox"> <span data-i18n="fNewOnly">🆕 2025~2026 최신 신작만</span>
      </label>
      <label style="display:flex;align-items:center;gap:8px;font-size:0.88rem;cursor:pointer">
        <input id="fStarter" type="checkbox"> <span data-i18n="fStarter">입문 추천작만 보기</span>
      </label>
    </div>
  </aside>
  <section>
    <div id="catalogGrid" class="card-grid"></div>
  </section>
</div>
"""
    return render_shell("전체 드라마 백과 (8축 필터)", "시대·플랫폼·장르·트로프·감정 톤으로 한국 드라마를 교차 검색하세요.", body, active="catalog", breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", "navCatalog", "8축 백과", ""))


def build_theater() -> str:
    body = """
<div class="section-head">
  <div>
    <h1 style="margin:0;font-size:1.7rem" data-i18n="theaterTitle">유튜브 대표 영상 시어터</h1>
    <p class="section-sub" data-i18n="theaterSub">공식 예고편과 대표 OST를 연속으로 넘겨보며 다음 정주행 드라마를 발견하세요.</p>
  </div>
  <div style="display:flex;gap:8px">
    <button type="button" class="btn btn-ghost btn-sm is-active" data-theater-mode="primary" data-i18n="playTrailer">▶ 대표 영상</button>
    <button type="button" class="btn btn-ghost btn-sm" data-theater-mode="ost" data-i18n="playOst">🎵 대표 OST</button>
  </div>
</div>
<div class="block-card" style="max-width:900px;margin:18px auto 0">
  <div id="theaterPlayer"></div>
  <div style="margin-top:16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
    <div>
      <h2 id="theaterTitle" style="margin:0 0 4px;font-size:1.3rem"></h2>
      <div id="theaterChannel" style="color:var(--muted);font-size:0.86rem"></div>
    </div>
    <span id="theaterCounter" class="badge"></span>
  </div>
  <p id="theaterSummary" style="color:var(--text);margin:12px 0 18px"></p>
  <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px">
    <div style="display:flex;gap:8px">
      <button id="theaterPrev" type="button" class="btn btn-ghost" data-i18n="prevVideo">← 이전 드라마</button>
      <button id="theaterNext" type="button" class="btn btn-primary" data-i18n="nextVideo">다음 드라마 →</button>
    </div>
    <a id="theaterDetailLink" href="/" class="btn btn-ghost" data-i18n="openDetail">상세 페이지 보기 →</a>
  </div>
</div>
"""
    return render_shell("유튜브 대표 영상 시어터", "한국 드라마 공식 유튜브 예고편과 대표 OST를 연속 감상하세요.", body, active="theater", breadcrumb=("pillar2Title", "🌍 트렌드 · 인물 · 영상", "navTheater", "유튜브 시어터", ""))


def build_courses(courses, dramas, maps) -> str:
    dmap = {d["slug"]: d for d in dramas}
    blocks = []
    for c in courses:
        cards = "".join(card_html(dmap[s], maps) for s in c["slugs"] if s in dmap)
        blocks.append(f"""
<section id="{c['id']}" class="section">
  <div class="section-head">
    <div>
      <h2 data-ko="{esc(c['ko'])}" data-en="{esc(c['en'])}">{esc(c['ko'])}</h2>
      <p class="section-sub" data-ko="{esc(c['desc_ko'])}" data-en="{esc(c['desc_en'])}">{esc(c['desc_ko'])}</p>
    </div>
  </div>
  <div class="card-grid">{cards}</div>
</section>""")
    body = '<h1 style="margin:0" data-i18n="secCourses">큐레이션 정주행 코스</h1>' + "".join(blocks)
    return render_shell("정주행 코스", "입문자 필수작부터 힐링·스릴러·사극·한류 레전드까지 테마별 정주행 로드맵.", body, active="courses", breadcrumb=("pillar3Title", "📚 큐레이션 · 문화 지식", "navCourses", "정주행 코스", ""))


def build_eras(tax, dramas, maps) -> str:
    sections = []
    for era in tax["eras"]:
        items = [d for d in dramas if d["era"] == era["id"]]
        if not items:
            continue
        cards = "".join(card_html(d, maps) for d in sorted(items, key=lambda x: x["year"]))
        sections.append(f"""
<section id="{era['id']}" class="section">
  <div class="section-head">
    <h2 style="border-left:4px solid {era['color']};padding-left:12px" data-ko="{esc(era['ko'])}" data-en="{esc(era['en'])}">{esc(era['ko'])}</h2>
    <span class="badge">{len(items)}편</span>
  </div>
  <div class="card-grid">{cards}</div>
</section>""")
    body = '<h1 style="margin:0" data-i18n="navEras">한국 드라마 연대기</h1>' + "".join(sections)
    return render_shell("한국 드라마 연대기", "1990년대부터 2020년대까지 시대별 한국 드라마 아카이브.", body, active="eras", breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", "navEras", "연대기", ""))


def build_glossary(glossary) -> str:
    cards = "".join(
        f"""<article class="block-card" style="margin:0">
          <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px">
            <h3 style="margin:0;color:var(--accent)">{esc(g['term'])} <span style="color:var(--muted);font-size:0.88rem">({esc(g['romanized'])})</span></h3>
          </div>
          <div style="font-weight:700;margin:6px 0 8px">{esc(g['en'])}</div>
          <p style="margin:0;color:var(--text);font-size:0.9rem" data-ko="{esc(g['desc_ko'])}" data-en="{esc(g['desc_en'])}">{esc(g['desc_ko'])}</p>
        </article>"""
        for g in glossary
    )
    body = f'<h1 style="margin:0 0 18px" data-i18n="navGlossary">K-드라마 문화 용어 사전</h1><div class="card-grid">{cards}</div>'
    return render_shell("K-드라마 용어 사전", "재벌·사극·막장·혐관·회빙환 등 K-드라마 핵심 문화 고유어를 10개국어로 쉽게 해설합니다.", body, active="glossary", breadcrumb=("pillar3Title", "📚 큐레이션 · 문화 지식", "navGlossary", "용어사전", ""))


def build_forest(stats) -> str:
    body = f"""
<div id="forestRoot">
  <section class="block-card" style="background:linear-gradient(135deg,#fffdf7 0%,#f3e8cc 70%,#eef5d3 100%);border:2px solid var(--forest)">
    <span class="hero-pill">🌲 K-DRAMA PANORAMA · 1960s ~ 2026</span>
    <h1 style="margin:12px 0 8px;font-size:clamp(1.6rem,3vw,2.3rem)" data-i18n="forestTitle">한눈에 보는 한국 드라마의 숲</h1>
    <p style="margin:0;color:var(--muted)" data-i18n="forestSub">개별 작품(나무)을 넘어 한국 드라마 60년 {stats['archive_total']:,}편의 시대 흐름·장르 생태계·거장 계보·전 세계 확산 지도를 한 화면에서 조망합니다.</p>
  </section>

  <div id="forestKpi" class="card-grid" style="grid-template-columns:repeat(auto-fit,minmax(210px,1fr));margin-bottom:22px"></div>

  <section class="block-card" style="background:linear-gradient(135deg,#fffdf7,#f3e8cc);border-color:var(--border-warm)">
    <div id="myInterestBar"></div>
    <p id="personalRecStatus" style="margin:12px 0 12px;font-size:0.88rem;color:var(--accent);font-weight:700"></p>
    <div id="personalRecGrid" class="card-grid"></div>
  </section>

  <section class="block-card">
    <h2 style="margin:0 0 6px;font-size:1.3rem" data-i18n="forestSec1">1. ⛰️ 한국 드라마 60년 시대별 스카이라인 (클릭해 시대별 명작 보기)</h2>
    <p style="margin:0 0 8px;color:var(--muted);font-size:0.88rem" data-i18n="forestSec1Sub">각 시대 막대를 누르면 그 시대를 대표하는 명작과 유튜브 링크가 바로 펼쳐집니다.</p>
    <div id="eraSkyline"></div>
    <div id="eraPreview" style="margin-top:14px;padding:14px 16px;border-radius:14px;background:var(--surface-kiwi);border:1.5px solid var(--kiwi)"></div>
  </section>

  <section class="block-card">
    <h2 style="margin:0 0 12px;font-size:1.3rem" data-i18n="forestSec2">2. 🎨 12대장르 · 8감정 톤 취향 생태계</h2>
    <div id="genreForest" class="meta-kv" style="grid-template-columns:repeat(auto-fill,minmax(210px,1fr));margin-bottom:16px"></div>
    <div style="font-size:0.86rem;font-weight:700;color:var(--muted);margin-bottom:8px" data-i18n="forestSec2Mood">감정 톤 숲 (클릭 시 해당 분위기 작품만 필터링):</div>
    <div id="moodForest" class="pill-row" style="margin-top:0"></div>
  </section>

  <section class="block-card">
    <h2 style="margin:0 0 12px;font-size:1.3rem" data-i18n="forestSec3">3. 🌿 거장 작가·감독 연결 계보도 (세계관 숲)</h2>
    <div id="creatorGraph" class="card-grid" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))"></div>
  </section>

  <div class="detail-grid">
    <section class="block-card">
      <h2 style="margin:0 0 12px;font-size:1.22rem" data-i18n="forestSec4">4. 🌍 세계가 가장 많이 아는 한국 드라마 TOP 10</h2>
      <div id="globalKnownTop" style="display:flex;flex-direction:column;gap:8px"></div>
    </section>
    <section class="block-card">
      <h2 style="margin:0 0 12px;font-size:1.22rem" data-i18n="forestSec5">5. 🗺️ 이번 주 10개국 넷플릭스 TV 1위 지도</h2>
      <div id="countryTop1Map" class="meta-kv"></div>
    </section>
  </div>

  <section class="block-card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px">
      <h2 style="margin:0;font-size:1.25rem" data-i18n="forestSec6">6. 🌳 내가 가꾼 드라마 숲 (내 기록 연동)</h2>
      <a href="/me/" class="more-link" data-i18n="forestOpenMe">내 구독·감상 노트 열기 →</a>
    </div>
    <div id="myDramaForest"></div>
  </section>
</div>
"""
    return render_shell("한국 드라마의 숲 (60년 대지도)", f"한국 드라마 60년 {stats['archive_total']:,}편의 시대·장르·거장 계보·글로벌 지도를 한눈에 조망합니다.", body, active="forest", breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", "navForest", "드라마 숲", ""))


def build_archive(stats) -> str:
    body = """
<div class="section-head">
  <div>
    <h1 style="margin:0;font-size:1.75rem" data-i18n="archTitle">한국 드라마 전수 아카이브 (1960s ~ 최신작)</h1>
    <p class="section-sub" id="archUpdated"></p>
  </div>
</div>

<section class="block-card" style="margin-top:14px">
  <div class="form-row">
    <input id="archQuery" class="filter-select" type="search" data-i18n-placeholder="archSearchPh" placeholder="드라마 제목(한/영/일/중) · 연도 · 키워드 검색">
    <select id="archEra" class="filter-select"></select>
    <select id="archSort" class="filter-select">
      <option value="popular" data-i18n="sortPopular">⭐ 인기순</option>
      <option value="newest" data-i18n="sortNewest">🆕 최신순</option>
      <option value="oldest" data-i18n="sortOldest">📜 오래된순</option>
    </select>
  </div>
  <div id="archCount" style="font-size:0.86rem;color:var(--muted);font-weight:700"></div>
</section>

<div id="archiveGrid" class="card-grid"></div>
<div style="text-align:center;margin-top:26px">
  <button id="archLoadMore" type="button" class="btn btn-primary" style="display:none"></button>
</div>
"""
    return render_shell(f"한국 드라마 전수 아카이브 ({stats['archive_total']:,}편)", "1960년대 고전부터 최신작까지 한국의 모든 드라마 설명과 유튜브 영상 링크.", body, active="archive", breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", "navArchive", "전수 아카이브", ""))


def build_rankings() -> str:
    body = """
<div class="section-head">
  <div>
    <h1 style="margin:0;font-size:1.75rem" data-i18n="rankTitle">🌍 국가별 · 글로벌 플랫폼 TV 인기 순위</h1>
    <p class="section-sub" id="rankingsMeta"></p>
  </div>
</div>

<section class="block-card" style="margin-top:14px">
  <div style="font-size:0.84rem;color:var(--muted);margin-bottom:8px;font-weight:700" data-i18n="rankCountryLbl">국가 선택 (10개국어 핵심 시장):</div>
  <div id="countryTabs" class="pill-row" style="margin-top:0"></div>
</section>

<div id="rankingsList" style="display:flex;flex-direction:column;gap:12px"></div>
"""
    return render_shell("글로벌 10개국 인기 순위", "한국·미국·일본·스페인·사우디·독일·브라질·인도네시아·인도·대만 넷플릭스 공식 TV Top 10 순위.", body, active="rankings", breadcrumb=("pillar2Title", "🌍 트렌드 · 인물 · 영상", "navRankings", "글로벌 순위", ""))


def build_legal(stats) -> str:
    body = f"""
<article class="block-card">
  <h1 style="margin:0 0 10px" data-i18n="navLegal">저작권 · 데이터 라이선스 · 권리 침해 신고</h1>
  <p style="color:var(--muted);margin:0 0 18px">시행일: 2026-12-26 · K-DRAMA FOREST는 대한민국 저작권법, 정보통신망법 및 국제 오픈 데이터 라이선스를 준수합니다.</p>

  <h3>1. 독립 아카이브 및 상표권 면책 (Non-Affiliation Disclaimer)</h3>
  <p>K-DRAMA FOREST는 KBS, MBC, SBS, EBS, tvN, JTBC, OCN, ENA, Netflix, Disney+, Apple TV+, Prime Video, TVING, Wavve, Coupang Play 등 각 방송사·제작사·OTT 플랫폼과 제휴·후원·공식 승인 관계가 없는 독립 정보 아카이브입니다. 사이트에 표기된 모든 드라마 제목, 로고 명칭, 방송사·플랫폼 상표 및 저작물의 권리는 각 원저작권자에게 귀속됩니다.</p>

  <h3>2. 유튜브 공식 임베드 및 저작권 보호 원칙</h3>
  <ul>
    <li>본 사이트는 드라마 본편 영상이나 방송사 포스터 이미지를 자체 서버에 복제·저장·재호스팅하지 않습니다.</li>
    <li>모든 영상은 권리자가 공개하고 임베드를 허용한 <strong>YouTube 공식 채널의 표준 iframe 임베드(<code>youtube-nocookie.com</code>)</strong> 및 공식 썸네일만 연결합니다.</li>
    <li>YouTube 플레이어의 제어 기능·광고·보안 기능을 우회하거나 변조하지 않으며, <a href="https://www.youtube.com/t/terms" target="_blank" rel="noopener noreferrer" class="more-link">YouTube 이용약관</a> 및 <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer" class="more-link">Google 개인정보처리방침</a>을 준수합니다.</li>
    <li>대한민국 대법원 2021. 9. 9. 선고 2017도19025 전원합의체 판결 취지에 따라 불법 복제·무단 업로드 영상의 임베드를 엄격히 금지하며, 공식 권리자가 영상을 삭제·비공개 또는 임베드 차단하는 즉시 재생이 자동 중단됩니다.</li>
  </ul>

  <h3>3. 오픈 데이터 출처 및 라이선스 고지</h3>
  <ul>
    <li><strong>Wikidata ({stats['archive_total']:,}편 드라마 · {stats['movies_archive_total']:,}편 영화 전수 메타데이터 · 10개국어 공식 출시 제목):</strong> <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer" class="more-link">CC0 1.0 Universal (Public Domain Dedication)</a>에 따라 이용하며, 출처를 <a href="https://www.wikidata.org/" target="_blank" rel="noopener noreferrer" class="more-link">Wikidata</a>로 표기합니다.</li>
    <li><strong>Wikipedia (외부 전체 설명 링크):</strong> 연결된 위키백과 문서의 텍스트는 <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer" class="more-link">Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)</a> 라이선스를 따릅니다.</li>
    <li><strong>Netflix 글로벌·국가별 순위 데이터:</strong> <a href="https://www.netflix.com/tudum/top10" target="_blank" rel="noopener noreferrer" class="more-link">Netflix Official Top 10 (Tudum)</a> 공개 주간 통계 데이터를 출처와 기준 주차를 명시하여 제공합니다.</li>
  </ul>

  <h3>4. 저작권 침해 신고 및 복제·전송 중단 절차 (저작권법 제103조 · DMCA)</h3>
  <p>본 사이트에 연결된 영상 링크·문구·이용자 감상평이 귀하의 저작권 또는 기타 권리를 침해한다고 판단되는 경우, 아래 공식 창구로 ① 권리자(또는 대리인) 확인 정보 ② 침해가 문제되는 페이지 URL ③ 침해 사실 소명을 보내주시면 <strong>대한민국 저작권법 제103조 및 미국 DMCA</strong>에 따라 지체 없이 링크 삭제 또는 게시 중단 조치를 이행하고 결과를 회신합니다.</p>
  <p><strong>권리 침해·게시 중단 신고 창구:</strong> <a href="mailto:meister8819@gmail.com" class="more-link">meister8819@gmail.com</a></p>
</article>
"""
    return render_shell("저작권 · 라이선스 고지", "K-DRAMA FOREST 저작권 보호 원칙, 오픈 데이터 라이선스(CC0, CC BY-SA 4.0), YouTube 약관 및 게시 중단 신고 안내.", body, breadcrumb=("pillar4Title", "📝 내 기록 · 커뮤니티", "navLegal", "저작권·라이선스", ""))


def build_terms() -> str:
    body = """
<article class="block-card">
  <h1 style="margin:0 0 10px" data-i18n="navTerms">서비스 이용약관 · 클린 커뮤니티 운영정책</h1>
  <p style="color:var(--muted);margin:0 0 18px">시행일: 2026-12-26 · 본 약관은 대한민국 「정보통신망 이용촉진 및 정보보호 등에 관한 법률」 제44조의2 및 제44조의3을 준수합니다.</p>

  <h3>제1조 (목적 및 서비스 성격)</h3>
  <p>K-DRAMA FOREST(이하 "서비스")는 한국 드라마의 분류 정보, 공식 유튜브 영상 링크, 국가별 공개 순위, 비로그인 개인 감상 기록노트 및 익명 감상평 공유 기능을 무료로 제공하는 정보 아카이브입니다.</p>

  <h3>제2조 (이용자의 의무 및 금지 행위)</h3>
  <p>이용자는 감상평 커뮤니티 이용 시 다음 각 호의 행위를 하여서는 안 됩니다.</p>
  <ul>
    <li>욕설, 비속어, 혐오 표현, 특정 배우·제작진·타 이용자에 대한 명예훼손·모욕·사생활 침해</li>
    <li>타인의 저작권·초상권 등 지식재산권을 침해하거나 불법 스트리밍·광고·스팸 링크를 게시하는 행위</li>
    <li>자동화 프로그램(봇·매크로)을 이용한 도배, 시스템 방해 또는 보안 우회 시도</li>
    <li>스포일러 표시 없이 작품의 핵심 결말을 고의로 유출하여 타인의 감상을 방해하는 행위</li>
  </ul>

  <h3>제3조 (정보의 삭제요청 및 임시조치 — 정보통신망법 제44조의2·제44조의3)</h3>
  <ul>
    <li><strong>권리 침해 삭제·임시조치 요청:</strong> 사생활 침해나 명예훼손 등 타인의 권리를 침해하는 게시물로 피해를 입은 당사자는 침해 사실을 소명하여 <a href="mailto:meister8819@gmail.com" class="more-link">meister8819@gmail.com</a>으로 삭제 또는 반박 내용 게재를 요청할 수 있습니다.</li>
    <li><strong>지체 없는 조치 및 임시조치(30일):</strong> 요청을 접수한 운영자는 지체 없이 삭제·임시조치 등 필요한 조치를 취하며, 권리 침해 여부의 판단이 어렵거나 다툼이 예상되는 경우 <strong>30일 이내의 임시조치(접근 차단)</strong>를 시행하고 그 사실을 게시판에 공시 및 신청인에게 통지합니다.</li>
    <li><strong>자동 안전망 및 직권 조치:</strong> 욕설·스팸 링크는 등록 단계에서 자동 차단되며, 이용자 신고가 3회 누적된 게시물은 즉시 자동 블라인드 처리됩니다. 운영자는 정보통신망법 제44조의3에 따라 명백한 권리 침해 게시물에 대해 직권으로 임시조치 또는 삭제할 수 있습니다.</li>
  </ul>

  <h3>제4조 (면책)</h3>
  <p>서비스는 외부 공식 데이터(Wikidata, Netflix Top 10, YouTube)의 최신성과 정확성을 높이기 위해 노력하나, 외부 제공처의 변경·삭제·지역 제한으로 인한 일시적 오류나 재생 불가에 대해 법령상 고의·중과실이 없는 한 책임을 지지 않습니다.</p>
</article>
"""
    return render_shell("서비스 이용약관 · 게시중단 정책", "K-DRAMA FOREST 이용약관, 클린 커뮤니티 금지 행위, 정보통신망법 제44조의2 삭제·임시조치 절차.", body, breadcrumb=("pillar4Title", "📝 내 기록 · 커뮤니티", "navTerms", "이용약관·게시중단", ""))


def build_privacy() -> str:
    body = """
<article class="block-card">
  <h1 style="margin:0 0 10px" data-i18n="navPrivacy">개인정보처리방침</h1>
  <p style="color:var(--muted);margin:0 0 18px">시행일: 2026-12-26 · 대한민국 「개인정보 보호법」 및 글로벌 프라이버시 원칙(GDPR/CCPA)을 준수합니다.</p>

  <h3>1. 개인정보 비수집 원칙 (Zero Personal Data Collection)</h3>
  <p>K-DRAMA FOREST는 <strong>회원가입·로그인을 요구하지 않으며</strong>, 이용자의 성명·이메일·전화번호·비밀번호·주민등록번호 등 어떠한 개인식별정보도 자체 서버에 수집·저장하지 않습니다.</p>

  <h3>2. 브라우저 로컬 저장소(localStorage) 이용 안내</h3>
  <p>아래 개인화 기능은 서버로 전송되지 않고 오직 <strong>이용자 본인 기기의 브라우저 저장소(<code>localStorage</code>)</strong>에만 저장됩니다.</p>
  <ul>
    <li>선택 언어 설정(<code>meister77-lang</code>) 및 관심 장르·감정 톤(<code>meister77-drama-prefs</code>)</li>
    <li>찜한 드라마·시청 완료 서랍(<code>meister77-drama-drawer</code>), OTT 구독 관리(<code>meister77-drama-subs</code>), 개인 감상 기록노트(<code>meister77-drama-notes</code>)</li>
  </ul>
  <p>이용자는 언제든지 브라우저 설정에서 사이트 데이터를 삭제하거나 <code>/me/</code> 페이지의 JSON 백업/복원 기능을 통해 본인의 기록을 직접 통제할 수 있습니다.</p>

  <h3>3. 제3자 서비스 연동 시 안내</h3>
  <ul>
    <li><strong>YouTube 공식 임베드:</strong> 이용자가 영상 재생 버튼을 클릭할 때만 개인정보 강화 모드(<code>youtube-nocookie.com</code>)로 플레이어가 로드됩니다. 재생 이후에는 <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer" class="more-link">Google 개인정보처리방침</a>이 적용됩니다.</li>
    <li><strong>봇 방지 및 호스팅(Cloudflare 등):</strong> 향후 공유 커뮤니티에 Cloudflare Turnstile이 연동될 경우, 봇 판별 목적의 비추적 보안 검증이 <a href="https://www.cloudflare.com/privacypolicy/" target="_blank" rel="noopener noreferrer" class="more-link">Cloudflare 개인정보처리방침</a>에 따라 처리됩니다.</li>
  </ul>

  <h3>4. 개인정보 및 권리 보호 문의</h3>
  <p>개인정보 보호 및 데이터 관련 문의는 <a href="mailto:meister8819@gmail.com" class="more-link">meister8819@gmail.com</a>으로 연락해 주시면 지체 없이 답변하겠습니다.</p>
</article>
"""
    return render_shell("개인정보처리방침", "K-DRAMA FOREST 개인정보 비수집 원칙, localStorage 로컬 저장 안내, YouTube/Cloudflare 제3자 고지.", body, breadcrumb=("pillar4Title", "📝 내 기록 · 커뮤니티", "navPrivacy", "개인정보처리방침", ""))


def build_creators(aliases) -> str:
    body = f"""
<div class="section-head">
  <div>
    <h1 style="margin:0;font-size:1.75rem" data-i18n="creatorsTitle">🎬 작가 · 감독 · 제작사 · 배우별 모아보기</h1>
    <p class="section-sub" data-i18n="creatorsSub">이름이나 제작사를 클릭하면 해당 인물·스튜디오의 모든 참여작을 한눈에 모아봅니다.</p>
  </div>
</div>

<section id="creatorDetail" class="block-card" style="display:none;border:2px solid var(--carrot);background:var(--cream)"></section>

<section class="block-card">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
    <button type="button" class="btn btn-ghost btn-sm is-active" data-role-tab="all" data-i18n="optAll">전체</button>
    <button type="button" class="btn btn-ghost btn-sm" data-role-tab="writer" data-i18n="lblWriter">작가</button>
    <button type="button" class="btn btn-ghost btn-sm" data-role-tab="director" data-i18n="lblDirector">감독</button>
    <button type="button" class="btn btn-ghost btn-sm" data-role-tab="studio" data-i18n="lblStudio">제작사</button>
    <button type="button" class="btn btn-ghost btn-sm" data-role-tab="cast" data-i18n="lblCast">주요 출연진</button>
  </div>
  <input id="creatorSearch" class="filter-select" type="search" data-i18n-placeholder="creatorsSearchPh" placeholder="작가·감독·제작사·배우 이름 검색" style="margin-bottom:8px">
  {trending_chips_html(aliases)}
  <div id="creatorsIndex" class="pill-row" style="margin-top:14px"></div>
</section>
"""
    return render_shell("작가 · 감독 · 제작사 · 배우 모아보기", "한국 드라마 작가, 감독, 제작사, 배우별로 모든 참여작을 한눈에 모아보세요.", body, active="creators", breadcrumb=("pillar2Title", "🌍 트렌드 · 인물 · 영상", "navCreators", "작가·제작사", ""))


def build_me() -> str:
    body = """
<div class="section-head">
  <div>
    <h1 style="margin:0" data-i18n="meTitle">내 드라마 구독 · 감상 기록노트</h1>
    <p class="section-sub" data-i18n="meSub">개인정보 수집 ZERO · 로그인 없이 이 기기에 자동 저장되며 옵시디언·노션 등 개인 노트 앱으로 바로 내보낼 수 있습니다.</p>
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <button id="btnExportNotionCsv" type="button" class="btn btn-primary btn-sm" data-i18n="btnExportNotionCsv">📊 노션(Notion) CSV 내보내기</button>
    <button id="btnExportAllMd" type="button" class="btn btn-ghost btn-sm" data-i18n="btnExportMd">📝 전체 Markdown 내보내기</button>
    <button id="btnExportJson" type="button" class="btn btn-ghost btn-sm" data-i18n="btnExportJson">💾 JSON 백업</button>
    <label class="btn btn-ghost btn-sm" style="cursor:pointer"><span data-i18n="btnRestoreJson">📂 JSON 복원</span><input id="inputRestoreJson" type="file" accept=".json" style="display:none"></label>
    <button id="btnPrintDiary" type="button" class="btn btn-ghost btn-sm" data-i18n="btnPrint">🖨️ A4 인쇄</button>
  </div>
</div>

<div class="detail-grid" style="margin-top:18px">
  <section class="block-card">
    <h3 data-i18n="secMissions">🏆 나의 K-드라마 정복 미션 & 배지</h3>
    <div id="missionBoard"></div>
  </section>
  <section class="block-card">
    <h3 data-i18n="secChecklist">✅ 나만의 드라마 체크리스트</h3>
    <form id="checklistForm" style="display:flex;gap:8px">
      <input id="chkInput" class="filter-select" type="text" data-i18n-placeholder="chkPh" placeholder="예: 이번 주말 도깨비 1~4화 정주행">
      <button type="submit" class="btn btn-primary btn-sm" data-i18n="chkAdd">추가</button>
    </form>
    <div id="customChecklist"></div>
  </section>
</div>

<section class="block-card">
  <h3 data-i18n="subTitle">📺 나의 OTT 구독 관리 & 다음 달 갈아타기 추천</h3>
  <p style="margin:0 0 12px;color:var(--muted);font-size:0.88rem" data-i18n="subDesc">현재 구독 중인 OTT를 체크하면 월 구독료 합계와 내 찜 드라마가 가장 많은 추천 OTT를 자동 계산합니다.</p>
  <div id="ottSubManager"></div>
</section>

<section class="section">
  <div class="section-head">
    <h2 data-i18n="secMyNotes">✍️ 내가 작성한 감상 기록노트</h2>
  </div>
  <div id="myNotesList" class="card-grid"></div>
</section>

<section class="section">
  <div class="section-head">
    <h2 data-i18n="secMyDrawer">📌 찜한 드라마 · 시청 완료 서랍</h2>
    <div style="display:flex;gap:8px">
      <button type="button" class="btn btn-ghost btn-sm is-active" data-drawer-tab="wish" data-i18n="tabWish">찜한 드라마</button>
      <button type="button" class="btn btn-ghost btn-sm" data-drawer-tab="watched" data-i18n="tabWatched">시청 완료</button>
    </div>
  </div>
  <div id="drawerGrid" class="card-grid"></div>
</section>
"""
    return render_shell("내 드라마 구독 · 감상 기록노트", "OTT 구독 관리, 미션·체크리스트, 노션 CSV·옵시디언 Markdown 내보내기.", body, active="me", breadcrumb=("pillar4Title", "📝 내 기록 · 커뮤니티", "navMe", "내 노트", ""))


def build_detail(d, all_dramas, maps) -> str:
    dmap = {x["slug"]: x for x in all_dramas}
    prim = d["youtube"]["primary"]
    ost = d["youtube"].get("ost")
    tabs = [
        f'<button type="button" class="btn btn-ghost btn-sm is-active" data-yt-tab="{prim["id"]}" data-yt-title="{esc(prim["title"])}" data-yt-channel="{esc(prim.get("channel", "Official"))}" data-i18n="playTrailer">▶ 대표 영상</button>'
    ]
    if ost and ost.get("id"):
        tabs.append(
            f'<button type="button" class="btn btn-ghost btn-sm" data-yt-tab="{ost["id"]}" data-yt-title="{esc(ost["title"])}" data-yt-channel="{esc(ost.get("channel", "Official OST"))}" data-i18n="playOst">🎵 대표 OST</button>'
        )

    genre_tags = [d["genres"]["primary"]] + d["genres"].get("secondary", [])
    genre_html = "".join(
        f'<a href="/catalog/?genre={g}" class="chip" data-ko="{esc(maps["genres"][g]["ko"])}" data-en="{esc(maps["genres"][g]["en"])}">{esc(maps["genres"][g]["ko"])}</a>'
        for g in genre_tags
    )
    trope_html = "".join(
        f'<a href="/catalog/?trope={t}" class="chip" data-ko="#{esc(maps["tropes"][t]["ko"])}" data-en="#{esc(maps["tropes"][t]["en"])}">#{esc(maps["tropes"][t]["ko"])}</a>'
        for t in d["tropes"]
    )
    mood_html = "".join(
        f'<a href="/catalog/?mood={m}" class="chip"><span class="mood-dot" style="background:{maps["moods"][m]["color"]}"></span>'
        f'<span data-ko="{esc(maps["moods"][m]["ko"])}" data-en="{esc(maps["moods"][m]["en"])}">{esc(maps["moods"][m]["ko"])}</span></a>'
        for m in d["moods"]
    )
    related_cards = "".join(card_html(dmap[s], maps) for s in d.get("related_slugs", []) if s in dmap)
    total_hours = round((d["episodes"] * d["avg_runtime_min"]) / 60, 1)
    ending_obj = maps["ending_types"][d["ending_type"]]
    src_obj = maps["source_types"][d["creators"]["source"]]
    ott_str = ", ".join(maps["global_otts"][o]["en"] for o in d.get("global_ott", []) if o in maps["global_otts"])
    net_str = ", ".join(maps["networks"][n]["ko"] for n in d.get("network", []) if n in maps["networks"])
    prestige_html = "".join(
        f'<span class="mini-tag" data-ko="🏆 {esc(maps["prestige_tags"][p]["ko"])}" data-en="🏆 {esc(maps["prestige_tags"][p]["en"])}">🏆 {esc(maps["prestige_tags"][p]["ko"])}</span>'
        for p in d.get("prestige_tags", [])
    )

    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "TVSeries",
        "name": d["titles"]["ko"],
        "alternateName": d["titles"]["en"],
        "numberOfEpisodes": d["episodes"],
        "datePublished": str(d["year"]),
        "description": d["summary_en"],
        "url": f"{BASE_URL}/drama/{d['slug']}/"
    }, ensure_ascii=False)

    def creator_links(names, role):
        return " ".join(
            f'<a href="/creators/?role={role}&name={esc(n)}" class="mini-tag" style="display:inline-block;margin:2px 2px 2px 0">{esc(n)}</a>'
            for n in (names or [])
        )

    awards_li = "".join(f'<li>🏅 {esc(a)}</li>' for a in d.get("awards", []))
    records_li = "".join(f'<li>🌍 {esc(r)}</li>' for r in d.get("records", []))

    import urllib.parse
    q_en = urllib.parse.quote(d["titles"]["en"])
    q_ko = urllib.parse.quote(d["titles"]["ko"])
    OTT_LINKS = {
        "netflix": ("Netflix", f"https://www.netflix.com/search?q={q_en}", "#E50914"),
        "disneyplus": ("Disney+", f"https://www.disneyplus.com/search?q={q_en}", "#113CCF"),
        "tving": ("TVING", f"https://www.tving.com/search/main?keyword={q_ko}", "#FF153C"),
        "wavve": ("Wavve", f"https://www.wavve.com/search?searchWord={q_ko}", "#1351F9"),
        "viki": ("Rakuten Viki", f"https://www.viki.com/search?q={q_en}", "#1C74E9"),
        "kocowa": ("KOCOWA+", f"https://www.kocowa.com/en_us/search?q={q_en}", "#6C3CE9"),
        "appletv": ("Apple TV+", f"https://tv.apple.com/search?term={q_en}", "#19532b"),
        "prime": ("Prime Video", f"https://www.primevideo.com/search/ref=atv_nb_sr?phrase={q_en}", "#00A8E1"),
        "youtube_free": ("YouTube Official", f"https://www.youtube.com/results?search_query={q_ko}+%EB%93%9C%EB%9D%BC%EB%A7%88+1%ED%9A%8C+%EA%B3%B5%EC%8B%9D", "#D42518"),
    }
    official_btn = (
        f'<a href="{esc(d["official_url"])}" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">🔗 <span data-i18n="lblOfficialSource">공식 출처</span></a>'
        if d.get("official_url") else ""
    )
    ott_btns = "".join(
        f'<a href="{OTT_LINKS[o][1]}" target="_blank" rel="noopener noreferrer" class="btn btn-sm" style="background:{OTT_LINKS[o][2]};color:#fff">▶ {OTT_LINKS[o][0]}</a>'
        for o in d.get("global_ott", []) if o in OTT_LINKS
    ) or f'<a href="https://www.youtube.com/results?search_query={q_ko}+%EB%93%9C%EB%9D%BC%EB%A7%88+%EA%B3%B5%EC%8B%9D" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">▶ YouTube Official</a>'
    ott_btns = ott_btns + official_btn
    titles_json_attr = esc(json.dumps(d["titles"], ensure_ascii=False))

    fl = d.get("famous_line") or {}
    body = f"""
<div style="margin-bottom:14px"><a href="/catalog/" class="more-link">← <span data-i18n="navCatalog">전체 백과</span></a></div>

<section class="block-card">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:14px">
    <div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">
        <span class="badge">{d['year']}</span>
        <span class="badge">{esc(net_str)}</span>
        <span class="badge" data-ko="{d['episodes']}부작 (~{total_hours}h)" data-en="{d['episodes']} eps (~{total_hours}h)">{d['episodes']}부작 (~{total_hours}h)</span>
        <span class="badge">{esc(d['rating'])}</span>
        <span id="dramaViewCounter" class="badge"></span>
      </div>
      <h1 style="margin:0 0 4px;font-size:clamp(1.5rem,2.8vw,2.15rem)" {title_attrs(d['titles'])}>{esc(d['titles']['ko'])}</h1>
      <div style="color:var(--muted);font-size:0.95rem">{esc(d['titles']['en'])} · {esc(d['titles'].get('ja', ''))} · {esc(d['titles'].get('zh', ''))}</div>
    </div>
    <div style="display:flex;gap:8px">
      <button type="button" class="btn btn-ghost" data-drawer-btn="wish" data-slug="{d['slug']}"></button>
      <button type="button" class="btn btn-ghost" data-drawer-btn="watched" data-slug="{d['slug']}"></button>
    </div>
  </div>
</section>

<div class="detail-grid">
  <div>
    <section class="block-card">
      <h3 data-i18n="blkVideo">유튜브 공식 대표 영상</h3>
      <div class="yt-tabs">{"".join(tabs)}</div>
      <div id="detailYtHost">
        <div class="yt-lite" data-yt-id="{prim['id']}" data-yt-title="{esc(prim['title'])}"></div>
      </div>
      <p id="detailYtCaption" style="margin:10px 0 0;color:var(--muted);font-size:0.84rem">📺 {esc(prim.get('channel', 'Official'))} — {esc(prim.get('title', ''))}</p>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkSummary">30초 한눈에 보기</h3>
      <p style="margin:0;color:var(--text)" data-ko="{esc(d['summary_ko'])}" data-en="{esc(d['summary_en'])}">{esc(d['summary_ko'])}</p>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkQuote">대표 명대사</h3>
      <div class="quote-box">
        <p class="quote-ko">“{esc(fl.get('ko', ''))}”</p>
        <p class="quote-rom">{esc(fl.get('romanized', ''))}</p>
        <p class="quote-en">{esc(fl.get('en', ''))}</p>
      </div>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkWatchWhere">📺 어디서 볼 수 있나요? (공식 시청 플랫폼)</h3>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">{ott_btns}</div>
      <p style="margin:0;font-size:0.82rem;color:var(--muted)" data-i18n="watchNote">※ 국가·지역에 따라 제공 플랫폼이 다를 수 있습니다.</p>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkYoutuber">🌍 해외에서 시청이 어렵나요? 유튜버 리뷰 · 요약 · 리액션 모아보기</h3>
      <p style="margin:0 0 12px;font-size:0.86rem;color:var(--muted)" data-i18n="youtuberNote">현지 OTT 미제공 지역에서도 전 세계 유튜버들의 요약·결말 해석·리액션·OST 분석으로 작품을 즐겨보세요.</p>
      <div id="youtuberReviewList" data-titles="{titles_json_attr}" class="meta-kv"></div>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkAwards">🏆 한국 · 글로벌 어워드 & 레코드</h3>
      <div style="font-size:0.82rem;font-weight:800;color:var(--carrot);margin-bottom:6px" data-i18n="lblAwards">주요 수상·노미네이트</div>
      <ul style="margin:0 0 14px;padding-left:18px;line-height:1.8">{awards_li}</ul>
      <div style="font-size:0.82rem;font-weight:800;color:var(--forest);margin-bottom:6px" data-i18n="lblRecords">글로벌·흥행 레코드</div>
      <ul style="margin:0;padding-left:18px;line-height:1.8">{records_li}</ul>
    </section>
  </div>

  <aside>
    <section class="block-card">
      <h3 data-i18n="blkTaxonomy">8축 분류 & K-트로프</h3>
      <div class="pill-row" style="margin-top:0">{genre_html}{mood_html}</div>
      <div class="pill-row">{trope_html}</div>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkCreators">제작진 & 주요 출연진</h3>
      <div class="meta-kv">
        <div class="meta-box"><span class="k" data-i18n="lblWriter">작가</span><div class="v" style="margin-top:4px">{creator_links(d['creators'].get('writers'), 'writer')}</div></div>
        <div class="meta-box"><span class="k" data-i18n="lblDirector">감독</span><div class="v" style="margin-top:4px">{creator_links(d['creators'].get('directors'), 'director')}</div></div>
        <div class="meta-box" style="grid-column:1/-1"><span class="k" data-i18n="lblStudio">제작사</span><div class="v" style="margin-top:4px">{creator_links(d['creators'].get('studios'), 'studio')}</div></div>
        <div class="meta-box" style="grid-column:1/-1"><span class="k" data-i18n="lblCast">주요 출연진</span><div class="v" style="margin-top:4px">{creator_links(d['creators'].get('cast'), 'cast')}</div></div>
        <div class="meta-box" style="grid-column:1/-1"><span class="k" data-i18n="lblSource">원작</span><span class="v" data-ko="{esc(src_obj['ko'])}" data-en="{esc(src_obj['en'])}">{esc(src_obj['ko'])}</span></div>
      </div>
    </section>

    <section class="block-card">
      <h3 data-i18n="blkStats">흥행·시청 정보 & 결말</h3>
      <div class="meta-kv" style="margin-bottom:12px">
        <div class="meta-box"><span class="k" data-i18n="lblPeakRating">최고 시청률</span><span class="v">{str(d['peak_rating_pct']) + '%' if d.get('peak_rating_pct') else 'OTT Original'}</span></div>
        <div class="meta-box"><span class="k" data-i18n="lblGlobalOtt">글로벌 OTT</span><span class="v">{esc(ott_str or 'YouTube / Local')}</span></div>
      </div>
      <div class="pill-row" style="margin:0 0 14px">{prestige_html}</div>
      <div class="spoiler-mask" role="button" tabindex="0">
        <span data-i18n="spoilerHint">🔒 클릭해서 결말 타입 보기 (스포일러 주의)</span>
        <span class="spoiler-val" data-ko="{esc(ending_obj['ko'])}" data-en="{esc(ending_obj['en'])}">{esc(ending_obj['ko'])}</span>
      </div>
    </section>

    <div class="ad-slot" data-ad-slot="detail_sidebar" style="display:none;margin-top:16px"></div>
  </aside>
</div>

<div class="ad-slot" data-ad-slot="detail_bottom" style="display:none;margin:20px 0"></div>

<section id="detailJournalHost" data-slug="{d['slug']}" class="block-card" style="margin-top:22px">
  <h3 data-i18n="jTitle">📝 내 감상 기록노트 (비로그인 로컬 저장 · 노트 앱 연계)</h3>
  <div class="form-row">
    <label><span style="font-size:0.78rem;color:var(--muted)" data-i18n="jStatus">시청 상태</span>
      <select id="noteStatus" class="filter-select">
        <option value="wish" data-i18n="stWish">보고 싶음 (찜)</option>
        <option value="watching" data-i18n="stWatching">보는 중</option>
        <option value="watched" data-i18n="stWatched">완주 완료</option>
        <option value="paused" data-i18n="stPaused">잠시 멈춤</option>
      </select>
    </label>
    <label><span style="font-size:0.78rem;color:var(--muted)" data-i18n="jEp">현재 시청 회차</span>
      <input id="noteEp" type="number" min="0" max="{d['episodes']}" value="0" class="filter-select">
    </label>
    <label><span style="font-size:0.78rem;color:var(--muted)" data-i18n="jRating">나의 별점</span>
      <select id="noteRating" class="filter-select">
        <option value="5">★★★★★ (5.0)</option>
        <option value="4.5">★★★★☆ (4.5)</option>
        <option value="4">★★★★ (4.0)</option>
        <option value="3.5">★★★☆ (3.5)</option>
        <option value="3">★★★ (3.0)</option>
        <option value="2">★★ (2.0)</option>
        <option value="1">★ (1.0)</option>
      </select>
    </label>
    <label style="display:flex;align-items:flex-end;gap:8px;padding-bottom:8px;cursor:pointer">
      <input id="noteFav" type="checkbox"> <span data-i18n="jFav">★ 내 인생작 고정</span>
    </label>
  </div>
  <textarea id="noteMemo" class="text-area" data-i18n-placeholder="jMemoPh" placeholder="나만의 감상평·메모를 자유롭게 기록하세요."></textarea>
  <input id="noteQuote" class="filter-select" style="margin-top:8px" type="text" data-i18n-placeholder="jQuotePh" placeholder="내가 뽑은 명대사 (선택)">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
    <button id="btnSaveNote" type="button" class="btn btn-primary btn-sm" data-i18n="jBtnSave">💾 내 노트에 저장</button>
    <button id="btnCopyMd" type="button" class="btn btn-ghost btn-sm" data-i18n="jBtnCopyMd">📋 옵시디언·노션용 Markdown 복사</button>
    <button id="btnDownloadMd" type="button" class="btn btn-ghost btn-sm" data-i18n="jBtnDownMd">⬇️ .md 파일 저장</button>
    <button id="btnShareFromNote" type="button" class="btn btn-ghost btn-sm" data-i18n="jBtnShare">💬 아래 커뮤니티에도 공유하기</button>
  </div>
  <p id="noteSaveMsg" style="margin:8px 0 0;font-size:0.85rem;color:var(--muted)"></p>
</section>

<section id="communitySection" class="block-card" style="margin-top:18px">
  <h3 data-i18n="cTitle">💬 시청자 클린 감상평 커뮤니티 (개인정보 미수집 · 봇/욕설 차단)</h3>
  <div class="policy-banner" data-i18n="cPolicy">🛡️ 클린 커뮤니티 원칙</div>
  <form id="reviewForm" style="margin-bottom:20px">
    <input id="revHp" class="hp-field" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="form-row">
      <div style="display:flex;gap:6px">
        <input id="revNick" class="filter-select" type="text" maxlength="14" data-i18n-placeholder="cNickPh" placeholder="익명 닉네임">
        <button id="btnRandNick" type="button" class="btn btn-ghost btn-sm">🎲</button>
      </div>
      <select id="revRating" class="filter-select">
        <option value="5">★★★★★ (5)</option>
        <option value="4">★★★★ (4)</option>
        <option value="3">★★★ (3)</option>
        <option value="2">★★ (2)</option>
        <option value="1">★ (1)</option>
      </select>
      <label style="display:flex;align-items:center;gap:8px;font-size:0.88rem;cursor:pointer">
        <input id="revSpoiler" type="checkbox"> <span data-i18n="cSpoiler">🔒 스포일러 포함</span>
      </label>
    </div>
    <div style="margin-bottom:10px">
      <div style="font-size:0.8rem;color:var(--muted);margin-bottom:6px" data-i18n="cPointsLbl">가장 좋았던 포인트 (최대 2개 선택):</div>
      <div id="revPointChips" class="pill-row" style="margin-top:0"></div>
    </div>
    <textarea id="revText" class="text-area" maxlength="300" data-i18n-placeholder="cTextPh" placeholder="감상평을 남겨주세요."></textarea>
    <div id="turnstileSlot" data-turnstile-ready="true" style="margin-top:8px;font-size:0.78rem;color:var(--muted)" data-i18n="cBotNote">🤖 봇 방지 보호 활성화</div>
    <div style="margin-top:10px;display:flex;align-items:center;gap:12px;flex-wrap:wrap">
      <button type="submit" class="btn btn-primary btn-sm" data-i18n="cSubmit">감상평 등록하기</button>
      <span id="revMsg" style="font-size:0.85rem"></span>
    </div>
  </form>
  <div id="reviewList"></div>
</section>

<section class="section">
  <div class="section-head"><h2 data-i18n="blkRelated">이어서 볼 비슷한 드라마</h2></div>
  <div class="card-grid">{related_cards}</div>
</section>
"""
    return render_shell(f"{d['titles']['ko']} ({d['year']})", d["summary_ko"], body, active="catalog", json_ld=ld, breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", None, d["titles"]["ko"], title_attrs(d["titles"])))


def build_movies(stats) -> str:
    body = f"""
<section class="block-card" style="background:linear-gradient(135deg,#fffdf7 0%,#f3e8cc 70%,#eef5d3 100%);border:2px solid var(--forest)">
  <span class="hero-pill">🎬 K-FILM ARCHIVE · {stats['movies_curated']} Curated · {stats['movies_archive_total']:,} All</span>
  <h1 style="margin:12px 0 8px;font-size:clamp(1.6rem,3vw,2.2rem)" data-i18n="moviesTitle">🎬 한국 영화 (K-FILM) 아카이브</h1>
  <p style="margin:0;color:var(--muted)" data-i18n="moviesSub">아카데미·칸 영화제 수상작부터 대한민국 역대 천만 영화까지, 공식 예고편과 전수 DB를 한곳에서.</p>
</section>

<section class="block-card" style="margin-top:18px">
  <div class="form-row">
    <input id="movQuery" class="filter-select" type="text" data-i18n-placeholder="moviesSearchPh" placeholder="영화 제목·감독·배우·제작사 검색">
    <select id="movEra" class="filter-select"></select>
    <select id="movGenre" class="filter-select"></select>
    <select id="movMood" class="filter-select"></select>
  </div>
  <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;justify-content:space-between">
    <div style="display:flex;gap:16px;flex-wrap:wrap">
      <label style="display:flex;align-items:center;gap:6px;font-size:0.88rem;cursor:pointer"><input id="movNew" type="checkbox"> <span data-i18n="moviesNewOnly">🆕 2025~2026 최신 영화만</span></label>
      <label style="display:flex;align-items:center;gap:6px;font-size:0.88rem;cursor:pointer"><input id="movMillion" type="checkbox"> <span data-i18n="moviesMillionOnly">🔥 천만 영화만 보기</span></label>
      <label style="display:flex;align-items:center;gap:6px;font-size:0.88rem;cursor:pointer"><input id="movAward" type="checkbox"> <span data-i18n="moviesAwardOnly">🏆 국제영화제 수상작만</span></label>
    </div>
    <span id="movCount" class="badge"></span>
  </div>
</section>

<section class="section" style="margin-top:20px">
  <div id="moviesGrid" class="card-grid"></div>
</section>

<section class="section">
  <div class="section-head">
    <div>
      <h2 data-i18n="moviesArchiveTitle">🗄️ 한국 영화 전수 아카이브 (Wikidata)</h2>
      <p class="section-sub" data-i18n="moviesArchiveSub">고전부터 최신작까지 한국 영화 전체 목록을 검색하고 유튜브·위키로 바로 이동하세요.</p>
    </div>
    <span id="movArchCount" class="badge"></span>
  </div>
  <div style="margin-bottom:14px">
    <input id="movArchQuery" class="filter-select" type="search" data-i18n-placeholder="moviesSearchPh" placeholder="영화 제목·감독·배우·제작사 검색">
  </div>
  <div id="movArchiveGrid" class="card-grid"></div>
  <div style="text-align:center;margin-top:20px">
    <button id="movArchMore" type="button" class="btn btn-primary" style="display:none"></button>
  </div>
</section>
"""
    return render_shell("한국 영화 (K-FILM) 아카이브", "아카데미·칸 수상작과 역대 천만 영화를 포함한 한국 영화 전수 아카이브.", body, active="movies", breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", "navMovies", "한국 영화", ""))


def build_movie_detail(m, movies, maps) -> str:
    vid = m["youtube"]["primary"]["id"]
    genres_html = "".join(
        f'<span class="mini-tag" data-ko="#{esc(maps["genres"][g]["ko"])}" data-en="#{esc(maps["genres"][g]["en"])}">#{esc(maps["genres"][g]["ko"])}</span>'
        for g in (m.get("genres") or []) if g in maps["genres"]
    )
    moods_html = "".join(
        f'<span class="mini-tag" data-ko="{esc(maps["moods"][md]["ko"])}" data-en="{esc(maps["moods"][md]["en"])}">{esc(maps["moods"][md]["ko"])}</span>'
        for md in (m.get("moods") or []) if md in maps["moods"]
    )
    awards_html = "".join(f"<li>{esc(a)}</li>" for a in (m.get("awards") or []))
    records_html = "".join(f"<li>{esc(r)}</li>" for r in (m.get("records") or []))
    official_btn = (
        f'<a href="{esc(m["official_url"])}" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">🔗 <span data-i18n="lblOfficialSource">공식 출처</span></a>'
        if m.get("official_url") else ""
    )
    otts_html = "".join(
        f'<span class="badge">{esc(maps["global_otts"].get(o, {}).get("ko", o))}</span>'
        for o in (m.get("global_ott") or [])
    ) + official_btn
    q_ko = urllib.parse.quote(m["titles"]["ko"]) if "urllib" in globals() else m["titles"]["ko"]
    yt_links = [
        ("ytRev1", "🎬 전체 줄거리 요약 · 리뷰", f"https://www.youtube.com/results?search_query={m['titles']['ko']} 영화 리뷰 결말"),
        ("ytRev2", "🎭 해외 팬 리액션 · 명장면 분석", f"https://www.youtube.com/results?search_query={m['titles']['en']} movie reaction"),
        ("ytRev3", "🎵 대표 OST · 비하인드 스토리", f"https://www.youtube.com/results?search_query={m['titles']['ko']} OST 비하인드"),
        ("ytRev4", "🔍 결말 해석 · 숨은 의미", f"https://www.youtube.com/results?search_query={m['titles']['ko']} 해석"),
    ]
    yt_btns = "".join(
        f'<a class="btn btn-ghost btn-sm" href="{esc(u)}" target="_blank" rel="noopener noreferrer" data-i18n="{k}">{lbl}</a>'
        for k, lbl, u in yt_links
    )
    related = [x for x in movies if x["slug"] != m["slug"]][:4]
    rel_cards = "".join(movie_card_html(x, maps) for x in related)
    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "Movie",
        "name": m["titles"]["ko"],
        "alternateName": m["titles"]["en"],
        "dateCreated": str(m["year"]),
        "director": [{"@type": "Person", "name": d} for d in (m.get("directors") or [])],
    }, ensure_ascii=False)

    body = f"""
<div id="detailPage" data-slug="movie-{m['slug']}">
  <section class="block-card">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px">
      <div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">
          <span class="badge">{m['year']}</span>
          <span class="badge">{m['runtime_min']}m</span>
          {'<span class="badge badge-starter">10M+ 천만영화</span>' if m.get('million_club') else ''}
          {'<span class="badge">🏆 국제영화제</span>' if m.get('festival_award') else ''}
        </div>
        <h1 style="margin:0;font-size:clamp(1.6rem,3vw,2.3rem)" {title_attrs(m['titles'])}>{esc(m['titles']['ko'])}</h1>
        <div style="color:var(--muted);margin-top:4px">{esc(m['titles']['en'])} · {esc(m['titles'].get('ja', ''))}</div>
      </div>
      <div id="dramaVisitBadge" class="badge"></div>
    </div>
  </section>

  <section class="block-card">
    <h2 style="margin:0 0 12px" data-i18n="blkVideo">유튜브 공식 대표 영상</h2>
    <div class="yt-lite" data-yt-id="{vid}" data-yt-title="{esc(m['titles']['ko'])}"></div>
  </section>

  <section class="block-card">
    <h2 style="margin:0 0 10px" data-i18n="blkSummary">30초 한눈에 보기</h2>
    <p style="margin:0 0 12px;font-size:1.02rem" data-ko="{esc(m['summary_ko'])}" data-en="{esc(m['summary_en'])}">{esc(m['summary_ko'])}</p>
    <div class="pill-row">{genres_html}{moods_html}</div>
  </section>

  <div class="detail-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px">
    <section class="block-card" style="margin:0">
      <h3 style="margin:0 0 10px" data-i18n="blkCreators">제작진 & 주요 출연진</h3>
      <p style="margin:4px 0"><strong data-i18n="lblDirectorSingle">감독</strong>: {esc(', '.join(m.get('directors') or []))}</p>
      <p style="margin:4px 0"><strong data-i18n="lblWriter">작가</strong>: {esc(', '.join(m.get('writers') or []))}</p>
      <p style="margin:4px 0"><strong data-i18n="lblStudio">제작사</strong>: {esc(', '.join(m.get('studios') or []))}</p>
      <p style="margin:4px 0"><strong data-i18n="lblCast">주요 출연진</strong>: {esc(', '.join(m.get('cast') or []))}</p>
    </section>

    <section class="block-card" style="margin:0">
      <h3 style="margin:0 0 10px" data-i18n="blkAwards">🏆 한국 · 글로벌 어워드 & 레코드</h3>
      <ul style="margin:0 0 8px;padding-left:18px;font-size:0.9rem">{awards_html}{records_html}</ul>
      <div style="display:flex;gap:12px;flex-wrap:wrap;font-size:0.88rem;color:var(--muted)">
        <span><strong data-i18n="lblRuntime">상영 시간</strong>: {m['runtime_min']}분</span>
        <span><strong data-i18n="lblAdmissions">누적 관객</strong>: {m['admissions_m']}M</span>
      </div>
      <div class="pill-row" style="margin-top:10px">{otts_html}</div>
    </section>
  </div>

  <section class="block-card" style="margin-top:16px">
    <h3 style="margin:0 0 8px" data-i18n="blkYoutuber">🌍 해외에서 시청이 어렵나요? 유튜버 리뷰 · 요약 · 리액션 모아보기</h3>
    <p style="margin:0 0 10px;color:var(--muted);font-size:0.86rem" data-i18n="youtuberNote">현지 OTT 미제공 지역에서도 유튜버 리뷰로 즐겨보세요.</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap">{yt_btns}</div>
  </section>

  <section id="communitySection" class="block-card" style="margin-top:18px">
    <h3 data-i18n="cTitle">💬 시청자 클린 감상평 커뮤니티 (개인정보 미수집 · 봇/욕설 차단)</h3>
    <div class="policy-banner" data-i18n="cPolicy">🛡️ 클린 커뮤니티 원칙</div>
    <form id="reviewForm" style="margin-bottom:20px">
      <input id="revHp" class="hp-field" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="form-row">
        <div style="display:flex;gap:6px">
          <input id="revNick" class="filter-select" type="text" maxlength="14" data-i18n-placeholder="cNickPh" placeholder="익명 닉네임">
          <button id="btnRandNick" type="button" class="btn btn-ghost btn-sm">🎲</button>
        </div>
        <select id="revRating" class="filter-select">
          <option value="5">★★★★★ (5)</option>
          <option value="4">★★★★ (4)</option>
          <option value="3">★★★ (3)</option>
          <option value="2">★★ (2)</option>
          <option value="1">★ (1)</option>
        </select>
        <label style="display:flex;align-items:center;gap:8px;font-size:0.88rem;cursor:pointer">
          <input id="revSpoiler" type="checkbox"> <span data-i18n="cSpoiler">🔒 스포일러 포함</span>
        </label>
      </div>
      <textarea id="revText" class="text-area" maxlength="300" data-i18n-placeholder="cTextPh" placeholder="감상평을 남겨주세요."></textarea>
      <div id="turnstileSlot" data-turnstile-ready="true" style="margin-top:8px;font-size:0.78rem;color:var(--muted)" data-i18n="cBotNote">🤖 봇 방지 보호 활성화</div>
      <div style="margin-top:10px;display:flex;align-items:center;gap:12px;flex-wrap:wrap">
        <button type="submit" class="btn btn-primary btn-sm" data-i18n="cSubmit">감상평 등록하기</button>
        <span id="revMsg" style="font-size:0.85rem"></span>
      </div>
    </form>
    <div id="reviewList"></div>
  </section>

  <section class="section">
    <div class="section-head"><h2 data-i18n="secMoviesHome">🎬 한국 영화 대표 명작 미리보기</h2></div>
    <div class="card-grid">{rel_cards}</div>
  </section>
</div>
"""
    return render_shell(f"{m['titles']['ko']} ({m['year']})", m["summary_ko"], body, active="movies", json_ld=ld, breadcrumb=("pillar1Title", "🌲 탐색 · 전수 아카이브", None, m["titles"]["ko"], title_attrs(m["titles"])))


def write_page(rel_path: str, content: str):
    target = ROOT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main():
    tax, courses, glossary, aliases, dramas, movies, stats = load_data()
    maps = {
        "eras": idx_map(tax["eras"]),
        "networks": idx_map(tax["networks"]),
        "global_otts": idx_map(tax["global_otts"]),
        "formats": idx_map(tax["formats"]),
        "genres": idx_map(tax["genres"]),
        "tropes": idx_map(tax["tropes"]),
        "moods": idx_map(tax["moods"]),
        "ending_types": idx_map(tax["ending_types"]),
        "source_types": idx_map(tax["source_types"]),
        "prestige_tags": idx_map(tax["prestige_tags"]),
    }

    # 1. search_index.json
    (DATA_DIR / "search_index.json").write_text(
        json.dumps({"taxonomy": tax, "actor_aliases": aliases, "dramas": dramas, "movies": movies}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 2. Core Pages
    write_page("index.html", build_home(tax, courses, glossary, dramas, movies, maps, aliases, stats))
    write_page("forest/index.html", build_forest(stats))
    write_page("catalog/index.html", build_catalog())
    write_page("archive/index.html", build_archive(stats))
    write_page("movies/index.html", build_movies(stats))
    write_page("rankings/index.html", build_rankings())
    write_page("creators/index.html", build_creators(aliases))
    write_page("theater/index.html", build_theater())
    write_page("courses/index.html", build_courses(courses, dramas, maps))
    write_page("eras/index.html", build_eras(tax, dramas, maps))
    write_page("glossary/index.html", build_glossary(glossary))
    write_page("me/index.html", build_me())
    write_page("legal/index.html", build_legal(stats))
    write_page("terms/index.html", build_terms())
    write_page("privacy/index.html", build_privacy())

    # 3. Detail pages
    urls = ["/", "/forest/", "/catalog/", "/archive/", "/movies/", "/rankings/", "/creators/", "/theater/", "/courses/", "/eras/", "/glossary/", "/me/", "/legal/", "/terms/", "/privacy/"]
    for d in dramas:
        write_page(f"drama/{d['slug']}/index.html", build_detail(d, dramas, maps))
        urls.append(f"/drama/{d['slug']}/")
    for m in movies:
        write_page(f"movie/{m['slug']}/index.html", build_movie_detail(m, movies, maps))
        urls.append(f"/movie/{m['slug']}/")

    # 4. sitemap.xml
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{BASE_URL}{u}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    write_page("sitemap.xml", "\n".join(sm) + "\n")

    print(f"[BUILD OK] 드라마 {len(dramas)}편 + 영화 {len(movies)}편 상세 페이지 + 핵심 페이지 + search_index.json + sitemap.xml 생성 완료")


if __name__ == "__main__":
    main()

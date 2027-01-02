#!/usr/bin/env python3
"""한국의 과거~최신 모든 드라마 전수 수집 및 신작 자동 업데이트기 (Wikidata CC0 공식 오픈 데이터)."""
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DRAMAS_DIR = DATA_DIR / "dramas"
OUT_PATH = DATA_DIR / "archive_all.json"

SPARQL_QUERY = """
SELECT ?item ?koLabel ?enLabel ?jaLabel ?esLabel ?arLabel ?deLabel ?ptLabel ?idLabel ?hiLabel ?zhLabel ?koDesc ?enDesc ?year ?episodes ?sitelinks ?koWiki ?enWiki
WHERE {
  ?item wdt:P31/wdt:P279* wd:Q5398426 ;
        wdt:P495 wd:Q884 .
  ?item wikibase:sitelinks ?sitelinks .
  OPTIONAL { ?item rdfs:label ?koLabel . FILTER(LANG(?koLabel) = "ko") }
  OPTIONAL { ?item rdfs:label ?enLabel . FILTER(LANG(?enLabel) = "en") }
  OPTIONAL { ?item rdfs:label ?jaLabel . FILTER(LANG(?jaLabel) = "ja") }
  OPTIONAL { ?item rdfs:label ?esLabel . FILTER(LANG(?esLabel) = "es") }
  OPTIONAL { ?item rdfs:label ?arLabel . FILTER(LANG(?arLabel) = "ar") }
  OPTIONAL { ?item rdfs:label ?deLabel . FILTER(LANG(?deLabel) = "de") }
  OPTIONAL { ?item rdfs:label ?ptLabel . FILTER(LANG(?ptLabel) = "pt") }
  OPTIONAL { ?item rdfs:label ?idLabel . FILTER(LANG(?idLabel) = "id") }
  OPTIONAL { ?item rdfs:label ?hiLabel . FILTER(LANG(?hiLabel) = "hi") }
  OPTIONAL { ?item rdfs:label ?zhLabel . FILTER(LANG(?zhLabel) = "zh") }
  OPTIONAL { ?item schema:description ?koDesc . FILTER(LANG(?koDesc) = "ko") }
  OPTIONAL { ?item schema:description ?enDesc . FILTER(LANG(?enDesc) = "en") }
  OPTIONAL { ?item wdt:P580 ?startDate . BIND(YEAR(?startDate) AS ?year) }
  OPTIONAL { ?item wdt:P1113 ?episodes . }
  OPTIONAL { ?koWiki schema:about ?item ; schema:isPartOf <https://ko.wikipedia.org/> . }
  OPTIONAL { ?enWiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}
ORDER BY DESC(?sitelinks) DESC(?year)
LIMIT 6000
"""


def era_from_year(y: int | None) -> str:
    if not y:
        return "unknown"
    if y < 1990:
        return "classic"
    if y < 2000:
        return "1990s"
    if y < 2010:
        return "2000s"
    if y < 2020:
        return "2010s"
    return "2020s"


def load_curated_titles():
    curated = []
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        for d in json.loads(p.read_text(encoding="utf-8")):
            curated.append({
                "slug": d["slug"],
                "year": d["year"],
                "ko": re.sub(r"\s+", "", d["titles"]["ko"]).lower(),
                "en": re.sub(r"\s+", "", d["titles"]["en"]).lower(),
            })
    return curated


def match_curated(ko_norm: str, en_norm: str, year: int | None, curated_list: list) -> str | None:
    for c in curated_list:
        if (ko_norm and ko_norm == c["ko"]) or (en_norm and en_norm == c["en"]):
            if year is None or abs(year - c["year"]) <= 1:
                return c["slug"]
    return None


def main():
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(SPARQL_QUERY)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Meister77DramaBot/1.0 (https://drama.meister77.com)",
            "Accept": "application/sparql-results+json",
        },
    )
    print("Wikidata 한국 드라마 전수 조회 중...", flush=True)
    raw = None
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            break
        except Exception as exc:
            print(f"  재시도 ({attempt}/3): {exc}", flush=True)
            if attempt == 3:
                raise

    curated_map = load_curated_titles()
    by_qid = {}
    for b in raw["results"]["bindings"]:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        ko = b.get("koLabel", {}).get("value", "").strip()
        en = b.get("enLabel", {}).get("value", "").strip()
        if not ko and not en:
            continue
        ja = b.get("jaLabel", {}).get("value", "").strip()
        es = b.get("esLabel", {}).get("value", "").strip()
        ar = b.get("arLabel", {}).get("value", "").strip()
        de = b.get("deLabel", {}).get("value", "").strip()
        pt = b.get("ptLabel", {}).get("value", "").strip()
        id_lbl = b.get("idLabel", {}).get("value", "").strip()
        hi = b.get("hiLabel", {}).get("value", "").strip()
        zh = b.get("zhLabel", {}).get("value", "").strip()
        ko_desc = b.get("koDesc", {}).get("value", "").strip()
        en_desc = b.get("enDesc", {}).get("value", "").strip()
        y_str = b.get("year", {}).get("value")
        year = int(y_str) if (y_str and y_str.isdigit() and 1950 <= int(y_str) <= 2030) else None
        ep_str = b.get("episodes", {}).get("value")
        episodes = int(float(ep_str)) if ep_str else None
        sitelinks = int(b.get("sitelinks", {}).get("value", "0"))
        ko_wiki = b.get("koWiki", {}).get("value", "")
        en_wiki = b.get("enWiki", {}).get("value", "")

        prev = by_qid.get(qid)
        if prev:
            if not prev["year"] and year:
                prev["year"] = year
                prev["era"] = era_from_year(year)
            if not prev["episodes"] and episodes:
                prev["episodes"] = episodes
            continue

        ko_norm = re.sub(r"\s+", "", ko).lower()
        en_norm = re.sub(r"\s+", "", en).lower()
        curated_slug = match_curated(ko_norm, en_norm, year, curated_map)

        # 유튜브 공식 검색 링크 (예고편·하이라이트·OST 바로 이동)
        yt_q = f"{ko or en} 드라마 공식 예고편 하이라이트"
        yt_ost_q = f"{ko or en} 드라마 OST"

        t_obj = {"ko": ko or en, "en": en or ko}
        for lk, lv in (("ja", ja), ("es", es), ("ar", ar), ("de", de), ("pt", pt), ("id", id_lbl), ("hi", hi), ("zh", zh)):
            if lv:
                t_obj[lk] = lv
        by_qid[qid] = {
            "qid": qid,
            "curated_slug": curated_slug,
            "titles": t_obj,
            "year": year,
            "era": era_from_year(year),
            "episodes": episodes,
            "pop": sitelinks + (1000 if curated_slug else 0),
            "sitelinks": sitelinks,
            "desc_ko": ko_desc or (f"{year}년 방영 한국 드라마." if year else "한국 텔레비전 드라마."),
            "desc_en": en_desc or (f"South Korean television series ({year})." if year else "South Korean television series."),
            "wiki_ko": ko_wiki,
            "wiki_en": en_wiki,
            "yt_search": "https://www.youtube.com/results?search_query=" + urllib.parse.quote(yt_q),
            "yt_ost_search": "https://www.youtube.com/results?search_query=" + urllib.parse.quote(yt_ost_q),
        }

    items = sorted(by_qid.values(), key=lambda x: (x["pop"], x["year"] or 0), reverse=True)
    era_counts = {}
    for it in items:
        era_counts[it["era"]] = era_counts.get(it["era"], 0) + 1

    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source": "Wikidata CC0 + Curated DB",
        "total": len(items),
        "era_counts": era_counts,
        "items": items,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[SYNC OK] 총 {len(items)}편 한국 드라마 전수 아카이브 저장 -> {OUT_PATH}")
    print("연대별 분포:", era_counts)


if __name__ == "__main__":
    main()

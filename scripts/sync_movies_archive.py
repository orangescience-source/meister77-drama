#!/usr/bin/env python3
"""한국의 과거~최신 모든 영화 전수 수집 및 신작 자동 업데이트기 (Wikidata CC0 공식 오픈 데이터)."""
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MOVIES_PATH = DATA_DIR / "movies.json"
OUT_PATH = DATA_DIR / "movies_archive.json"

SPARQL_QUERY = """
SELECT ?item ?koLabel ?enLabel ?jaLabel ?esLabel ?arLabel ?deLabel ?ptLabel ?idLabel ?hiLabel ?zhLabel ?koDesc ?enDesc ?year ?sitelinks ?koWiki ?enWiki
WHERE {
  ?item wdt:P31/wdt:P279* wd:Q11424 ;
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
  OPTIONAL { ?item wdt:P577 ?pubDate . BIND(YEAR(?pubDate) AS ?year) }
  OPTIONAL { ?koWiki schema:about ?item ; schema:isPartOf <https://ko.wikipedia.org/> . }
  OPTIONAL { ?enWiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
}
ORDER BY DESC(?sitelinks) DESC(?year)
LIMIT 5000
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


def load_curated_movies():
    if not MOVIES_PATH.exists():
        return []
    out = []
    for m in json.loads(MOVIES_PATH.read_text(encoding="utf-8")):
        out.append({
            "slug": m["slug"],
            "year": m["year"],
            "ko": re.sub(r"\s+", "", m["titles"]["ko"]).lower(),
            "en": re.sub(r"\s+", "", m["titles"]["en"]).lower(),
        })
    return out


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
    print("Wikidata 한국 영화 전수 조회 중...", flush=True)
    with urllib.request.urlopen(req, timeout=55) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    curated_map = load_curated_movies()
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
        id_ = b.get("idLabel", {}).get("value", "").strip()
        hi = b.get("hiLabel", {}).get("value", "").strip()
        zh = b.get("zhLabel", {}).get("value", "").strip()
        ko_desc = b.get("koDesc", {}).get("value", "").strip()
        en_desc = b.get("enDesc", {}).get("value", "").strip()
        sitelinks = int(b.get("sitelinks", {}).get("value", 0) or 0)
        year_val = b.get("year", {}).get("value")
        year = int(year_val) if year_val and year_val.lstrip("-").isdigit() else None
        ko_wiki = b.get("koWiki", {}).get("value", "")
        en_wiki = b.get("enWiki", {}).get("value", "")

        cur = by_qid.get(qid)
        if not cur or (year and not cur["year"]):
            ko_norm = re.sub(r"\s+", "", ko).lower()
            en_norm = re.sub(r"\s+", "", en).lower()
            by_qid[qid] = {
                "qid": qid,
                "titles": {
                    "ko": ko or en,
                    "en": en or ko,
                    "ja": ja or en or ko,
                    "es": es or en or ko,
                    "ar": ar or en or ko,
                    "de": de or en or ko,
                    "pt": pt or en or ko,
                    "id": id_ or en or ko,
                    "hi": hi or en or ko,
                    "zh": zh or en or ko,
                },
                "desc_ko": ko_desc,
                "desc_en": en_desc,
                "year": year,
                "era": era_from_year(year),
                "sitelinks": sitelinks,
                "ko_wiki": ko_wiki,
                "en_wiki": en_wiki,
                "curated_slug": match_curated(ko_norm, en_norm, year, curated_map),
            }

    items = sorted(by_qid.values(), key=lambda x: (-x["sitelinks"], -(x["year"] or 0)))
    out = {
        "updated": datetime.now().strftime("%Y-%m-%d"),
        "source": "Wikidata CC0 (Korean films, Q11424)",
        "total": len(items),
        "items": items,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[SYNC MOVIES OK] 총 {len(items)}편 저장 -> {OUT_PATH}")


if __name__ == "__main__":
    main()

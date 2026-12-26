#!/usr/bin/env python3
"""넷플릭스 공식 90개국 Top 10 TSV에서 핵심 10개국 + 글로벌 최신 TV 인기 순위 자동 추출기."""
import csv
import io
import json
import re
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DRAMAS_DIR = DATA_DIR / "dramas"
OUT_PATH = DATA_DIR / "rankings.json"

COUNTRIES_URL = "https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv"
TARGET_COUNTRIES = [
    ("KR", "🇰🇷 한국", "South Korea"),
    ("US", "🇺🇸 미국", "United States"),
    ("JP", "🇯🇵 일본", "Japan"),
    ("ES", "🇪🇸 스페인", "Spain"),
    ("SA", "🇸🇦 사우디", "Saudi Arabia"),
    ("DE", "🇩🇪 독일", "Germany"),
    ("BR", "🇧🇷 브라질", "Brazil"),
    ("ID", "🇮🇩 인도네시아", "Indonesia"),
    ("IN", "🇮🇳 인도", "India"),
    ("TW", "🇹🇼 대만", "Taiwan"),
]


def load_title_to_slug():
    m = {}
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        for d in json.loads(p.read_text(encoding="utf-8")):
            for k in ("ko", "en"):
                val = re.sub(r"[^a-z0-9가-힣]", "", d["titles"].get(k, "").lower())
                if val:
                    m[val] = d["slug"]
    return m


def main():
    print("넷플릭스 공식 국가별 Top 10 데이터 다운로드 중...", flush=True)
    req = urllib.request.Request(COUNTRIES_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8", errors="ignore")

    target_iso = {c[0] for c in TARGET_COUNTRIES}
    rows_by_country = {iso: [] for iso in target_iso}
    latest_week = ""

    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    all_rows = []
    for r in reader:
        iso = r.get("country_iso2", "")
        cat = r.get("category", "")
        if iso in target_iso and cat == "TV":
            wk = r.get("week", "")
            if wk > latest_week:
                latest_week = wk
            all_rows.append(r)

    slug_map = load_title_to_slug()
    for r in all_rows:
        if r.get("week") != latest_week:
            continue
        iso = r["country_iso2"]
        title = r.get("show_title", "").strip()
        norm = re.sub(r"[^a-z0-9가-힣]", "", title.lower())
        rows_by_country[iso].append({
            "rank": int(r.get("weekly_rank", "0") or 0),
            "title": title,
            "season": r.get("season_title", "N/A"),
            "weeks": int(r.get("cumulative_weeks_in_top_10", "1") or 1),
            "slug": slug_map.get(norm),
        })

    for iso in rows_by_country:
        rows_by_country[iso].sort(key=lambda x: x["rank"])

    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "week": latest_week,
        "source": "Netflix Official Top 10 (Tudum)",
        "countries": [{"iso": c[0], "ko": c[1], "en": c[2]} for c in TARGET_COUNTRIES],
        "netflix": rows_by_country,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[RANKINGS OK] 최신 주차 {latest_week} · {len(TARGET_COUNTRIES)}개국 TV Top 10 저장 -> {OUT_PATH}")


if __name__ == "__main__":
    main()

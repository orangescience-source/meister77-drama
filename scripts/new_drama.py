#!/usr/bin/env python3
"""신규 한국 드라마 1편을 연대별 원장(data/dramas/<era>.json)에 스캐폴딩하는 CLI."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"


def main():
    ap = argparse.ArgumentParser(description="신규 한국 드라마 원장 스캐폴딩")
    ap.add_argument("slug", help="예: moving-2023")
    ap.add_argument("--era", required=True, choices=["classic", "1990s", "2000s", "2010s", "2020s"])
    ap.add_argument("--ko", required=True, help="한국어 원제")
    ap.add_argument("--en", required=True, help="영어 공식 제목")
    ap.add_argument("--year", type=int, required=True, help="방영 시작 연도")
    ap.add_argument("--network", required=True, help="방송사/OTT 코드 (예: tvn, netflix)")
    ap.add_argument("--genre", required=True, help="주장르 코드 (예: romance, thriller)")
    ap.add_argument("--yt", required=True, help="대표 공식 유튜브 11자리 Video ID")
    args = ap.parse_args()

    target = DRAMAS_DIR / f"{args.era}.json"
    items = json.loads(target.read_text(encoding="utf-8")) if target.exists() else []
    if any(x["slug"] == args.slug for x in items):
        raise SystemExit(f"이미 존재하는 슬러그입니다: {args.slug}")

    items.append({
        "slug": args.slug,
        "titles": {"ko": args.ko, "en": args.en},
        "era": args.era, "year": args.year, "end_year": args.year,
        "network": [args.network], "global_ott": [],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": args.genre, "secondary": [], "subgenres": []},
        "tropes": ["underdog_rise", "found_family"],
        "moods": ["warm_healing"],
        "ending_type": "happy", "starter_pick": False,
        "creators": {"writers": ["TBD"], "directors": ["TBD"], "cast": ["TBD"], "source": "original"},
        "prestige_tags": [], "peak_rating_pct": None,
        "summary_ko": "3줄 요약(한국어)을 입력하세요.",
        "summary_en": "Enter a 3-line English overview.",
        "famous_line": {"ko": "", "romanized": "", "en": ""},
        "related_slugs": [],
        "youtube": {
            "primary": {"id": args.yt, "type": "trailer", "title": args.ko, "channel": "Official", "official": True},
            "ost": None, "episode1_free": None, "highlight": None, "behind": None
        }
    })
    target.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] {args.slug} 추가 완료 -> {target}")


if __name__ == "__main__":
    main()

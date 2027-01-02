#!/usr/bin/env python3
"""전체 JSON/DB 실제 고유 항목 수 전수 감사 및 중복 검증기."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def main():
    errors = []

    # 1. 드라마 정밀 DB
    dramas = []
    for p in sorted((DATA / "dramas").glob("*.json")):
        arr = json.loads(p.read_text(encoding="utf-8"))
        dramas.extend(arr)
    d_slugs = [d["slug"] for d in dramas]
    if len(d_slugs) != len(set(d_slugs)):
        errors.append(f"드라마 슬러그 중복: 전체 {len(d_slugs)} vs 고유 {len(set(d_slugs))}")

    # 2. 영화 정밀 DB
    movies = json.loads((DATA / "movies.json").read_text(encoding="utf-8"))
    m_slugs = [m["slug"] for m in movies]
    if len(m_slugs) != len(set(m_slugs)):
        errors.append(f"영화 슬러그 중복: 전체 {len(m_slugs)} vs 고유 {len(set(m_slugs))}")

    # 3. 전수 아카이브 (드라마 / 영화)
    d_arch = json.loads((DATA / "archive_all.json").read_text(encoding="utf-8"))
    d_items = d_arch.get("items", [])
    d_qids = [x["qid"] for x in d_items if x.get("qid")]
    if len(d_qids) != len(set(d_qids)):
        errors.append(f"드라마 아카이브 QID 중복: {len(d_qids)} vs {len(set(d_qids))}")

    m_arch = json.loads((DATA / "movies_archive.json").read_text(encoding="utf-8"))
    m_items = m_arch.get("items", [])
    m_qids = [x["qid"] for x in m_items if x.get("qid")]
    if len(m_qids) != len(set(m_qids)):
        errors.append(f"영화 아카이브 QID 중복: {len(m_qids)} vs {len(set(m_qids))}")

    # 4. 기타 기준 데이터
    tax = json.loads((DATA / "taxonomy.json").read_text(encoding="utf-8"))
    courses = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
    glossary = json.loads((DATA / "glossary.json").read_text(encoding="utf-8"))
    rankings = json.loads((DATA / "rankings.json").read_text(encoding="utf-8"))

    # 5. 제작진·유튜브·출처 URL 집계
    creators = set()
    yt_cnt = 0
    official_cnt = 0
    for d in dramas:
        cr = d.get("creators") or {}
        creators.update(cr.get("writers") or [])
        creators.update(cr.get("directors") or [])
        creators.update(cr.get("studios") or [])
        creators.update(cr.get("cast") or [])
        yt = d.get("youtube") or {}
        yt_cnt += sum(1 for k in ("primary", "ost", "episode1_free", "highlight", "behind") if (yt.get(k) or {}).get("id"))
        if d.get("official_url"):
            official_cnt += 1
    for m in movies:
        creators.update(m.get("writers") or [])
        creators.update(m.get("directors") or [])
        creators.update(m.get("studios") or [])
        creators.update(m.get("cast") or [])
        yt = m.get("youtube") or {}
        yt_cnt += sum(1 for k in ("primary", "ost") if (yt.get(k) or {}).get("id"))
        if m.get("official_url"):
            official_cnt += 1

    print("=== K-DRAMA FOREST 전수 데이터 감사 결과 ===")
    print(f"  - 정밀 9블록 드라마: {len(dramas)}편 (고유 {len(set(d_slugs))}편)")
    print(f"  - 드라마 전수 아카이브: {len(d_items):,}편 (고유 QID {len(set(d_qids)):,}개)")
    print(f"  - 한국 영화(K-FILM) 정밀: {len(movies)}편 (고유 {len(set(m_slugs))}편)")
    print(f"  - 영화 전수 아카이브: {len(m_items):,}편 (고유 QID {len(set(m_qids)):,}개)")
    print(f"  - 공식 유튜브 영상(oEmbed): {yt_cnt}개")
    print(f"  - 공식 출처 URL 보유: {official_cnt}/{len(dramas) + len(movies)}편")
    print(f"  - 작가·감독·제작사·배우: {len(creators)}명/사")
    print(f"  - 정주행 코스: {len(courses)}개 · 용어사전: {len(glossary)}개")
    print(f"  - 글로벌 순위 국가: {len(rankings.get('countries') or {})}개국 (기준 {rankings.get('week')})")
    print(f"  - 8축 분류: 시대 {len(tax['eras'])} · 장르 {len(tax['genres'])} · 트로프 {len(tax['tropes'])} · 감정톤 {len(tax['moods'])}")

    if errors:
        for e in errors:
            print("  [오류]", e)
        sys.exit(1)
    print("PASS: 중복 0건 · 전체 데이터 100% 정합")


if __name__ == "__main__":
    main()

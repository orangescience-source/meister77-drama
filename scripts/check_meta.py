#!/usr/bin/env python3
"""K-Drama Archive 메타데이터·8축 분류 사전·유튜브 형식 검증기 (오류 0 · 경고 0 관문)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
CHANNELS_PATH = ROOT / "data" / "youtube_channels.json"
DRAMAS_DIR = ROOT / "data" / "dramas"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-\d{4}$")
YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def load_all_dramas():
    dramas = []
    if not DRAMAS_DIR.exists():
        return dramas
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        items = json.loads(p.read_text(encoding="utf-8"))
        for item in items:
            item["_file"] = p.name
            dramas.append(item)
    return dramas


def main():
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    era_ids = {x["id"] for x in tax["eras"]}
    net_ids = {x["id"] for x in tax["networks"]}
    ott_ids = {x["id"] for x in tax["global_otts"]}
    fmt_ids = {x["id"] for x in tax["formats"]}
    genre_ids = {x["id"] for x in tax["genres"]}
    subgenre_ids = {s for g in tax["genres"] for s in g.get("subgenres", [])}
    trope_ids = {x["id"] for x in tax["tropes"]}
    mood_ids = {x["id"] for x in tax["moods"]}
    status_ids = {x["id"] for x in tax["statuses"]}
    ending_ids = {x["id"] for x in tax["ending_types"]}
    source_ids = {x["id"] for x in tax["source_types"]}
    prestige_ids = {x["id"] for x in tax["prestige_tags"]}

    dramas = load_all_dramas()
    errors = []
    warnings = []
    seen_slugs = set()

    if not dramas:
        errors.append("등록된 드라마가 0편입니다 (data/dramas/*.json 확인).")

    for d in dramas:
        slug = d.get("slug", "<missing>")
        f = d.get("_file", "?")

        if not SLUG_RE.match(slug):
            errors.append(f"[{f}] 슬러그 형식 오류: {slug}")
        if slug in seen_slugs:
            errors.append(f"[{f}] 중복 슬러그: {slug}")
        seen_slugs.add(slug)

        titles = d.get("titles", {})
        if not titles.get("ko") or not titles.get("en"):
            errors.append(f"[{slug}] titles.ko 와 titles.en 은 필수입니다.")

        if d.get("era") not in era_ids:
            errors.append(f"[{slug}] 잘못된 era: {d.get('era')}")
        if not d.get("network") or any(n not in net_ids for n in d.get("network", [])):
            errors.append(f"[{slug}] 잘못된 network: {d.get('network')}")
        if any(o not in ott_ids for o in d.get("global_ott", [])):
            errors.append(f"[{slug}] 잘못된 global_ott: {d.get('global_ott')}")
        if d.get("format") not in fmt_ids:
            errors.append(f"[{slug}] 잘못된 format: {d.get('format')}")

        g = d.get("genres", {})
        if g.get("primary") not in genre_ids:
            errors.append(f"[{slug}] 잘못된 genres.primary: {g.get('primary')}")
        sec = g.get("secondary", [])
        if len(sec) > 2 or any(x not in genre_ids for x in sec):
            errors.append(f"[{slug}] genres.secondary 오류(최대 2개): {sec}")
        for sg in g.get("subgenres", []):
            if sg not in subgenre_ids:
                errors.append(f"[{slug}] 잘못된 subgenre: {sg}")

        tropes = d.get("tropes", [])
        if not (2 <= len(tropes) <= 6) or any(t not in trope_ids for t in tropes):
            errors.append(f"[{slug}] tropes 오류(2~6개 표준 코드): {tropes}")

        moods = d.get("moods", [])
        if not (1 <= len(moods) <= 2) or any(m not in mood_ids for m in moods):
            errors.append(f"[{slug}] moods 오류(1~2개 표준 코드): {moods}")

        if d.get("status") not in status_ids:
            errors.append(f"[{slug}] 잘못된 status: {d.get('status')}")
        if d.get("ending_type") not in ending_ids:
            errors.append(f"[{slug}] 잘못된 ending_type: {d.get('ending_type')}")

        creators = d.get("creators", {})
        if creators.get("source") not in source_ids:
            errors.append(f"[{slug}] 잘못된 creators.source: {creators.get('source')}")
        if not creators.get("cast"):
            errors.append(f"[{slug}] creators.cast 누락")

        for p in d.get("prestige_tags", []):
            if p not in prestige_ids:
                errors.append(f"[{slug}] 잘못된 prestige_tag: {p}")

        yt = d.get("youtube", {})
        prim = yt.get("primary") or {}
        if not YT_ID_RE.match(str(prim.get("id", ""))):
            errors.append(f"[{slug}] youtube.primary.id 형식 오류: {prim.get('id')}")
        for slot in ("ost", "episode1_free", "highlight", "behind"):
            val = yt.get(slot)
            if val and not YT_ID_RE.match(str(val.get("id", ""))):
                errors.append(f"[{slug}] youtube.{slot}.id 형식 오류: {val.get('id')}")

        if not d.get("summary_ko") or not d.get("summary_en"):
            errors.append(f"[{slug}] summary_ko / summary_en 필수")

    print(f"=== check_meta 결과: 총 {len(dramas)}편 | 오류 {len(errors)}건 | 경고 {len(warnings)}건 ===")
    for w in warnings:
        print("  [경고]", w)
    for e in errors:
        print("  [오류]", e)

    if errors or warnings:
        sys.exit(1)
    print("PASS: 오류 0건, 경고 0건")


if __name__ == "__main__":
    main()

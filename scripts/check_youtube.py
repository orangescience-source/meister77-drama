#!/usr/bin/env python3
"""등록된 모든 드라마·영화의 유튜브 대표 영상 oEmbed 생존·임베드 가능 여부 정기 점검기."""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"
MOVIES_PATH = ROOT / "data" / "movies.json"


def check_oembed(vid: str) -> bool:
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    checks = []
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        for d in json.loads(p.read_text(encoding="utf-8")):
            slug = d["slug"]
            yt = d.get("youtube", {})
            for slot in ("primary", "ost", "episode1_free", "highlight", "behind"):
                val = yt.get(slot)
                if val and val.get("id"):
                    checks.append((f"drama/{slug}", slot, val["id"]))

    if MOVIES_PATH.exists():
        for m in json.loads(MOVIES_PATH.read_text(encoding="utf-8")):
            slug = m["slug"]
            yt = m.get("youtube", {})
            for slot in ("primary", "ost"):
                val = yt.get(slot)
                if val and val.get("id"):
                    checks.append((f"movie/{slug}", slot, val["id"]))

    failed = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(check_oembed, vid): (slug, slot, vid) for slug, slot, vid in checks}
        for f in as_completed(futs):
            slug, slot, vid = futs[f]
            if not f.result():
                failed.append((slug, slot, vid))

    print(f"=== check_youtube 결과: 총 {len(checks)}개 영상 점검 | 정상 {len(checks) - len(failed)}개 | 실패 {len(failed)}개 ===")
    for slug, slot, vid in sorted(failed):
        print(f"  [실패] {slug} ({slot}): {vid}")
    if failed:
        sys.exit(1)
    print("PASS: 모든 드라마·영화 유튜브 대표 영상 임베드 정상")


if __name__ == "__main__":
    main()

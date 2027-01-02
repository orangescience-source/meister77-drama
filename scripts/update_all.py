#!/usr/bin/env python3
"""K-DRAMA FOREST 원클릭 전체 자동 보강 파이프라인 ('업데이트해줘!' 실행기)."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
ARCHIVE_PATH = ROOT / "data" / "archive_all.json"
MOVIES_ARCHIVE_PATH = ROOT / "data" / "movies_archive.json"
RANKINGS_PATH = ROOT / "data" / "rankings.json"


def run_step(title: str, script_name: str):
    print(f"\n▶ [{title}] 실행 중...", flush=True)
    res = subprocess.run([sys.executable, str(SCRIPTS / script_name)], cwd=str(ROOT))
    if res.returncode != 0:
        raise SystemExit(f"[실패] {script_name} 종료 코드 {res.returncode}")


def main():
    before_total = 0
    if ARCHIVE_PATH.exists():
        before_total = json.loads(ARCHIVE_PATH.read_text(encoding="utf-8")).get("total", 0)

    run_step("1/7 드라마 전수 아카이브 동기화 (Wikidata)", "sync_archive.py")
    run_step("2/7 드라마 10개국어 공식 출시 제목 보강", "sync_localized_titles.py")
    run_step("3/7 넷플릭스 공식 10개국 최신 순위 동기화", "fetch_rankings.py")
    run_step("4/7 한국 영화 전수 아카이브 동기화 (Wikidata)", "sync_movies_archive.py")
    run_step("5/7 전체 정적 사이트·인덱스·사이트맵 재빌드", "build_site.py")
    run_step("6/7 메타데이터·8축 분류 검증", "check_meta.py")
    run_step("7/7 10개국어 번역 정합성 전수 검증", "check_i18n.py")

    after_total = json.loads(ARCHIVE_PATH.read_text(encoding="utf-8")).get("total", 0)
    movies_total = json.loads(MOVIES_ARCHIVE_PATH.read_text(encoding="utf-8")).get("total", 0) if MOVIES_ARCHIVE_PATH.exists() else 0
    rank_week = json.loads(RANKINGS_PATH.read_text(encoding="utf-8")).get("week", "-")
    diff = after_total - before_total
    sign = f"+{diff}" if diff >= 0 else str(diff)

    print("\n========================================")
    print(f"✅ K-DRAMA FOREST 자동 업데이트 완료 ({datetime.now().strftime('%Y-%m-%d %H:%M')})")
    print(f" - 드라마 전수 아카이브: {after_total:,}편 (이전 대비 {sign}편)")
    print(f" - 한국 영화 전수 아카이브: {movies_total:,}편")
    print(f" - 글로벌 10개국 순위 기준 주차: {rank_week}")
    print(" - 검증 결과: check_meta PASS · check_i18n PASS")
    print("========================================")


if __name__ == "__main__":
    main()

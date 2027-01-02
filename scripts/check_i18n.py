#!/usr/bin/env python3
"""10개국어 번역 정합성 전수 검증기 (키 대칭성 · 분류사전 완전성 · 비한국어 한글 잔재 · HTML data-i18n 참조)."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DICT_JS = ROOT / "assets" / "i18n-dict.js"
LANGS = ["ko", "en", "ja", "es", "ar", "de", "pt", "id", "hi", "zh"]
HANGUL_RE = re.compile(r"[가-힣]")
I18N_ATTR_RE = re.compile(r'data-i18n(?:-placeholder)?="([A-Za-z0-9_]+)"')


def load_dict_via_node():
    code = f"global.window={{}}; require({json.dumps(str(DICT_JS))}); console.log(JSON.stringify(global.window.KDRAMA_DICT));"
    res = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        raise RuntimeError(f"i18n-dict.js 구문 오류:\n{res.stderr}")
    return json.loads(res.stdout)


def main():
    d = load_dict_via_node()
    errors = []

    ui = d.get("UI", {})
    base_keys = set(ui.get("ko", {}).keys())
    if not base_keys:
        errors.append("UI.ko 사전이 비어 있습니다.")

    # 1. 10개국어 UI 키 대칭성 & 비한국어 한글 잔재 검사
    for lang in LANGS:
        lm = ui.get(lang)
        if not isinstance(lm, dict):
            errors.append(f"UI.{lang} 언어 사전 누락")
            continue
        missing = sorted(base_keys - set(lm.keys()))
        extra = sorted(set(lm.keys()) - base_keys)
        if missing:
            errors.append(f"[UI.{lang}] 누락 키 {len(missing)}개: {missing[:10]}")
        if extra:
            errors.append(f"[UI.{lang}] 불일치 여분 키 {len(extra)}개: {extra[:10]}")
        for k, v in lm.items():
            if not str(v).strip():
                errors.append(f"[UI.{lang}.{k}] 빈 번역 문자열")
            if lang != "ko" and HANGUL_RE.search(str(v)):
                errors.append(f"[UI.{lang}.{k}] 비한국어 사전에 한글 잔재: {v}")

    # 2. 분류 사전(ERAS, GENRES, MOODS, COUNTRIES) 10개국어 완전성
    for group in ("ERAS", "GENRES", "MOODS", "COUNTRIES"):
        gmap = d.get(group, {})
        for item_id, translations in gmap.items():
            for lang in LANGS:
                val = translations.get(lang, "")
                if not str(val).strip():
                    errors.append(f"[{group}.{item_id}.{lang}] 누락")
                elif lang != "ko" and HANGUL_RE.search(str(val)):
                    errors.append(f"[{group}.{item_id}.{lang}] 한글 잔재: {val}")

    # 3. 빌드된 HTML의 모든 data-i18n 키 참조 검증
    html_files = (
        list(ROOT.glob("index.html"))
        + list(ROOT.glob("*/index.html"))
        + list((ROOT / "drama").glob("*/index.html"))
        + list((ROOT / "movie").glob("*/index.html"))
    )
    missing_refs = set()
    used_keys = set()
    for hf in html_files:
        txt = hf.read_text(encoding="utf-8")
        for m in I18N_ATTR_RE.findall(txt):
            used_keys.add(m)
            if m not in base_keys:
                missing_refs.add((hf.relative_to(ROOT).as_posix(), m))
    for rel, key in sorted(missing_refs):
        errors.append(f"[HTML 참조 누락] {rel} -> data-i18n='{key}' 가 UI 사전에 없음")

    print(
        f"=== check_i18n 결과: 10개 언어 × UI {len(base_keys)}키 · HTML {len(html_files)}파일 ({len(used_keys)}키 참조) | 오류 {len(errors)}건 ==="
    )
    for e in errors[:30]:
        print("  [오류]", e)
    if errors:
        sys.exit(1)
    print("PASS: 10개국어 번역 정합성 100% 일치 (누락 0건 · 한글 잔재 0건 · 미등록 키 0건)")


if __name__ == "__main__":
    main()

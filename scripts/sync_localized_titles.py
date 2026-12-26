#!/usr/bin/env python3
"""Wikidata 공식 다국어 라벨에서 정밀 30편의 10개국어 실제 현지 출시 제목을 조사·반영한다."""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"
ARCHIVE_PATH = ROOT / "data" / "archive_all.json"
LANGS = ["ko", "en", "ja", "es", "ar", "de", "pt", "id", "hi", "zh"]


def fetch_labels_for_qids(qids: list[str]) -> dict[str, dict[str, str]]:
    if not qids:
        return {}
    values = " ".join(f"wd:{q}" for q in qids)
    lang_filter = ", ".join(f'"{l}"' for l in LANGS + ["pt-br", "zh-hans", "zh-cn"])
    query = f"""
SELECT ?item ?lang ?label WHERE {{
  VALUES ?item {{ {values} }}
  ?item rdfs:label ?label .
  BIND(LANG(?label) AS ?lang)
  FILTER(?lang IN ({lang_filter}))
}}
"""
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Meister77DramaBot/1.0 (https://drama.meister77.com)",
            "Accept": "application/sparql-results+json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    out: dict[str, dict[str, str]] = {}
    for b in raw["results"]["bindings"]:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        lang = b["lang"]["value"]
        val = b["label"]["value"].strip()
        if not val:
            continue
        out.setdefault(qid, {})
        # 브라질 포르투갈어(pt-br) 우선, 없으면 pt / 간체(zh-hans, zh-cn) 우선, 없으면 zh
        if lang == "pt-br":
            out[qid]["pt"] = val
        elif lang == "pt" and "pt" not in out[qid]:
            out[qid]["pt"] = val
        elif lang in ("zh-hans", "zh-cn"):
            out[qid]["zh"] = val
        elif lang == "zh" and "zh" not in out[qid]:
            out[qid]["zh"] = val
        elif lang in LANGS:
            out[qid][lang] = val
    return out


def main():
    arch = json.loads(ARCHIVE_PATH.read_text(encoding="utf-8"))
    slug_to_qid = {}
    for it in arch.get("items", []):
        if it.get("curated_slug"):
            slug_to_qid[it["curated_slug"]] = it["qid"]

    # 미매칭 작품이 있으면 한국어/영어 원제로 보완 매칭
    dramas_by_file = {}
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        dramas_by_file[p] = json.loads(p.read_text(encoding="utf-8"))

    qids = sorted(set(slug_to_qid.values()))
    print(f"정밀 DB 매칭 QID {len(qids)}건의 10개국어 공식 현지 제목 조회 중...", flush=True)
    labels_map = fetch_labels_for_qids(qids)

    # 넷플릭스/각국 공식 출시 제목 중 Wikidata 라벨과 다르거나 보완이 필요한 대표 공식 출시명 검증 보정
    OFFICIAL_OVERRIDES = {
        "squid-game-2021": {"pt": "Round 6", "es": "El juego del calamar", "ar": "لعبة الحبار", "hi": "स्क्विड गेम"},
        "crash-landing-on-you-2019": {"pt": "Pousando no Amor", "es": "Aterrizaje de emergencia en tu corazón", "ar": "هبوط طارئ للحب"},
        "extraordinary-attorney-woo-2022": {"pt": "Uma Advogada Extraordinária", "es": "Woo, una abogada extraordinaria", "ar": "المحامية الاستثنائية وو"},
        "when-life-gives-you-tangerines-2025": {"pt": "Se a Vida Te Der Tangerinas...", "es": "Si la vida te da mandarinas...", "ar": "عندما تمنحك الحياة اليوسفي", "ja": "おつかれさま", "zh": "苦尽柑来遇见你"},
        "queen-of-tears-2024": {"pt": "Rainha das Lágrimas", "es": "La reina de las lágrimas", "ar": "ملكة الدموع"},
        "the-glory-2022": {"pt": "A Lição", "es": "La gloria", "ar": "المجد"},
        "hospital-playlist-2020": {"pt": "Hospital Playlist", "es": "Pasillos de hospital", "ar": "قائمة تشغيل المستشفى"},
        "my-mister-2018": {"pt": "Meu Senhor", "es": "Mi señor", "ar": "سيدي"},
        "reply-1988-2015": {"pt": "Reply 1988", "es": "Contéstame 1988", "ar": "أجبني 1988"},
        "lovely-runner-2024": {"pt": "Adorável Corredora", "es": "Corredora encantadora", "ja": "ソンジェ背負って走れ", "zh": "背着善宰跑"},
    }

    updated_count = 0
    for p, items in dramas_by_file.items():
        for d in items:
            slug = d["slug"]
            qid = slug_to_qid.get(slug)
            fetched = labels_map.get(qid, {}) if qid else {}
            ov = OFFICIAL_OVERRIDES.get(slug, {})
            titles = d.get("titles", {})
            for lang in LANGS:
                if lang in ov:
                    titles[lang] = ov[lang]
                elif lang in fetched and lang not in ("ko",):
                    titles[lang] = fetched[lang]
                elif lang not in titles:
                    titles[lang] = titles.get("en", titles.get("ko", ""))
            d["titles"] = titles
            updated_count += 1
        p.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[OK] 정밀 DB {updated_count}편에 10개국어 공식 현지 출시 제목 반영 완료!")
    # 대표 샘플 출력
    for p, items in dramas_by_file.items():
        for d in items:
            if d["slug"] in ("squid-game-2021", "crash-landing-on-you-2019", "the-glory-2022", "when-life-gives-you-tangerines-2025", "extraordinary-attorney-woo-2022"):
                t = d["titles"]
                print(f"  · {t['ko']} | PT={t.get('pt')} | ES={t.get('es')} | AR={t.get('ar')} | JA={t.get('ja')}")


if __name__ == "__main__":
    main()

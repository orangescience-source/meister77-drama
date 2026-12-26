#!/usr/bin/env python3
"""공식 유튜브 대표 영상(예고편·하이라이트·OST) 자동 탐색 및 oEmbed 검증기."""
import json
import subprocess
import sys
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WHITELIST_PATH = ROOT / "data" / "youtube_channels.json"


def load_official_aliases():
    data = json.loads(WHITELIST_PATH.read_text(encoding="utf-8"))
    aliases = []
    for ch in data.get("channels", []):
        for a in ch.get("aliases", []):
            aliases.append(a.lower())
    return aliases


def check_oembed(video_id: str) -> dict | None:
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None
    return None


def search_best_video(query: str, aliases: list[str], max_results: int = 5) -> dict | None:
    cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--dump-json",
        "--no-warnings",
        f"ytsearch{max_results}:{query}",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=25)
    except Exception:
        return None
    if res.returncode != 0 or not res.stdout.strip():
        return None

    candidates = []
    for line in res.stdout.strip().splitlines():
        try:
            item = json.loads(line)
        except Exception:
            continue
        vid = item.get("id")
        if not vid or len(vid) != 11:
            continue
        channel = (item.get("channel") or item.get("uploader") or "").strip()
        ch_low = channel.lower()
        title = (item.get("title") or "").strip()
        is_official = any(a in ch_low for a in aliases)
        score = (100 if is_official else 0)
        if "official" in title.lower() or "공식" in title or "예고" in title or "trailer" in title.lower() or "ost" in title.lower() or "하이라이트" in title:
            score += 20
        candidates.append((score, vid, title, channel, is_official))

    candidates.sort(key=lambda x: x[0], reverse=True)
    for score, vid, title, channel, is_official in candidates:
        meta = check_oembed(vid)
        if meta:
            return {
                "id": vid,
                "title": meta.get("title") or title,
                "channel": meta.get("author_name") or channel,
                "official": is_official,
            }
    return None


SEED_QUERIES = [
    ("sandglass-1995", "모래시계 SBS 드라마 하이라이트", "모래시계 백학 OST"),
    ("first-love-1996", "첫사랑 KBS 드라마 최수종 배용준 하이라이트", "첫사랑 Forever OST"),
    ("star-in-my-heart-1997", "별은 내 가슴에 MBC 드라마 안재욱 최진실", "안재욱 Forever 별은 내 가슴에 OST"),
    ("soonpoong-clinic-1998", "순풍산부인과 SBS 레전드", "순풍산부인과 오프닝"),
    ("hur-jun-1999", "허준 MBC 드라마 하이라이트", "허준 OST 송인"),
    ("autumn-in-my-heart-2000", "가을동화 KBS 드라마 하이라이트", "가을동화 OST 기도 정일영"),
    ("winter-sonata-2002", "겨울연가 KBS 드라마 하이라이트", "겨울연가 OST 처음부터 지금까지 류"),
    ("jewel-in-the-palace-2003", "대장금 MBC 드라마 하이라이트", "대장금 OST 오나라"),
    ("my-lovely-sam-soon-2005", "내 이름은 김삼순 MBC 드라마 하이라이트", "내 이름은 김삼순 OST She Is 클래지콰이"),
    ("coffee-prince-2007", "커피프린스 1호점 MBC 드라마 하이라이트", "커피프린스 1호점 OST 랄랄라 It's Love"),
    ("boys-over-flowers-2009", "꽃보다 남자 KBS 드라마 하이라이트", "꽃보다 남자 OST Paradise 티맥스"),
    ("queen-seondeok-2009", "선덕여왕 MBC 드라마 하이라이트", "선덕여왕 OST 발밤발밤 홍광호"),
    ("secret-garden-2010", "시크릿 가든 SBS 드라마 하이라이트", "시크릿 가든 OST 그여자 백지영"),
    ("my-love-from-the-star-2013", "별에서 온 그대 SBS 드라마 하이라이트", "별에서 온 그대 OST My Destiny 린"),
    ("misaeng-2014", "미생 tvN 드라마 하이라이트", "미생 OST 날아 이승열"),
    ("reply-1988-2015", "응답하라 1988 tvN 드라마 하이라이트", "응답하라 1988 OST 혜화동 박보람"),
    ("signal-2016", "시그널 tvN 드라마 예고편 하이라이트", "시그널 OST 회상 장범준"),
    ("goblin-2016", "도깨비 tvN 드라마 하이라이트", "도깨비 OST Stay With Me 찬열 펀치"),
    ("my-mister-2018", "나의 아저씨 tvN 드라마 하이라이트", "나의 아저씨 OST 어른 Sondia"),
    ("sky-castle-2018", "SKY 캐슬 JTBC 드라마 하이라이트", "SKY 캐슬 OST We all lie 하진"),
    ("crash-landing-on-you-2019", "사랑의 불시착 tvN 공식 예고편", "사랑의 불시착 OST 다시 난 여기 백예린"),
    ("kingdom-2019", "킹덤 Netflix Korea 공식 예고편", "Kingdom Netflix Official Trailer"),
    ("hospital-playlist-2020", "슬기로운 의사생활 tvN 공식 하이라이트", "슬기로운 의사생활 OST 아로하 조정석"),
    ("squid-game-2021", "오징어 게임 Netflix Korea 공식 예고편", "Squid Game Official Trailer Netflix"),
    ("extraordinary-attorney-woo-2022", "이상한 변호사 우영우 ENA 공식 예고편", "이상한 변호사 우영우 OST 용기 김종완"),
    ("the-glory-2022", "더 글로리 Netflix Korea 공식 예고편", "더 글로리 OST You Remember 폴킴"),
    ("moving-2023", "무빙 Disney Plus Korea 공식 예고편", "Moving Disney+ Official Trailer"),
    ("lovely-runner-2024", "선재 업고 튀어 tvN 공식 하이라이트", "선재 업고 튀어 OST 소나기 이클립스"),
    ("queen-of-tears-2024", "눈물의 여왕 tvN 공식 하이라이트", "눈물의 여왕 OST 미안해 미워해 사랑해 크러쉬"),
    ("when-life-gives-you-tangerines-2025", "폭싹 속았수다 Netflix Korea 공식 예고편", "When Life Gives You Tangerines Official Trailer Netflix"),
]


def main():
    aliases = load_official_aliases()
    out = {}

    def worker(item):
        slug, q_primary, q_ost = item
        p = search_best_video(q_primary, aliases, max_results=5)
        o = search_best_video(q_ost, aliases, max_results=4)
        return slug, {"primary": p, "ost": o}

    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(worker, it) for it in SEED_QUERIES]
        for f in as_completed(futs):
            slug, res = f.result()
            out[slug] = res
            p_id = res["primary"]["id"] if res["primary"] else "NONE"
            o_id = res["ost"]["id"] if res["ost"] else "NONE"
            print(f"[OK] {slug}: primary={p_id} ost={o_id}", flush=True)

    tmp_dir = ROOT / "tmp"
    tmp_dir.mkdir(exist_ok=True)
    target = tmp_dir / "seed_youtube_verified.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(out)} entries -> {target}")


if __name__ == "__main__":
    main()

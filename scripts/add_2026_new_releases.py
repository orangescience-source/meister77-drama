#!/usr/bin/env python3
"""2025~2026 최신 신작 보강(드라마 +5편→70편, 영화 +5편→25편) 및 전 작품 공식 출처 URL 보강."""
import json
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"
MOVIES_PATH = ROOT / "data" / "movies.json"
sys.path.insert(0, str(ROOT / "scripts"))

from find_youtube import load_official_aliases, search_best_video  # noqa: E402

NETWORK_URLS = {
    "netflix": "https://www.netflix.com/kr/",
    "disneyplus": "https://www.disneyplus.com/ko-kr",
    "appletv": "https://tv.apple.com/kr",
    "prime": "https://www.primevideo.com/",
    "tvn": "https://tvn.cjenm.com/",
    "jtbc": "https://tv.jtbc.co.kr/",
    "sbs": "https://programs.sbs.co.kr/",
    "mbc": "https://www.imbc.com/",
    "kbs1": "https://program.kbs.co.kr/",
    "kbs2": "https://program.kbs.co.kr/",
    "ocn": "https://ocn.cjenm.com/",
    "ena": "https://ena.skylifetv.co.kr/",
    "tving": "https://www.tving.com/",
    "wavve": "https://www.wavve.com/",
    "coupangplay": "https://www.coupangplay.com/",
}

NEW_5_DRAMAS = [
    {
        "slug": "can-this-love-be-translated-2026",
        "titles": {"ko": "이 사랑 통역 되나요?", "en": "Can This Love Be Translated?", "ja": "恋の通訳、できますか？", "zh": "这爱情可以翻译吗？", "es": "¿Cómo se traduce este amor?", "ar": "هل يمكن ترجمة هذا الحب؟", "de": "Kann man diese Liebe übersetzen?", "pt": "O Amor Pode Ser Traduzido?", "id": "Can This Love Be Translated?", "hi": "कैन दिस लव बी ट्रांसलेटेड?"},
        "era": "2020s", "year": 2026, "end_year": 2026,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "miniseries", "episodes": 12, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["comedy"], "subgenres": ["romcom", "office_romance"]},
        "tropes": ["enemies_to_lovers", "fish_out_of_water", "cold_lead_warm_heart"],
        "moods": ["heart_flutter", "laugh_out_loud"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["홍정은", "홍미란"], "directors": ["유영은"],
            "studios": ["이매지너스", "트리스튜디오"], "cast": ["김선호", "고윤정", "후쿠시 소타"], "source": "original"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["2026 넷플릭스 글로벌 비영어권 TV TOP 10 상위권 흥행"],
        "records": ["홍자매 작가 × 김선호 × 고윤정 글로벌 로맨틱 코미디"],
        "summary_ko": "다중언어 통역사 주호진이 글로벌 톱스타 차무희의 전담 통역을 맡게 되면서 언어와 감정의 장벽을 넘어 펼쳐지는 예측 불허 로맨틱 코미디.",
        "summary_en": "A multilingual interpreter becomes the personal translator for a global top star, sparking an unpredictable romance across cultures.",
        "famous_line": {"ko": "당신의 마음은 어떤 언어로 번역해야 하나요?", "romanized": "Dangsinui maeumeun eotteon eoneoro beonyeokhaeya hanayo?", "en": "What language translates your heart?"},
        "related_slugs": ["hotel-del-luna-2019", "alchemy-of-souls-2022", "hometown-cha-cha-cha-2021"],
        "_q_primary": "이 사랑 통역 되나요 넷플릭스 공식 예고편 김선호 고윤정",
        "_q_ost": "이 사랑 통역 되나요 OST"
    },
    {
        "slug": "the-wonderfools-2026",
        "titles": {"ko": "원더풀스", "en": "The Wonderfools", "ja": "ワンダフルズ", "zh": "超能傻瓜们", "es": "Los Maravillosos", "ar": "المذهلون", "de": "The Wonderfools", "pt": "The Wonderfools", "id": "The Wonderfools", "hi": "द वंडरफूल्स"},
        "era": "2020s", "year": 2026, "end_year": 2026,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "miniseries", "episodes": 12, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "fantasy", "secondary": ["comedy", "revenge_action"], "subgenres": ["superpower", "buddy_comedy"]},
        "tropes": ["found_family", "nostalgia_retro", "underdog_rise"],
        "moods": ["laugh_out_loud", "cider_thrill"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["허다중"], "directors": ["유인식"],
            "studios": ["낭만크루", "카카오엔터테인먼트"], "cast": ["박은빈", "차은우", "김해숙", "손현주"], "source": "original"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["2026 넷플릭스 글로벌 화제작"],
        "records": ["유인식 감독 × 박은빈('이상한 변호사 우영우') 재회작"],
        "summary_ko": "종말론이 득세하던 1999년, 뜻밖의 사고로 초능력을 얻게 된 허당 동네 이웃들이 해성시의 평화를 위협하는 빌런에 맞서는 코믹 액션 어드벤처.",
        "summary_en": "In 1999, quirky small-town neighbors unexpectedly gain flawed superpowers and band together to protect their city from villains.",
        "famous_line": {"ko": "초능력이 완벽할 필요는 없잖아!", "romanized": "Choneungnyeogi wanbyeokhal piryoneun eopjana!", "en": "Superpowers don't have to be perfect!"},
        "related_slugs": ["extraordinary-attorney-woo-2022", "moving-2023", "strong-woman-do-bong-soon-2017"],
        "_q_primary": "원더풀스 넷플릭스 박은빈 차은우 예고편",
        "_q_ost": "원더풀스 넷플릭스"
    },
    {
        "slug": "get-schooled-2026",
        "titles": {"ko": "참교육", "en": "Get Schooled", "ja": "真の教育", "zh": "真教育", "es": "Educación real", "ar": "التعليم الحقيقي", "de": "Get Schooled", "pt": "Lição Real", "id": "Get Schooled", "hi": "गेट स्कूल्ड"},
        "era": "2020s", "year": 2026, "end_year": 2026,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "short_series", "episodes": 8, "avg_runtime_min": 55,
        "status": "completed", "rating": "19+",
        "genres": {"primary": "revenge_action", "secondary": ["youth", "thriller"], "subgenres": ["cider_revenge", "school_revenge"]},
        "tropes": ["school_bullying", "corruption_fight", "mastermind_revenge"],
        "moods": ["cider_thrill", "edge_of_seat"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["이남규"], "directors": ["홍종찬"],
            "studios": ["스튜디오드래곤", "지티스트"], "cast": ["김무열", "이성민", "진기주", "표지훈"], "source": "webtoon"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["2026 넷플릭스 글로벌 비영어권 TV 차트 상위권"],
        "records": ["인기 네이버 웹툰 실사화 · 사이다 학원 액션 화제작"],
        "summary_ko": "교권 추락과 학교 폭력으로 무너진 교실을 바로잡기 위해 신설된 교권보호국 감독관들이 현장에 직접 투입되어 응징에 나서는 통쾌한 액션 스릴러.",
        "summary_en": "Special inspectors from a newly created education authority step into lawless classrooms to deliver uncompromising justice.",
        "famous_line": {"ko": "오늘부터 참교육 시작합니다.", "romanized": "Oneulbuteo chamgyoyuk sijakhamnida.", "en": "Class is officially in session."},
        "related_slugs": ["the-glory-2022", "vincenzo-2021", "dp-2021"],
        "_q_primary": "참교육 넷플릭스 김무열 이성민 공식 예고편",
        "_q_ost": "참교육 넷플릭스"
    },
    {
        "slug": "east-palace-2026",
        "titles": {"ko": "동궁", "en": "East Palace", "ja": "東宮", "zh": "东宫", "es": "El Palacio del Este", "ar": "القصر الشرقي", "de": "East Palace", "pt": "Palácio do Leste", "id": "East Palace", "hi": "ईस्ट पैलेस"},
        "era": "2020s", "year": 2026, "end_year": 2026,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "short_series", "episodes": 8, "avg_runtime_min": 55,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["horror", "fantasy"], "subgenres": ["fantasy_sageuk", "exorcism_shaman"]},
        "tropes": ["palace_intrigue", "hidden_identity", "whodunit_mystery"],
        "moods": ["edge_of_seat", "dark_intense"],
        "ending_type": "open", "starter_pick": True,
        "creators": {
            "writers": ["권소라", "서재원"], "directors": ["최정규"],
            "studios": ["쇼러너스", "이매지너스"], "cast": ["남주혁", "노윤서", "조승우"], "source": "original"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["2026 넷플릭스 K-오컬트 사극 화제작"],
        "records": ["남주혁·노윤서·조승우 조합의 미스터리 궁중 오컬트"],
        "summary_ko": "귀(鬼)의 세계를 넘나드는 능력을 지닌 구천과 비밀을 품은 궁녀 생강이 왕의 부름을 받아 동궁에 깃든 기괴한 저주를 파헤치는 미스터리 사극.",
        "summary_en": "A ghost-slayer who crosses into the spirit realm and a secretive court lady are summoned to uncover the dark curse haunting the Crown Prince's palace.",
        "famous_line": {"ko": "저주받은 궁궐의 문이 열렸다.", "romanized": "Jeojubadeun gunggwolui muni yeollyeotda.", "en": "The gates of the cursed palace have opened."},
        "related_slugs": ["kingdom-2019", "alchemy-of-souls-2022", "stranger-2017"],
        "_q_primary": "동궁 넷플릭스 남주혁 노윤서 조승우 예고편",
        "_q_ost": "동궁 넷플릭스"
    },
    {
        "slug": "the-art-of-sarah-2026",
        "titles": {"ko": "레이디 두아", "en": "The Art of Sarah", "ja": "レディ・ドゥア", "zh": "莎拉的真伪人生", "es": "El arte de Sarah", "ar": "فن سارة", "de": "Die Kunst der Sarah", "pt": "A Arte de Sarah", "id": "The Art of Sarah", "hi": "द आर्ट ऑफ़ सारा"},
        "era": "2020s", "year": 2026, "end_year": 2026,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "short_series", "episodes": 8, "avg_runtime_min": 55,
        "status": "completed", "rating": "19+",
        "genres": {"primary": "thriller", "secondary": ["human"], "subgenres": ["psychological", "legal_crime"]},
        "tropes": ["hidden_identity", "whodunit_mystery", "twist_ending"],
        "moods": ["edge_of_seat", "dark_intense"],
        "ending_type": "bittersweet", "starter_pick": True,
        "creators": {
            "writers": ["추송연"], "directors": ["김진민"],
            "studios": ["SLL"], "cast": ["신혜선", "이준혁"], "source": "original"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["2026 넷플릭스 미스터리 스릴러 글로벌 TOP 10"],
        "records": ["신혜선 × 이준혁('비밀의 숲' 이후 재회) 심리 추적극"],
        "summary_ko": "가짜일지라도 명품이 되고 싶었던 여자 사라 킴과, 그녀의 진짜 정체와 욕망을 끝까지 파헤치는 형사 무경의 치밀한 심리 추적 스릴러.",
        "summary_en": "A relentless detective investigates the mysterious identity of a woman who built a luxury empire on lies.",
        "famous_line": {"ko": "진짜와 구별할 수 없다면, 그것도 진짜 아닐까요?", "romanized": "Jinjjawa gubyeolhal su eopdamyeon, geugeotdo jinjja anilkkayo?", "en": "If you cannot tell it apart from the real thing, isn't it real too?"},
        "related_slugs": ["stranger-2017", "the-glory-2022", "sky-castle-2018"],
        "_q_primary": "레이디 두아 넷플릭스 신혜선 이준혁 예고편",
        "_q_ost": "레이디 두아 넷플릭스"
    }
]

NEW_5_MOVIES = [
    {
        "slug": "the-man-who-lives-with-the-king-2026",
        "titles": {"ko": "왕과 사는 남자", "en": "The Man Who Lives with the King", "ja": "王と生きる男", "zh": "与王同住的男人", "es": "El hombre que vive con el rey", "ar": "الرجل الذي يعيش مع الملك", "de": "Der Mann, der mit dem König lebt", "pt": "O Homem que Vive com o Rei", "id": "The Man Who Lives with the King", "hi": "द मैन हू लिव्स विद द किंग"},
        "year": 2026, "era": "2020s", "runtime_min": 130, "admissions_m": 16.93,
        "million_club": True, "festival_award": False,
        "genres": ["sageuk", "human"], "moods": ["deep_resonance", "tearjerker"],
        "directors": ["장항준"], "writers": ["황성구"], "studios": ["쇼박스"],
        "cast": ["유해진", "박지훈", "유지태", "전미도"],
        "awards": ["2026 대한민국 박스오피스 1위 · 역대 국내 개봉작 매출 최고 기록"],
        "records": ["누적 관객 1,693만 명 돌파 (역대 한국 영화 2위급 대흥행)"],
        "global_ott": ["netflix", "tving"],
        "summary_ko": "1457년 청령포, 마을의 부흥을 위해 유배지를 자처한 촌장과 왕위에서 쫓겨난 어린 선왕이 함께 살아가며 싹트는 인간적 유대를 그린 사극.",
        "summary_en": "In 1457, a village headman and a deposed young king exiled to a remote riverside hamlet form an unforgettable bond.",
        "_q_primary": "왕과 사는 남자 공식 예고편 유해진 박지훈"
    },
    {
        "slug": "my-daughter-is-a-zombie-2025",
        "titles": {"ko": "좀비딸", "en": "My Daughter Is a Zombie", "ja": "ゾンビ娘", "zh": "我的僵尸女儿", "es": "Mi hija es una zombi", "ar": "ابنتي زومبي", "de": "Meine Tochter ist ein Zombie", "pt": "Minha Filha É um Zumbi", "id": "My Daughter Is a Zombie", "hi": "माय डॉटर इज़ अ ज़ॉम्बी"},
        "year": 2025, "era": "2020s", "runtime_min": 114, "admissions_m": 5.63,
        "million_club": False, "festival_award": False,
        "genres": ["comedy", "human", "horror"], "moods": ["laugh_out_loud", "warm_healing"],
        "directors": ["필감성"], "writers": ["김현"], "studios": ["스튜디오N", "NEW"],
        "cast": ["조정석", "이정은", "조여정", "윤경호", "최유리"],
        "awards": ["2025년 개봉 한국 영화 박스오피스 1위 (563만 관객)"],
        "records": ["인기 동명 네이버 웹툰 실사화 · 2025년 한국 영화 최고 흥행"],
        "global_ott": ["netflix", "tving"],
        "summary_ko": "세상 마지막 남은 좀비가 된 딸 수아를 지키기 위해 시골 어머니 집으로 숨어든 아빠 정환의 눈물 나고 웃긴 극비 길들이기 프로젝트.",
        "summary_en": "A devoted father hides his zombie-infected teenage daughter in his mother's countryside home, determined to train and protect her.",
        "_q_primary": "좀비딸 메인 예고편 조정석"
    },
    {
        "slug": "no-other-choice-2025",
        "titles": {"ko": "어쩔수가없다", "en": "No Other Choice", "ja": "仕方ない", "zh": "无可奈何", "es": "Sin otra opción", "ar": "لا خيار آخر", "de": "Keine andere Wahl", "pt": "Sem Outra Escolha", "id": "No Other Choice", "hi": "नो अदर चॉइस"},
        "year": 2025, "era": "2020s", "runtime_min": 139, "admissions_m": 3.12,
        "million_club": False, "festival_award": True,
        "genres": ["thriller", "comedy"], "moods": ["dark_intense", "edge_of_seat"],
        "directors": ["박찬욱"], "writers": ["박찬욱", "이경미", "돈 맥켈러"], "studios": ["모호필름", "CJ ENM"],
        "cast": ["이병헌", "손예진", "박희순", "이성민", "염혜란"],
        "awards": ["베니스 국제영화제 경쟁부문 초청 · 평단 극찬 (2025)"],
        "records": ["박찬욱 감독 × 이병헌 × 손예진 블랙 코미디 스릴러"],
        "global_ott": ["netflix", "tving"],
        "summary_ko": "25년 경력의 제지 회사 중간관리자가 갑작스러운 해고 이후 재취업과 가족을 지키기 위해 극단적인 경쟁자 제거에 나서는 블랙 코미디 스릴러.",
        "summary_en": "After losing his longtime paper-company job, a desperate family man devises a ruthless plan to eliminate rival applicants.",
        "_q_primary": "어쩔수가없다 박찬욱 이병헌 손예진 예고편"
    },
    {
        "slug": "colony-2026",
        "titles": {"ko": "군체", "en": "Colony", "ja": "群体", "zh": "群体", "es": "Colonia", "ar": "المستعمرة", "de": "Colony", "pt": "Colônia", "id": "Colony", "hi": "कॉलोनी"},
        "year": 2026, "era": "2020s", "runtime_min": 121, "admissions_m": 5.95,
        "million_club": False, "festival_award": False,
        "genres": ["horror", "revenge_action"], "moods": ["edge_of_seat", "dark_intense"],
        "directors": ["연상호"], "writers": ["연상호"], "studios": ["와우포인트", "쇼박스"],
        "cast": ["전지현", "구교환", "지창욱", "신현빈", "김신록"],
        "awards": ["2026 한국 영화 박스오피스 2위 (595만 관객)"],
        "records": ["연상호 감독 × 전지현·구교환·지창욱 초호화 K-크리처 블록버스터"],
        "global_ott": ["netflix", "tving"],
        "summary_ko": "정체불명의 바이러스로 봉쇄된 건물 안에서 예측 불가능한 형태로 진화하는 감염체들과 고립된 생존자들이 맞서는 재난 액션 스릴러.",
        "summary_en": "Trapped inside a quarantined building, survivors confront a terrifyingly evolving viral swarm.",
        "_q_primary": "군체 영화 예고편 연상호 전지현 구교환"
    },
    {
        "slug": "hope-2026",
        "titles": {"ko": "호프", "en": "Hope", "ja": "ホープ", "zh": "希望", "es": "Hope", "ar": "أمل", "de": "Hope", "pt": "Hope", "id": "Hope", "hi": "होप"},
        "year": 2026, "era": "2020s", "runtime_min": 136, "admissions_m": 4.60,
        "million_club": False, "festival_award": True,
        "genres": ["horror", "fantasy"], "moods": ["edge_of_seat", "dark_intense"],
        "directors": ["나홍진"], "writers": ["나홍진"], "studios": ["포지드필름스", "플러스엠 엔터테인먼트"],
        "cast": ["황정민", "조인성", "정호연", "마이클 패스벤더", "알리시아 비칸데르"],
        "awards": ["2026 글로벌 기대작 · 국내 460만 관객 흥행"],
        "records": ["나홍진 감독 10년 만의 신작 · 한미 합작 SF 미스터리 스릴러"],
        "global_ott": ["netflix", "tving"],
        "summary_ko": "고립된 항구마을 호포항 외곽에서 미지의 존재가 목격된 후, 마을을 지키기 위해 사투를 벌이는 주민들의 이야기를 그린 미스터리 SF 스릴러.",
        "summary_en": "When a mysterious presence is discovered on the outskirts of a remote Korean harbor town, residents fight for survival.",
        "_q_primary": "호프 영화 나홍진 황정민 조인성 예고편"
    }
]


def build_official_url_drama(d: dict) -> str:
    if d.get("official_url"):
        return d["official_url"]
    nets = d.get("network") or []
    for n in nets:
        if n in NETWORK_URLS:
            return NETWORK_URLS[n]
    return "https://www.kmdb.or.kr/db/search?searchText=" + urllib.parse.quote(d["titles"]["ko"])


def build_official_url_movie(m: dict) -> str:
    if m.get("official_url"):
        return m["official_url"]
    return "https://www.kmdb.or.kr/db/search?searchText=" + urllib.parse.quote(m["titles"]["ko"])


def main():
    aliases = load_official_aliases()

    # 1. 드라마 +5편 (65 → 70편)
    existing_by_file = {}
    existing_slugs = set()
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        existing_by_file[p.name] = data
        for d in data:
            existing_slugs.add(d["slug"])

    to_add_dramas = [d for d in NEW_5_DRAMAS if d["slug"] not in existing_slugs]
    movies_existing = json.loads(MOVIES_PATH.read_text(encoding="utf-8")) if MOVIES_PATH.exists() else []
    movie_slugs = {m["slug"] for m in movies_existing}
    to_add_movies = [m for m in NEW_5_MOVIES if m["slug"] not in movie_slugs]

    print(f"신규 드라마 {len(to_add_dramas)}편 · 신규 영화 {len(to_add_movies)}편 유튜브 탐색 시작...", flush=True)
    yt_tasks = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for d in to_add_dramas:
            yt_tasks[ex.submit(search_best_video, d["_q_primary"], aliases, 6)] = ("d", d["slug"], "primary")
            yt_tasks[ex.submit(search_best_video, d["_q_ost"], aliases, 6)] = ("d", d["slug"], "ost")
        for m in to_add_movies:
            yt_tasks[ex.submit(search_best_video, m["_q_primary"], aliases, 6)] = ("m", m["slug"], "primary")

        d_yt = {d["slug"]: {} for d in to_add_dramas}
        m_yt = {m["slug"]: {} for m in to_add_movies}
        for f in as_completed(yt_tasks):
            kind, slug, slot = yt_tasks[f]
            res = f.result()
            if res:
                print(f"  [YT OK] {kind}:{slug} ({slot}): {res['id']} | {res['channel']}", flush=True)
                if kind == "d":
                    d_yt[slug][slot] = res
                else:
                    m_yt[slug][slot] = res
            else:
                print(f"  [YT MISS] {kind}:{slug} ({slot})", flush=True)

    for d in to_add_dramas:
        slug = d["slug"]
        yt = d_yt.get(slug, {})
        if not yt.get("primary"):
            raise RuntimeError(f"드라마 {slug} primary 유튜브 검색 실패")
        clean = {k: v for k, v in d.items() if not k.startswith("_q_")}
        clean["youtube"] = yt
        existing_by_file.setdefault("2020s.json", []).append(clean)

    # 전 드라마 공식 출처 URL 보강
    total_d = 0
    for fname, items in existing_by_file.items():
        for d in items:
            d["official_url"] = build_official_url_drama(d)
            total_d += 1
        (DRAMAS_DIR / fname).write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. 영화 +5편 (20 → 25편) + 전 영화 공식 출처 URL 보강
    for m in to_add_movies:
        slug = m["slug"]
        yt = m_yt.get(slug, {})
        if not yt.get("primary"):
            raise RuntimeError(f"영화 {slug} primary 유튜브 검색 실패")
        clean = {k: v for k, v in m.items() if not k.startswith("_q_")}
        clean["youtube"] = yt
        movies_existing.append(clean)

    for m in movies_existing:
        m["official_url"] = build_official_url_movie(m)

    MOVIES_PATH.write_text(json.dumps(movies_existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"완료: 드라마 총 {total_d}편 · 영화 총 {len(movies_existing)}편 (공식 출처 URL 보강 포함)")


if __name__ == "__main__":
    main()

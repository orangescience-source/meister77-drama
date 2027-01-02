#!/usr/bin/env python3
"""정밀 9블록 작품 50편 → 65편(+15편) 보강 및 공식 유튜브 ID(primary+ost) 수집·oEmbed 검증."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"
sys.path.insert(0, str(ROOT / "scripts"))

from find_youtube import load_official_aliases, search_best_video  # noqa: E402

NEW_15_DRAMAS = [
    # ===== 1990s (2편) =====
    {
        "slug": "eyes-of-dawn-1991",
        "titles": {"ko": "여명의 눈동자", "en": "Eyes of Dawn", "ja": "黎明の瞳", "zh": "黎明的眼睛"},
        "era": "1990s", "year": 1991, "end_year": 1992,
        "network": ["mbc"], "global_ott": ["wavve", "youtube_free"],
        "format": "mid_epic", "episodes": 36, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["romance", "revenge_action"], "subgenres": ["modern_history", "melodrama"]},
        "tropes": ["forbidden_love", "love_triangle", "north_south_korea", "second_chance"],
        "moods": ["deep_resonance", "tearjerker"],
        "ending_type": "sad", "starter_pick": False,
        "creators": {
            "writers": ["송지나"], "directors": ["김종학"],
            "studios": ["MBC"], "cast": ["채시라", "박상원", "최재성"], "source": "novel"
        },
        "prestige_tags": ["baeksang_winner", "rating_50plus", "hall_of_fame"],
        "peak_rating_pct": 58.4,
        "awards": ["백상예술대상 TV부문 대상 (1992)", "백상예술대상 작품상·남녀최우수연기상 (1992)", "한국방송대상 최우수작품상"],
        "records": ["최고 시청률 58.4% 국민드라마", "한국 근현대사 대작 드라마의 시초"],
        "summary_ko": "일제강점기부터 해방과 한국전쟁까지 격동의 근현대사를 온몸으로 관통한 세 청춘의 비극적 사랑과 생존을 그린 한국 드라마사의 기념비적 대작.",
        "summary_en": "Spanning Japanese colonial rule through the Korean War, three intertwined lives endure tragedy, separation, and history in a landmark 1991 epic.",
        "famous_line": {"ko": "여옥아, 살아만 있어 다오.", "romanized": "Yeook-a, saraman isseo dao.", "en": "Yeo-ok, just stay alive."},
        "related_slugs": ["sandglass-1995", "mr-sunshine-2018", "my-dearest-2023"],
        "_q_primary": "여명의 눈동자 MBC 드라마 하이라이트 채시라 최재성",
        "_q_ost": "여명의 눈동자 OST 테마"
    },
    {
        "slug": "jealousy-1992",
        "titles": {"ko": "질투", "en": "Jealousy", "ja": "嫉妬", "zh": "嫉妒"},
        "era": "1990s", "year": 1992, "end_year": 1992,
        "network": ["mbc"], "global_ott": ["wavve", "youtube_free"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 55,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["youth"], "subgenres": ["romcom", "retro_first_love"]},
        "tropes": ["childhood_friends", "enemies_to_lovers", "unrequited_love"],
        "moods": ["heart_flutter", "laugh_out_loud"],
        "ending_type": "happy", "starter_pick": False,
        "creators": {
            "writers": ["최연지"], "directors": ["이승렬"],
            "studios": ["MBC"], "cast": ["최수종", "최진실", "이응경"], "source": "original"
        },
        "prestige_tags": ["rating_50plus", "hall_of_fame"],
        "peak_rating_pct": 56.1,
        "awards": ["MBC 연기대상 최우수연기상 (최수종, 1992)"],
        "records": ["최고 시청률 56.1% 기록", "한국 '트렌디 드라마' 시대를 연 첫 작품", "중국 한류 드라마 초기 수출작"],
        "summary_ko": "오랜 친구였던 영호와 하경이 일과 사랑 속에서 서로를 향한 질투를 계기로 사랑을 깨닫는 90년대 한국 트렌디 로맨스의 효시.",
        "summary_en": "Longtime friends Young-ho and Ha-kyung discover romance through jealousy in the 1992 hit that pioneered Korea's modern trendy drama.",
        "famous_line": {"ko": "너, 나 좋아하지?", "romanized": "Neo, na joahaji?", "en": "You like me, don't you?"},
        "related_slugs": ["star-in-my-heart-1997", "first-love-1996", "reply-1997-2012"],
        "_q_primary": "질투 MBC 드라마 최수종 최진실 하이라이트",
        "_q_ost": "질투 OST 유승범"
    },
    # ===== 2000s (3편) =====
    {
        "slug": "lovers-in-paris-2004",
        "titles": {"ko": "파리의 연인", "en": "Lovers in Paris", "ja": "パリの恋人", "zh": "巴黎恋人"},
        "era": "2000s", "year": 2004, "end_year": 2004,
        "network": ["sbs"], "global_ott": ["wavve", "youtube_free"],
        "format": "miniseries", "episodes": 20, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["comedy"], "subgenres": ["romcom"]},
        "tropes": ["chaebol", "cinderella", "contract_romance", "love_triangle"],
        "moods": ["heart_flutter", "laugh_out_loud"],
        "ending_type": "open", "starter_pick": True,
        "creators": {
            "writers": ["김은숙", "강은정"], "directors": ["신우철", "손정현"],
            "studios": ["SBS", "삼화네트웍스"], "cast": ["박신양", "김정은", "이동건"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_50plus", "hall_of_fame"],
        "peak_rating_pct": 57.6,
        "awards": ["백상예술대상 TV부문 대상 (김정은·박신양, 2005)", "SBS 연기대상 공동 대상 (2004)"],
        "records": ["최고 시청률 57.6% 기록", "'애기야 가자' 전 국민 유행어 신드롬", "김은숙 작가 로맨스 신화의 출발점"],
        "summary_ko": "파리 유학 중 가난한 한국인 여학생 태영이 재벌 2세 기주와 얽히며 펼쳐지는 신데렐라 로맨스 신드롬의 정점.",
        "summary_en": "In Paris, a struggling Korean student becomes tangled with a cold chaebol executive, sparking one of Korea's biggest romantic phenomena.",
        "famous_line": {"ko": "애기야, 가자.", "romanized": "Aegiya, gaja.", "en": "Baby, let's go."},
        "related_slugs": ["secret-garden-2010", "goblin-2016", "my-lovely-sam-soon-2005"],
        "_q_primary": "파리의 연인 SBS 드라마 박신양 김정은 하이라이트",
        "_q_ost": "파리의 연인 OST 너의 곁으로 조성모"
    },
    {
        "slug": "im-sorry-i-love-you-2004",
        "titles": {"ko": "미안하다, 사랑한다", "en": "I'm Sorry, I Love You", "ja": "ごめん、愛してる", "zh": "对不起，我爱你"},
        "era": "2000s", "year": 2004, "end_year": 2004,
        "network": ["kbs2"], "global_ott": ["wavve", "viki", "youtube_free"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["human"], "subgenres": ["melodrama"]},
        "tropes": ["terminal_illness", "birth_secret", "grief_healing", "forbidden_love"],
        "moods": ["tearjerker", "deep_resonance"],
        "ending_type": "sad", "starter_pick": False,
        "creators": {
            "writers": ["이경희"], "directors": ["이형민"],
            "studios": ["KBS", "이김프로덕션"], "cast": ["소지섭", "임수정", "정경호", "서지영"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_20plus", "hall_of_fame"],
        "peak_rating_pct": 29.2,
        "awards": ["백상예술대상 TV부문 남자최우수연기상 (소지섭, 2005)", "KBS 연기대상 네티즌상·인기상 (2004)"],
        "records": ["'미사 폐인' 신드롬 탄생", "박효신 '눈의 꽃' OST 전설", "일본·중국·태국 공식 리메이크"],
        "summary_ko": "호주에서 버려져 시한부 선고를 받은 무혁이 한국으로 돌아와 복수와 마지막 사랑 사이에서 흔들리는 한국 멜로드라마의 전설.",
        "summary_en": "Abandoned as a child and given months to live, a hardened man returns to Korea for revenge—only to fall deeply for an innocent woman.",
        "famous_line": {"ko": "밥 먹을래, 나랑 뽀뽀할래!", "romanized": "Bap meogeullae, narang ppoppohallae!", "en": "Will you eat with me, or kiss me!"},
        "related_slugs": ["autumn-in-my-heart-2000", "winter-sonata-2002", "my-mister-2018"],
        "_q_primary": "미안하다 사랑한다 KBS 드라마 소지섭 임수정 하이라이트",
        "_q_ost": "미안하다 사랑한다 OST 눈의 꽃 박효신"
    },
    {
        "slug": "jumong-2006",
        "titles": {"ko": "주몽", "en": "Jumong", "ja": "朱蒙", "zh": "朱蒙"},
        "era": "2000s", "year": 2006, "end_year": 2007,
        "network": ["mbc"], "global_ott": ["wavve", "youtube_free"],
        "format": "long_daily", "episodes": 81, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["revenge_action"], "subgenres": ["authentic_sageuk"]},
        "tropes": ["underdog_rise", "birth_secret", "palace_intrigue", "bromance"],
        "moods": ["cider_thrill", "deep_resonance"],
        "ending_type": "happy", "starter_pick": False,
        "creators": {
            "writers": ["최완규", "정형수"], "directors": ["이주환", "김근홍"],
            "studios": ["초록뱀미디어", "올리브나인"], "cast": ["송일국", "한혜진", "김승수", "전광렬"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_50plus", "hall_of_fame"],
        "peak_rating_pct": 51.9,
        "awards": ["백상예술대상 TV부문 대상 (2007)", "MBC 연기대상 대상 (송일국, 2006)"],
        "records": ["최고 시청률 51.9% (35주 연속 1위)", "이란·중동·동남아 시청률 80%대 한류 사극 돌풍"],
        "summary_ko": "나약했던 왕자 주몽이 시련을 딛고 고구려를 건국하는 영웅적 성장과 소서노와의 운명적 연대를 그린 국민 사극.",
        "summary_en": "From timid prince to legendary founder of Goguryeo, Jumong's epic journey became a massive hit from Korea to the Middle East.",
        "famous_line": {"ko": "다물군의 활시위를 당겨라!", "romanized": "Damulgunui hwalsiwirul danggyeora!", "en": "Draw the bows of the Damul Army!"},
        "related_slugs": ["queen-seondeok-2009", "jewel-in-the-palace-2003", "hur-jun-1999"],
        "_q_primary": "주몽 MBC 드라마 송일국 한혜진 하이라이트",
        "_q_ost": "주몽 OST 하늘이여 제발 인순이"
    },
    # ===== 2010s (4편) =====
    {
        "slug": "chuno-2010",
        "titles": {"ko": "추노", "en": "The Slave Hunters", "ja": "推奴〜チュノ〜", "zh": "推奴"},
        "era": "2010s", "year": 2010, "end_year": 2010,
        "network": ["kbs2"], "global_ott": ["wavve", "viki", "youtube_free"],
        "format": "mid_epic", "episodes": 24, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["revenge_action", "romance"], "subgenres": ["fusion_sageuk", "noir_crime"]},
        "tropes": ["class_divide", "second_chance", "bromance", "mastermind_revenge"],
        "moods": ["edge_of_seat", "deep_resonance"],
        "ending_type": "sad", "starter_pick": True,
        "creators": {
            "writers": ["천성일"], "directors": ["곽정환"],
            "studios": ["초록뱀미디어"], "cast": ["장혁", "이다해", "오지호", "성동일"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 35.9,
        "awards": ["백상예술대상 TV부문 극본상 (2010)", "KBS 연기대상 대상 (장혁, 2010)", "서울드라마어워즈 한류드라마 대상"],
        "records": ["최고 시청률 35.9%", "레드원 4K 카메라 도입으로 한국 사극 영상미 혁명"],
        "summary_ko": "양반에서 추노꾼으로 전락한 대길이 도망 노비 송태하와 옛 연인 언년을 쫓으며 신분 사회의 비극을 정면으로 그린 퓨전 액션 사극.",
        "summary_en": "A fallen nobleman turned slave hunter chases a fugitive general and his lost love across Joseon in a visually groundbreaking action sageuk.",
        "famous_line": {"ko": "언년아...", "romanized": "Eonnyeon-a...", "en": "Eon-nyeon..."},
        "related_slugs": ["kingdom-2019", "my-dearest-2023", "mr-sunshine-2018"],
        "_q_primary": "추노 KBS 드라마 장혁 오지호 하이라이트",
        "_q_ost": "추노 OST 낙인 임재범"
    },
    {
        "slug": "moon-embracing-the-sun-2012",
        "titles": {"ko": "해를 품은 달", "en": "Moon Embracing the Sun", "ja": "太陽を抱く月", "zh": "拥抱太阳的月亮"},
        "era": "2010s", "year": 2012, "end_year": 2012,
        "network": ["mbc"], "global_ott": ["netflix", "wavve", "viki"],
        "format": "miniseries", "episodes": 20, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["romance", "fantasy"], "subgenres": ["romance_sageuk", "fantasy_sageuk"]},
        "tropes": ["amnesia", "forbidden_love", "palace_intrigue", "second_chance"],
        "moods": ["heart_flutter", "tearjerker"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["진수완"], "directors": ["김도훈", "이성준"],
            "studios": ["팬엔터테인먼트"], "cast": ["김수현", "한가인", "정일우", "김유정"], "source": "novel"
        },
        "prestige_tags": ["baeksang_winner", "rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 42.2,
        "awards": ["백상예술대상 TV부문 작품상·남자최우수연기상 (김수현, 2012)", "MBC 연기대상 올해의 드라마상"],
        "records": ["최고 시청률 42.2% 국민 로맨스 사극", "아역(여진구·김유정) 신드롬"],
        "summary_ko": "기억을 잃고 무녀가 된 세자빈 연우와 그녀를 잊지 못한 조선의 왕 이훤의 애절한 궁중 판타지 로맨스.",
        "summary_en": "A Joseon king uncovers a dark palace conspiracy when he meets a shaman who looks exactly like his late first love.",
        "famous_line": {"ko": "잊어달라 하였느냐. 잊어주길 바라느냐.", "romanized": "Ijeodalla hayeonneunya.", "en": "Did you ask me to forget you?"},
        "related_slugs": ["moon-lovers-2016", "goblin-2016", "my-love-from-the-star-2013"],
        "_q_primary": "해를 품은 달 MBC 드라마 김수현 한가인 하이라이트",
        "_q_ost": "해를 품은 달 OST 시간을 거슬러 린"
    },
    {
        "slug": "reply-1997-2012",
        "titles": {"ko": "응답하라 1997", "en": "Reply 1997", "ja": "応答せよ1997", "zh": "请回答1997"},
        "era": "2010s", "year": 2012, "end_year": 2012,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 55,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "youth", "secondary": ["romance", "comedy"], "subgenres": ["retro_first_love", "high_school"]},
        "tropes": ["childhood_friends", "nostalgia_retro", "unrequited_love", "whodunit_mystery"],
        "moods": ["laugh_out_loud", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["이우정"], "directors": ["신원호"],
            "studios": ["CJ ENM"], "cast": ["정은지", "서인국", "신소율", "호야"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "hall_of_fame"],
        "peak_rating_pct": 7.5,
        "awards": ["백상예술대상 TV부문 여자신인연기상 (정은지, 2013)", "코리아드라마어워즈 베스트커플상"],
        "records": ["케이블 드라마 최초 지상파 동시간대 1위", "'응답하라' 레트로 시리즈 및 신원호·이우정 콤비의 시작"],
        "summary_ko": "1997년 부산을 배경으로 H.O.T.에 열광하던 여고생 시원와 소꿉친구들의 풋풋한 첫사랑과 '남편 찾기'를 그린 레트로 청춘 드라마.",
        "summary_en": "Set in 1997 Busan at the height of first-gen K-pop fandom, six high school friends reunite in 2012 as one couple prepares to wed.",
        "famous_line": {"ko": "만나지 마까?", "romanized": "Mannaji makka?", "en": "Should we not meet?"},
        "related_slugs": ["reply-1988-2015", "hospital-playlist-2020", "twenty-five-twenty-one-2022"],
        "_q_primary": "응답하라 1997 tvN 드라마 서인국 정은지 하이라이트",
        "_q_ost": "응답하라 1997 OST All For You 서인국 정은지"
    },
    {
        "slug": "its-okay-thats-love-2014",
        "titles": {"ko": "괜찮아, 사랑이야", "en": "It's Okay, That's Love", "ja": "大丈夫、愛だ", "zh": "没关系，是爱情啊"},
        "era": "2010s", "year": 2014, "end_year": 2014,
        "network": ["sbs"], "global_ott": ["netflix", "wavve", "viki"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["human"], "subgenres": ["melodrama", "slice_of_life"]},
        "tropes": ["cohabitation", "grief_healing", "enemies_to_lovers", "twist_ending"],
        "moods": ["warm_healing", "deep_resonance"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["노희경"], "directors": ["김규태"],
            "studios": ["지티엔터테인먼트", "CJ ENM"], "cast": ["조인성", "공효진", "성동일", "이광수", "도경수"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "hall_of_fame"],
        "peak_rating_pct": 12.9,
        "awards": ["백상예술대상 TV부문 남자신인상 노미네이트 · 에이판 스타 어워즈 대상 (조인성, 2014)"],
        "records": ["정신건강의학과와 마음의 상처를 따뜻하게 다룬 K-힐링 명작", "오키나와 로케이션 화제"],
        "summary_ko": "완벽해 보이지만 깊은 마음의 병을 숨긴 추리소설가 재열과 겉은 시크하지만 상처를 품은 정신과 의사 해수가 서로를 치유하는 힐링 로맨스.",
        "summary_en": "A charismatic mystery novelist with hidden trauma and a sharp psychiatrist living in a shared house help each other heal.",
        "famous_line": {"ko": "굿나잇, 장재열.", "romanized": "Goodnight, Jang Jae-yeol.", "en": "Goodnight, Jang Jae-yeol."},
        "related_slugs": ["my-mister-2018", "my-liberation-notes-2022", "hometown-cha-cha-cha-2021"],
        "_q_primary": "괜찮아 사랑이야 SBS 드라마 조인성 공효진 하이라이트",
        "_q_ost": "괜찮아 사랑이야 OST 최고의 행운 첸"
    },
    # ===== 2020s (6편) =====
    {
        "slug": "sweet-home-2020",
        "titles": {"ko": "스위트홈", "en": "Sweet Home", "ja": "Sweet Home －俺と世界の絶望－", "zh": "甜蜜家园"},
        "era": "2020s", "year": 2020, "end_year": 2024,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "seasonal", "episodes": 26, "avg_runtime_min": 55,
        "status": "completed", "rating": "19+",
        "genres": {"primary": "horror", "secondary": ["revenge_action", "fantasy"], "subgenres": ["zombie_creature", "disaster_survival"]},
        "tropes": ["survival_game", "found_family", "underdog_rise"],
        "moods": ["edge_of_seat", "dark_intense"],
        "ending_type": "open", "starter_pick": True,
        "creators": {
            "writers": ["홍소리", "김형민"], "directors": ["이응복", "장영우"],
            "studios": ["스튜디오드래곤", "스튜디오N"], "cast": ["송강", "이진욱", "이시영", "이도현", "고민시"], "source": "webtoon"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["아시안 아카데미 크리에이티브 어워즈 최고 남우주연상/여우조연상 (2021)"],
        "records": ["한국 시리즈 최초 미국 넷플릭스 TOP 3 진입", "글로벌 13개국 1위 달성 · 시즌 3까지 완결"],
        "summary_ko": "은둔형 외톨이 고등학생 현수가 가족을 잃고 이사 간 아파트에서 인간의 욕망이 괴물로 변하는 재난을 맞아 주민들과 사투를 벌이는 크리처 호러.",
        "summary_en": "As humans suddenly transform into savage monsters reflecting their inner desires, isolated residents of Green Home fight to survive.",
        "famous_line": {"ko": "괴물이 되지 않기 위해 싸운다.", "romanized": "Goemuri doeji anki wihae ssaunda.", "en": "We fight so we don't become monsters."},
        "related_slugs": ["all-of-us-are-dead-2022", "kingdom-2019", "squid-game-2021"],
        "_q_primary": "스위트홈 넷플릭스 공식 예고편 송강",
        "_q_ost": "스위트홈 OST Side by Side 비와이"
    },
    {
        "slug": "dp-2021",
        "titles": {"ko": "D.P.", "en": "D.P.", "ja": "D.P. －脱走兵追跡官－", "zh": "D.P：逃兵追缉令"},
        "era": "2020s", "year": 2021, "end_year": 2023,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "seasonal", "episodes": 12, "avg_runtime_min": 50,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "thriller", "secondary": ["human", "revenge_action"], "subgenres": ["military_spy", "slice_of_life"]},
        "tropes": ["bromance", "corruption_fight", "social_satire"],
        "moods": ["deep_resonance", "dark_intense"],
        "ending_type": "bittersweet", "starter_pick": True,
        "creators": {
            "writers": ["김보통", "한준희"], "directors": ["한준희"],
            "studios": ["클라이맥스 스튜디오"], "cast": ["정해인", "구교환", "김성균", "손석구"], "source": "webtoon"
        },
        "prestige_tags": ["baeksang_winner", "blue_dragon", "netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["백상예술대상 TV부문 작품상 (2022)", "청룡시리즈어워즈 최우수작품상 (2022)", "뉴욕타임스 올해의 국제 TV쇼 선정"],
        "records": ["병영 부조리 공론화를 이끈 사회고발 걸작", "시즌 1·2 모두 백상·청룡 석권"],
        "summary_ko": "군무 이탈 체포조(D.P.) 안준호와 한호열이 탈영병들을 쫓으며 미처 알지 못했던 군 내 폭력과 현실을 마주하는 묵직한 사회파 드라마.",
        "summary_en": "Two military police soldiers assigned to catch army deserters confront painful truths behind why young men flee their posts.",
        "famous_line": {"ko": "뭐라도 해야지.", "romanized": "Mworado haeyaji.", "en": "Someone has to do something."},
        "related_slugs": ["signal-2016", "stranger-2017", "squid-game-2021"],
        "_q_primary": "D.P. 넷플릭스 공식 예고편 정해인 구교환",
        "_q_ost": "D.P. OST Crazy 프라이머리 케빈오"
    },
    {
        "slug": "my-dearest-2023",
        "titles": {"ko": "연인", "en": "My Dearest", "ja": "恋人", "zh": "恋人"},
        "era": "2020s", "year": 2023, "end_year": 2023,
        "network": ["mbc"], "global_ott": ["wavve", "viki", "kocowa"],
        "format": "miniseries", "episodes": 21, "avg_runtime_min": 70,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["romance"], "subgenres": ["romance_sageuk", "authentic_sageuk"]},
        "tropes": ["forbidden_love", "second_chance", "enemies_to_lovers", "cold_lead_warm_heart"],
        "moods": ["tearjerker", "deep_resonance"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["황진영"], "directors": ["김성용", "이한준", "천수진"],
            "studios": ["MBC"], "cast": ["남궁민", "안은진", "이학주", "이다인"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "hall_of_fame"],
        "peak_rating_pct": 12.9,
        "awards": ["백상예술대상 TV부문 작품상·남자최우수연기상 (남궁민, 2024)", "MBC 연기대상 대상 (남궁민, 2023)"],
        "records": ["전란(병자호란) 속 가장 애절한 정통 멜로 사극", "백상 작품상 수상"],
        "summary_ko": "병자호란이라는 참혹한 전란 속에서 엇갈리고 다시 만나는 사내 이장현과 여인 유길채의 목숨 건 사랑과 민초들의 생명력을 그린 명작 사극.",
        "summary_en": "Amid the 1636 Qing invasion of Joseon, a mysterious man and a spirited noblewoman fight through war and captivity to reunite.",
        "famous_line": {"ko": "정말 밉군. 내 마음이.", "romanized": "Jeongmal mipgun. Nae maeumi.", "en": "I truly resent my own heart."},
        "related_slugs": ["mr-sunshine-2018", "chuno-2010", "moon-lovers-2016"],
        "_q_primary": "연인 MBC 드라마 남궁민 안은진 하이라이트",
        "_q_ost": "연인 OST 다만 마음으로만 안은진"
    },
    {
        "slug": "the-good-bad-mother-2023",
        "titles": {"ko": "나쁜엄마", "en": "The Good Bad Mother", "ja": "良くも、悪くも、だって母親", "zh": "坏妈妈"},
        "era": "2020s", "year": 2023, "end_year": 2023,
        "network": ["jtbc"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 14, "avg_runtime_min": 70,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "human", "secondary": ["comedy", "revenge_action"], "subgenres": ["family_human", "rural_healing"]},
        "tropes": ["amnesia", "rural_village", "mastermind_revenge", "grief_healing"],
        "moods": ["warm_healing", "tearjerker"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["배세영"], "directors": ["심나연"],
            "studios": ["드라마하우스스튜디오", "SLL"], "cast": ["라미란", "이도현", "안은진", "유인수"], "source": "original"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": 12.0,
        "awards": ["JTBC 수목드라마 역대 최고 시청률 12.0% 경신"],
        "records": ["넷플릭스 글로벌 비영어권 TV TOP 10 장기 흥행", "라미란·이도현 모자 연기 극찬"],
        "summary_ko": "자식을 위해 악착같이 나쁜 엄마가 될 수밖에 없었던 영순과, 사고로 일곱 살 어린아이가 되어버린 검사 아들 강호의 눈물겨운 화해와 복수.",
        "summary_en": "After a tragic accident leaves an ambitious prosecutor with the mind of a seven-year-old, he returns home to rebuild life with his tough mother.",
        "famous_line": {"ko": "미안해, 엄마가 잘못했어.", "romanized": "Mianhae, eommaga jalmothaesseo.", "en": "I'm sorry, Mom was wrong."},
        "related_slugs": ["when-life-gives-you-tangerines-2025", "hometown-cha-cha-cha-2021", "reply-1988-2015"],
        "_q_primary": "나쁜엄마 JTBC 공식 예고편 라미란 이도현",
        "_q_ost": "나쁜엄마 OST 다시 사랑할 수 있게 양다일"
    },
    {
        "slug": "marry-my-husband-2024",
        "titles": {"ko": "내 남편과 결혼해줘", "en": "Marry My Husband", "ja": "私の夫と結婚して", "zh": "请和我的老公结婚"},
        "era": "2020s", "year": 2024, "end_year": 2024,
        "network": ["tvn"], "global_ott": ["prime", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "revenge_action", "secondary": ["romance", "fantasy"], "subgenres": ["cider_revenge", "time_slip"]},
        "tropes": ["regression_rebirth", "mastermind_revenge", "corporate_office", "cold_lead_warm_heart"],
        "moods": ["cider_thrill", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["신유담"], "directors": ["박원국", "한진선"],
            "studios": ["스튜디오드래곤", "DK E&M"], "cast": ["박민영", "나인우", "이이경", "송하윤"], "source": "webnovel"
        },
        "prestige_tags": ["rating_20plus"],
        "peak_rating_pct": 12.0,
        "awards": ["아마존 프라임 비디오 글로벌 TV쇼 1위 (한국 드라마 최초)"],
        "records": ["Prime Video 글로벌 112개국 TOP 10 · 주간 1위", "회귀 사이다 복수극 글로벌 흥행"],
        "summary_ko": "절친과 남편의 배신으로 비참하게 살해당한 강지원이 10년 전으로 회귀해 자신의 끔찍한 운명을 절친에게 되돌려주는 통쾌한 인생 2회차 복수극.",
        "summary_en": "Murdered after catching her husband and best friend together, a woman wakes up ten years in the past and plots to hand them her fate.",
        "famous_line": {"ko": "내가 버린 쓰레기는 네가 주워 가.", "romanized": "Naega beorin sseuregineun nega juwo ga.", "en": "Pick up the trash I threw away."},
        "related_slugs": ["the-glory-2022", "reborn-rich-2022", "vincenzo-2021"],
        "_q_primary": "내 남편과 결혼해줘 tvN 예고편 박민영 나인우",
        "_q_ost": "내 남편과 결혼해줘 OST 연극 빈센트블루"
    },
    {
        "slug": "the-trauma-code-2025",
        "titles": {"ko": "중증외상센터", "en": "The Trauma Code: Heroes on Call", "ja": "トラウマコード", "zh": "重症外伤中心"},
        "era": "2020s", "year": 2025, "end_year": 2025,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "short_series", "episodes": 8, "avg_runtime_min": 50,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "professional", "secondary": ["comedy", "revenge_action"], "subgenres": ["medical", "cider_revenge"]},
        "tropes": ["hospital_er", "mentor_mentee", "underdog_rise", "bromance"],
        "moods": ["cider_thrill", "edge_of_seat"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["최태강"], "directors": ["이도윤"],
            "studios": ["스튜디오N", "메이스엔터테인먼트"], "cast": ["주지훈", "추영우", "하영", "윤경호"], "source": "webnovel"
        },
        "prestige_tags": ["netflix_top10", "baeksang_winner"],
        "peak_rating_pct": None,
        "awards": ["백상예술대상 방송부문 남자최우수연기상 (주지훈, 2025)", "청룡시리즈어워즈 최우수작품상·남우주연상 (2025)"],
        "records": ["넷플릭스 글로벌 비영어권 TV 1위", "2025년 상반기 최고 화제 메디컬 사이다 히트작"],
        "summary_ko": "전장을 누비던 천재 외상외과 전문의 백강혁이 유명무실한 대학병원 중증외상팀에 부임해 팀원들과 환자를 살려내는 통쾌한 메디컬 히어로물.",
        "summary_en": "A brilliant trauma surgeon honed in war zones takes over a struggling university trauma center, turning underdogs into life-saving heroes.",
        "famous_line": {"ko": "닥쳐! 환자부터 살리고 얘기해!", "romanized": "Dakchyeo! Hwanjabuteo salligo yaegihae!", "en": "Shut up and save the patient first!"},
        "related_slugs": ["hospital-playlist-2020", "kingdom-2019", "extraordinary-attorney-woo-2022"],
        "_q_primary": "중증외상센터 넷플릭스 공식 예고편 주지훈",
        "_q_ost": "중증외상센터 OST 메인 테마"
    },
]


def decade_file(era: str) -> Path:
    return DRAMAS_DIR / f"{era}.json"


def main():
    aliases = load_official_aliases()
    existing_by_file = {}
    existing_slugs = set()
    for p in sorted(DRAMAS_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        existing_by_file[p.name] = data
        for d in data:
            existing_slugs.add(d["slug"])

    to_add = [d for d in NEW_15_DRAMAS if d["slug"] not in existing_slugs]
    print(f"기존 {len(existing_slugs)}편 확인 / 신규 추가 대상 {len(to_add)}편 유튜브 검색 시작...", flush=True)

    tasks = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for d in to_add:
            slug = d["slug"]
            tasks[ex.submit(search_best_video, d["_q_primary"], aliases, 6)] = (slug, "primary")
            tasks[ex.submit(search_best_video, d["_q_ost"], aliases, 6)] = (slug, "ost")

        yt_map = {d["slug"]: {} for d in to_add}
        for f in as_completed(tasks):
            slug, slot = tasks[f]
            res = f.result()
            if res:
                yt_map[slug][slot] = res
                print(f"  [YT OK] {slug} ({slot}): {res['id']} | {res['channel']}", flush=True)
            else:
                print(f"  [YT MISS] {slug} ({slot})", flush=True)

    added_cnt = 0
    for d in to_add:
        slug = d["slug"]
        yt = yt_map.get(slug, {})
        if not yt.get("primary"):
            raise RuntimeError(f"{slug}의 primary 유튜브 영상을 찾지 못했습니다.")
        clean = {k: v for k, v in d.items() if not k.startswith("_q_")}
        clean["youtube"] = yt
        fname = f"{d['era']}.json"
        existing_by_file.setdefault(fname, []).append(clean)
        added_cnt += 1

    for fname, items in existing_by_file.items():
        (DRAMAS_DIR / fname).write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"완료: +{added_cnt}편 추가 (총 {len(existing_slugs) + added_cnt}편)")


if __name__ == "__main__":
    main()

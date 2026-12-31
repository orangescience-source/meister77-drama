#!/usr/bin/env python3
"""정밀 9블록 작품 30편 → 50편(+20편) 확장 및 공식 유튜브 ID(primary+ost) 수집·oEmbed 검증."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAMAS_DIR = ROOT / "data" / "dramas"
sys.path.insert(0, str(ROOT / "scripts"))

from find_youtube import load_official_aliases, search_best_video  # noqa: E402

NEW_20_DRAMAS = [
    # ===== 2000s (3편) =====
    {
        "slug": "all-in-2003",
        "titles": {"ko": "올인", "en": "All In", "ja": "オールイン 運命の愛", "zh": "洛城生死恋"},
        "era": "2000s", "year": 2003, "end_year": 2003,
        "network": ["sbs"], "global_ott": ["wavve", "youtube_free"],
        "format": "mid_epic", "episodes": 24, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["revenge_action"], "subgenres": ["melodrama", "noir_crime"]},
        "tropes": ["underdog_rise", "second_chance", "love_triangle", "mastermind_revenge"],
        "moods": ["deep_resonance", "edge_of_seat"],
        "ending_type": "happy", "starter_pick": False,
        "creators": {
            "writers": ["최완규"], "directors": ["유철용"],
            "studios": ["초록뱀미디어", "SBS 프로덕션"],
            "cast": ["이병헌", "송혜교", "지성", "박솔미"], "source": "true_story"
        },
        "prestige_tags": ["baeksang_winner", "rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 47.7,
        "awards": ["백상예술대상 TV부문 남자최우수연기상 (이병헌, 2003)", "SBS 연기대상 대상 (이병헌, 2003)", "한국방송대상 작품상"],
        "records": ["최고 시청률 47.7% 기록", "제주 섭지코지 한류 성지 열풍"],
        "summary_ko": "불우한 어린 시절을 딛고 세계적 프로 갬블러로 거듭난 김인하와 첫사랑 민수연의 운명적 사랑과 승부를 그린 대서사 멜로.",
        "summary_en": "Based on a real pro gambler's life, Kim In-ha rises from street brawls to the high-stakes tables of Las Vegas while fighting for his first love.",
        "famous_line": {"ko": "내가 가진 모든 걸 걸겠어. 내 전부를.", "romanized": "Naega gajin modeun geol geolgesseo.", "en": "I'm putting everything I have on the line."},
        "related_slugs": ["sandglass-1995", "autumn-in-my-heart-2000", "iris-2009"],
        "_q_primary": "올인 SBS 드라마 하이라이트 이병헌 송혜교",
        "_q_ost": "올인 OST 처음 그날처럼 박용하"
    },
    {
        "slug": "full-house-2004",
        "titles": {"ko": "풀하우스", "en": "Full House", "ja": "フルハウス", "zh": "浪漫满屋"},
        "era": "2000s", "year": 2004, "end_year": 2004,
        "network": ["kbs2"], "global_ott": ["wavve", "viki", "youtube_free"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["comedy"], "subgenres": ["romcom"]},
        "tropes": ["contract_romance", "cohabitation", "enemies_to_lovers", "marriage_first"],
        "moods": ["laugh_out_loud", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["민효정"], "directors": ["표민수"],
            "studios": ["김종학프로덕션"],
            "cast": ["송혜교", "비", "한은정", "김성수"], "source": "novel"
        },
        "prestige_tags": ["rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 40.2,
        "awards": ["KBS 연기대상 최우수연기상·인기상·베스트커플상 (2004)"],
        "records": ["최고 시청률 40.2%", "태국·필리핀·중국 등 다수 국가 공식 리메이크된 K-로코 원조"],
        "summary_ko": "집을 사기 당한 순수한 작가 지은과 톱스타 영재가 한 지붕 아래 계약결혼을 시작하며 벌어지는 유쾌한 동거 로맨스.",
        "summary_en": "Swindled out of her beloved home, an aspiring writer enters a contract marriage with the superstar actor who bought it.",
        "famous_line": {"ko": "곰 세 마리가 한 집에 있어!", "romanized": "Gom se mariga han jibe isseo!", "en": "Three bears live in one house!"},
        "related_slugs": ["my-lovely-sam-soon-2005", "coffee-prince-2007", "boys-over-flowers-2009"],
        "_q_primary": "풀하우스 KBS 드라마 하이라이트 송혜교 비",
        "_q_ost": "풀하우스 OST 운명 Why"
    },
    {
        "slug": "iris-2009",
        "titles": {"ko": "아이리스", "en": "IRIS", "ja": "IRIS-アイリス-", "zh": "IRIS"},
        "era": "2000s", "year": 2009, "end_year": 2009,
        "network": ["kbs2"], "global_ott": ["wavve", "youtube_free"],
        "format": "miniseries", "episodes": 20, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "revenge_action", "secondary": ["thriller", "romance"], "subgenres": ["military_spy", "noir_crime"]},
        "tropes": ["hidden_identity", "mastermind_revenge", "north_south_korea", "forbidden_love"],
        "moods": ["edge_of_seat", "dark_intense"],
        "ending_type": "sad", "starter_pick": False,
        "creators": {
            "writers": ["김현준", "조규원", "김재은"], "directors": ["김규태", "양윤호"],
            "studios": ["태원엔터테인먼트"],
            "cast": ["이병헌", "김태희", "정준호", "김소연"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 39.9,
        "awards": ["백상예술대상 TV부문 작품상·남자최우수연기상 (이병헌, 2010)", "도쿄 드라마 어워즈 해외작품 특별상 (2010)"],
        "records": ["최고 시청률 39.9%", "한국 첩보 블록버스터 드라마의 신호탄"],
        "summary_ko": "국가안전국(NSS) 특수요원들이 비밀 조직 아이리스의 음모와 배신 속에서 펼치는 초대형 첩보 액션 멜로.",
        "summary_en": "Elite intelligence agents uncover a shadowy global conspiracy called IRIS that threatens peace on the Korean peninsula.",
        "famous_line": {"ko": "사탕 키스, 기억해?", "romanized": "Satang kiseu, gieokhae?", "en": "Remember the candy kiss?"},
        "related_slugs": ["sandglass-1995", "all-in-2003", "descendants-of-the-sun-2016"],
        "_q_primary": "아이리스 KBS 드라마 하이라이트 이병헌 김태희",
        "_q_ost": "아이리스 OST 잊지 말아요 백지영"
    },

    # ===== 2010s (8편) =====
    {
        "slug": "descendants-of-the-sun-2016",
        "titles": {"ko": "태양의 후예", "en": "Descendants of the Sun", "ja": "太陽の末裔", "zh": "太阳的后裔"},
        "era": "2010s", "year": 2016, "end_year": 2016,
        "network": ["kbs2"], "global_ott": ["netflix", "viki", "wavve"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["professional", "revenge_action"], "subgenres": ["military_spy", "medical", "melodrama"]},
        "tropes": ["second_chance", "forbidden_love", "hospital_er", "found_family"],
        "moods": ["heart_flutter", "edge_of_seat"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["김은숙", "김원석"], "directors": ["이응복", "백상훈"],
            "studios": ["NEW", "바른손"],
            "cast": ["송중기", "송혜교", "진구", "김지원"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "rating_30plus", "hall_of_fame"],
        "peak_rating_pct": 38.8,
        "awards": ["백상예술대상 TV부문 대상 (2016)", "KBS 연기대상 대상 (송중기·송혜교)", "한국방송대상 작품상"],
        "records": ["최고 시청률 38.8%", "중국 아이치이 누적 20억 뷰+ · 전 세계 32개국 수출 신드롬"],
        "summary_ko": "낯선 재난 지역 우르크에 파병된 특전사 대위 유시진과 의료봉사단 외과의사 강모연이 생사의 기로에서 키워가는 기적 같은 사랑.",
        "summary_en": "An elite special-forces captain and a principled surgeon fall in love amid earthquakes and crises in a distant peacekeeping zone.",
        "famous_line": {"ko": "사과할까요, 고백할까요?", "romanized": "Sagwahalkkayo, gobaekhalkkayo?", "en": "Should I apologize, or should I confess?"},
        "related_slugs": ["goblin-2016", "crash-landing-on-you-2019", "mr-sunshine-2018"],
        "_q_primary": "태양의 후예 KBS 공식 하이라이트 송중기 송혜교",
        "_q_ost": "태양의 후예 OST Always 윤미래"
    },
    {
        "slug": "moon-lovers-2016",
        "titles": {"ko": "달의 연인 - 보보경심 려", "en": "Moon Lovers: Scarlet Heart Ryeo", "ja": "麗＜レイ＞〜花萌ゆる8人の皇子たち〜", "zh": "步步惊心：丽"},
        "era": "2010s", "year": 2016, "end_year": 2016,
        "network": ["sbs"], "global_ott": ["viki", "wavve"],
        "format": "miniseries", "episodes": 20, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["romance", "fantasy"], "subgenres": ["romance_sageuk", "time_slip", "melodrama"]},
        "tropes": ["time_travel", "palace_intrigue", "love_triangle", "forbidden_love"],
        "moods": ["tearjerker", "heart_flutter"],
        "ending_type": "sad", "starter_pick": True,
        "creators": {
            "writers": ["조윤영"], "directors": ["김규태"],
            "studios": ["바람이분다", "NBC유니버설"],
            "cast": ["이준기", "아이유", "강하늘", "홍종현"], "source": "remake"
        },
        "prestige_tags": ["hall_of_fame"],
        "peak_rating_pct": 11.3,
        "awards": ["SBS 연기대상 베스트커플상·10대스타상 (이준기·아이유, 2016)"],
        "records": ["해외 팬덤 시즌2 청원 최다 기록", "글로벌 누적 스트리밍 수억 뷰 기록"],
        "summary_ko": "개기일식 날 21세기에서 고려 황실로 타임슬립한 해수가 차가운 4황자 왕소와 비극적 권력 다툼 속에서 펼치는 애절한 궁중 로맨스.",
        "summary_en": "Swept back in time during a solar eclipse to the Goryeo dynasty, a modern woman is caught between royal brothers and a fierce throne struggle.",
        "famous_line": {"ko": "너와 나의 세계가 같지 않다면 내가 너를 찾아가겠어.", "romanized": "Naega neoreul chajagagesseo.", "en": "If our worlds are different, I will come find you."},
        "related_slugs": ["goblin-2016", "hotel-del-luna-2019", "my-mister-2018"],
        "_q_primary": "달의 연인 보보경심 려 SBS 하이라이트 이준기 아이유",
        "_q_ost": "달의 연인 보보경심 려 OST 너를 위해 첸 백현 시우민"
    },
    {
        "slug": "weightlifting-fairy-kim-bok-joo-2016",
        "titles": {"ko": "역도요정 김복주", "en": "Weightlifting Fairy Kim Bok-joo", "ja": "恋のゴールドメダル〜僕が恋したキム・ボクジュ〜", "zh": "举重妖精金福珠"},
        "era": "2010s", "year": 2016, "end_year": 2017,
        "network": ["mbc"], "global_ott": ["netflix", "viki", "wavve"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "youth", "secondary": ["romance", "comedy"], "subgenres": ["campus", "youth_romance", "sports"]},
        "tropes": ["childhood_friends", "enemies_to_lovers", "underdog_rise", "food_comfort"],
        "moods": ["heart_flutter", "laugh_out_loud"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["양희승", "김수진"], "directors": ["오현종"],
            "studios": ["초록뱀미디어"],
            "cast": ["이성경", "남주혁", "경수진", "이재윤"], "source": "original"
        },
        "prestige_tags": ["hall_of_fame"],
        "peak_rating_pct": 5.4,
        "awards": ["MBC 연기대상 미니시리즈 우수연기상 (이성경)·신인상 (남주혁, 2016)"],
        "records": ["국내 시청률 대비 글로벌 OTT·유튜브 역주행 1위 청춘 로코", "'메시 좋아하세요?' 글로벌 밈 탄생"],
        "summary_ko": "바벨만 들던 스물한 살 역도선수 김복주에게 닥친 폭풍 같은 첫사랑과, 체대 청춘들의 풋풋하고 건강한 성장기를 그린 힐링 캠퍼스 로코.",
        "summary_en": "A dedicated college weightlifter experiences her chaotic first love alongside a teasing swimmer in Korea's most beloved feel-good campus rom-com.",
        "famous_line": {"ko": "메시 좋아하세요?", "romanized": "Messi joahaseyo?", "en": "Do you like Messi?"},
        "related_slugs": ["strong-woman-do-bong-soon-2017", "twenty-five-twenty-one-2022", "lovely-runner-2024"],
        "_q_primary": "역도요정 김복주 MBC 하이라이트 이성경 남주혁",
        "_q_ost": "역도요정 김복주 OST 꿈꾼다 한희정"
    },
    {
        "slug": "strong-woman-do-bong-soon-2017",
        "titles": {"ko": "힘쎈여자 도봉순", "en": "Strong Woman Do Bong-soon", "ja": "力の強い女 ト・ボンスン", "zh": "大力女子都奉顺"},
        "era": "2010s", "year": 2017, "end_year": 2017,
        "network": ["jtbc"], "global_ott": ["netflix", "viki", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "comedy", "secondary": ["romance", "fantasy"], "subgenres": ["romcom", "superpower"]},
        "tropes": ["hidden_identity", "boss" if False else "corporate_office", "love_triangle", "unrequited_love"],
        "moods": ["laugh_out_loud", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["백미경"], "directors": ["이형민"],
            "studios": ["JS픽쳐스", "드라마하우스"],
            "cast": ["박보영", "박형식", "지수"], "source": "original"
        },
        "prestige_tags": ["hall_of_fame"],
        "peak_rating_pct": 9.7,
        "awards": ["서울드라마어워즈 한류드라마 여자연기자상 (박보영, 2017)"],
        "records": ["방영 당시 JTBC 역대 드라마 최고 시청률 경신(9.7%)", "박보영·박형식 '멍뭉커플' 글로벌 열풍"],
        "summary_ko": "선천적으로 어마어마한 괴력을 타고난 도봉순이 엉뚱한 게임회사 CEO 안민혁의 경호원이 되며 벌어지는 유쾌한 판타지 로코.",
        "summary_en": "Born with superhuman strength, tiny Do Bong-soon becomes bodyguard to an eccentric gaming CEO while catching a neighborhood kidnapper.",
        "famous_line": {"ko": "땅콩처럼 작은 게 내 마음속엔 꽉 찼네.", "romanized": "Ttangkoncheoreom jageun ge nae maeumsogen kkwak channe.", "en": "Someone as tiny as a peanut has completely filled my heart."},
        "related_slugs": ["weightlifting-fairy-kim-bok-joo-2016", "secretary-kim-2018", "business-proposal-2022"],
        "_q_primary": "힘쎈여자 도봉순 JTBC 하이라이트 박보영 박형식",
        "_q_ost": "힘쎈여자 도봉순 OST 그대란 정원 정은지"
    },
    {
        "slug": "stranger-2017",
        "titles": {"ko": "비밀의 숲", "en": "Stranger", "ja": "秘密の森〜深い闇の向こうに〜", "zh": "秘密森林"},
        "era": "2010s", "year": 2017, "end_year": 2020,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "seasonal", "episodes": 32, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "thriller", "secondary": ["professional"], "subgenres": ["legal_crime", "detective", "psychological"]},
        "tropes": ["corruption_fight", "whodunit_mystery", "cold_lead_warm_heart", "courtroom"],
        "moods": ["edge_of_seat", "deep_resonance"],
        "ending_type": "open", "starter_pick": True,
        "creators": {
            "writers": ["이수연"], "directors": ["안길호", "박현석"],
            "studios": ["시그널엔터테인먼트", "아이오케이미디어", "스튜디오드래곤"],
            "cast": ["조승우", "배두나", "이준혁", "유재명"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "emmy_global", "hall_of_fame"],
        "peak_rating_pct": 9.4,
        "awards": ["백상예술대상 TV부문 대상·극본상·남자최우수연기상(조승우) 3관왕 (2018)", "뉴욕타임스 선정 '2017 최고의 인터내셔널 TV쇼 Top 10'"],
        "records": ["뉴욕타임스 베스트 인터내셔널 TV쇼 선정", "한국 웰메이드 검찰 수사물의 절대 기준"],
        "summary_ko": "감정을 느끼지 못하는 외톨이 검사 황시목과 정의로운 형사 한여진이 검찰 스폰서 살인사건과 거대 부패 카르텔의 실체를 파헤치는 치밀한 추적극.",
        "summary_en": "An emotionless prosecutor teams up with a warm-hearted detective to unravel a murder tied to deep institutional corruption.",
        "famous_line": {"ko": "침묵하는 자가 공범이다.", "romanized": "Chimmukhaneun jaga gongbeomida.", "en": "Those who stay silent are accomplices."},
        "related_slugs": ["signal-2016", "my-mister-2018", "vincenzo-2021"],
        "_q_primary": "비밀의 숲 tvN 공식 하이라이트 조승우 배두나",
        "_q_ost": "비밀의 숲 OST 끝없이 윤도현"
    },
    {
        "slug": "mr-sunshine-2018",
        "titles": {"ko": "미스터 션샤인", "en": "Mr. Sunshine", "ja": "ミスター・サンシャイン", "zh": "阳光先生"},
        "era": "2010s", "year": 2018, "end_year": 2018,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "mid_epic", "episodes": 24, "avg_runtime_min": 75,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "sageuk", "secondary": ["romance", "revenge_action"], "subgenres": ["modern_history", "melodrama"]},
        "tropes": ["forbidden_love", "class_divide", "love_triangle", "mastermind_revenge"],
        "moods": ["deep_resonance", "tearjerker"],
        "ending_type": "sad", "starter_pick": True,
        "creators": {
            "writers": ["김은숙"], "directors": ["이응복"],
            "studios": ["화앤담픽쳐스", "스튜디오드래곤"],
            "cast": ["이병헌", "김태리", "유연석", "김민정", "변요한"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 18.1,
        "awards": ["백상예술대상 TV부문 남자최우수연기상 (이병헌, 2019)", "아시아태평양 스타어워즈 대상 (이병헌) · 올해의 드라마상"],
        "records": ["tvN 역대 최고 시청률 최상위권(18.1%)", "전 세계 영화급 미장센으로 극찬받은 구한말 의병 대서사"],
        "summary_ko": "신미양요 때 군함에 승선해 미국으로 건너간 노비 출신 미 해병대 장교 유진 초이가 조선으로 돌아와 사대부 애기씨 고애신과 조국의 독립을 마주하는 대서사.",
        "summary_en": "Returning to late-Joseon Korea as a US Marine officer, a former slave meets a noblewoman secretly fighting as a freedom sniper.",
        "famous_line": {"ko": "합시다, 러브. 나랑 같이.", "romanized": "Hapsida, reobeu. Narang gachi.", "en": "Let's do 'love.' Together with me."},
        "related_slugs": ["goblin-2016", "twenty-five-twenty-one-2022", "sandglass-1995"],
        "_q_primary": "미스터 션샤인 tvN 공식 하이라이트 이병헌 김태리",
        "_q_ost": "미스터 션샤인 OST 그날 박효신"
    },
    {
        "slug": "secretary-kim-2018",
        "titles": {"ko": "김비서가 왜 그럴까", "en": "What's Wrong with Secretary Kim", "ja": "キム秘書はいったい、なぜ？", "zh": "金秘书为何那样"},
        "era": "2010s", "year": 2018, "end_year": 2018,
        "network": ["tvn"], "global_ott": ["netflix", "viki", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["comedy"], "subgenres": ["office_romance", "romcom"]},
        "tropes": ["corporate_office", "chaebol", "childhood_friends", "cold_lead_warm_heart"],
        "moods": ["heart_flutter", "laugh_out_loud"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["백선우", "최보림"], "directors": ["박준화"],
            "studios": ["본팩토리", "스튜디오드래곤"],
            "cast": ["박서준", "박민영", "이태환"], "source": "webnovel"
        },
        "prestige_tags": ["hall_of_fame"],
        "peak_rating_pct": 8.7,
        "awards": ["아시아태평양 스타어워즈 중편드라마 남자최우수연기상 (박서준)", "코리아드라마어워즈 여자우수연기상 (박민영)"],
        "records": ["유튜브 클립 누적 조회수 수억 뷰 오피스 로코 교과서", "필리핀 등 해외 리메이크"],
        "summary_ko": "재력·얼굴·수완을 모두 갖춘 나르시시스트 부회장 이영준과 그를 9년간 완벽히 보좌해온 비서계 레전드 김미소의 갑작스러운 퇴사 밀당 로맨스.",
        "summary_en": "A narcissistic vice-chairman panics when his flawless secretary of nine years suddenly hands in her resignation.",
        "famous_line": {"ko": "내가 영준이니까. 완벽한 이영준이니까.", "romanized": "Wabyeokhan Lee Young-jun-inikka.", "en": "Because I am Lee Young-joon. Perfection himself."},
        "related_slugs": ["business-proposal-2022", "strong-woman-do-bong-soon-2017", "itaewon-class-2020"],
        "_q_primary": "김비서가 왜 그럴까 tvN 공식 하이라이트 박서준 박민영",
        "_q_ost": "김비서가 왜 그럴까 OST Love Virus 기현 설아"
    },
    {
        "slug": "hotel-del-luna-2019",
        "titles": {"ko": "호텔 델루나", "en": "Hotel Del Luna", "ja": "ホテルデルーナ〜月明かりの恋人〜", "zh": "德鲁纳酒店"},
        "era": "2010s", "year": 2019, "end_year": 2019,
        "network": ["tvn"], "global_ott": ["netflix", "viki", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 75,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "fantasy", "secondary": ["romance", "horror"], "subgenres": ["mythology_afterlife", "melodrama"]},
        "tropes": ["regression_rebirth", "grief_healing", "cold_lead_warm_heart", "enemies_to_lovers"],
        "moods": ["heart_flutter", "tearjerker"],
        "ending_type": "bittersweet", "starter_pick": True,
        "creators": {
            "writers": ["홍정은", "홍미란"], "directors": ["오충환"],
            "studios": ["지티스트", "스튜디오드래곤"],
            "cast": ["아이유", "여진구", "신정근", "배해선"], "source": "original"
        },
        "prestige_tags": ["hall_of_fame"],
        "peak_rating_pct": 12.0,
        "awards": ["멜론뮤직어워드 베스트 OST상 (거미)", "코리아드라마어워즈 작품상 노미네이트"],
        "records": ["2019년 tvN 최고 시청률 1위(12.0%)", "OST 6곡 이상 음원 차트 1위 올킬 기록"],
        "summary_ko": "엘리트 호텔리어 구찬성이 천 년의 세월을 갇혀 살던 까칠하고 아름다운 사장 장만월의 귀신 전용 호텔 '델루나'를 운영하며 겪는 판타지 로맨스.",
        "summary_en": "An elite hotelier becomes manager of a mystical Seoul hotel exclusively serving lingering ghosts and its fiercely stylish millennia-old owner.",
        "famous_line": {"ko": "사라져야 할 것들은 사라져야 해. 그래야 다음이 오는 거야.", "romanized": "Geuraeya daeumi oneun geoya.", "en": "What must fade away has to go, so the next chapter can arrive."},
        "related_slugs": ["goblin-2016", "my-mister-2018", "alchemy-of-souls-2022"],
        "_q_primary": "호텔 델루나 tvN 공식 하이라이트 아이유 여진구",
        "_q_ost": "호텔 델루나 OST 기억해줘요 내 모든 날과 그때를 거미"
    },

    # ===== 2020s (9편) =====
    {
        "slug": "itaewon-class-2020",
        "titles": {"ko": "이태원 클라쓰", "en": "Itaewon Class", "ja": "梨泰院クラス", "zh": "梨泰院Class"},
        "era": "2020s", "year": 2020, "end_year": 2020,
        "network": ["jtbc"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 70,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "revenge_action", "secondary": ["human", "professional"], "subgenres": ["cider_revenge", "coming_of_age"]},
        "tropes": ["underdog_rise", "mastermind_revenge", "found_family", "love_triangle"],
        "moods": ["cider_thrill", "deep_resonance"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["광진"], "directors": ["김성윤"],
            "studios": ["쇼박스", "지음"],
            "cast": ["박서준", "김다미", "유재명", "권나라"], "source": "webtoon"
        },
        "prestige_tags": ["baeksang_winner", "netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 16.5,
        "awards": ["백상예술대상 TV부문 여자신인연기상 (김다미, 2020)", "아시안 텔레비전 어워즈 최우수 드라마상"],
        "records": ["일본 넷플릭스 장기 1위 & 일본판 '롯폰기 클라쓰' 리메이크", "JTBC 역대 시청률 최상위권(16.5%)"],
        "summary_ko": "불합리한 세상과 거대 외식 기업에 맞서 이태원 작은 포차 '단밤'에서 시작해 소신과 패기로 역전 드라마를 써 내려가는 청춘들의 통쾌한 반란.",
        "summary_en": "An ex-convict and his misfit crew open a street bar in Itaewon, vowing to topple the food conglomerate that ruined his family.",
        "famous_line": {"ko": "소신 있게, 꺾이지 마. 내 가치는 내가 정해.", "romanized": "Nae gachineun naega jeonghae.", "en": "Stick to your convictions. I decide my own worth."},
        "related_slugs": ["misaeng-2014", "reborn-rich-2022", "vincenzo-2021"],
        "_q_primary": "이태원 클라쓰 JTBC 공식 하이라이트 박서준 김다미",
        "_q_ost": "이태원 클라쓰 OST 시작 가호"
    },
    {
        "slug": "vincenzo-2021",
        "titles": {"ko": "빈센조", "en": "Vincenzo", "ja": "ヴィンチェンツォ", "zh": "文森佐"},
        "era": "2020s", "year": 2021, "end_year": 2021,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 20, "avg_runtime_min": 80,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "revenge_action", "secondary": ["comedy", "thriller"], "subgenres": ["cider_revenge", "black_comedy", "legal_crime"]},
        "tropes": ["mastermind_revenge", "corruption_fight", "found_family", "courtroom"],
        "moods": ["cider_thrill", "laugh_out_loud"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["박재범"], "directors": ["김희원"],
            "studios": ["로고스필름", "스튜디오드래곤"],
            "cast": ["송중기", "전여빈", "옥택연", "김여진"], "source": "original"
        },
        "prestige_tags": ["netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 14.6,
        "awards": ["서울드라마어워즈 한류드라마 최우수작품상·남자연기자상 (송중기, 2021)"],
        "records": ["넷플릭스 글로벌 TV TOP 10 장기 흥행", "한국형 다크히어로 법정 복수극의 대표작"],
        "summary_ko": "이탈리아 마피아 변호사 빈센조 까사노가 한국 금가프라자 사람들과 손잡고 법으로 처단할 수 없는 악덕 재벌을 마피아 방식으로 응징하는 블랙코미디.",
        "summary_en": "An Italian mafia consigliere returns to Korea and teams up with a fiery lawyer to deliver ruthless justice against a corrupt conglomerate.",
        "famous_line": {"ko": "악은 악으로 처단한다.", "romanized": "Ageun ageuro cheodanhanda.", "en": "Evil is punished by evil."},
        "related_slugs": ["the-glory-2022", "itaewon-class-2020", "reborn-rich-2022"],
        "_q_primary": "빈센조 tvN 공식 하이라이트 송중기 전여빈",
        "_q_ost": "빈센조 OST Adrenaline 알리아"
    },
    {
        "slug": "hometown-cha-cha-cha-2021",
        "titles": {"ko": "갯마을 차차차", "en": "Hometown Cha-Cha-Cha", "ja": "海街チャチャチャ", "zh": "海岸村恰恰恰"},
        "era": "2020s", "year": 2021, "end_year": 2021,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 75,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["human", "comedy"], "subgenres": ["romcom", "rural_healing"]},
        "tropes": ["rural_village", "enemies_to_lovers", "grief_healing", "neighborhood_bond"],
        "moods": ["warm_healing", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["신하은"], "directors": ["유제원"],
            "studios": ["지티스트", "스튜디오드래곤"],
            "cast": ["신민아", "김선호", "이상이"], "source": "remake"
        },
        "prestige_tags": ["netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 12.7,
        "awards": ["에이판 스타 어워즈 인기상·글로벌 스타상", "포브스(Forbes) 선정 2021 최고의 한국 드라마"],
        "records": ["넷플릭스 글로벌 비영어 TV 16주 연속 TOP 10 대기록", "포항 촬영지 글로벌 관광 성지화"],
        "summary_ko": "현실주의 치과의사 윤혜진과 바닷마을 공진의 만능 백수 홍반장이 짭짤한 바다 내음과 정겨운 이웃들 속에서 서로의 상처를 보듬어가는 힐링 로맨스.",
        "summary_en": "A big-city dentist opens a clinic in a seaside village and clashes—then falls—for the town's charming jack-of-all-trades.",
        "famous_line": {"ko": "인생이 꼭 공평하진 않지만, 그래도 살 만한 날들이 분명히 와요.", "romanized": "Sal manhan naldeuri bunmyeonghi wayo.", "en": "Life isn't always fair, yet days worth living surely come."},
        "related_slugs": ["when-life-gives-you-tangerines-2025", "hospital-playlist-2020", "reply-1988-2015"],
        "_q_primary": "갯마을 차차차 tvN 공식 하이라이트 신민아 김선호",
        "_q_ost": "갯마을 차차차 OST 로맨틱 선데이 카더가든"
    },
    {
        "slug": "all-of-us-are-dead-2022",
        "titles": {"ko": "지금 우리 학교는", "en": "All of Us Are Dead", "ja": "今、私たちの学校は…", "zh": "僵尸校园"},
        "era": "2020s", "year": 2022, "end_year": 2022,
        "network": ["netflix"], "global_ott": ["netflix"],
        "format": "seasonal", "episodes": 12, "avg_runtime_min": 60,
        "status": "completed", "rating": "19+",
        "genres": {"primary": "horror", "secondary": ["youth", "revenge_action"], "subgenres": ["zombie_creature", "high_school", "disaster_survival"]},
        "tropes": ["survival_game", "school_bullying", "found_family", "unrequited_love"],
        "moods": ["edge_of_seat", "dark_intense"],
        "ending_type": "open", "starter_pick": True,
        "creators": {
            "writers": ["천성일"], "directors": ["이재규", "김남수"],
            "studios": ["필름몬스터", "SLL", "김종학프로덕션"],
            "cast": ["박지후", "윤찬영", "조이현", "로몬"], "source": "webtoon"
        },
        "prestige_tags": ["baeksang_winner", "netflix_top10"],
        "peak_rating_pct": None,
        "awards": ["백상예술대상 TV부문 남자신인연기상 (유인수, 2022)", "아시아콘텐츠어워즈 베스트 라이징스타상"],
        "records": ["공개 직후 넷플릭스 전 세계 TV쇼 1위(90여 개국 TOP 10)", "누적 5억 6천만 시간 시청 (K-좀비 학원물 신화)"],
        "summary_ko": "좀비 바이러스가 순식간에 퍼진 효산고등학교에 고립된 학생들이 구조의 손길을 기다리며 우정과 생존을 걸고 사투를 벌이는 하이틴 좀비 스릴러.",
        "summary_en": "Trapped inside their high school as a zombie virus erupts, students must improvise weapons and fight together to survive.",
        "famous_line": {"ko": "우리는 절대 친구를 버리지 않아.", "romanized": "Urineun jeoldae chingureul beoriji ana.", "en": "We never leave a friend behind."},
        "related_slugs": ["kingdom-2019", "squid-game-2021", "moving-2023"],
        "_q_primary": "지금 우리 학교는 Netflix Korea 공식 예고편",
        "_q_ost": "All of Us Are Dead Netflix Official Trailer"
    },
    {
        "slug": "twenty-five-twenty-one-2022",
        "titles": {"ko": "스물다섯 스물하나", "en": "Twenty-Five Twenty-One", "ja": "二十五、二十一", "zh": "二十五，二十一"},
        "era": "2020s", "year": 2022, "end_year": 2022,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 75,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "youth", "secondary": ["romance", "human"], "subgenres": ["retro_first_love", "sports", "coming_of_age"]},
        "tropes": ["nostalgia_retro", "underdog_rise", "second_chance", "found_family"],
        "moods": ["heart_flutter", "tearjerker"],
        "ending_type": "bittersweet", "starter_pick": True,
        "creators": {
            "writers": ["권도은"], "directors": ["정지현"],
            "studios": ["화앤담픽쳐스", "스튜디오드래곤"],
            "cast": ["김태리", "남주혁", "보나", "최현욱"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 11.5,
        "awards": ["백상예술대상 TV부문 여자최우수연기상·인기상 (김태리, 2022)", "NME 선정 '2022 최고의 한국 드라마'"],
        "records": ["넷플릭스 글로벌 비영어 TV 10주 연속 TOP 10", "전 세계 2030 세대 인생 청춘 드라마 1순위"],
        "summary_ko": "1998년 IMF 시대에 꿈을 빼앗긴 청춘들이 스물둘과 열여덟에 만나 서로의 이름을 부르며 치열하게 사랑하고 성장한 눈부신 청춘 기록.",
        "summary_en": "Amid the 1998 financial crisis, a fearless teenage fencer and a struggling young reporter push each other toward their dreams.",
        "famous_line": {"ko": "네가 어디에 있든 네가 있는 곳에 내 응원이 닿게 할게.", "romanized": "Nae eungwoni dakke halkke.", "en": "Wherever you are, I'll make sure my cheering reaches you."},
        "related_slugs": ["reply-1988-2015", "lovely-runner-2024", "weightlifting-fairy-kim-bok-joo-2016"],
        "_q_primary": "스물다섯 스물하나 tvN 공식 하이라이트 김태리 남주혁",
        "_q_ost": "스물다섯 스물하나 OST 아주 천천히 비비"
    },
    {
        "slug": "business-proposal-2022",
        "titles": {"ko": "사내맞선", "en": "Business Proposal", "ja": "社内お見合い", "zh": "社内相亲"},
        "era": "2020s", "year": 2022, "end_year": 2022,
        "network": ["sbs"], "global_ott": ["netflix", "wavve"],
        "format": "miniseries", "episodes": 12, "avg_runtime_min": 60,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "romance", "secondary": ["comedy"], "subgenres": ["office_romance", "romcom"]},
        "tropes": ["contract_romance", "hidden_identity", "chaebol", "corporate_office"],
        "moods": ["laugh_out_loud", "heart_flutter"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["한설희", "홍보희"], "directors": ["박선호"],
            "studios": ["크로스픽쳐스", "스튜디오S"],
            "cast": ["안효섭", "김세정", "김민규", "설인아"], "source": "webnovel"
        },
        "prestige_tags": ["netflix_top10"],
        "peak_rating_pct": 11.6,
        "awards": ["SBS 연기대상 최우수연기상·베스트커플상 (안효섭·김세정, 2022)"],
        "records": ["넷플릭스 글로벌 비영어 TV 부문 3주 연속 1위", "12부작 콤팩트 로코의 글로벌 흥행 표준"],
        "summary_ko": "친구를 대신해 부캐로 나간 맞선 자리에서 자기 회사 대표 강태무를 만난 직원 신하리의 아슬아슬한 이중생활 사내 로코.",
        "summary_en": "In disguise on a blind date to scare off a suitor, an office worker discovers her date is actually her company's perfectionist CEO.",
        "famous_line": {"ko": "사만다랑 레이첼한테 안부 전해 주세요!", "romanized": "Samandarang Reichelhante anbu jeonhae juseyo!", "en": "Say hello to Samantha and Rachel!"},
        "related_slugs": ["secretary-kim-2018", "strong-woman-do-bong-soon-2017", "crash-landing-on-you-2019"],
        "_q_primary": "사내맞선 SBS 공식 하이라이트 안효섭 김세정",
        "_q_ost": "사내맞선 OST 사랑인가 봐 멜로망스"
    },
    {
        "slug": "my-liberation-notes-2022",
        "titles": {"ko": "나의 해방일지", "en": "My Liberation Notes", "ja": "私の解放日誌", "zh": "我的解放日志"},
        "era": "2020s", "year": 2022, "end_year": 2022,
        "network": ["jtbc"], "global_ott": ["netflix", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "human", "secondary": ["romance"], "subgenres": ["slice_of_life", "family_human"]},
        "tropes": ["career_burnout", "rural_village", "grief_healing", "cold_lead_warm_heart"],
        "moods": ["deep_resonance", "warm_healing"],
        "ending_type": "happy", "starter_pick": False,
        "creators": {
            "writers": ["박해영"], "directors": ["김석윤"],
            "studios": ["스튜디오피닉스", "초록뱀미디어", "SLL"],
            "cast": ["이민기", "김지원", "손석구", "이엘"], "source": "original"
        },
        "prestige_tags": ["baeksang_winner", "netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 6.7,
        "awards": ["백상예술대상 TV부문 극본상 (박해영, 2023)", "에이판 스타 어워즈 남자우수연기상 (손석구)"],
        "records": ["'추앙' 신드롬 및 손석구 글로벌 스타덤 등극", "글로벌 비평가 극찬 웰메이드 어른 휴먼 드라마"],
        "summary_ko": "경기도 산포에서 매일 서울로 출퇴근하며 꽉 막힌 일상을 견디던 삼 남매와 미스터리한 외지인 구씨가 서로를 '추앙'하며 해방으로 나아가는 이야기.",
        "summary_en": "Three weary siblings commuting from a quiet suburb and a mysterious stranger seek emotional liberation from their suffocating routines.",
        "famous_line": {"ko": "날 추앙해요. 봄이 오면 피어나게.", "romanized": "Nal chuanghaeyo.", "en": "Worship me, so I can bloom when spring comes."},
        "related_slugs": ["my-mister-2018", "misaeng-2014", "when-life-gives-you-tangerines-2025"],
        "_q_primary": "나의 해방일지 JTBC 공식 하이라이트 김지원 손석구",
        "_q_ost": "나의 해방일지 OST 푹 이수현"
    },
    {
        "slug": "alchemy-of-souls-2022",
        "titles": {"ko": "환혼", "en": "Alchemy of Souls", "ja": "還魂", "zh": "还魂"},
        "era": "2020s", "year": 2022, "end_year": 2023,
        "network": ["tvn"], "global_ott": ["netflix", "tving"],
        "format": "seasonal", "episodes": 30, "avg_runtime_min": 80,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "fantasy", "secondary": ["sageuk", "romance"], "subgenres": ["fantasy_sageuk", "superpower"]},
        "tropes": ["possession_isekai", "mentor_mentee", "hidden_identity", "forbidden_love"],
        "moods": ["heart_flutter", "cider_thrill"],
        "ending_type": "happy", "starter_pick": True,
        "creators": {
            "writers": ["홍정은", "홍미란"], "directors": ["박준화"],
            "studios": ["스튜디오드래곤", "하이퀄리티"],
            "cast": ["이재욱", "정소민", "고윤정", "황민현"], "source": "original"
        },
        "prestige_tags": ["netflix_top10", "hall_of_fame"],
        "peak_rating_pct": 9.7,
        "awards": ["코리아드라마어워즈 글로벌 우수연기상 (이재욱)", "아시아 아티스트 어워즈 베스트 액팅 퍼포먼스"],
        "records": ["넷플릭스 글로벌 비영어 TV 파트1·2 연속 TOP 10", "한국 무협 판타지 사극의 새 지평"],
        "summary_ko": "영혼을 바꾸는 금술 '환혼술'로 얽힌 가상의 나라 대호국 술사들이, 천하제일 살수 낙수의 혼이 깃든 무덕이와 도련님 장욱을 중심으로 운명을 개척하는 판타지 활극.",
        "summary_en": "In a mythical realm of mages, a fierce assassin's soul trapped inside a frail servant's body trains a troubled young noble.",
        "famous_line": {"ko": "당신의 도련님으로, 나의 제자로.", "romanized": "Dangsinui doryeonnimuro, naui jejaro.", "en": "As my young master, and as my pupil."},
        "related_slugs": ["goblin-2016", "hotel-del-luna-2019", "moving-2023"],
        "_q_primary": "환혼 tvN 공식 하이라이트 이재욱 정소민 고윤정",
        "_q_ost": "환혼 OST 상처는 아름다운 흔적이 되어 카더가든"
    },
    {
        "slug": "reborn-rich-2022",
        "titles": {"ko": "재벌집 막내아들", "en": "Reborn Rich", "ja": "財閥家の末息子", "zh": "财阀家的小儿子"},
        "era": "2020s", "year": 2022, "end_year": 2022,
        "network": ["jtbc"], "global_ott": ["netflix", "viki", "tving"],
        "format": "miniseries", "episodes": 16, "avg_runtime_min": 65,
        "status": "completed", "rating": "15+",
        "genres": {"primary": "revenge_action", "secondary": ["fantasy", "professional"], "subgenres": ["cider_revenge", "office_corporate", "time_slip"]},
        "tropes": ["regression_rebirth", "chaebol", "mastermind_revenge", "class_divide"],
        "moods": ["cider_thrill", "edge_of_seat"],
        "ending_type": "twist_ending" if False else "bittersweet", "starter_pick": True,
        "creators": {
            "writers": ["김태희", "장은재"], "directors": ["정대윤"],
            "studios": ["SLL", "래몽래인"],
            "cast": ["송중기", "이성민", "신현빈"], "source": "webnovel"
        },
        "prestige_tags": ["baeksang_winner", "rating_20plus", "hall_of_fame"],
        "peak_rating_pct": 26.9,
        "awards": ["백상예술대상 TV부문 남자최우수연기상 (이성민, 2023)", "서울드라마어워즈 한류드라마 작품상·남자연기자상"],
        "records": ["최고 시청률 26.9% (JTBC 역대 2위)", "전 세계 라쿠텐 비키(Viki) 50여 개국 1위 & '회빙환' 글로벌 흥행 증명"],
        "summary_ko": "재벌 총수 일가의 오너리스크를 관리하던 비서 윤현우가 억울하게 살해된 뒤, 그 재벌가의 막내아들 진도준으로 회귀해 거대 그룹을 통째로 집어삼키는 복수극.",
        "summary_en": "Betrayed and murdered by the chaebol family he faithfully served, a loyal secretary is reborn in 1987 as the family's youngest grandson.",
        "famous_line": {"ko": "돈으로 못 사는 게 어딨어? 아직 덜 줘서 그렇지.", "romanized": "Ajik deol jwoseo geureochi.", "en": "What can't money buy? It just means you haven't offered enough yet."},
        "related_slugs": ["vincenzo-2021", "itaewon-class-2020", "the-glory-2022"],
        "_q_primary": "재벌집 막내아들 JTBC 공식 하이라이트 송중기 이성민",
        "_q_ost": "재벌집 막내아들 OST GRAVITY 종호"
    }
]


def main():
    aliases = load_official_aliases()
    yt_results = {}

    def worker(item):
        slug = item["slug"]
        p = search_best_video(item["_q_primary"], aliases, max_results=5)
        o = search_best_video(item["_q_ost"], aliases, max_results=4)
        return slug, p, o

    print(f"신규 {len(NEW_20_DRAMAS)}편 공식 유튜브 영상(40개) 수집·검증 중...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(worker, d) for d in NEW_20_DRAMAS]
        for f in as_completed(futs):
            slug, p, o = f.result()
            yt_results[slug] = (p, o)
            print(f"  [YT] {slug}: primary={p['id'] if p else 'NONE'} ost={o['id'] if o else 'NONE'}", flush=True)

    by_era = {}
    for raw in NEW_20_DRAMAS:
        d = {k: v for k, v in raw.items() if not k.startswith("_")}
        p, o = yt_results[d["slug"]]
        if not p:
            raise RuntimeError(f"primary 유튜브 영상을 찾지 못함: {d['slug']}")
        d["youtube"] = {
            "primary": {
                "id": p["id"], "type": "trailer", "title": p["title"],
                "channel": p["channel"], "official": bool(p["official"])
            },
            "ost": {
                "id": o["id"], "title": o["title"],
                "channel": o["channel"], "official": bool(o["official"])
            } if o else None,
            "episode1_free": None, "highlight": None, "behind": None
        }
        by_era.setdefault(d["era"], []).append(d)

    for era, new_items in by_era.items():
        path = DRAMAS_DIR / f"{era}.json"
        existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        existing_slugs = {x["slug"] for x in existing}
        added = 0
        for item in new_items:
            if item["slug"] not in existing_slugs:
                existing.append(item)
                added += 1
        path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] {path.name}: +{added}편 추가 (총 {len(existing)}편)")


if __name__ == "__main__":
    main()

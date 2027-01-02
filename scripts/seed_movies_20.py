#!/usr/bin/env python3
"""한국 영화(K-FILM) 정밀 20편 DB 생성 및 공식 유튜브 예고편 oEmbed 검증기."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "movies.json"
sys.path.insert(0, str(ROOT / "scripts"))

from find_youtube import load_official_aliases, search_best_video  # noqa: E402

MOVIES_20 = [
    {
        "slug": "parasite-2019",
        "titles": {"ko": "기생충", "en": "Parasite", "ja": "パラサイト 半地下の家族", "zh": "寄生虫", "es": "Parásitos", "ar": "طفيلي", "de": "Parasite", "pt": "Parasita", "id": "Parasite", "hi": "पैरासाइट"},
        "year": 2019, "era": "2010s", "runtime_min": 132, "admissions_m": 10.31,
        "million_club": True, "festival_award": True,
        "genres": ["thriller", "comedy", "human"], "moods": ["dark_intense", "edge_of_seat"],
        "directors": ["봉준호"], "writers": ["봉준호", "한진원"], "studios": ["바른손이앤에이"],
        "cast": ["송강호", "이선균", "조여정", "최우식", "박소담", "이정은"],
        "awards": ["아카데미 시상식 작품상·감독상·각본상·국제장편영화상 (4관왕, 2020)", "칸 영화제 황금종려상 (2019)", "골든글로브·BAFTA 외국어영화상"],
        "records": ["비영어권 영화 최초 아카데미 작품상 수상", "천만 관객(1,031만) + 황금종려상 + 오스카 동시 석권"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "전원 백수인 기택 가족이 글로벌 IT 기업 박 사장 집에 하나둘씩 스며들며 벌어지는 계급 풍자 블랙 코미디 스릴러.",
        "summary_en": "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.",
        "_q_primary": "기생충 공식 예고편 봉준호 송강호"
    },
    {
        "slug": "oldboy-2003",
        "titles": {"ko": "올드보이", "en": "Oldboy", "ja": "オールド・ボーイ", "zh": "老男孩", "es": "Oldboy", "ar": "الفتى العجوز", "de": "Oldboy", "pt": "Oldboy", "id": "Oldboy", "hi": "ओल्डबॉय"},
        "year": 2003, "era": "2000s", "runtime_min": 120, "admissions_m": 3.26,
        "million_club": False, "festival_award": True,
        "genres": ["thriller", "revenge_action"], "moods": ["dark_intense", "deep_resonance"],
        "directors": ["박찬욱"], "writers": ["박찬욱", "황조윤", "임준형"], "studios": ["쇼이스트", "에그필름"],
        "cast": ["최민식", "유지태", "강혜정", "김병옥"],
        "awards": ["칸 영화제 심사위원대상 (2004)", "청룡영화상 감독상·남우주연상", "대종상 최우수작품상·감독상"],
        "records": ["한국 영화 최초 칸 영화제 2등상(심사위원대상) 수상", "장도리 원테이크 복도 액션 전 세계 영화사 명장면"],
        "global_ott": ["netflix", "wavve"],
        "summary_ko": "이유도 모른 채 15년간 사설 감옥에 감금됐던 오대수가 풀려난 뒤 5일 안에 진실을 찾아 나서는 박찬욱 복수 3부작의 정점.",
        "summary_en": "After being kidnapped and imprisoned for fifteen years without explanation, Oh Dae-su has five days to uncover his captor's motive.",
        "_q_primary": "올드보이 공식 예고편 박찬욱 최민식"
    },
    {
        "slug": "memories-of-murder-2003",
        "titles": {"ko": "살인의 추억", "en": "Memories of Murder", "ja": "殺人の追憶", "zh": "杀人回忆", "es": "Crónica de un asesino en serie", "ar": "ذكريات قاتل", "de": "Memories of Murder", "pt": "Memórias de um Assassino", "id": "Memories of Murder", "hi": "मेमोरीज़ ऑफ़ मर्डर"},
        "year": 2003, "era": "2000s", "runtime_min": 131, "admissions_m": 5.25,
        "million_club": False, "festival_award": True,
        "genres": ["thriller", "human"], "moods": ["deep_resonance", "edge_of_seat"],
        "directors": ["봉준호"], "writers": ["봉준호", "심성보"], "studios": ["싸이더스"],
        "cast": ["송강호", "김상경", "김뢰하", "송재호", "박해일"],
        "awards": ["산세바스티안 국제영화제 감독상·신인감독상 (2003)", "대종상 최우수작품상·감독상·남우주연상"],
        "records": ["한국 범죄 스릴러 역대 최고 걸작 평가", "2019년 실제 범인 검거와 함께 재조명된 불멸의 엔딩"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "1986년 경기도 화성 연쇄살인 사건을 배경으로, 시골 형사와 서울 형사가 시대적 무력감 속에서 진범을 쫓는 실화 기반 걸작 스릴러.",
        "summary_en": "In 1986 rural Korea, two detectives with clashing methods struggle to catch the nation's first known serial killer.",
        "_q_primary": "살인의 추억 공식 예고편 봉준호 송강호"
    },
    {
        "slug": "decision-to-leave-2022",
        "titles": {"ko": "헤어질 결심", "en": "Decision to Leave", "ja": "別れる決心", "zh": "分手的决心", "es": "La decisión de partir", "ar": "قرار الرحيل", "de": "Die Frau im Nebel", "pt": "Decisão de Partir", "id": "Decision to Leave", "hi": "डिसीजन टू लीव"},
        "year": 2022, "era": "2020s", "runtime_min": 138, "admissions_m": 1.89,
        "million_club": False, "festival_award": True,
        "genres": ["romance", "thriller"], "moods": ["deep_resonance", "heart_flutter"],
        "directors": ["박찬욱"], "writers": ["정서경", "박찬욱"], "studios": ["모호필름"],
        "cast": ["탕웨이", "박해일", "이정현", "고경표", "박용우"],
        "awards": ["칸 영화제 감독상 (박찬욱, 2022)", "청룡영화상 최우수작품상·감독상·남녀주연상 (6관왕)"],
        "records": ["박찬욱 감독 칸 영화제 감독상 수상", "'마침내'·'붕괴' 대사 열풍과 N차 관람 신드롬"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "산 정상 변사 사건을 수사하던 형사 해준이 사망자의 아내 서래를 의심하면서도 동시에 깊은 사랑에 빠져드는 매혹적인 수사 멜로.",
        "summary_en": "A sleepless detective investigating a man's fatal fall from a mountain peak develops a dangerous obsession with the dead man's mysterious widow.",
        "_q_primary": "헤어질 결심 메인 예고편 박찬욱 탕웨이 박해일"
    },
    {
        "slug": "the-handmaiden-2016",
        "titles": {"ko": "아가씨", "en": "The Handmaiden", "ja": "お嬢さん", "zh": "小姐", "es": "La doncella", "ar": "الخادمة", "de": "Die Taschendiebin", "pt": "A Criada", "id": "The Handmaiden", "hi": "द हैंडमेडेन"},
        "year": 2016, "era": "2010s", "runtime_min": 145, "admissions_m": 4.28,
        "million_club": False, "festival_award": True,
        "genres": ["thriller", "romance", "sageuk"], "moods": ["edge_of_seat", "dark_intense"],
        "directors": ["박찬욱"], "writers": ["정서경", "박찬욱"], "studios": ["모호필름", "용필름"],
        "cast": ["김민희", "김태리", "하정우", "조진웅"],
        "awards": ["영국 아카데미(BAFTA) 외국어영화상 (2018)", "칸 영화제 경쟁부문 진출·벌칸상 (류성희 미술감독)"],
        "records": ["한국 영화 최초 BAFTA 외국어영화상 수상", "김태리 신데렐라 데뷔작 · 3부작 반전 구조 호평"],
        "global_ott": ["prime", "tving", "wavve"],
        "summary_ko": "1930년대 일제강점기, 막대한 재산을 상속받을 귀족 아가씨와 그녀를 노리는 백작, 그리고 백작과 거래한 하녀가 서로 속고 속이는 미스터리 스릴러.",
        "summary_en": "In 1930s Korea, a con man hires a young pickpocket to pose as a handmaiden to a Japanese heiress, only for unexpected desire to upend the plot.",
        "_q_primary": "아가씨 메인 예고편 박찬욱 김민희 김태리"
    },
    {
        "slug": "burning-2018",
        "titles": {"ko": "버닝", "en": "Burning", "ja": "バーニング 劇場版", "zh": "燃烧", "es": "Burning", "ar": "احتراق", "de": "Burning", "pt": "Em Chamas", "id": "Burning", "hi": "बर्निंग"},
        "year": 2018, "era": "2010s", "runtime_min": 148, "admissions_m": 0.52,
        "million_club": False, "festival_award": True,
        "genres": ["thriller", "human"], "moods": ["deep_resonance", "dark_intense"],
        "directors": ["이창동"], "writers": ["오정미", "이창동"], "studios": ["파인하우스필름"],
        "cast": ["유아인", "스티븐 연", "전종서"],
        "awards": ["칸 영화제 국제영화비평가연맹(FIPRESCI)상 (2018)", "LA 비평가협회 외국어영화상"],
        "records": ["칸 영화제 스크린데일리 역대 최고 평점(3.8/4.0) 기록", "한국 영화 최초 아카데미 국제장편영화 예비후보 진출"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "유통회사 아르바이트생 종수가 어린 시절 친구 해미와 정체불명의 남자 벤을 만나면서 벌어지는 청춘의 불안과 미스터리.",
        "summary_en": "An aspiring writer's quiet life unravels when an old friend returns from Africa with a wealthy, enigmatic stranger who admits a strange hobby.",
        "_q_primary": "버닝 메인 예고편 이창동 유아인 스티븐연 전종서"
    },
    {
        "slug": "the-host-2006",
        "titles": {"ko": "괴물", "en": "The Host", "ja": "グエムル-漢江の怪物-", "zh": "汉江怪物", "es": "The Host", "ar": "المضيف", "de": "The Host", "pt": "O Hospedeiro", "id": "The Host", "hi": "द होस्ट"},
        "year": 2006, "era": "2000s", "runtime_min": 119, "admissions_m": 13.01,
        "million_club": True, "festival_award": True,
        "genres": ["horror", "human", "revenge_action"], "moods": ["edge_of_seat", "tearjerker"],
        "directors": ["봉준호"], "writers": ["봉준호", "하준원", "백철현"], "studios": ["청어람"],
        "cast": ["송강호", "변희봉", "박해일", "배두나", "고아성"],
        "awards": ["청룡영화상 최우수작품상 (2006)", "아시안 필름 어워드 최우수작품상 (2007)", "시체스 영화제 특수효과상"],
        "records": ["당시 한국 영화 역대 최다 관객(1,301만) 기록", "한강 괴수라는 한국적 소재와 사회 풍자의 결합"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "평화롭던 한강 둔치에 정체불명의 괴물이 나타나 어린 딸 현서를 납치하자, 평범하고 힘없는 가족들이 사투에 나서는 한국형 괴수 영화.",
        "summary_en": "When a giant mutated creature emerges from Seoul's Han River and abducts his young daughter, an ordinary vendor and his family fight to save her.",
        "_q_primary": "괴물 2006 공식 예고편 봉준호 송강호"
    },
    {
        "slug": "train-to-busan-2016",
        "titles": {"ko": "부산행", "en": "Train to Busan", "ja": "新感染 ファイナル・エクスプレス", "zh": "釜山行", "es": "Estación Zombie", "ar": "قطار إلى بوسان", "de": "Train to Busan", "pt": "Invasão Zumbi", "id": "Train to Busan", "hi": "ट्रेन टू बुसान"},
        "year": 2016, "era": "2010s", "runtime_min": 118, "admissions_m": 11.56,
        "million_club": True, "festival_award": True,
        "genres": ["horror", "revenge_action", "human"], "moods": ["edge_of_seat", "tearjerker"],
        "directors": ["연상호"], "writers": ["박주석"], "studios": ["영화사 레드피터"],
        "cast": ["공유", "정유미", "마동석", "김수안", "최우식", "안소희"],
        "awards": ["청룡영화상 최다관객상·기술상 (2016)", "시체스 국제판타스틱영화제 감독상·특수효과상"],
        "records": ["1,156만 관객 돌파", "전 세계 160여 개국 판매 및 'K-좀비' 영화 세계화의 기폭제"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "정체불명의 바이러스가 퍼진 대한민국, 서울에서 부산으로 향하는 KTX 열차 안에서 살아남기 위해 사투를 벌이는 승객들의 재난 블록버스터.",
        "summary_en": "While a zombie virus breaks out in South Korea, passengers aboard a speeding train to Busan struggle to survive.",
        "_q_primary": "부산행 메인 예고편 공유 마동석"
    },
    {
        "slug": "the-admiral-roaring-currents-2014",
        "titles": {"ko": "명량", "en": "The Admiral: Roaring Currents", "ja": "バトル・オーシャン 海上決戦", "zh": "鸣梁海战", "es": "El almirante", "ar": "الأدميرال: التيارات الهادرة", "de": "Der Admiral – Kampf um Myeongryang", "pt": "O Almirante", "id": "The Admiral: Roaring Currents", "hi": "द एडमिरल: रोरिंग करेंट्स"},
        "year": 2014, "era": "2010s", "runtime_min": 128, "admissions_m": 17.61,
        "million_club": True, "festival_award": False,
        "genres": ["sageuk", "revenge_action"], "moods": ["cider_thrill", "deep_resonance"],
        "directors": ["김한민"], "writers": ["전철홍", "김한민"], "studios": ["빅스톤픽쳐스"],
        "cast": ["최민식", "류승룡", "조진웅", "진구", "이정현"],
        "awards": ["대종상 최우수작품상·남우주연상 (최민식, 2014)", "청룡영화상 감독상"],
        "records": ["대한민국 역대 박스오피스 1위 (1,761만 관객, 부동의 1위)"],
        "global_ott": ["tving", "wavve"],
        "summary_ko": "1597년 임진왜란 6년, 단 12척의 배로 330척 왜군을 맞서 기적의 대승을 거둔 이순신 장군의 명량해전을 그린 전쟁 대작.",
        "summary_en": "In 1597, Admiral Yi Sun-sin leads just 12 remaining Korean ships against an invading armada of 330 Japanese vessels at Myeongnyang Strait.",
        "_q_primary": "명량 메인 예고편 최민식"
    },
    {
        "slug": "extreme-job-2019",
        "titles": {"ko": "극한직업", "en": "Extreme Job", "ja": "エクストリーム・ジョブ", "zh": "极限职业", "es": "Trabajo extremo", "ar": "عمل شاق", "de": "Extreme Job", "pt": "Trabalho Extremo", "id": "Extreme Job", "hi": "एक्सट्रीम जॉब"},
        "year": 2019, "era": "2010s", "runtime_min": 111, "admissions_m": 16.26,
        "million_club": True, "festival_award": False,
        "genres": ["comedy", "revenge_action"], "moods": ["laugh_out_loud", "cider_thrill"],
        "directors": ["이병헌"], "writers": ["배세영"], "studios": ["어바웃필름"],
        "cast": ["류승룡", "이하늬", "진선규", "이동휘", "공명"],
        "awards": ["청룡영화상 최다관객상 (2019)", "대종상 여우조연상 (이하늬)"],
        "records": ["역대 한국 코미디 영화 1위 · 전체 2위 (1,626만 관객)", "'수원 왕갈비 통닭' 전국 신드롬"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "해체 위기의 마약반 형사 5인방이 범죄 조직 소탕을 위해 위장 창업한 치킨집이 뜻밖의 맛집으로 대박 나면서 벌어지는 코믹 수사극.",
        "summary_en": "A squad of bungling narcotics detectives buys a failing fried chicken joint for a stakeout—only for their recipe to go viral nationwide.",
        "_q_primary": "극한직업 메인 예고편 류승룡 이하늬"
    },
    {
        "slug": "along-with-the-gods-2017",
        "titles": {"ko": "신과함께-죄와 벌", "en": "Along with the Gods: The Two Worlds", "ja": "神と共に 第一章：罪と罰", "zh": "与神同行：罪与罚", "es": "Junto a los dioses", "ar": "مع الآلهة: العالمان", "de": "Along with the Gods", "pt": "Junto aos Deuses", "id": "Along with the Gods", "hi": "अलॉन्ग विद द गॉड्स"},
        "year": 2017, "era": "2010s", "runtime_min": 139, "admissions_m": 14.41,
        "million_club": True, "festival_award": False,
        "genres": ["fantasy", "human"], "moods": ["tearjerker", "edge_of_seat"],
        "directors": ["김용화"], "writers": ["김용화"], "studios": ["리얼라이즈픽쳐스", "덱스터스튜디오"],
        "cast": ["하정우", "차태현", "주지훈", "김향기", "김동욱"],
        "awards": ["청룡영화상 최다관객상·기술상 (2018)", "백상예술대상 영화부문 감독상 (김용화)"],
        "records": ["1,441만 관객 돌파 (1·2편 쌍천만 한국 최초 기록)"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "화재 현장에서 순직한 소방관 김자홍이 저승 삼차사와 함께 49일 동안 7개의 지옥 재판을 통과하며 벌어지는 판타지 휴먼 블록버스터.",
        "summary_en": "After dying heroically, a firefighter is guided by three grim reapers through seven trials of the afterlife in 49 days.",
        "_q_primary": "신과함께 죄와 벌 메인 예고편 하정우 차태현"
    },
    {
        "slug": "ode-to-my-father-2014",
        "titles": {"ko": "국제시장", "en": "Ode to My Father", "ja": "国際市場で逢いましょう", "zh": "国际市场", "es": "Oda a mi padre", "ar": "قصيدة لأبي", "de": "Ode to My Father", "pt": "Ode ao Meu Pai", "id": "Ode to My Father", "hi": "ओड टू माय फ़ादर"},
        "year": 2014, "era": "2010s", "runtime_min": 126, "admissions_m": 14.26,
        "million_club": True, "festival_award": False,
        "genres": ["human", "sageuk"], "moods": ["tearjerker", "deep_resonance"],
        "directors": ["윤제균"], "writers": ["박수진"], "studios": ["JK필름"],
        "cast": ["황정민", "김윤진", "오달수", "정진영"],
        "awards": ["대종상 최우수작품상·감독상·남우주연상 (2015)", "베를린 국제영화제 파노라마 부문 초청"],
        "records": ["1,426만 관객 돌파", "한국 근현대사 가족애를 그린 국민 감동 대작"],
        "global_ott": ["tving", "wavve"],
        "summary_ko": "한국전쟁 흥남철수부터 파독 광부·간호사, 베트남전까지 오직 가족을 지키기 위해 살아온 평범한 아버지 덕수의 일대기.",
        "summary_en": "Spanning from the Korean War to West German mines, an ordinary eldest son sacrifices everything across decades to keep his family together.",
        "_q_primary": "국제시장 메인 예고편 황정민"
    },
    {
        "slug": "veteran-2015",
        "titles": {"ko": "베테랑", "en": "Veteran", "ja": "ベテラン", "zh": "老手", "es": "Por encima de la ley", "ar": "محنك", "de": "Veteran", "pt": "Veterano", "id": "Veteran", "hi": "वेटरन"},
        "year": 2015, "era": "2010s", "runtime_min": 123, "admissions_m": 13.41,
        "million_club": True, "festival_award": False,
        "genres": ["revenge_action", "comedy"], "moods": ["cider_thrill", "laugh_out_loud"],
        "directors": ["류승완"], "writers": ["류승완"], "studios": ["외유내강"],
        "cast": ["황정민", "유아인", "유해진", "오달수"],
        "awards": ["청룡영화상 감독상 (류승완, 2015)", "백상예술대상 영화부문 감독상 (2016)"],
        "records": ["1,341만 관객 돌파", "'어이가 없네' 전 국민 유행어 탄생"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "한 번 꽂힌 건 무조건 끝을 보는 광역수사대 형사 서도철과 안하무인 재벌 3세 조태오의 자존심을 건 한판 승부.",
        "summary_en": "A relentless veteran detective takes on an untouchable young chaebol heir in a high-energy battle for justice.",
        "_q_primary": "베테랑 메인 예고편 황정민 유아인"
    },
    {
        "slug": "12-12-the-day-2023",
        "titles": {"ko": "서울의 봄", "en": "12.12: The Day", "ja": "ソウルの春", "zh": "首尔之春", "es": "12.12: El día", "ar": "ربيع سيول", "de": "12.12: The Day", "pt": "12.12: O Dia", "id": "12.12: The Day", "hi": "12.12: द डे"},
        "year": 2023, "era": "2020s", "runtime_min": 141, "admissions_m": 13.12,
        "million_club": True, "festival_award": False,
        "genres": ["sageuk", "thriller"], "moods": ["edge_of_seat", "deep_resonance"],
        "directors": ["김성수"], "writers": ["홍인표", "홍원찬", "이영종", "김성수"], "studios": ["하이브미디어코프"],
        "cast": ["황정민", "정우성", "이성민", "박해준", "김성균"],
        "awards": ["백상예술대상 영화부문 대상·작품상·남자최우수연기상 (2024)", "청룡영화상 최우수작품상·남우주연상 (2024)"],
        "records": ["1,312만 관객 돌파 (비수기 11월 개봉작 사상 최고 흥행)", "2030 세대 심박수 챌린지 신드롬"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "1979년 12월 12일 수도 서울에서 일어난 신군부 세력의 반란을 막기 위한 일촉즉발 9시간을 그린 한국 현대사 대작.",
        "summary_en": "Over nine tense hours on December 12, 1979, military commanders clash in Seoul to stop—or seize—a coup d'état.",
        "_q_primary": "서울의 봄 메인 예고편 황정민 정우성"
    },
    {
        "slug": "exhuma-2024",
        "titles": {"ko": "파묘", "en": "Exhuma", "ja": "破墓／パミョ", "zh": "破墓", "es": "Exhuma", "ar": "إكسهوما", "de": "Exhuma", "pt": "Exhuma", "id": "Exhuma", "hi": "एक्सह्यूमा"},
        "year": 2024, "era": "2020s", "runtime_min": 134, "admissions_m": 11.91,
        "million_club": True, "festival_award": True,
        "genres": ["horror", "thriller"], "moods": ["edge_of_seat", "dark_intense"],
        "directors": ["장재현"], "writers": ["장재현"], "studios": ["쇼박스", "파인타운프로덕션"],
        "cast": ["최민식", "김고은", "유해진", "이도현"],
        "awards": ["백상예술대상 영화부문 감독상·여자최우수연기상(김고은)·남자신인상(이도현)", "베를린 국제영화제 포럼 부문 초청"],
        "records": ["한국 오컬트 영화 사상 최초 천만 관객(1,191만) 돌파", "인도네시아·대만 등 아시아 박스오피스 신드롬"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "거액의 의뢰를 받고 수상한 묘를 이장한 풍수사, 장의사, 무속인들에게 벌어지는 기이한 사건을 그린 K-오컬트 미스터리.",
        "summary_en": "A geomancer, a mortician, and two shamans team up to relocate a cursed ancestral grave—unleashing a terrifying force buried beneath.",
        "_q_primary": "파묘 메인 예고편 최민식 김고은"
    },
    {
        "slug": "a-taxi-driver-2017",
        "titles": {"ko": "택시운전사", "en": "A Taxi Driver", "ja": "タクシー運転手 約束は海を越えて", "zh": "出租车司机", "es": "A Taxi Driver", "ar": "سائق سيارة أجرة", "de": "A Taxi Driver", "pt": "O Motorista de Táxi", "id": "A Taxi Driver", "hi": "अ टैक्सी ड्राइवर"},
        "year": 2017, "era": "2010s", "runtime_min": 137, "admissions_m": 12.18,
        "million_club": True, "festival_award": False,
        "genres": ["human", "sageuk"], "moods": ["tearjerker", "deep_resonance"],
        "directors": ["장훈"], "writers": ["엄유나"], "studios": ["더 램프"],
        "cast": ["송강호", "토마스 크레취만", "유해진", "류준열"],
        "awards": ["청룡영화상 최우수작품상·남우주연상(송강호, 2017)", "대종상 최우수작품상"],
        "records": ["1,218만 관객 돌파", "1980년 5월 광주를 전 세계에 알린 실화 기반 감동작"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "1980년 5월, 서울의 평범한 택시운전사 만섭이 거액의 택시비에 이끌려 독일 기자 피터를 태우고 광주로 향하며 겪는 실화 기반 감동 드라마.",
        "summary_en": "In May 1980, a widowed Seoul cabbie drives a German journalist into locked-down Gwangju, witnessing history firsthand.",
        "_q_primary": "택시운전사 메인 예고편 송강호"
    },
    {
        "slug": "miracle-in-cell-no-7-2013",
        "titles": {"ko": "7번방의 선물", "en": "Miracle in Cell No. 7", "ja": "7番房の奇跡", "zh": "7号房的礼物", "es": "Milagro en la celda 7", "ar": "معجزة في الزنزانة 7", "de": "Miracle in Cell No. 7", "pt": "Milagre na Cela 7", "id": "Miracle in Cell No. 7", "hi": "मिरेकल इन सेल नंबर 7"},
        "year": 2013, "era": "2010s", "runtime_min": 127, "admissions_m": 12.81,
        "million_club": True, "festival_award": False,
        "genres": ["human", "comedy"], "moods": ["tearjerker", "warm_healing"],
        "directors": ["이환경"], "writers": ["이환경", "김황성", "김영석"], "studios": ["화인웍스"],
        "cast": ["류승룡", "갈소원", "박신혜", "오달수", "박원상"],
        "awards": ["대종상 남우주연상 (류승룡, 2013)", "백상예술대상 영화부문 대상 (류승룡)"],
        "records": ["1,281만 관객 돌파", "튀르키예·인도네시아·필리핀 등에서 리메이크되어 글로벌 대히트"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "누명을 쓰고 교도소에 수감된 6살 지능의 아빠 용구와 그를 돕기 위해 어린 딸 예승이를 몰래 반입하려는 7번방 식구들의 눈물과 웃음.",
        "summary_en": "Wrongfully imprisoned for murder, a loving father with an intellectual disability forms a bond with inmates who smuggle his young daughter in.",
        "_q_primary": "7번방의 선물 메인 예고편 류승룡"
    },
    {
        "slug": "the-outlaws-2017",
        "titles": {"ko": "범죄도시", "en": "The Outlaws", "ja": "犯罪都市", "zh": "犯罪都市", "es": "Ciudad del crimen", "ar": "الخارجون عن القانون", "de": "The Outlaws", "pt": "Fora da Lei", "id": "The Outlaws", "hi": "द आउटलॉज़"},
        "year": 2017, "era": "2010s", "runtime_min": 121, "admissions_m": 6.88,
        "million_club": False, "festival_award": False,
        "genres": ["revenge_action", "thriller"], "moods": ["cider_thrill", "edge_of_seat"],
        "directors": ["강윤성"], "writers": ["강윤성"], "studios": ["홍필름", "비에이엔터테인먼트"],
        "cast": ["마동석", "윤계상", "조재윤", "최귀화", "진선규"],
        "awards": ["청룡영화상 남우조연상 (진선규, 2017)", "백상예술대상 신인감독상"],
        "records": ["대한민국 최초 단일 시리즈 트리플 천만(2·3·4편)의 출발점", "'진실의 방'·'니 내가 누군지 아니' 유행어"],
        "global_ott": ["netflix", "disneyplus", "tving"],
        "summary_ko": "금천서 강력반 괴물 형사 마석도가 신흥 범죄 조직 보스 장첸 일당을 맨주먹으로 일망타진하는 통쾌한 범죄 액션.",
        "summary_en": "Tough Seoul detective Ma Seok-do wages an all-out street war to crush a ruthless new gang taking over Chinatown.",
        "_q_primary": "범죄도시 메인 예고편 마동석 윤계상"
    },
    {
        "slug": "taegukgi-2004",
        "titles": {"ko": "태극기 휘날리며", "en": "Taegukgi: The Brotherhood of War", "ja": "ブラザーフッド", "zh": "太极旗飘扬", "es": "Lazos de guerra", "ar": "تأيغوكغي: أخوة الحرب", "de": "Brotherhood – Wenn Brüder aufeinander schießen müssen", "pt": "A Irmandade da Guerra", "id": "Taegukgi", "hi": "तेगुकगी: ब्रदरहुड ऑफ़ वॉर"},
        "year": 2004, "era": "2000s", "runtime_min": 148, "admissions_m": 11.74,
        "million_club": True, "festival_award": False,
        "genres": ["sageuk", "human", "revenge_action"], "moods": ["tearjerker", "deep_resonance"],
        "directors": ["강제규"], "writers": ["강제규", "한지훈", "김상돈"], "studios": ["강제규필름"],
        "cast": ["장동건", "원빈", "이은주"],
        "awards": ["청룡영화상 남우주연상(장동건)·촬영상 (2004)", "대종상 촬영상·미술상"],
        "records": ["1,174만 관객 (실미도에 이어 두 번째 천만 영화)", "한국 전쟁 블록버스터의 새 지평"],
        "global_ott": ["wavve", "tving"],
        "summary_ko": "1950년 한국전쟁에 징집된 두 형제가 동생을 살리기 위해 무공훈장을 쫓던 형의 비극적 변모와 뜨거운 형제애를 그린 전쟁 대작.",
        "summary_en": "Drafted into the Korean War, an elder brother volunteers for suicidal missions to earn a medal that could send his younger brother home.",
        "_q_primary": "태극기 휘날리며 예고편 장동건 원빈"
    },
    {
        "slug": "the-man-from-nowhere-2010",
        "titles": {"ko": "아저씨", "en": "The Man from Nowhere", "ja": "アジョシ", "zh": "孤胆特工", "es": "El hombre sin pasado", "ar": "الرجل من لا مكان", "de": "The Man from Nowhere", "pt": "O Homem de Lugar Nenhum", "id": "The Man from Nowhere", "hi": "द मैन फ़्रॉम नोव्हेयर"},
        "year": 2010, "era": "2010s", "runtime_min": 119, "admissions_m": 6.17,
        "million_club": False, "festival_award": False,
        "genres": ["revenge_action", "thriller"], "moods": ["cider_thrill", "dark_intense"],
        "directors": ["이정범"], "writers": ["이정범"], "studios": ["오퍼스픽쳐스"],
        "cast": ["원빈", "김새론", "김태훈", "김희원"],
        "awards": ["대종상 남우주연상 (원빈, 2010)", "청룡영화상 최다관객상 (2010)"],
        "records": ["2010년 대한민국 전체 박스오피스 1위 (617만 관객)", "한국 느와르 액션의 교과서"],
        "global_ott": ["netflix", "tving", "wavve"],
        "summary_ko": "세상을 등지고 전당포를 운영하던 전직 특수요원 태식이 유일한 친구였던 옆집 소녀 소미를 구하기 위해 범죄 조직에 맞서는 감성 액션.",
        "summary_en": "A quiet pawnshop keeper with a dark special-forces past unleashes fury on a crime ring after his young neighbor is kidnapped.",
        "_q_primary": "아저씨 메인 예고편 원빈 김새론"
    }
]


def main():
    aliases = load_official_aliases()
    print(f"한국 영화 정밀 {len(MOVIES_20)}편 유튜브 예고편 검색 시작...", flush=True)
    tasks = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for m in MOVIES_20:
            tasks[ex.submit(search_best_video, m["_q_primary"], aliases, 6)] = m["slug"]
        yt_map = {}
        for f in as_completed(tasks):
            slug = tasks[f]
            res = f.result()
            if res:
                yt_map[slug] = res
                print(f"  [YT OK] {slug}: {res['id']} | {res['channel']}", flush=True)
            else:
                print(f"  [YT MISS] {slug}", flush=True)

    out = []
    for m in MOVIES_20:
        slug = m["slug"]
        if slug not in yt_map:
            raise RuntimeError(f"영화 {slug}의 유튜브 영상을 찾지 못했습니다.")
        clean = {k: v for k, v in m.items() if not k.startswith("_q_")}
        clean["youtube"] = {"primary": yt_map[slug]}
        out.append(clean)

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"완료: {OUT_PATH} ({len(out)}편 저장)")


if __name__ == "__main__":
    main()

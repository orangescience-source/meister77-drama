# K-Drama Archive (`drama.meister77.com`)

한국의 모든 드라마를 **8축 다차원 분류 체계**와 **유튜브 공식 대표 영상**으로 탐색하는 10개국어 글로벌 K-드라마 아카이브.

## 구조 원칙
- 정적 HTML/CSS/JS + 연대별 JSON 원장 + Python 빌드 파이프라인 (서버 유지비 0원, PWA 지원)
- 저작권 100% 안전: 유튜브 공식 썸네일 + 자체 디자인 16:9 시네마틱 카드
- 10개국어 지원: `ko`, `en`, `ja`, `es`, `ar`(RTL), `de`, `pt`, `id`, `hi`, `zh`

## 주요 명령
```powershell
py -3 scripts/build_site.py       # 전체 정적 페이지 · search_index.json · sitemap.xml 빌드
py -3 scripts/check_meta.py       # 8축 분류 사전 · 필수 필드 · 슬러그 중복 검증
py -3 scripts/check_youtube.py    # 유튜브 대표 영상 oEmbed 생존·임베드 검증
py -3 scripts/new_drama.py --help # 신규 드라마 스캐폴딩
```

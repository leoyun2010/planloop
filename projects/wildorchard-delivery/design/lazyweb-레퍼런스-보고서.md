# Lazyweb 레퍼런스 보고서 — 디자인 시안 3안

| 항목 | 내용 |
|---|---|
| 작성일 | 2026-11-10 |
| 대상 | 와일드오차드 배송 관리 서비스 (wildorchard-delivery) |
| 적용 화면 | SCR-007 상품 목록(담당자 모바일), SCR-008 주문서(담당자 모바일), SCR-017 주문 현황(관리자 PC) |
| 결과물 | [index.html](index.html) (시안 비교), [A안](concept-a-농장형.html), [B안](concept-b-업무형.html), [C안](concept-c-큰글씨형.html) |
| Lazyweb 모음 | <https://www.lazyweb.com/agentic-search/17262df4-f180-45f2-bea3-adc5bea927f3> (비공개, 계정 로그인 필요) |

## 1. 진행 방식

1. 시안 3안의 방향을 먼저 정했다. ① 따뜻한 농장형 ② 깔끔한 업무형 ③ 큰 글씨 접근성형.
2. 방향마다 Lazyweb 화면 검색(`lazyweb_search_screens`)을 돌려 후보를 뽑고, 스크린샷을 직접 보고 하나씩 골랐다.
3. 고른 레퍼런스에서는 **레이아웃·정보 위계·컴포넌트 패턴만** 가져왔다. 로고·브랜드 이름·일러스트·고유 색 조합은 쓰지 않았다.
4. 화면의 기능·문구·데이터는 화면정의서(04-screens/)와 정책서(02-policy.md)를 그대로 따른다. 시안은 시각 방향을 비교하는 자료이며, 와이어프레임(로파이)을 대신하지 않는다.

## 2. 쓴 레퍼런스

### A안 · 따뜻한 농장형 — Whole Foods Market 상품 화면

| 항목 | 내용 |
|---|---|
| Lazyweb 결과 | `screens:20cc5140733315edcf1a6a13` (whole-foods, Shopping, 모바일) |
| 화면 설명(Lazyweb) | 매장의 이번 주 할인 상품 화면. 상품 카드에 사진·유효 기간·브랜드·이름·할인 가격·[Add to list] 버튼 |
| 검색어 | `fresh produce grocery app warm organic product list` |
| 가져온 것 | 짙은 녹색 머리 띠와 그 아래 밝은 녹색 안내 띠 · 세리프 제목 · 2열 상품 카드(위 사진 자리 → 출처 작은 글씨 → 상품명 → 강조 가격 → 테두리 버튼) · 가격을 형광 띠로 강조 · 글자 달린 아래 탭 |
| 가져오지 않은 것 | 브랜드 로고와 이름, 「SALE」 원형 스티커, Prime 회원가 표기(이 서비스에 할인·회원가가 없음) |
| 이 서비스에 맞춘 것 | 브랜드 줄 대신 생산지(「제주 구좌 밭」 등) 표시 · 품절 상품은 한 줄 가로 카드로 내리고 흐리게 · 배송지 중심 주문서(D-29)에 같은 카드 체계 적용 |

### B안 · 깔끔한 업무형 — Square 대시보드 All orders

| 항목 | 내용 |
|---|---|
| Lazyweb 결과 | `screens:9e20b68853fd604a1ddc3d9e` (square, Fintech, 데스크톱) |
| 화면 설명(Lazyweb) | 「All Orders」 표. 왼쪽 메뉴, 검색, 활성 주문 표, 오른쪽에 주문 상세 요약 패널 |
| 검색어 | `order management admin dashboard data table` |
| 가져온 것 | 왼쪽 흰 메뉴(현재 항목 연한 강조) · 상태 탭(전체/진행/완료/취소) · 검색 + 필터 칩 줄 · 가는 선 표 · 오른쪽 상세 패널(닫기 · 주요 동작 버튼 · 키-값 목록 · 품목 요약) |
| 가져오지 않은 것 | 브랜드 로고, 채널·영수증 같은 POS 전용 항목, 보라색 품목 썸네일 |
| 이 서비스에 맞춘 것 | 상태 탭을 주문 상태 6종(전체·입금대기·확정·일부 발송·발송·취소)으로 · 패널의 주요 동작을 [입금 확인](POL-029)으로 · 담당자 모바일은 같은 체계의 짧은 행 목록 |

### C안 · 큰 글씨 접근성형 — Target 앱 Buy Again

| 항목 | 내용 |
|---|---|
| Lazyweb 결과 | `screens:fc8b83111e33337f5af17020` (target, Shopping, 모바일) |
| 화면 설명(Lazyweb) | 재주문 방식 고르기 화면. 큰 제목과 질문 한 줄, 픽업·당일 배송·택배·목록 만들기를 고르는 큰 카드 |
| 검색어 | `big tappable cards order list home screen simple` |
| 가져온 것 | 화면 맨 위의 큰 질문형 제목 + 보조 한 줄 · 화면 폭 전체를 쓰는 큰 카드(아이콘 → 굵은 제목 → 설명) · 카드 사이 넉넉한 간격 · 아래 탭의 아이콘 + 글자 |
| 가져오지 않은 것 | 일러스트, 브랜드 로고·빨간 과녁 표시, 어두운 바탕(어르신 가독성을 위해 흰 바탕·검은 글자로 바꿈) |
| 이 서비스에 맞춘 것 | 본문 18px·상품명 24px·버튼 56~64px·수량 버튼 56px(NFR-002 기준보다 크게) · 2px 검은 테두리로 대비 강화 · 품절은 점선 테두리 + 「품절」 글자(색만으로 구분하지 않음) |

## 3. 검토했지만 쓰지 않은 후보

| Lazyweb 결과 | 회사 | 쓰지 않은 이유 |
|---|---|---|
| `screens:e1806371e0d026641ffcf02c` | instacart | 매장·카테고리 탐색 중심이라 이 서비스의 「판매 열린 상품 몇 개를 고르는」 흐름과 맞지 않음 |
| `screens:83850027a3b65124ab425cb2` | gopuff | 카테고리 격자 위주, 상품 카드 패턴이 약함 |
| `screens:c82f3a53e54dd98f22680631` | shopify | 주문 상세 단독 화면이라 목록 + 패널 구성은 Square가 더 맞음 |
| `screens:f7f547062e8ba5fb769d3f0d` | chime | 큰 버튼은 좋지만 어두운 바탕이고 화면 안에 이모지가 많음(이번 요청의 이모지 금지와 맞지 않음) |
| `screens:48b98e5f14a22de222c7b686` 외 | flipboard, ap, clear-todo | 글자 크기 설정 화면이라 주문 화면에 옮길 패턴이 없음 |

## 4. 공통 규칙

- **이모지**: 어떤 UI 요소에도 쓰지 않았다. 세 시안 HTML에서 이모지 문자 0건을 확인했다.
- **아이콘**: Lucide(`lucide@0.469.0`, `data-lucide`)만 썼다. 쓴 아이콘: alarm-clock, arrow-down-up, arrow-left, ban, banknote, book-user, carrot, check, circle-check, circle-user, circle-x, clipboard-check, clipboard-list, clock, download, egg, file-up, house, leaf, link, list-ordered, map-pin, megaphone, minus, package, package-open, plus, receipt, refresh-cw, search, settings, shopping-basket, sprout, truck, user, user-cog, user-plus, users, x (비교 페이지에 arrow-right 추가).
- **상품 사진**: 실제 사진이 없어 상품별 Lucide 아이콘(egg·carrot·leaf)을 사진 자리에 두었다. 출시 때는 실제 사진으로 바꾼다.
- **상태 표시**: 주문 상태는 아이콘 + 글자 라벨로 표시하고 색은 보조로만 쓴다(NFR-002).
- **글꼴**: Pretendard(본문), A안 제목만 Noto Serif KR.

## 5. 고를 때 볼 점

| 기준 | A안 | B안 | C안 |
|---|---|---|---|
| 어르신 담당자 가독성 | 보통 (본문 15~16px, 2열 카드라 상품명이 작음) | 보통 이하 (정보 밀도 높음) | 가장 좋음 (18px 이상, 카드 1열) |
| 한 화면에 보이는 상품 수 | 3~4개 | 5~6개 | 2개 |
| 관리자 업무 효율 | 보통 | 가장 좋음 (목록 + 상세 패널) | 보통 (글자가 커서 표가 길어짐) |
| 브랜드 인상 | 가장 강함 (제주·농장) | 약함 (일반 업무 도구) | 중간 |

조합도 가능하다. 예: 담당자 모바일은 C안의 크기·대비 + A안의 색, 관리자·물류 PC는 B안.

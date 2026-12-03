# 정책서 — 와일드오차드 배송 관리 서비스 (wildorchard-delivery)

| 항목 | 내용 |
|---|---|
| 문서 버전 | v0.19 |
| 상태 | 검토중 |
| 작성일 | 2026-11-10 |
| 최종 수정일 | 2026-12-03 |
| 근거 회의록 | [개발정리 원문](minutes/2026-11-10-개발정리-원문.md) · [2026-11-10 결정사항](minutes/2026-11-10-결정사항.md) (D-01 ~ D-44) · [2026-11-18 2회차 기획회의](minutes/2026-11-18-2회차-기획회의.md) · [2026-11-23 정례회의(토스 PG)](minutes/2026-11-23-정례회의-토스PG.md) — D-32 ~ D-44는 두 회의와 2026-11-24 사용자 판정 · 사용자 요청(2026-11-24) D-45 ~ D-49 (상품 상세·쇼핑 편의 기능) · 사용자 요청(2026-11-24) D-50 ~ D-56 (관리 기능 개선) · [2026-11-25 3회차 기획회의](minutes/2026-11-25-3회차-기획회의.md) D-59 ~ D-71 (선교비·할인가·예치금·배송비·출고 6단계·주문서 재설계, 2026-11-26 사용자 판정 포함) · [2026-11-30 정례회의 와이어프레임 리뷰](minutes/2026-11-30-밑그림스-정례회의-와이어프레임리뷰.md) D-73 ~ D-79 (2026-12-01 사용자 판정) · 사용자 요청(2026-12-01) D-80 ~ D-82 (관리자 메뉴·목록 정리) · [2026-12-02 4회차 기획회의](minutes/2026-12-02-4회차-기획회의.md) (D-83 ~ D-89, D-90은 2026-12-03 사용자 판정) · 사용자 지시·판정(2026-12-03) D-119 ~ D-125 (담당자 텔레그램 로그인) · 사용자 판정(2026-12-03) D-128 ~ D-131 (spec-review 텔레그램 로그인) |
| 관련 문서 | [01-prd.md](01-prd.md), [00-brief.md](00-brief.md), [03-ia.md](03-ia.md), [04-screens/](04-screens/), [04-screens-v2/design-rules.md](04-screens-v2/design-rules.md)(디자인 규칙 v1.0), [05-qa-tc.md](05-qa-tc.md) |

> 정책서는 "시스템이 어떤 규칙으로 검증하는가"를 정의한다.
> 설명이 아니라 **검증 가능한 규칙**으로 쓴다. 정책 문서 자체가 스펙이자 테스트 기준이 되어,
> 개발자·QA(사람이든 Claude든)가 이 문서만 보고 되묻지 않고 판단할 수 있어야 한다.
> 각 정책은 6요소를 갖춘다: 규칙 / 적용 시점 / 위반 시 처리(문구 그대로) / 예외 / 검증 의사코드 / 관련 TC

## 0. 읽는 법

- **정책 상태**
  - `확정`: 근거가 있다. 결정(D-xx)이나 PRD에 명시된 값이다.
  - `검토중`: 이 문서가 처음 제안한 값이 들어 있다. 규칙 안에서 **「제안값」**으로 표시했다. 검토에서 확정하거나 바꾼다.
  - `미확정`: 외부 조건(택배사 선정, 배송비, 법무 확인, 와일드오차드가 줄 원문)이 정해져야 확정할 수 있다.
  - `결번`: 삭제된 정책이다. ID는 재사용하지 않는다.
- **요구 수준 키워드** (D-90): v0.11(2026-12-03)에서 새로 쓰거나 고친 문장은 [PRD 0장](01-prd.md)의 키워드 표를 따른다 — **반드시**(MUST) · **절대** ~해서는 안 된다(MUST NOT) · **권장**(SHOULD) · **할 수 있다**(MAY). 굵은 키워드가 없는 기존 문장은 문서 전체를 다시 쓸 때 고친다.
- **역할**: 역할은 `담당자`·`관리자` 둘이다. 역할 `물류`와 물류용 메뉴는 없앴고 출고 목록·포장 묶음·송장 업무는 관리자가 한다 (D-89). 출고 화면의 경로 `/logistics/*`와 API `/api/logistics/*`는 이름만 그대로 두고 관리자 전용이다.
- **문구**: 「」 안이 사용자에게 보이는 문구 원문이다. `{변수}`는 값으로 바뀐다. 화면·API·엑셀·텔레그램에서 같은 문구를 쓴다.
- **API 오류 형식**: HTTP 상태 코드와 `{"code":"<코드>","message":"<문구>"}`를 돌려준다. 의사코드의 `block(code)`는 이 형식의 차단, `warn(code)`는 진행은 되지만 경고 문구를 보여 주는 것이다.
- **시각**: 모든 시각은 한국 표준시(KST, UTC+9)다. 화면 표기는 `11월 12일(목) 오전 10:30` 형식이다. 관리자 날짜·시간 입력칸(날짜 선택기)은 연도를 늘 넣어 `2026년 11월 30일(월) 오후 6:00`으로 쓴다(디자인 규칙 3-3).
- **화면 용어**(디자인 규칙 7장·D-6, 2026-11-29 확정): 「배송지」(예전 「받는 곳」), [배송지 추가](예전 [받는 곳 고르기]), 「합계 금액」(= 주문 금액, 예전 「입금할 금액」), 「결제할 금액」(= 결제 금액, 예치금을 뺀 뒤), 「엑셀 다운로드」(예전 「엑셀 받기」), 「종료 일시」·「게시 종료」(예전 「끝 일시」·「게시 끝」), 카테고리 속성 「예치금 차감 대상」(D-85로 없앰). 목록에 페이지 이동이 있으면 **페이지당 25 / 50 / 100건**을 고를 수 있고 기본은 50건이다(D-73, 「제안값」 기본값).
- **관련 화면(SCR)은 [03-ia.md](03-ia.md) v0.6·[04-screens/](04-screens/) 기준이다.** SCR-002·SCR-003은 결번이다. 관련 TC는 [05-qa-tc.md](05-qa-tc.md) v0.2 기준이다.
- **공통 의사코드 함수**: `ok()` 통과, `block(code, opts)` 차단, `warn(code)` 경고, `now()` 현재 시각, `hours(n)` n시간, `normPhone(s)` POL-002 정규화, `josa(word, pair)` 조사 고르기, `checkReason(reason, max, code)` 사유 칸 검사, `toss.*` 토스페이먼츠 API 호출(서버에서 시크릿 키로, 결제 승인·취소는 멱등 키 `Idempotency-Key`를 붙인다), `notify(event, order, vars)` 텔레그램 알림(POL-040), `audit(type, detail)` 처리 기록(POL-035), `notifyAdmins(event, ref, vars)` 관리 알림(POL-056), `touchLastSeen(user)` 마지막 접속 시각(POL-057), `loginPathFor(path)`·`homeOf(role)` 로그인 화면·역할 첫 화면(POL-052).
- **판매 표기**: 판매(회차)에는 따로 이름이 없다. 관리자 화면·엑셀·관리 알림에서 판매 하나를 가리킬 때는 「{상품명} {MM/DD} 오픈 판매」로 쓴다(예: 「유정란 10구 11/24 오픈 판매」). `{MM/DD}`는 판매 오픈 시각(KST)이고, 아직 오픈하지 않은 `준비` 판매는 「{상품명} 준비 중 판매」로 쓴다(「제안값」). 같은 상품을 같은 날 두 번 연 경우는 뒤에 「 (2)」를 붙인다(오픈 순). 구독 판매(POL-070)는 「{상품명} {M}월 구독 판매」로 쓴다(「제안값」, D-84).
- **조사 표기**: 문구 틀의 `을(를)`·`은(는)`·`이(가)`는 앞 글자의 받침에 맞춰 하나만 보여 준다. 예: 「연락처를 입력해 주세요.」, 「이름을 입력해 주세요.」. 괄호째로 보여 주지 않는다.
- **사유 칸 공통 규칙**: 사유를 받는 모든 칸은 앞뒤 공백을 지운 뒤 1자 이상, 각 정책이 정한 상한 이하다. 비면 그 정책의 「…사유를 적어 주세요.」로, 상한을 넘으면 「사유는 {n}자까지 쓸 수 있습니다.」(`REASON_TOO_LONG`, HTTP 400)로 차단한다.
- **행 동작 표기**: 이 문서의 「행별 [버튼]」·「행의 [버튼]」은 한 줄에 동작이 2개 이상인 목록(사용자 관리·담당자 사용 현황·그룹 상세 담당자 표·주문 현황 환불 실패 탭)에서는 첫 열 라디오로 그 줄을 고른 뒤 목록 머리 줄 「작업」 메뉴의 같은 이름 항목으로 실행한다(D-82, 디자인 규칙 4-7). 동작·확인 창·문구는 같다.
- **필수 입력 공통 문구**: 필수 칸이 비어 있으면 저장할 때 막고 그 칸에 빨간 테두리와 「{항목}을(를) 입력해 주세요.」를 보여 준다(`{항목}` = 칸 이름). 날짜 칸은 필수여도 칸 안 지우기 X로 비울 수 있고, 비운 채 저장하면 이 문구로 막는다(디자인 규칙 R1, 2026-11-28). 예: 「게시 시작을 입력해 주세요.」 고르는 칸(선택 상자·라디오)은 「{항목}을(를) 골라 주세요.」다(예: 「상품을 골라 주세요.」, 「제안값」).
- **글자 수 초과 공통 문구**: 화면은 입력 칸 최대 길이로 먼저 막고, 서버가 막을 때는 「{항목}은(는) {n}자까지 쓸 수 있습니다.」(`TOO_LONG`, HTTP 400)를 쓴다.
- **토스 오류 문구**: 토스 API가 실패하면 토스가 돌려준 오류 메시지를 문구의 `{토스 오류 메시지}` 자리에 그대로 넣는다. 오류 코드는 처리 기록에만 남긴다.

  ```js
  function josa(word, pair) {                      // pair: "을/를" | "은/는" | "이/가"
    const [withF, withoutF] = pair.split("/");
    const c = word.charCodeAt(word.length - 1);
    const DIGIT_FINAL = { "0": true, "1": true, "2": false, "3": true, "4": false, "5": false, "6": true, "7": true, "8": true, "9": false };   // 영·일·이·삼·사·오·육·칠·팔·구
    const last = word[word.length - 1];
    const hasFinal = c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 !== 0 : (last in DIGIT_FINAL ? DIGIT_FINAL[last] : false);   // 숫자는 읽는 소리, 그 밖의 한글이 아닌 글자는 받침 없음
    return word + (hasFinal ? withF : withoutF);
  }
  function checkReason(reason, max, emptyCode) {
    const r = String(reason ?? "").trim();
    if (!r) return block(emptyCode, { status: 400 });
    if (r.length > max) return block("REASON_TOO_LONG", { status: 400, max });
    return ok(r);
  }
  ```

## 정책 목록

| ID | 분류 | 정책명 | 관련 REQ | 관련 TC | 상태 |
|---|---|---|---|---|---|
| POL-001 | 회원/인증 | 접근 통제·로그인 유지 | REQ-001, REQ-005, REQ-034, REQ-042, REQ-043 | TC-010, TC-011, TC-012, TC-013, TC-014, TC-015, TC-021, TC-034, TC-035, TC-047, TC-196, TC-232, TC-267, TC-369, TC-466, TC-483 | 검토중 |
| POL-002 | 회원/인증 | 휴대폰번호·연락처 형식 | REQ-002, REQ-005, REQ-007, REQ-008, REQ-010, REQ-030 | TC-001, TC-002, TC-028, TC-036, TC-041, TC-103 | 검토중 |
| POL-003 | 회원/인증 | 비밀번호 규칙 | REQ-005, REQ-006 | TC-019, TC-042, TC-465, TC-466, TC-467, TC-475 | 확정 |
| POL-004 | 회원/인증 | 로그인 실패 잠금 | REQ-005, REQ-043 | TC-001, TC-002, TC-003, TC-005, TC-021, TC-475 | 검토중 |
| POL-005 | 회원/인증 | 임시·초기 비밀번호 | REQ-005, REQ-006, REQ-007, REQ-043 | TC-018, TC-020, TC-021, TC-022, TC-023, TC-025, TC-030, TC-035, TC-040, TC-044, TC-045, TC-392, TC-397, TC-467 | 검토중 |
| POL-073 | 회원/인증 | 담당자 텔레그램 로그인 | REQ-005, REQ-001, REQ-006, REQ-033, REQ-048 | TC-476, TC-477, TC-478, TC-479, TC-480, TC-481, TC-482, TC-483, TC-484, TC-485, TC-486, TC-487, TC-488, TC-489, TC-490 | 검토중 |
| POL-006 | 회원/인증 | 그룹·담당자 등록 | REQ-002, REQ-030 | TC-025, TC-026, TC-027, TC-028, TC-029, TC-030, TC-031, TC-036, TC-040, TC-041, TC-046, TC-333, TC-485, TC-490 | 검토중 |
| POL-007 | 회원/인증 | 가입·자동 승인 | — | — | 결번 |
| POL-008 | 회원/인증 | 계정 상태·그룹 이동 | REQ-002, REQ-007 | TC-017, TC-030, TC-032, TC-033, TC-034, TC-392, TC-393, TC-399, TC-489 | 검토중 |
| POL-009 | 주소록 | 수령인 입력 규칙 | REQ-008, REQ-009 | TC-100, TC-101, TC-102, TC-103, TC-104, TC-105, TC-106, TC-107, TC-108, TC-111, TC-112, TC-113, TC-115, TC-119, TC-121, TC-129, TC-321, TC-322, TC-468 | 검토중 |
| POL-010 | 주소록 | 수령인 엑셀 일괄 등록 | REQ-010 | TC-114, TC-115, TC-116, TC-117, TC-118, TC-119 | 검토중 |
| POL-011 | 주소록 | 주문 배송지 스냅샷·제출 후 수정 | REQ-008, REQ-018 | TC-109, TC-110, TC-121, TC-321, TC-322, TC-468 | 검토중 |
| POL-012 | 상품·판매 | 상품 입력 규칙(마스터·사진·영상) | REQ-011, REQ-035, REQ-039, REQ-054 | TC-048, TC-049, TC-050, TC-051, TC-052, TC-053, TC-054, TC-293, TC-413, TC-414 | 검토중 |
| POL-013 | 상품·판매 | 판매 상태·판매 오픈·마감 | REQ-012, REQ-014, REQ-036, REQ-039 | TC-056, TC-058, TC-059, TC-060, TC-061, TC-062, TC-063, TC-064, TC-065, TC-066, TC-085, TC-099, TC-127, TC-292, TC-346, TC-348, TC-349, TC-359, TC-363, TC-364, TC-365, TC-445 | 검토중 |
| POL-014 | 상품·판매 | 남은 수량 계산·초과 주문 차단 | REQ-014, REQ-015, NFR-005 | TC-069, TC-070, TC-071, TC-072, TC-085, TC-127, TC-246, TC-270, TC-375, TC-376, TC-377 | 확정 |
| POL-015 | 상품·판매 | 판매 수량 변경 | REQ-016 | TC-069, TC-073, TC-074, TC-075, TC-082, TC-245, TC-347, TC-350 | 확정 |
| POL-016 | 상품·판매 | 출고 부족 처리 | REQ-017, REQ-065 | TC-076, TC-077, TC-078, TC-079, TC-080, TC-081, TC-082, TC-288, TC-350, TC-443 | 확정 |
| POL-068 | 상품·판매 | 입고·재고와 판매 수량 배정 | REQ-060, REQ-012, REQ-016, REQ-061 | TC-341, TC-342, TC-343, TC-344, TC-345, TC-346, TC-347, TC-348, TC-349, TC-350, TC-351, TC-352, TC-365 | 검토중 |
| POL-017 | 주문 | 주문 구성·금액 | REQ-018, REQ-042, REQ-050, REQ-058 | TC-086, TC-120, TC-122, TC-123, TC-124, TC-125, TC-126, TC-127, TC-128, TC-129, TC-319, TC-326 | 검토중 |
| POL-018 | 주문 | 주문번호·박스 번호·토스 주문 ID | REQ-018, REQ-026, REQ-031, REQ-032 | TC-120, TC-136, TC-137, TC-212 | 검토중 |
| POL-019 | 주문 | 주문 상태 전이 | REQ-018 ~ REQ-024, REQ-028, REQ-031, REQ-032, REQ-063, REQ-064, REQ-065 | TC-120, TC-138, TC-139, TC-140, TC-143, TC-145, TC-146, TC-220, TC-225, TC-261, TC-301, TC-403, TC-425, TC-432, TC-444, TC-471 | 확정 |
| POL-020 | 주문 | 담당자 주문 수정·취소 | REQ-020, REQ-053 | TC-139, TC-140, TC-141, TC-142, TC-143, TC-144, TC-277, TC-287, TC-304, TC-349, TC-374, TC-400, TC-401, TC-402, TC-403, TC-404, TC-405, TC-406, TC-407, TC-446 | 검토중 |
| POL-021 | 주문 | 관리자 취소·환불(PG 취소) | REQ-017, REQ-021, REQ-065 | TC-076, TC-081, TC-182, TC-183, TC-184, TC-185, TC-186, TC-187, TC-188, TC-189, TC-192, TC-197, TC-278, TC-288, TC-305, TC-311, TC-349, TC-383, TC-394, TC-395, TC-399, TC-469 | 확정 |
| POL-022 | 배송 | 출고 목록·박스 수·출고 마감 | REQ-026, REQ-054, REQ-056, REQ-065 | TC-212, TC-213, TC-214, TC-215, TC-219, TC-294, TC-314, TC-323, TC-324, TC-439 | 확정 |
| POL-023 | 배송 | 송장 엑셀 내보내기 | REQ-027, REQ-056 | TC-216, TC-217, TC-218, TC-219, TC-325 | 미확정 |
| POL-024 | 배송 | 송장번호 업로드·자동 매핑 | REQ-028 | TC-220, TC-221, TC-222, TC-223, TC-312 | 미확정 |
| POL-025 | 배송 | 송장번호 수동 수정 | REQ-028 | TC-224, TC-225 | 검토중 |
| POL-026 | 배송 | 배송 조회 링크 | REQ-029 | TC-226, TC-227 | 미확정 |
| POL-027 | 결제 | 결제 안내·결제수단 선택 | REQ-022 | TC-154, TC-156, TC-164, TC-165, TC-177, TC-196, TC-286, TC-301, TC-302 | 확정 |
| POL-028 | 결제 | 결제 기한·자동 취소 | REQ-023, REQ-063 | TC-174, TC-175, TC-176, TC-178, TC-230, TC-304, TC-438, TC-473, TC-474 | 확정 |
| POL-029 | 결제 | 결제 완료 처리·결제 순번 | REQ-024, NFR-009, REQ-064 | TC-155, TC-161, TC-169, TC-170, TC-171, TC-172, TC-173, TC-174, TC-180, TC-181, TC-191, TC-432, TC-470 | 확정 |
| POL-030 | 결제 | 기한 후 결제 처리 | REQ-023, REQ-024 | TC-179 | 검토중 |
| POL-031 | 결제 | 주문 현황 결제대기·환불 탭 | REQ-021, REQ-025 | TC-171, TC-183, TC-193, TC-194, TC-195, TC-244, TC-249, TC-366, TC-367, TC-368, TC-382, TC-383, TC-384, TC-385, TC-395 | 검토중 |
| POL-032 | 알림 | 판매 오픈 안내 문구 | REQ-013 | TC-067, TC-068 | 검토중 |
| POL-033 | 권한 | 역할별 접근 권한 | REQ-007, REQ-030, REQ-035, REQ-037, REQ-038, REQ-039, REQ-040, REQ-041, REQ-042, REQ-043 ~ REQ-049, REQ-052, REQ-056, REQ-063, REQ-064, REQ-065 | TC-008, TC-016, TC-022, TC-033, TC-035, TC-036, TC-037, TC-038, TC-041, TC-045, TC-046, TC-047, TC-101, TC-147, TC-151, TC-210, TC-242, TC-300, TC-352, TC-384, TC-385, TC-392, TC-397, TC-421, TC-422 | 확정 |
| POL-034 | 운영 | 운영 설정(결제 기한·연락처·사업자 정보·약관 본문·카테고리) | REQ-013, REQ-022, REQ-023, REQ-029, REQ-034, REQ-039 | TC-024, TC-227, TC-228, TC-229, TC-230, TC-231 | 검토중 |
| POL-035 | 운영 | 처리 기록 | REQ-002, REQ-006, REQ-016, REQ-021, REQ-024, REQ-027, REQ-028, REQ-031, REQ-032, REQ-033, REQ-037, REQ-039, REQ-043, REQ-046, REQ-047, REQ-049 | TC-003, TC-008, TC-021, TC-040, TC-110, TC-216, TC-220, TC-225, TC-230, TC-236, TC-237, TC-238, TC-241, TC-258, TC-262, TC-271, TC-295, TC-341, TC-344, TC-353, TC-481 | 검토중 |
| POL-036 | 개인정보 | 개인정보 제공·수집 동의 확인 | REQ-005, REQ-008, REQ-010, REQ-018, NFR-008 | TC-018, TC-100, TC-113, TC-118, TC-121, TC-265, TC-476, TC-487 | 미확정 |
| POL-037 | 개인정보 | 수령인 연락처 마스킹 | NFR-007, REQ-009, REQ-049 | TC-111, TC-216, TC-236, TC-258, TC-262, TC-315 | 검토중 |
| POL-038 | 개인정보 | 배송지 기록 보관·파기 | NFR-008 | TC-263, TC-264 | 미확정 |
| POL-039 | 권한 | 그룹 데이터 공유 범위 | REQ-007, REQ-008, REQ-019 | TC-032, TC-038, TC-039, TC-101, TC-140, TC-145, TC-300 | 확정 |
| POL-040 | 알림 | 텔레그램 알림 | REQ-033, REQ-047, REQ-040, REQ-064 | TC-155, TC-164, TC-169, TC-170, TC-175, TC-182, TC-189, TC-202, TC-203, TC-204, TC-205, TC-206, TC-330, TC-418, TC-419, TC-420, TC-469, TC-488 | 검토중 |
| POL-041 | 결제 | 카드 결제 | REQ-031, NFR-009 | TC-155, TC-156, TC-157, TC-158, TC-159, TC-160, TC-161, TC-162, TC-163, TC-177, TC-286, TC-379 | 확정 |
| POL-042 | 결제 | 가상계좌 발급 | REQ-032, NFR-009 | TC-077, TC-163, TC-164, TC-166, TC-167, TC-168, TC-189, TC-190, TC-191 | 검토중 |
| POL-043 | 법적 | 사업자 정보·약관 공개 | REQ-034 | TC-232, TC-233, TC-234, TC-235 | 미확정 |
| POL-044 | 상품·판매 | 상품 상세 표시 | REQ-035 | TC-054, TC-072, TC-083, TC-084, TC-085, TC-087, TC-370 | 검토중 |
| POL-045 | 상품·판매 | 상품정보 제공고시 | REQ-036 | TC-055, TC-056, TC-057 | 미확정 |
| POL-046 | 알림 | 공지·팝업 | REQ-037 | TC-092, TC-093, TC-094, TC-095, TC-096, TC-097, TC-372, TC-380 | 검토중 |
| POL-047 | 주문 | 재주문(지난 주문 다시 담기) | REQ-038 | TC-148, TC-149, TC-150, TC-151, TC-371 | 검토중 |
| POL-048 | 상품·판매 | 카테고리·검색 | REQ-039, REQ-058 | TC-072, TC-088, TC-089, TC-090, TC-091, TC-098, TC-279, TC-316, TC-317, TC-318, TC-370, TC-375, TC-376 | 검토중 |
| POL-049 | 결제 | 결제 영수증·거래명세서 | REQ-040, REQ-064 | TC-198, TC-199, TC-200, TC-327, TC-436 | 검토중 |
| POL-050 | 결제 | 수령인별 정산표 | REQ-041, REQ-050 | TC-151, TC-152, TC-153, TC-285, TC-328 | 검토중 |
| POL-051 | 주문 | 주문서 서버 저장(그룹 공유) | REQ-042, REQ-018, REQ-058 | TC-086, TC-120, TC-123, TC-130, TC-131, TC-132, TC-134, TC-135, TC-148, TC-317, TC-319, TC-340, TC-369, TC-370, TC-371, TC-376, TC-472 | 검토중 |
| POL-052 | 회원/인증 | 직원 로그인 분리 | REQ-043, REQ-005 | TC-001, TC-007, TC-008, TC-009, TC-010, TC-014, TC-015, TC-016, TC-017, TC-023, TC-047, TC-369, TC-479, TC-490 | 검토중 |
| POL-053 | 운영 | 관리자 대시보드 집계 | REQ-044 | TC-075, TC-242, TC-244, TC-245, TC-246, TC-247, TC-248, TC-249, TC-266, TC-367, TC-368 | 검토중 |
| POL-054 | 운영 | 운영 통계 집계 | REQ-045, NFR-010 | TC-250, TC-251, TC-252, TC-253, TC-254, TC-255, TC-256, TC-266 | 검토중 |
| POL-055 | 운영 | 처리 기록 조회 | REQ-046 | TC-237, TC-239, TC-240, TC-241, TC-242, TC-243, TC-248 | 검토중 |
| POL-056 | 알림 | 관리자 텔레그램 알림 | REQ-047 | TC-171, TC-172, TC-179, TC-183, TC-187, TC-207, TC-208, TC-209, TC-210, TC-211 | 검토중 |
| POL-057 | 회원/인증 | 담당자 사용 현황 | REQ-048, REQ-006 | TC-018, TC-043, TC-044, TC-045, TC-254, TC-394, TC-397, TC-476 | 검토중 |
| POL-058 | 운영 | 주문 엑셀 내보내기 | REQ-049 | TC-257, TC-258, TC-259, TC-260, TC-261, TC-263, TC-266, TC-329 | 검토중 |
| POL-059 | 상품·판매 | 카테고리 주문·정산 속성 | REQ-059, REQ-050, REQ-054, REQ-055, REQ-053 | TC-271, TC-272, TC-273, TC-274, TC-292, TC-332, TC-359, TC-417 | 검토중 |
| POL-060 | 주문 | 배송지별 묶음 수량 | REQ-055, REQ-018, REQ-020 | TC-275, TC-276, TC-277, TC-278 | 검토중 |
| POL-061 | 상품·판매 | 기간 한정 할인가 | REQ-051, REQ-012 | TC-279, TC-280, TC-281, TC-282, TC-283, TC-363, TC-381, TC-415, TC-416 | 검토중 |
| POL-062 | 주문 | 주문 금액 구성(상품 금액·선교비·배송비·예치금) | REQ-050, REQ-018, REQ-020, REQ-021, REQ-022, REQ-017 | TC-274, TC-282, TC-283, TC-284, TC-285, TC-286, TC-287, TC-288, TC-305, TC-306, TC-327, TC-328, TC-360, TC-366, TC-373, TC-374 | 확정 |
| POL-063 | 주문 | 고기 배송비·박스 자동 구성 | REQ-054, REQ-057, REQ-011 | TC-284, TC-287, TC-289, TC-290, TC-291, TC-292, TC-293, TC-294, TC-310, TC-313, TC-319, TC-323, TC-353, TC-360, TC-361, TC-362 | 검토중 |
| POL-069 | 주문 | 배송비 규칙 설정 | REQ-062, REQ-054, REQ-059 | TC-284, TC-289, TC-290, TC-291, TC-353, TC-354, TC-355, TC-356, TC-357, TC-358, TC-359, TC-360, TC-361, TC-362 | 검토중 |
| POL-064 | 결제 | 그룹 예치금 기록 | REQ-052 | TC-295, TC-296, TC-297, TC-298, TC-299, TC-300, TC-333 | 검토중 |
| POL-065 | 결제 | 예치금 결제 사용·반환 | REQ-053, REQ-020, REQ-021, REQ-022, REQ-023, REQ-064 | TC-286, TC-301, TC-302, TC-303, TC-304, TC-305, TC-306, TC-327, TC-330, TC-383, TC-408, TC-409, TC-410, TC-411, TC-412 | 확정 |
| POL-070 | 주문 | 구독 판매·구독 신청 | REQ-063, REQ-012 | TC-423, TC-424, TC-425, TC-426, TC-427, TC-428, TC-429, TC-430 | 검토중 |
| POL-071 | 결제 | 구독 묶음 결제 | REQ-064, REQ-053, REQ-040 | TC-431, TC-432, TC-433, TC-434, TC-435, TC-436 | 검토중 |
| POL-072 | 주문 | 구독 주문 관리(관리자) | REQ-065, REQ-026, REQ-021 | TC-437, TC-438, TC-439, TC-440, TC-441, TC-442, TC-443, TC-444 | 검토중 |
| POL-066 | 배송 | 포장 묶음·포장 리스트 | REQ-056, REQ-026 | TC-307, TC-308, TC-309, TC-310, TC-311, TC-312, TC-325, TC-331 | 미확정 |
| POL-067 | 배송 | 박스별 품목표 | REQ-057 | TC-313, TC-314, TC-315 | 검토중 |

## 1. 회원/인증 정책

> 가입 화면은 없다. 담당자는 관리자나 같은 그룹의 현 담당자가, 관리자(직원)는 관리자가 등록한다 (D-35). 담당자 계정에는 비밀번호가 없다. 담당자는 텔레그램으로 로그인하고, 첫 로그인 때 텔레그램 계정이 연결되며 본인 개인정보 수집·이용에 동의한다 (D-119, D-120, POL-073). 관리자(직원)는 등록할 때 받은 초기 비밀번호로 첫 로그인하고 새 비밀번호를 정한다 (D-124, POL-005).

### POL-001 접근 통제·로그인 유지

- **규칙** (한 문장): 공개 경로를 뺀 모든 화면과 `/api/*`는 유효한 세션이 있어야 쓸 수 있고, 세션은 로그인 후 **담당자 — 로그인 유지 켬 30일 · 끔 12시간(만료 시각이 없는 세션 쿠키), 관리자 12시간**이 지나면 만료된다 (D-25, D-121).
- **적용 시점**: 모든 화면 진입, 모든 `/api/*` 요청, 담당자 텔레그램 로그인 `GET /api/auth/telegram/start`·`GET /api/auth/telegram/callback`(POL-073), 직원 로그인 `POST /api/auth/staff-login`(POL-052), 로그아웃 `POST /api/auth/logout`
- **위반/실패 시 처리**
  - 세션 없이 화면에 들어오면 차단한다. 요청한 경로를 `returnTo`로 보존하고 로그인 화면으로 보낸다 — `/admin/*`·`/logistics/*` 화면이면 직원 로그인 `/admin/login`, 그 밖의 화면이면 담당자 로그인 `/login`(POL-052). 문구는 없다.
  - 세션 없이 API를 호출하면 차단한다. HTTP 401, `{"code":"AUTH_REQUIRED","message":"로그인이 필요합니다."}`. 데이터는 돌려주지 않는다.
  - 사용 중 세션이 만료되면(화면이 401을 받으면) 「로그인 시간이 지났습니다. 다시 로그인해 주세요.」를 보여 준 뒤 로그인 화면으로 보낸다(관리자는 `/admin/login`, 담당자는 `/login`, POL-052).
  - 주문서(REQ-018)를 쓰던 중 만료되면 다시 로그인해 주문서로 돌아왔을 때 서버에 저장된 그룹 주문서를 불러온다(POL-051). 브라우저 `sessionStorage` 복원은 하지 않는다(POL-051로 대체). 만료 직전 1초 안의 입력은 저장되지 않았을 수 있다.
  - **세션 발급** (spec-review 2026-12-03 #7): 시스템은 로그인 성공(텔레그램·직원)과 첫 로그인 동의 완료 때 세션 ID를 **반드시** 새로 발급하고 이전 ID를 무효로 해야 한다. 세션 쿠키 속성: `HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, Domain 속성 없음.
  - **도메인별 세션** (D-128 — D-126의 「한 브라우저에 세션 1개」를 없앰): 세션 쿠키는 도메인마다 따로다(Domain 속성 없음 = host-only). 시스템은 한 도메인의 로그인·로그아웃으로 다른 도메인의 세션을 **절대** 끝내서는 안 된다. 담당자(`market.…`)·관리자(`market-admin.…`)는 같은 브라우저에서 둘 다 로그인해 동시에 쓸 수 있다.
- **예외**
  - 공개 경로: 화면 `/login`, `/admin/login`(직원 로그인, POL-052), `/login-help`(로그인 도움말), `/policies`(약관·정책, POL-043)와 API `GET /api/auth/telegram/start`, `GET /api/auth/telegram/callback`(POL-073), `POST /api/auth/staff-login`, `GET /api/public/contact`(관리자 연락처), `GET /api/public/business-info`(하단 사업자 정보), `GET /api/public/policies`(약관·정책 본문), `GET /healthz`(데이터 없음), 정적 파일.
  - 외부 호출 경로(세션 대신 다른 방법으로 검증): `POST /api/payments/webhook`(토스 웹훅 — 받은 내용을 믿지 않고 토스 결제 조회로 다시 확인한다, POL-029), `POST /api/telegram/webhook`(텔레그램 봇 — 봇 등록 때 정한 비밀 토큰이 `X-Telegram-Bot-Api-Secret-Token` 헤더와 같을 때만 처리, 다르면 HTTP 401, POL-040).
  - 카드 결제창이 돌려보내는 결과 화면 `/orders/{id}/pay/result`는 공개 경로가 아니다. 같은 브라우저의 세션으로 들어온다. 세션이 없으면 로그인 뒤 그 경로로 돌아와 결제 승인을 이어 한다(POL-041).
  - 시스템은 `returnTo`(p)를 p가 문자열이고, `/`로 시작하고, `//`로 시작하지 않고, `\`를 포함하지 않고, 제어 문자(U+0000 ~ U+001F, U+007F)를 포함하지 않고, `new URL(p, 현재 출처).origin`이 현재 출처와 같을 때만 **반드시** 써야 한다. 그렇지 않으면 시스템은 `returnTo`를 무시하고 역할별 첫 화면으로 보낸다(외부 주소 리다이렉트 방지, spec-review 2026-12-03 #1).
  - 역할 변경, 사용 중지·그룹 이동(POL-008), 임시 비밀번호 발급(POL-005, 직원 계정), 텔레그램 연결 해제(POL-073, D-123), 관리자의 연결된 담당자 휴대폰번호 수정(POL-073)이 일어나면 그 사용자의 모든 세션을 즉시 만료한다(「제안값」). 관리자 내 정보 비밀번호 변경(POL-003, D-124)이 성공하면 요청을 보낸 세션만 남기고 나머지 세션을 즉시 만료한다(D-97). 만료된 세션의 처리는 이 정책의 사용 중 만료와 같다.
  - 모든 응답에 `X-Robots-Tag: noindex, nofollow`를 붙이고, `robots.txt`는 `Disallow: /`이다(REQ-001). 단 `/policies`는 PG 심사를 위해 로그인 없이 열리지만 검색엔진 수집은 막는다.
- **검증 의사코드**:

  ```js
  const SESSION_HOURS = { 관리자: 12 };   // D-25 — 담당자는 로그인 유지 켬 30일·끔 12시간(POL-073, D-121)
  const sessionHours = s => s.role === "담당자" ? (s.remember ? SESSION_HOURS_REMEMBER : SESSION_HOURS_NO_REMEMBER) : SESSION_HOURS[s.role];
  const PUBLIC = ["/login", "/admin/login", "/login-help", "/policies", "/healthz",
                  "/api/auth/telegram/start", "/api/auth/telegram/callback", "/api/auth/staff-login", "/api/public/contact", "/api/public/business-info", "/api/public/policies"];
  const EXTERNAL = { "/api/payments/webhook": verifyByTossLookup, "/api/telegram/webhook": verifyTelegramSecret };
  function checkPol001(req) {
    if (PUBLIC.includes(req.path) || req.isStatic) return ok();
    if (EXTERNAL[req.path]) return EXTERNAL[req.path](req);
    const s = req.session;
    const expired = !s || now() - s.loginAt > hours(sessionHours(s)) || s.revokedAt;   // 로그인 유지 끔은 만료 시각 없는 세션 쿠키 + 서버 만료 12시간(#15) — 브라우저 세션 복원으로 쿠키가 남아도 12시간에 끝남
    if (expired) {
      return req.isApi ? block("AUTH_REQUIRED", { status: 401 })
                       : redirect(loginPathFor(req.path) + "?returnTo=" + encodeURIComponent(req.fullPath));   // POL-052
    }
    touchLastSeen(s.user);                                            // 마지막 접속 시각, 1시간에 1번(POL-057)
    return checkPol008(s.user, req)                                    // 계정 상태
        ?? (s.role === "담당자" ? checkConsentSession(s, req)          // 담당자: 첫 로그인 동의(POL-073)
                                : checkPol005Session(s, req));         // 관리자: 비밀번호 변경 필요(POL-005)
  }
  function safeReturnTo(p, role, origin = currentOrigin()) {        // spec-review 2026-12-03 #1 — `/\evil.example.com` 거부
    if (typeof p !== "string" || !p.startsWith("/") || p.startsWith("//") || p.includes("\\")
        || /[\u0000-\u001F\u007F]/.test(p)) return homeOf(role);
    try { return new URL(p, origin).origin === origin ? p : homeOf(role); } catch { return homeOf(role); }
  }
  const SESSION_COOKIE = { httpOnly: true, secure: true, sameSite: "Lax", path: "/" };   // Domain 속성 없음 = host-only — 도메인마다 따로(D-128, #7)
  function createSession(u, opts = {}, req = currentReq()) {         // 로그인 성공(텔레그램·직원)·첫 로그인 동의 완료 때(#7)
    if (req.session) sessions.invalidate(req.session.id);           // 이전 세션 ID 무효 — 이 도메인의 세션만(D-128)
    const s = sessions.create(u, opts);                              // 새 세션 ID
    setCookie("sid", s.id, opts.cookie === "persistent" ? { ...SESSION_COOKIE, maxAge: opts.hours * 3600 } : SESSION_COOKIE);   // 끔: 만료 시각 없는 세션 쿠키(#15)
    return s;
  }
  ```

- **관련 요구사항**: REQ-001, REQ-005, REQ-034, REQ-042, REQ-043
- **관련 화면**: SCR-001, SCR-004, SCR-005, SCR-006, SCR-007, SCR-008, SCR-009, SCR-010, SCR-016, SCR-017, SCR-018, SCR-024, SCR-030, SCR-035, SCR-049
- **관련 테스트**: TC-010, TC-011, TC-012, TC-013, TC-014, TC-015, TC-021, TC-034, TC-035, TC-047, TC-196, TC-232, TC-267, TC-369, TC-466, TC-483

### POL-002 휴대폰번호·연락처 형식

- **규칙** (한 문장): 입력값에서 하이픈·공백·점을 지운 뒤, **계정 휴대폰번호는 `010`으로 시작하는 11자리 숫자**, **수령인 연락처는 `0`으로 시작하는 9~11자리 숫자**(「제안값」, 모임집 일반전화 허용)여야 한다.
- **적용 시점**: 직원 로그인(REQ-043), 담당자 텔레그램 로그인의 번호 정규화(REQ-005, POL-073), 담당자 등록·엑셀 일괄 등록(REQ-002, REQ-030), 직원 등록(REQ-007), 수령인 등록·수정·엑셀 등록(REQ-008, REQ-010), 주문서 새 배송지 입력(REQ-018), 운영 설정의 고객센터 전화(POL-034, 수령인 형식). 서버와 화면 모두 검사한다.
- **위반/실패 시 처리**
  - 계정 휴대폰번호가 형식에 맞지 않으면 차단한다. 문구: 「휴대폰번호를 확인해 주세요. 010으로 시작하는 11자리 숫자입니다.」
  - 수령인 연락처가 형식에 맞지 않으면 차단한다. 문구: 「연락처를 확인해 주세요. 0으로 시작하는 9~11자리 숫자입니다.」
  - 직원 로그인 화면에서는 형식 오류도 POL-004의 실패 문구로만 보여 준다(계정 존재 여부를 드러내지 않음). 텔레그램이 준 번호가 계정 형식이 아니면 POL-073의 「등록되지 않은 휴대폰번호입니다.」로 처리한다.
- **예외**: 저장은 숫자만 한다. 화면 표기는 11자리면 `010-1234-5678`, 10자리면 `02-1234-5678`(02 시작) 또는 `031-123-4567`, 9자리면 `02-123-4567`로 하이픈을 넣는다.
- **검증 의사코드**:

  ```js
  const normPhone = s => String(s ?? "").replace(/[\s.\-]/g, "");
  function checkAccountPhone(input) {
    const p = normPhone(input);
    return /^010\d{8}$/.test(p) ? ok(p) : block("PHONE_INVALID", { status: 400 });
  }
  function checkRecipientPhone(input) {
    const p = normPhone(input);
    return /^0\d{8,10}$/.test(p) ? ok(p) : block("CONTACT_INVALID", { status: 400 });
  }
  ```

- **관련 요구사항**: REQ-002, REQ-005, REQ-007, REQ-008, REQ-010, REQ-030
- **관련 화면**: SCR-001, SCR-009, SCR-014, SCR-015, SCR-016, SCR-018, SCR-023, SCR-024, SCR-025, SCR-028
- **관련 테스트**: TC-001, TC-002, TC-028, TC-036, TC-041, TC-103

### POL-003 비밀번호 규칙

- **규칙** (한 문장): **관리자(직원) 계정의** 비밀번호는 **8~64자**이고 **영문자 1자 이상과 숫자 1자 이상**을 포함하며 공백을 쓸 수 없다 (D-24, D-124). 상한 64자는 「제안값」이다.
- **적용 시점**: 관리자(직원)가 초기·임시 비밀번호로 직원 로그인한 뒤 새 비밀번호 설정(REQ-005, REQ-006, REQ-043), 관리자 내 정보에서 비밀번호 변경. 둘 다 `POST /api/auth/password`다 (D-124)
- **위반/실패 시 처리**
  - 규칙에 맞지 않으면 차단한다. 문구: 「비밀번호는 8자 이상, 영문과 숫자를 함께 넣어 주세요.」
  - [비밀번호 확인] 값이 다르면 차단한다. 문구: 「비밀번호가 서로 다릅니다. 다시 입력해 주세요.」
  - 새 비밀번호가 받은 초기·임시 비밀번호와 같으면 차단한다. 문구: 「받은 비밀번호와 다른 비밀번호를 정해 주세요.」
  - 관리자 내 정보에서 바꿀 때 시스템은 [현재 비밀번호]를 **반드시** 받아 확인해야 한다. 비어 있거나 맞지 않으면 차단한다. HTTP 400 `PW_CURRENT_WRONG`, 문구: 「현재 비밀번호가 맞지 않습니다.」 (D-97)
  - 현재 비밀번호 확인 실패는 그 계정 휴대폰번호의 로그인 실패 횟수(POL-004)에 더한다. 5번째 실패면 시스템은 그 번호를 10분 잠그고 그 계정의 모든 세션을 **반드시** 끝내야 한다. HTTP 429 `LOGIN_LOCKED`, 문구는 POL-004 잠금 문구다. 현재 비밀번호가 맞으면 실패 횟수를 0으로 돌린다 (D-114)
  - 관리자 내 정보에서 바꾸는 데 성공하면 시스템은 이 요청을 보낸 세션만 남기고 그 계정의 다른 세션을 **반드시** 모두 끝내야 한다. 다른 기기는 다음 요청에서 로그인 화면으로 간다(POL-001) (D-97). 성공 문구: 「비밀번호를 바꾸었습니다. 다른 기기에서는 로그아웃됩니다.」 (D-118)
- **예외**: 초기·임시 비밀번호 세션의 새 비밀번호 설정(`mustChangePw`, POL-005)은 현재 비밀번호를 받지 않는다 — 받은 비밀번호로 이미 로그인했다. 저장은 NFR-006에 따라 솔트를 넣은 단방향 해시로만 한다. 담당자 계정에는 비밀번호가 없다 (D-119). 담당자 세션이 `POST /api/auth/password`를 부르면 POL-033의 HTTP 403 `FORBIDDEN`이다(「비밀번호 변경」은 관리자만).
- **검증 의사코드**:

  ```js
  function checkPol003(pw, confirm, issuedPw, current = null, session = null) {   // current·session: 내 정보 변경일 때만(D-97)
    if (session && !session.user.mustChangePw) {
      if (!(current && verifyHash(current, session.user.pwHash))) return failCurrentPw(session);   // D-114
      failCounter.clear(session.user.phone);
    }
    if (typeof pw !== "string" || pw.length < 8 || pw.length > 64 || /\s/.test(pw)
        || !/[A-Za-z]/.test(pw) || !/[0-9]/.test(pw)) return block("PW_RULE", { status: 400 });
    if (pw !== confirm) return block("PW_MISMATCH", { status: 400 });
    if (issuedPw && pw === issuedPw) return block("PW_SAME_AS_ISSUED", { status: 400 });
    return ok();
  }
  function failCurrentPw(session) {                   // POL-004 실패 횟수에 합산(D-114)
    const phone = session.user.phone, n = (failCounter.get(phone)?.count ?? 0) + 1;
    if (n >= MAX_FAIL) {
      failCounter.set(phone, { count: 0, lockedUntil: now() + LOCK_MIN * 60e3 });
      sessions.revokeAll(session.user.id);
      return block("LOGIN_LOCKED", { status: 429, until: failCounter.get(phone).lockedUntil });
    }
    failCounter.set(phone, { count: n });
    return block("PW_CURRENT_WRONG", { status: 400 });
  }
  function afterPwChanged(session) {                     // 내 정보 변경 성공 뒤(D-97)
    if (!session.user.mustChangePw) sessions.revokeAllExcept(session.user.id, session.id);
  }
  ```

- **관련 요구사항**: REQ-005, REQ-006
- **관련 화면**: SCR-005, SCR-016
- **관련 테스트**: TC-019, TC-042, TC-465, TC-466, TC-467, TC-475

### POL-004 로그인 실패 잠금

- **규칙** (한 문장): 같은 휴대폰번호로 **5회 연속** 로그인에 실패하면 그 번호는 **10분** 동안 로그인할 수 없다(「제안값」 5회·10분).
- **적용 시점**: 직원 로그인 `POST /api/auth/staff-login`(POL-052), 관리자 내 정보 비밀번호 변경의 현재 비밀번호 확인(POL-003, D-114). 두 곳의 실패를 휴대폰번호 하나로 합쳐 센다. 시스템은 담당자 텔레그램 로그인(POL-073)의 거부를 실패 횟수에 **절대** 더해서는 안 된다 — 담당자 계정에는 비밀번호가 없다 (D-119)
- **위반/실패 시 처리**
  - 휴대폰번호 형식 오류, 없는 계정, 비밀번호 불일치는 모두 같은 문구로 차단한다. HTTP 401, 문구: 「휴대폰번호 또는 비밀번호가 맞지 않습니다.」
  - 잠긴 번호로 로그인하면 비밀번호가 맞아도 차단한다. HTTP 429, 문구: 「로그인을 5번 잘못 시도해서 {해제시각}까지 로그인할 수 없습니다. 비밀번호가 기억나지 않으면 관리자에게 문의해 주세요.」
  - 실패와 잠금은 처리 기록(POL-035)에 남긴다.
- **예외**: 로그인에 성공하면 실패 횟수를 0으로 돌린다. 담당자 계정 번호로 직원 로그인을 하면 담당자 계정에는 비밀번호가 없으므로 비밀번호 불일치와 같이 실패로 센다(POL-052, D-119). 관리자가 임시 비밀번호를 발급하면(POL-005) 잠금이 풀린다. 없는 계정 번호도 같은 방식으로 세어 계정 존재 여부를 드러내지 않는다.
- **검증 의사코드**:

  ```js
  const MAX_FAIL = 5, LOCK_MIN = 10;
  function login(phoneInput, pw) {                    // 직원 로그인(POL-052 loginAt)만 — 담당자는 POL-073
    const phone = normPhone(phoneInput);
    const c = failCounter.get(phone);
    if (c?.lockedUntil > now()) return block("LOGIN_LOCKED", { status: 429, until: c.lockedUntil });
    const u = users.findByPhone(phone, "관리자");                 // 직원 계정만 찾음 — 같은 번호의 담당자 계정은 무시(D-126, spec-review 2026-12-03 #9)
    if (!u || !verifyHash(pw, u.pwHash)) {
      const n = (c?.count ?? 0) + 1;
      failCounter.set(phone, n >= MAX_FAIL ? { count: 0, lockedUntil: now() + LOCK_MIN * 60e3 } : { count: n });
      return block("LOGIN_FAILED", { status: 401 });
    }
    failCounter.clear(phone);
    return checkPol008Login(u) ?? checkPol005Login(u) ?? createSession(u);
  }
  ```

- **관련 요구사항**: REQ-005, REQ-043
- **관련 화면**: SCR-035, SCR-016
- **관련 테스트**: TC-001, TC-002, TC-003, TC-005, TC-021, TC-475

### POL-005 임시·초기 비밀번호

- **규칙** (한 문장): **관리자(직원) 계정**을 등록할 때 발급하는 **초기 비밀번호**와 관리자가 **관리자(직원) 계정**의 비밀번호 분실 때 발급하는 **임시 비밀번호**는 **영문 소문자·숫자 10자**이고, 초기 비밀번호는 **7일**, 임시 비밀번호는 **24시간** 동안만 쓸 수 있으며(10자 형식·화면 1회 표시 = D-105, 「제안값」 7일·24시간), 그것으로 로그인하면 새 비밀번호를 정하기 전에는 다른 화면으로 갈 수 없다 (D-16, D-35, D-124).
- **적용 시점**
  - 초기 비밀번호: 직원 등록 `POST /api/admin/users`. 담당자 등록·엑셀 일괄 등록(POL-006)에는 없다 (D-119)
  - 임시 비밀번호: 관리자 사용자 관리의 직원 행 [임시 비밀번호 발급] `POST /api/admin/users/{id}/temp-password`
  - 직원 로그인, 이후 모든 요청
- **위반/실패 시 처리**
  - 초기 비밀번호는 등록 완료 화면에 한 번만 보여 준다. 문구: 「{이름} 님의 초기 비밀번호: {값} — 이 화면을 닫으면 다시 볼 수 없습니다. {만료시각}까지 첫 로그인을 하도록 전해 주세요.」
  - 임시 비밀번호는 발급 즉시 기존 비밀번호와 세션을 모두 무효로 하고 로그인 잠금을 풀며, 발급 화면에 한 번만 보여 준다. 문구: 「임시 비밀번호: {값} — 이 화면을 닫으면 다시 볼 수 없습니다. {만료시각}까지 쓸 수 있습니다.」
  - 초기·임시 비밀번호로 로그인한 세션이 새 비밀번호 설정 외 화면·API에 접근하면 차단하고 설정 화면 `/password/new`로 보낸다. API는 HTTP 403, `{"code":"PW_CHANGE_REQUIRED","message":"새 비밀번호를 먼저 정해 주세요."}`.
  - 만료된 초기·임시 비밀번호로 로그인하면 차단한다. HTTP 401, 문구: 「받은 비밀번호의 유효 시간이 지났습니다. 관리자에게 다시 요청해 주세요.」
  - 관리자가 자기 계정에 임시 비밀번호를 발급하려 하면 차단한다. HTTP 400, 문구: 「자기 계정에는 임시 비밀번호를 발급할 수 없습니다. 비밀번호는 내 정보에서 바꿔 주세요.」
  - 담당자는 임시 비밀번호를 발급할 수 없다(D-16, 관리자만). 담당자 화면에는 버튼이 없고 API는 HTTP 403 `FORBIDDEN`(POL-033).
  - 시스템은 담당자 계정에 초기·임시 비밀번호를 **절대** 발급해서는 안 된다 (D-119). 담당자 계정에 임시 비밀번호 발급을 요청하면 차단한다. HTTP 400 `NO_PASSWORD_MEMBER`, 문구: 「담당자는 비밀번호 없이 텔레그램으로 로그인합니다. 로그인이 안 되면 텔레그램 연결을 해제해 주세요.」 시스템은 작업 메뉴의 [임시 비밀번호 발급]을 담당자 줄에서 흐리게(누를 수 없음, D-82 관례) **반드시** 보여야 한다 (spec-review 2026-12-03 #29, D-123 — 담당자는 [텔레그램 연결 해제], POL-073).
- **예외**: 혼동하기 쉬운 문자 `0 o 1 l i`는 쓰지 않는다. 직원이 초기 비밀번호로 처음 로그인할 때는 새 비밀번호 설정과 함께 본인 개인정보 동의를 받는다(POL-036). 초기 비밀번호 만료 전에 첫 로그인을 못 했으면 다른 관리자가 임시 비밀번호를 발급한다(같은 흐름). 직원(관리자)이 초기·임시 비밀번호로 직원 로그인(POL-052)하면 새 비밀번호 설정 화면을 거치고, 설정 후 관리자 대시보드 `/admin`으로 간다(직원 역할은 관리자 하나, D-89). 담당자의 첫 로그인 완료 시각은 첫 로그인 동의를 마친 시각이다(POL-073, POL-057).
- **검증 의사코드**:

  ```js
  const PW_LEN = 10, CHARSET = "abcdefghjkmnpqrstuvwxyz23456789";
  const VALID_HOURS = { initial: 24 * 7, temp: 24 };
  function issuePassword(actor, target, kind) {          // kind: "initial" | "temp"
    if (kind === "temp" && actor.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    if (target.role === "담당자") return block("NO_PASSWORD_MEMBER", { status: 400 });   // D-119 — 담당자 계정에는 비밀번호가 없다
    if (kind === "temp" && actor.id === target.id) return block("TEMP_PW_SELF", { status: 400 });
    const pw = randomString(CHARSET, PW_LEN), expiresAt = now() + hours(VALID_HOURS[kind]);
    users.update(target.id, { pwHash: hash(pw), mustChangePw: true, issuedPwExpiresAt: expiresAt });
    if (kind === "temp") { sessions.revokeAll(target.id); failCounter.clear(target.phone); }
    audit(kind === "temp" ? "TEMP_PW_ISSUED" : "INITIAL_PW_ISSUED", { by: actor.id, target: target.id });
    return ok({ pw, expiresAt });                          // 응답에만 1회 포함
  }
  function checkPol005Login(u) {
    if (u.mustChangePw && u.issuedPwExpiresAt < now()) return block("ISSUED_PW_EXPIRED", { status: 401 });
    return null;
  }
  function checkPol005Session(s, req) {
    if (!s.user.mustChangePw || ["/password/new", "/api/auth/password", "/api/auth/logout"].includes(req.path)) return ok();
    return req.isApi ? block("PW_CHANGE_REQUIRED", { status: 403 }) : redirect("/password/new");
  }
  ```

- **관련 요구사항**: REQ-005, REQ-006, REQ-007, REQ-043
- **관련 화면**: SCR-005, SCR-024, SCR-035
- **관련 테스트**: TC-018, TC-020, TC-021, TC-022, TC-023, TC-025, TC-030, TC-035, TC-040, TC-044, TC-045, TC-392, TC-397, TC-467

### POL-073 담당자 텔레그램 로그인

- **규칙** (한 문장): 담당자는 `/login`의 [텔레그램으로 로그인]으로만 로그인하고, 시스템은 텔레그램이 준 휴대폰번호가 `사용` 담당자 계정의 휴대폰번호와 같을 때만 세션을 **반드시** 만들어야 한다 (D-119, D-120).
- **적용 시점**: 로그인 시작 `GET /api/auth/telegram/start?remember=1|0&returnTo=`, 콜백 `GET /api/auth/telegram/callback?code=&state=`, 동의 `POST /api/auth/consent`, 관리자 연결 해제 `DELETE /api/admin/members/{id}/telegram`(본문 `{ "memo": "…" }`, D-129), 관리자 번호 수정 `PUT /api/admin/users/{id}`, 동의 기록이 없는 담당자 세션의 모든 요청(POL-001·POL-008 다음), 직원 세션의 `/consent`·`POST /api/auth/consent`
- **위반/실패 시 처리**
  - **로그인 흐름**
    1. [텔레그램으로 로그인] → start: 시스템은 누를 때마다 새 `state`(10분 유효, 「제안값」)와 PKCE(S256) 값을 만들고 `remember`·`returnTo`와 함께 서버에 저장한다. 시스템은 같은 `state` 값을 쿠키 `tg_state`(`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/api/auth/telegram`, `Max-Age=600`)로도 **반드시** 줘야 한다 (spec-review 2026-12-03 #2). 그 뒤 시스템은 `https://oauth.telegram.org/auth`로 보낸다. scope = `openid profile phone telegram:bot_access`. 시작이 실패하면 시스템은 `/login?error=TG_AUTH_FAILED`로 **반드시** 보내야 한다 (#31). [텔레그램으로 로그인]을 누를 때 브라우저가 오프라인(`navigator.onLine === false`)이면 화면은 시작 주소로 이동하지 않고 `/login`의 오류 영역에 「인터넷에 연결되어 있지 않습니다. 연결을 확인한 뒤 다시 눌러 주세요.」(「제안」)를 **반드시** 보여야 한다. 버튼은 다시 누를 수 있다 (D-134). 브라우저가 온라인으로 알리지만 실제로 연결되지 않은 경우는 브라우저 기본 오류 화면이다.
    2. callback: 시스템은 쿼리 `state`가 쿠키 `tg_state`와 같고 서버 기록이 10분 안일 때만 **반드시** 처리해야 한다 (#2). 다르거나 없으면 시스템은 `/login`으로 **반드시** 보내야 한다. 문구는 「로그인 시간이 지났습니다. 다시 시도해 주세요.」다(`TG_STATE_EXPIRED`). `state`를 만든 지 10분이 지났을 때도 같다. 다른 브라우저로 옮긴 콜백 주소는 쿠키 `tg_state`가 없으므로 `TG_STATE_EXPIRED`다. 시스템은 처리 결과와 관계없이 `tg_state` 쿠키와 서버 기록을 **반드시** 지워야 한다 (#2).
    3. 사용자가 텔레그램 화면에서 취소했으면(`error=access_denied`) 시스템은 `/login`으로 **반드시** 보내야 한다. 문구는 없다 (#38).
    4. 시스템은 code를 토큰으로 바꾸고 ID 토큰을 검증한다: 서명(텔레그램 JWKS, RS256), `iss` = `https://oauth.telegram.org`, `aud` = 봇 Client ID, `exp`. 시스템은 검증에 실패한 토큰으로 세션을 **절대** 만들어서는 안 된다. ID 토큰의 `id`가 양의 정수가 아니면 시스템은 `TG_AUTH_FAILED`로 **반드시** 거부해야 한다 (#20). 토큰 교환·JWKS 조회가 실패해도 `TG_AUTH_FAILED`다 (#31). 실패하면 시스템은 `/login`으로 **반드시** 보내야 한다. 문구 「텔레그램 로그인에 실패했습니다. 잠시 뒤 다시 시도해 주세요.」를 보여 주고(`TG_AUTH_FAILED`) 처리 기록(POL-035)에 남긴다.
    5. ID 토큰에 `phone_number`가 없으면(휴대폰번호 제공에 동의하지 않음) 문구 「휴대폰번호 제공에 동의해야 로그인할 수 있습니다. 다시 시도해 주세요.」를 보여 준다(`TG_PHONE_REQUIRED`).
    6. 번호 정규화: 숫자만 남기고, `82`로 시작하면 `82`를 `0`으로 바꾼다(예: `821012345678` → `01012345678`). 결과가 POL-002 계정 형식(010 + 8자리)이 아니면 「등록되지 않은 휴대폰번호입니다.」와 같이 처리한다.
    7. 시스템은 텔레그램 사용자 ID(`id`)로 연결된 계정을 먼저 찾는다. 판단 순서: 텔레그램 ID로 찾기 → (찾으면) 상태 검사(8단계) → 번호 갱신 / 번호로 담당자 찾기 → (찾으면) 상태 검사(8단계) → 연결 (#18).
       - 연결된 계정이 있고 정규화한 번호가 그 계정 번호와 다를 때(D-122):
         - 다른 **담당자** 계정이 그 번호를 쓰면 `TG_PHONE_TAKEN`, 문구 「텔레그램의 휴대폰번호가 다른 계정에 등록되어 있습니다. 관리자에게 문의해 주세요.」. 시스템은 이때 세션을 **절대** 만들어서는 안 된다. 처리 기록에 대상 계정 ID와 함께 남긴다 (#17).
         - 그 번호를 쓰는 다른 담당자 계정이 없으면(직원 계정만 쓰는 번호도 포함, D-126) 시스템은 계정 번호를 새 번호로 **반드시** 바꿔야 한다. 처리 기록 `PHONE_CHANGED_BY_TELEGRAM`(대상 계정만, 휴대폰번호는 기록에 남기지 않는다 — REQ-046)을 남긴다.
       - 연결된 계정이 없으면 시스템은 번호로 **담당자** 계정을 찾는다. 같은 번호의 직원 계정은 이 단계에서 찾지 않는다 (D-126).
         - 담당자 계정도 직원 계정도 없음 → `PHONE_NOT_REGISTERED`, 문구 「등록되지 않은 휴대폰번호입니다.」 (D-120). 처리 기록에 남긴다.
         - 담당자 계정은 없고 같은 번호의 직원(관리자) 계정만 있음 → `STAFF_LOGIN_ONLY`, 문구 「직원 계정은 직원 로그인 화면에서 로그인해 주세요.」 + [직원 로그인으로] → `/admin/login` (POL-052).
         - 다른 텔레그램 사용자 ID가 이미 연결된 담당자 → `TG_ALREADY_LINKED`, 문구 「이 휴대폰번호는 다른 텔레그램 계정에 연결되어 있습니다. 관리자에게 문의해 주세요.」. 처리 기록에 대상 계정 ID와 함께 남긴다 (#17).
         - 연결되지 않은 담당자 → 시스템은 텔레그램 사용자 ID·텔레그램 이름(`name`)을 저장해 연결한다. 처리 기록 `TELEGRAM_LINKED`. 텔레그램 이름은 앞뒤 공백을 지우고 64자까지 저장한다(「제안값」, 넘으면 64자에서 자름). 비어 있으면 화면에 「텔레그램」으로 보인다 (#35).
    8. 계정 상태 검사: 시스템은 7단계에서 계정을 찾은 직후, 번호를 바꾸거나 텔레그램을 연결하기 **전에** 이 검사를 **반드시** 해야 한다. `사용 중지` 계정이면 시스템은 `/login?error=ACCOUNT_DISABLED`(HTTP 302)로 **반드시** 보내야 한다. 문구는 POL-008 「사용이 중지된 계정입니다. 관리자에게 문의해 주세요.」 그대로다. 직원 로그인 `POST /api/auth/staff-login`의 사용 중지는 HTTP 403 `ACCOUNT_DISABLED` 그대로다 (#19).
    9. 시스템은 토큰 응답의 `scope`에 `telegram:bot_access`가 있을 때만 텔레그램 사용자 ID를 알림 채팅 ID로 **반드시** 저장해야 한다 (D-125, D-131, POL-040). 없으면 시스템은 알림 채팅 ID를 **반드시** 비워야 한다. 이때도 로그인은 그대로 진행한다 (D-131).
    10. 세션 생성(아래 로그인 유지, 세션 ID 새로 발급 — POL-001). 본인 개인정보 동의 기록이 없으면 `/consent`(SCR-049)로, 있으면 `returnTo`(POL-001 `safeReturnTo`) 또는 주문하기 `/orders/new`로 보낸다.
    11. **동시 처리** (#6): 시스템은 7 ~ 10단계(계정 조회 ~ 연결·번호 갱신 ~ 세션 생성)를 한 트랜잭션에서 계정 행을 잠그고(`SELECT … FOR UPDATE`) **반드시** 처리해야 한다. 관리자 연결 해제·번호 수정도 같은 행을 잠근다. 먼저 잠근 쪽이 끝난 뒤 나머지가 바뀐 상태로 다시 검사한다(해제가 먼저면 콜백은 연결되지 않은 계정으로 처리).
  - **로그인 유지** (D-121)
    - SCR-001에 체크 「이 기기에서 로그인 유지」를 둔다. 기본값: User-Agent에 `Mobi`가 있으면 켬, 없으면 끔(「제안값」 기기 판정 기준).
    - 켬 → 만료 30일 영구 쿠키(D-25). 끔 → 시스템은 만료 시각이 없는 세션 쿠키로 발급하고 서버 만료를 12시간(「제안값」)으로 **반드시** 둬야 한다 (#15). 브라우저가 세션 복원을 켜 두면 닫았다 열어도 남을 수 있고, 이때도 12시간이 지나면 끝난다.
  - 콜백은 브라우저 이동이라 HTTP 상태로 거부를 알리지 않는다. 시스템은 거부할 때 `/login?error={오류 코드}`로 **반드시** 보내야 한다(HTTP 302). SCR-001은 `error` 값의 문구를 [5] 오류 영역에 보이고, 위 목록에 없는 값은 무시한다. 위반 처리 문구는 모두 SCR-001 버튼 위 오류 영역에 보인다. 시스템은 텔레그램 로그인 거부를 로그인 실패 잠금(POL-004)에 **절대** 세어서는 안 된다 — 담당자 계정에는 비밀번호가 없다 (D-119). 거부·장애로 `/login`에 돌아오면 [텔레그램으로 로그인](SCR-001 [3])을 다시 누를 수 있고, 시스템은 누를 때마다 새 `state`를 **반드시** 만들어야 한다 (#31).
  - **첫 로그인 동의** (POL-036): 동의 기록이 없는 담당자 세션은 동의 전 허용 목록 밖의 화면·API에 **절대** 들어가서는 안 된다. 동의 전 허용 목록 = `/consent`, `GET /api/me`, `POST /api/auth/consent`, `POST /api/auth/logout` + 공개 경로(POL-001 목록). 공개 경로는 동의 전에도 열린다 (#24·#25). 시스템은 화면 요청을 `/consent`로 **반드시** 보내야 하고, API는 HTTP 403 `{"code":"CONSENT_PENDING","message":"개인정보 수집·이용 동의를 먼저 해 주세요."}`로 막는다. 담당자가 동의하면 시스템은 첫 로그인 완료 시각을 저장한다(POL-057). 이때 시스템은 세션 ID를 새로 발급한다(POL-001, #7).
    - 이미 동의한 담당자가 `/consent`에 오면 시스템은 `/orders/new`로 **반드시** 보내야 한다. 이미 동의한 담당자의 `POST /api/auth/consent`는 기록을 새로 만들지 않고 HTTP 200이다 (#27).
    - 시스템은 관리자 도메인(`market-admin.…`)에 `/consent` 화면과 `POST /api/auth/consent`를 **절대** 두어서는 안 된다. 관리자 도메인의 그 요청은 HTTP 404다 (D-132). 직원 세션 쿠키는 담당자 도메인에 가지 않으므로(D-128) 담당자 도메인의 세션은 언제나 담당자 세션이다.
  - **관리자 [텔레그램 연결 해제]** (D-123): SCR-028 그룹 상세·SCR-024 사용자 관리·SCR-039 담당자 사용 현황의 작업 메뉴에 둔다. 시스템은 [텔레그램 연결 해제]를 **연결된 담당자** 줄에서만 누를 수 있게 **반드시** 해야 한다. 연결되지 않은 줄에서는 흐리게(누를 수 없음, D-82 관례) 보인다 (#29). 시스템은 `사용 중지` 담당자도 연결돼 있으면 해제를 **반드시** 허용해야 한다 — 분실 복구는 사용 중지 여부와 관계없다 (#30).
    - 본인 확인 방법은 정하지 않고 관리자 재량에 맡긴다 (D-129).
    - 확인 창 「{이름} 님의 텔레그램 연결을 해제할까요? 모든 기기에서 로그아웃되고, 다음에 텔레그램으로 로그인할 때 등록된 휴대폰번호({휴대폰번호})로 다시 연결됩니다.」 [취소] [해제](화면 관례 순서). 확인 창(SCR-024 [15] · SCR-028 [22] · SCR-039 [11])에는 입력 「확인 메모」(필수, 1~200자 「제안값」, 자리 표시 「본인 확인 방법 (예: 같은 그룹 담당자에게 확인)」)를 둔다 (D-129). 메모 길이는 앞뒤 공백을 지운 뒤 센다(0장 사유 칸 공통 규칙과 같음). 메모가 비어 있으면 [해제]는 비활성이다. 완료 토스트 「텔레그램 연결을 해제했습니다.」
    - API `DELETE /api/admin/members/{id}/telegram`은 본문 `{ "memo": "…" }`를 받는다. 메모가 비어 있으면 시스템은 HTTP 400 `MEMO_REQUIRED` 「확인 메모를 입력해 주세요.」로 **반드시** 막아야 한다. 200자를 넘으면 0장 글자 수 초과 공통 문구(`TOO_LONG`)로 막는다 (D-129).
    - 시스템은 해제할 때 텔레그램 사용자 ID·텔레그램 이름·알림 채팅 ID를 지우고 그 담당자의 모든 세션을 **반드시** 끝내야 한다. 처리 기록 `TELEGRAM_UNLINKED`(관리자 ID, 확인 메모 — D-129). 관리자의 담당자 연결 해제는 담당자 계정의 알림 채팅 ID만 지운다(같은 번호의 직원 계정은 그대로, POL-040 #34).
    - 담당자가 다른 담당자의 연결을 해제하려 하면 차단한다. HTTP 403 `FORBIDDEN`(POL-033).
  - **관리자 번호 수정** (D-127): 관리자가 **연결된** 담당자의 휴대폰번호를 바꾸면 시스템은 텔레그램 연결도 함께 **반드시** 해제해야 한다(위 해제와 같은 효과, 처리 기록 `TELEGRAM_UNLINKED`). 번호 수정으로 인한 자동 해제는 확인 메모를 받지 않는다 (D-129). SCR-028 [12] 이름·번호 고치기 창 안내 문구: 「휴대폰번호를 바꾸면 텔레그램 연결이 해제되고, 새 번호를 쓰는 텔레그램 계정으로 다시 로그인합니다.」 — 연결을 남기면 다음 로그인 때 D-122 자동 갱신이 번호를 되돌리기 때문이다.
- **예외**: 직원(관리자)은 텔레그램 로그인을 쓰지 않는다(D-124). 로그아웃은 이 기기·이 도메인의 세션만 끝내고(D-128) 텔레그램 쪽 로그인은 건드리지 않는다. BotFather에 사이트 주소(Allowed URLs: origin과 콜백 주소)를 등록하고 Client ID·Secret은 배포 설정으로 둔다(NFR-006). 텔레그램 장애로 인증이 안 되면 이미 로그인된 기기는 세션이 끝날 때까지 계속 쓴다. 관리자가 연결을 해제해 다시 연결해도 이미 본인 동의가 있으면 동의를 다시 받지 않는다(POL-036). 가입 화면은 없다(D-35, D-120). 텔레그램 계정이 없는 담당자는 텔레그램을 설치한 뒤 이용한다(D-119, 안내는 SCR-004). 연결되지 않은 담당자나 직원 계정에 연결 해제 API를 부르면 HTTP 409 `TG_NOT_LINKED`, 문구 「연결된 텔레그램이 없습니다.」로 차단한다(화면에서는 흐림이라 누를 수 없다, 「제안값」).
- **검증 의사코드**:

  ```js
  const STATE_TTL_MIN = 10, SESSION_HOURS_REMEMBER = 24 * 30, SESSION_HOURS_NO_REMEMBER = 12;   // D-121, 「제안값」 10분·12시간
  const TG_ISS = "https://oauth.telegram.org", TG_NAME_MAX = 64, MEMO_MAX = 200;              // 「제안값」 64자(#35)·200자(D-129)
  const TG_STATE_COOKIE = { httpOnly: true, secure: true, sameSite: "Lax", path: "/api/auth/telegram", maxAge: 600 };   // 시작한 브라우저에 묶음(#2)
  function telegramStart(req, res) {                                // GET /api/auth/telegram/start — 누를 때마다 새 state(#31)
    const st = { state: randomString(32), verifier: pkceVerifier(), remember: req.query.remember === "1", returnTo: req.query.returnTo, at: now() };
    try { oauthStates.save(st); } catch { return loginError("TG_AUTH_FAILED"); }              // 시작 실패(#31)
    res.setCookie("tg_state", st.state, TG_STATE_COOKIE);                                    // 서버 기록과 같은 값(#2)
    return redirect(`${TG_ISS}/auth?` + qs({ client_id: env.TG_CLIENT_ID, redirect_uri: env.TG_CALLBACK_URL, response_type: "code",
      scope: "openid profile phone telegram:bot_access", state: st.state, code_challenge: s256(st.verifier), code_challenge_method: "S256" }));
  }
  function telegramCallback(req, res) {                             // GET /api/auth/telegram/callback
    const qState = req.query.state, cState = req.cookies.tg_state;
    const st = qState ? oauthStates.take(qState) : null;            // 한 번 쓰면 지움
    if (cState && cState !== qState) oauthStates.delete(cState);    // 쿠키 쪽 서버 기록도 지움(#2)
    res.clearCookie("tg_state", TG_STATE_COOKIE);                   // 처리 결과와 관계없이 지움(#2)
    if (!st || cState !== qState || now() - st.at > STATE_TTL_MIN * 60e3) return loginError("TG_STATE_EXPIRED");   // 다른 브라우저로 옮긴 콜백 포함(#2)
    if (req.query.error === "access_denied") return redirect("/login");               // 사용자가 취소 — 문구 없음
    // 1) 검증 — 토큰 교환·JWKS 조회 실패도 TG_AUTH_FAILED(#31)
    let tok = null, c = null;
    try {
      tok = telegram.exchangeCode(req.query.code, st.verifier);
      c = tok && verifyIdToken(tok.id_token, { jwks: TG_JWKS, alg: "RS256", iss: TG_ISS, aud: env.TG_CLIENT_ID });   // exp 포함
    } catch { c = null; }
    if (!c || !(Number.isSafeInteger(c.id) && c.id > 0)) { audit("TG_AUTH_FAILED", {}); return loginError("TG_AUTH_FAILED"); }   // id는 양의 정수(#20)
    if (!c.phone_number) return loginError("TG_PHONE_REQUIRED");
    const botAccess = String(tok.scope ?? "").split(" ").includes("telegram:bot_access");     // D-131
    const tgName = String(c.name ?? "").trim().slice(0, TG_NAME_MAX);                         // #35 — 비면 화면에 「텔레그램」
    // 2) 번호 정규화
    const phone = normTgPhone(c.phone_number);
    if (!/^010\d{8}$/.test(phone)) return reject("PHONE_NOT_REGISTERED", 403);       // POL-002 계정 형식이 아니면 없는 번호와 같게
    return db.transaction(tx => {                                   // 3) ~ 6) 한 트랜잭션, 계정 행 잠금(#6) — 해제·번호 수정이 먼저 끝났으면 바뀐 상태로 검사
      // 3) 텔레그램 사용자 ID로 찾기 → 상태 검사 → 번호 갱신
      let u = tx.users.findByTelegramId(c.id, { forUpdate: true });                    // SELECT … FOR UPDATE
      if (u && checkPol008Login(u)) return loginError("ACCOUNT_DISABLED");             // 상태 검사 먼저(8단계) — /login?error=ACCOUNT_DISABLED 302(#19)
      if (u && u.phone !== phone) {                                                     // D-122
        const other = tx.users.findByPhone(phone, "담당자", { forUpdate: true });      // 같은 번호의 직원 계정은 허용(D-126)
        if (other && other.id !== u.id) return reject("TG_PHONE_TAKEN", 409, u.id);     // 세션 없음, 대상 계정 ID(#17)
        audit("PHONE_CHANGED_BY_TELEGRAM", { target: u.id });                           // 번호는 남기지 않음(REQ-046)
        tx.users.update(u.id, { phone }); u.phone = phone;
      }
      // 4) 번호로 담당자 찾기 → 상태 검사 → 연결
      if (!u) {
        u = tx.users.findByPhone(phone, "담당자", { forUpdate: true });                // 담당자 계정만 찾음(D-126)
        if (!u) return tx.users.findByPhone(phone, "관리자") ? loginError("STAFF_LOGIN_ONLY")   // 직원 계정만 있으면 직원 로그인 안내(POL-052)
                      : reject("PHONE_NOT_REGISTERED", 403);                           // D-120
        if (checkPol008Login(u)) return loginError("ACCOUNT_DISABLED");                // 연결 전에 상태 검사(8단계, #18·#19)
        if (u.telegramId) return reject("TG_ALREADY_LINKED", 409, u.id);               // 대상 계정 ID(#17)
        tx.users.update(u.id, { telegramId: c.id, telegramName: tgName });
        audit("TELEGRAM_LINKED", { target: u.id });
      }
      // 5) 채팅 ID → 6) 세션 → 7) 동의 분기 (상태 검사는 위에서 끝남)
      tx.users.update(u.id, { telegramChatId: botAccess ? c.id : null });              // D-125 — 봇 권한이 없으면 비우고 로그인은 진행(D-131)
      createSession(u, { remember: st.remember, hours: st.remember ? SESSION_HOURS_REMEMBER : SESSION_HOURS_NO_REMEMBER,
                         cookie: st.remember ? "persistent" : "browser-session" }, req);   // 새 세션 ID(POL-001, #7)
      touchLastSeen(u, { force: true });                                               // POL-057
      return consents.hasSelf(u.id) ? redirect(safeReturnTo(st.returnTo, u.role))
                                    : redirect("/consent?returnTo=" + encodeURIComponent(st.returnTo ?? ""));
    });
  }
  const normTgPhone = s => { const d = String(s ?? "").replace(/\D/g, ""); return d.startsWith("82") ? "0" + d.slice(2) : d; };
  function reject(code, status, targetId = null) {                  // 처리 기록(POL-035), 실패 횟수(POL-004)에 넣지 않음
    audit(code, targetId ? { target: targetId } : {});              // 대상 계정을 찾은 거부만 대상 ID — 휴대폰번호는 어떤 기록에도 남기지 않음(REQ-046, #17)
    return loginError(code, { status });
  }
  // loginError(code): /login?error={code}로 보낸다(HTTP 302). SCR-001 [5] 오류 영역에 code의 문구를 보인다
  const CONSENT_OPEN = ["GET /consent", "GET /api/me", "POST /api/auth/consent", "POST /api/auth/logout"];   // 동의 전 허용 목록 — 공개 경로는 POL-001이 먼저 통과(#24·#25)
  function checkConsentSession(s, req) {                            // POL-001에서 담당자 세션마다
    if (consents.hasSelf(s.user.id)) return req.path === "/consent" ? redirect("/orders/new") : ok();   // 이미 동의(#27)
    if (CONSENT_OPEN.includes(`${req.method} ${req.path}`)) return ok();
    return req.isApi ? block("CONSENT_PENDING", { status: 403 })   // POL-036 CONSENT_REQUIRED(400)와 다른 코드
                     : redirect("/consent");
  }
  function consentSubmit(req, s, checked, returnTo) {               // POST /api/auth/consent — 담당자 도메인에만 있다(관리자 도메인은 404, D-132)
    if (consents.hasSelf(s.user.id)) return ok({ next: safeReturnTo(returnTo, "담당자") });   // 이미 동의 — 기록을 새로 만들지 않고 200(#27)
    const r = requireConsent("self", checked, s.user); if (r.failed) return r;   // POL-036 CONSENT_REQUIRED 400
    recordConsent(s.user, null, "self");
    onConsent(s.user);                                              // 첫 로그인 완료 시각(POL-057)
    createSession(s.user, s.opts, req);                             // 세션 ID 새로 발급(POL-001, #7)
    return ok({ next: safeReturnTo(returnTo, "담당자") });
  }
  function unlinkTelegram(actor, memberId, memo, { auto = false } = {}) {   // DELETE /api/admin/members/{id}/telegram 본문 { "memo": "…" } (D-123, D-129)
    if (actor.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    const m = String(memo ?? "").trim();
    if (!auto && !m) return block("MEMO_REQUIRED", { status: 400 });                    // 「확인 메모를 입력해 주세요.」
    if (!auto && m.length > MEMO_MAX) return block("TOO_LONG", { status: 400, field: "확인 메모", max: MEMO_MAX });   // 0장 글자 수 초과 공통 문구
    return db.transaction(tx => {
      const member = tx.users.get(memberId, { forUpdate: true });                     // 콜백과 같은 행 잠금(#6)
      if (member.role !== "담당자" || !member.telegramId) return block("TG_NOT_LINKED", { status: 409 });   // 「제안값」 — 상태(사용 중지)는 보지 않음(#30)
      tx.users.update(member.id, { telegramId: null, telegramName: null, telegramChatId: null });   // 담당자 계정만 — 같은 번호의 직원 계정은 그대로(#34)
      sessions.revokeAll(member.id);
      audit("TELEGRAM_UNLINKED", { by: actor.id, target: member.id, memo: auto ? null : m });   // 번호 수정 자동 해제는 메모 없음(D-129)
      return ok();
    });
  }
  function onAdminPhoneEdit(actor, member, newPhone) {              // PUT /api/admin/users/{id} — D-127, 같은 계정 행을 잠근 트랜잭션 안(#6)
    if (member.role === "담당자" && member.telegramId && newPhone !== member.phone) unlinkTelegram(actor, member.id, null, { auto: true });
  }
  ```

- **관련 요구사항**: REQ-005, REQ-001, REQ-006, REQ-033, REQ-048
- **관련 화면**: SCR-001, SCR-004, SCR-049, SCR-016, SCR-024, SCR-028, SCR-039
- **관련 테스트**: TC-476, TC-477, TC-478, TC-479, TC-480, TC-481, TC-482, TC-483, TC-484, TC-485, TC-486, TC-487, TC-488, TC-489, TC-490

### POL-006 그룹·담당자 등록

- **규칙** (한 문장): 그룹은 **그룹 이름 1~20자(전체에서 중복 불가)와 지역 1~20자**를 갖고, 담당자는 **이름 1~20자, 휴대폰번호(POL-002 계정 형식, 담당자 계정끼리 중복 불가 — 같은 번호의 직원 계정 1개는 허용, D-126), 그룹 1개**를 가지며, 한 그룹의 `사용` 담당자는 **10명**까지이고, **관리자는 단건·엑셀(1,000행·5MB)로 모든 그룹에, 담당자는 단건으로 자기 그룹에만** 등록한다(「제안값」 10명·1,000행·5MB) (D-35).
- **적용 시점**: 그룹 등록·수정·삭제 `POST/PUT/DELETE /api/admin/groups`, 관리자 담당자 등록 `POST /api/admin/groups/{id}/members`, 담당자의 같은 그룹 담당자 등록 `POST /api/my-group/members`, 엑셀 일괄 등록·조정 `POST /api/admin/members/upload`
- **위반/실패 시 처리**
  - 그룹 이름·지역이 비거나 20자를 넘으면 차단한다. HTTP 400, 문구: 「{항목}을(를) 확인해 주세요. 1~20자입니다.」 (예: 「그룹 이름을 확인해 주세요. 1~20자입니다.」)
  - 같은 그룹 이름이면 차단한다. HTTP 409, 문구: 「같은 이름의 그룹이 있습니다.」
  - 담당자·수령인·주문이 하나라도 있는 그룹을 지우려 하면 차단한다. HTTP 409, 문구: 「이 그룹에 담당자·수령인·주문이 있어 지울 수 없습니다. 이름만 바꿀 수 있습니다.」
  - 예치금 내역(POL-064)이 있는 그룹을 지우려 하면 차단한다. HTTP 409 `GROUP_HAS_DEPOSIT`, 문구: 「이 그룹에 예치금 내역이 있어 지울 수 없습니다. 이름만 바꿀 수 있습니다.」
  - 담당자 이름이 비면 「이름을 입력해 주세요.」, 20자를 넘으면 「이름은 20자까지 쓸 수 있습니다.」로 차단한다. HTTP 400. 휴대폰번호 형식은 POL-002 문구.
  - 같은 역할의 계정(담당자 등록이면 담당자 계정, 직원 등록이면 직원 계정)에 이미 등록된 휴대폰번호면 시스템은 **반드시** 차단해야 한다. 다른 역할 계정의 번호는 차단하지 않는다 — 같은 사람이 직원 계정 1개와 담당자 계정 1개를 쓸 수 있다 (D-126). HTTP 409. 관리자 화면 문구: 「이미 등록된 휴대폰번호입니다: {이름} ({그룹 또는 역할})」. 담당자 화면 문구: 「이미 등록된 휴대폰번호입니다. 관리자에게 문의해 주세요.」(다른 사람의 소속을 드러내지 않음)
  - 그룹의 `사용` 담당자가 10명이면 차단한다. HTTP 409, 문구: 「한 그룹에는 담당자를 10명까지 둘 수 있습니다. 쓰지 않는 담당자의 사용 중지를 관리자에게 요청해 주세요.」
  - 담당자가 다른 그룹에 등록하려 하면 HTTP 403 `FORBIDDEN`(POL-033).
  - 담당자 단건 등록(관리자·같은 그룹 담당자)이 끝나면 문구 「{이름} 님을 등록했습니다. 텔레그램으로 로그인하도록 안내해 주세요.」를 보여 준다. 시스템은 담당자에게 초기 비밀번호를 **절대** 발급해서는 안 된다 (D-119).
  - 엑셀 일괄 등록·조정(관리자)
    - 첫 행이 양식 열 이름(`이름`, `휴대폰번호`, `그룹`)과 다르면 파일 전체를 받지 않는다. 문구: 「양식이 맞지 않습니다. [양식 받기]로 받은 파일을 사용해 주세요.」
    - `.xlsx`가 아니거나 5MB·1,000행을 넘으면 파일 전체를 받지 않는다. 문구: 「엑셀(.xlsx) 파일, 5MB·1,000행 이하만 올릴 수 있습니다.」
    - 행마다 처리한다: 휴대폰번호가 없는 번호면 **새 담당자 계정**(비밀번호 없음, 첫 텔레그램 로그인 때 연결 — POL-073), 이미 있는 담당자 번호면 **이름·그룹을 바꾼다**(그룹이 바뀌면 POL-008 그룹 이동). 정상 행만 반영한다(부분 반영).
    - 결과 문구: 「{등록}명 등록, {변경}명 변경, {실패}건 오류」. 오류 행마다 행 번호와 사유를 보여 준다. 사유 문구: 「이름이 비어 있습니다」, 「이름은 20자까지 쓸 수 있습니다」, 「휴대폰번호 형식이 맞지 않습니다」, 「등록되지 않은 그룹입니다: {그룹}」, 「파일 안에 같은 휴대폰번호가 있습니다」, 「그룹 담당자가 10명을 넘습니다: {그룹}」
    - 결과는 화면의 결과 문구와 오류 행으로만 보여 준다. 결과 파일(초기 비밀번호 열)은 없다 (D-119).
- **예외**: 그룹은 엑셀로 만들지 않는다(그룹 관리 화면에서 먼저 만든다). 이름·그룹 이름·지역은 앞뒤 공백을 지우고 저장한다. 그룹 이름을 바꿔도 이미 제출된 주문의 그룹 이름은 제출 시점 값으로 남는다(POL-039). 담당자 등록 때 텔레그램은 연결하지 않는다. 첫 텔레그램 로그인 때 연결된다(POL-073). 관리자가 연결된 담당자의 휴대폰번호를 고치면 텔레그램 연결도 해제한다(POL-073, D-127). 엑셀에 없는 기존 담당자는 바뀌지 않는다(엑셀로 사용 중지하지 않음).
- **검증 의사코드**:

  ```js
  const MAX_MEMBERS = 10;
  function checkGroup(g, editingId = null) {
    for (const [k, label] of [["name", "그룹 이름"], ["region", "지역"]]) {
      const v = String(g[k] ?? "").trim();
      if (!v || v.length > 20) return block("GROUP_FIELD", { status: 400, field: label });
    }
    if (groups.findByName(g.name.trim()).some(x => x.id !== editingId)) return block("GROUP_DUP", { status: 409 });
    return ok();
  }
  function deleteGroup(id) {
    if (users.countByGroup(id) || recipients.countByGroup(id) || orders.countByGroup(id)) return block("GROUP_IN_USE", { status: 409 });
    if (depositLedger.countByGroup(id)) return block("GROUP_HAS_DEPOSIT", { status: 409 });   // POL-064
    return groups.delete(id);
  }
  function addMember(actor, groupId, input) {
    if (actor.role === "담당자" && actor.groupId !== groupId) return block("FORBIDDEN", { status: 403 });
    const name = String(input.name ?? "").trim();
    if (!name) return block("NAME_REQUIRED", { status: 400 });
    if (name.length > 20) return block("TOO_LONG", { status: 400, field: "이름", max: 20 });
    const p = checkAccountPhone(input.phone); if (p.failed) return p;
    const dup = users.findByPhone(p.value, "담당자");                 // 같은 역할끼리만 중복 검사 — 직원 계정 번호는 허용(D-126)
    if (dup) return block("PHONE_TAKEN", { status: 409, detail: actor.role === "관리자" ? dup : null });
    if (users.countActiveByGroup(groupId) >= MAX_MEMBERS) return block("GROUP_FULL", { status: 409 });
    const u = users.create({ name, phone: p.value, groupId, role: "담당자", status: "사용" });
    audit("MEMBER_ADDED", { by: actor.id, target: u.id, groupId });
    return ok({ user: u });                                 // D-119 — 초기 비밀번호 없음
  }
  ```

- **관련 요구사항**: REQ-002, REQ-030
- **관련 화면**: SCR-016, SCR-023, SCR-028
- **관련 테스트**: TC-025, TC-026, TC-027, TC-028, TC-029, TC-030, TC-031, TC-036, TC-040, TC-041, TC-046, TC-333, TC-485, TC-490

### POL-007 가입·자동 승인 (결번)

D-35로 가입이 없어져 삭제. ID는 재사용하지 않는다.

### POL-008 계정 상태·그룹 이동

- **규칙** (한 문장): 계정 상태는 **`사용` / `사용 중지`** 둘이고 `사용`만 로그인할 수 있으며, 상태 변경과 담당자의 그룹 이동은 **관리자만** 아래 표대로 하고, 자기 계정은 바꿀 수 없다 (D-35).

  | 지금 상태 | 할 수 있는 변경 | 조건 |
  |---|---|---|
  | 사용 | 사용 중지 | 자기 계정은 불가 |
  | 사용 중지 | 사용 | 담당자면 그 그룹 `사용` 담당자가 10명 미만(POL-006) |
  | 사용·사용 중지 (담당자 계정) | 그룹 이동 | 옮길 그룹 `사용` 담당자가 10명 미만 |

- **적용 시점**: 사용자 관리·그룹 상세의 [사용 중지]·[다시 사용] `POST /api/admin/users/{id}/status`, [그룹 바꾸기] `POST /api/admin/users/{id}/group`, 엑셀 일괄 조정(POL-006), 로그인 직후, 모든 요청(POL-001 뒤)
- **위반/실패 시 처리**
  - `사용 중지` 사용자는 세션을 만들지 않는다. HTTP 403 `ACCOUNT_DISABLED`, 문구: 「사용이 중지된 계정입니다. 관리자에게 문의해 주세요.」 사용 중에 중지되면 세션을 즉시 만료한다(POL-001). 담당자 텔레그램 로그인 콜백은 브라우저 이동이라 HTTP 403 대신 `/login?error=ACCOUNT_DISABLED`(HTTP 302)로 보내고 같은 문구를 보인다(POL-073, spec-review 2026-12-03 #19).
  - 표에 없는 변경은 차단한다. HTTP 409, 문구: 「이 계정 상태에서는 바꿀 수 없습니다.」
  - 자기 계정의 상태를 바꾸려 하면 차단한다. HTTP 409, 문구: POL-033과 같은 「자기 계정의 상태는 바꿀 수 없습니다. 다른 관리자에게 요청해 주세요.」
  - 관리자 계정의 그룹을 바꾸려 하면 차단한다. HTTP 409, 문구: 「담당자 계정만 그룹을 바꿀 수 있습니다.」
  - 옮길 그룹이 10명이면 POL-006의 「한 그룹에는 담당자를 10명까지 둘 수 있습니다. …」로 차단한다.
  - [그룹 바꾸기]는 확인 창을 거친다. 문구: 「{이름} 님의 그룹을 바꿉니다. 바꾼 그룹: {새 그룹}. 지금까지의 주문과 주소록은 {원래 그룹}에 남고, 바꾼 뒤에는 {새 그룹}의 주문과 주소록만 봅니다.」 [그룹 바꾸기] [취소]
- **예외**: 계정은 삭제하지 않는다(주문 이력 보존). 관리자는 계정의 이름·휴대폰번호를 고칠 수 있다(POL-002·POL-006 중복 검사, 「제안값」). 연결된 담당자의 휴대폰번호를 바꾸면 텔레그램 연결도 해제한다(POL-073, D-127). 휴대폰번호 중복 검사는 같은 역할의 계정끼리만 한다(POL-006, D-126). 사용 중지해도 그 사람이 낸 주문은 그룹에 남아 그대로 진행되고, `결제대기` 주문은 같은 그룹의 다른 담당자가 결제하거나 결제 기한이 지나면 자동 취소된다(POL-028). 담당자는 같은 그룹 담당자를 사용 중지할 수 없고, 사용 중지는 관리자만 한다 (D-103). 그룹 이동·사용 중지는 그 사용자의 세션을 모두 만료한다.
- **검증 의사코드**:

  ```js
  const STATUS_TRANSITIONS = { "사용": ["사용 중지"], "사용 중지": ["사용"] };
  function changeStatus(admin, target, to) {
    if (admin.id === target.id) return block("SELF_CHANGE", { status: 409 });   // POL-033과 같은 코드·문구
    if (!STATUS_TRANSITIONS[target.status]?.includes(to)) return block("STATUS_TRANSITION", { status: 409 });
    if (to === "사용" && target.role === "담당자" && users.countActiveByGroup(target.groupId) >= MAX_MEMBERS) return block("GROUP_FULL", { status: 409 });
    users.update(target.id, { status: to });
    if (to === "사용 중지") sessions.revokeAll(target.id);
    audit("USER_STATUS", { by: admin.id, target: target.id, to });
    return ok();
  }
  function moveGroup(admin, target, groupId) {
    if (admin.id === target.id) return block("SELF_CHANGE", { status: 409 });
    if (target.role !== "담당자") return block("MOVE_NOT_MEMBER", { status: 409 });
    if (users.countActiveByGroup(groupId) >= MAX_MEMBERS) return block("GROUP_FULL", { status: 409 });
    audit("USER_GROUP", { by: admin.id, target: target.id, from: target.groupId, to: groupId });
    users.update(target.id, { groupId }); sessions.revokeAll(target.id);
    return ok();
  }
  function checkPol008(user, req) {
    return user.status === "사용" ? null : block("ACCOUNT_DISABLED", { status: 403 });
  }
  const checkPol008Login = u => (u.status === "사용" ? null : block("ACCOUNT_DISABLED", { status: 403 }));
  ```

- **관련 요구사항**: REQ-002, REQ-007
- **관련 화면**: SCR-001, SCR-024, SCR-028
- **관련 테스트**: TC-017, TC-030, TC-032, TC-033, TC-034, TC-392, TC-393, TC-399, TC-489

### POL-052 직원 로그인 분리

- **규칙** (한 문장): 담당자 로그인은 **`/login`의 텔레그램 로그인(POL-073)으로만**, 관리자 로그인은 **`/admin/login`의 휴대폰번호 + 비밀번호(`POST /api/auth/staff-login`)로만** **반드시** 이루어져야 한다 (D-50, D-119, D-124).
- **적용 시점**: 담당자 텔레그램 로그인 콜백 `GET /api/auth/telegram/callback`(POL-073), 직원 로그인 `POST /api/auth/staff-login`, 세션 없는 화면 접근 시 로그인 화면으로 보내기(POL-001), 로그아웃 `POST /api/auth/logout` 뒤 이동, 세션 만료 뒤 이동
- **위반/실패 시 처리**
  - 텔레그램이 준 휴대폰번호의 **담당자 계정**이 없고 **직원 계정**만 있으면 시스템은 세션을 **절대** 만들어서는 안 된다 (D-126, spec-review 2026-12-03 #10). 시스템은 `/login?error=STAFF_LOGIN_ONLY`(HTTP 302, POL-073)로 보낸다. 문구: 「직원 계정은 직원 로그인 화면에서 로그인해 주세요.」 + 문구 안 링크 [직원 로그인으로] → `/admin/login`. 같은 번호의 담당자 계정이 있으면 그 담당자 계정으로 로그인된다. 이 차단은 로그인 실패 횟수(POL-004)와 관계없다.
  - **담당자 계정** 번호로 `/api/auth/staff-login`에 오면 담당자 계정에는 비밀번호가 없으므로 POL-004 실패로 처리한다. HTTP 401, 문구: 「휴대폰번호 또는 비밀번호가 맞지 않습니다.」 시스템은 직원 로그인에서 계정 종류를 **절대** 드러내서는 안 된다 (D-119). `MEMBER_LOGIN_ONLY`는 없앴다.
  - 비밀번호가 틀리거나 계정이 없으면 직원 로그인 화면은 POL-004의 실패 문구 「휴대폰번호 또는 비밀번호가 맞지 않습니다.」를 쓴다(계정 종류를 드러내지 않음).
  - 직원 로그인 화면에는 고정 안내 「담당자는 담당자 로그인 화면에서 텔레그램으로 로그인합니다.」와 [담당자 로그인으로] → `/login`이 **반드시** 있어야 한다 (D-119).
- **예외**
  - 세션 없이 `/admin/*`·`/logistics/*` 화면에 들어오면 `/admin/login?returnTo=…`, 그 밖의 화면은 `/login?returnTo=…`로 보낸다(POL-001).
  - 관리자의 [로그아웃]과 세션 만료 뒤 이동은 `/admin/login`, 담당자는 `/login`이다.
  - 세션은 도메인마다 따로다(D-128 — D-126의 「한 브라우저에 세션 1개」를 없앰, POL-001). 이미 유효한 **관리자** 세션으로 `/admin/login`(관리자 도메인)에 오면 시스템은 관리자 대시보드 `/admin`으로 **반드시** 보내야 한다. 이미 유효한 **담당자** 세션으로 `/login`(담당자 도메인)에 오면 시스템은 주문하기 `/orders/new`로 **반드시** 보내야 한다. 시스템은 한 도메인의 로그인·로그아웃으로 다른 도메인의 세션을 **절대** 끝내서는 안 된다 — 같은 브라우저에서 담당자·관리자로 동시에 로그인해 쓸 수 있다.
  - `/login` 화면에는 직원 로그인 링크를 두지 않는다(「제안값」 — 담당자 화면을 단순하게). 직원은 주소를 즐겨찾기한다.
  - 직원 로그인 화면의 비밀번호 분실 안내: 「비밀번호가 기억나지 않으면 다른 관리자에게 임시 비밀번호 발급을 요청해 주세요.」 (SCR-004로 보내지 않음)
  - 직원이 초기·임시 비밀번호로 로그인하면 새 비밀번호 설정 화면(SCR-005)을 거친다(POL-005). 설정 후 역할 첫 화면으로 간다.
  - 로그인 실패 잠금(POL-004)은 직원 로그인에만 적용한다. 사용 중지(POL-008) 문구는 두 화면이 같다. 받은 비밀번호 만료(POL-005)는 직원 로그인에만 있다.
  - 하단 사업자 정보는 다른 화면과 같이 둔다(POL-043).
  - 성공한 직원 로그인은 처리 기록에 남긴다(POL-035, 「제안값」). 담당자 로그인 성공은 남기지 않고 마지막 접속 시각만 갱신한다(POL-057).
- **검증 의사코드**:

  ```js
  const ENDPOINT_ROLES = { "/api/auth/staff-login": ["관리자"] };   // 담당자는 텔레그램 로그인(POL-073) — /api/auth/login 없음(D-119)
  function loginAt(endpoint, phoneInput, pw) {
    const phone = normPhone(phoneInput);
    const c = failCounter.get(phone);                                    // 직원 로그인·관리자 현재 비밀번호 확인이 같은 카운터(POL-004)
    if (c?.lockedUntil > now()) return block("LOGIN_LOCKED", { status: 429, until: c.lockedUntil });
    const u = users.findByPhone(phone, "관리자");                      // 직원 계정만 찾음 — 같은 번호의 담당자 계정은 무시(D-126)
    if (!u || !u.pwHash || !verifyHash(pw, u.pwHash)) return countFailure(phone);   // POL-004 LOGIN_FAILED 401 — 담당자 계정은 pwHash 없음(D-119)
    failCounter.clear(phone);
    const r = checkPol008Login(u) ?? checkPol005Login(u); if (r) return r;
    const s = createSession(u);                                         // 새 세션 ID·이전 ID 무효 — 이 도메인 세션만(POL-001, #7, D-128)
    audit("STAFF_LOGIN", { by: u.id });
    touchLastSeen(u, { force: true });                                  // POL-057
    return ok({ session: s, next: u.mustChangePw ? "/password/new" : homeOf(u.role) });
  }
  const loginPathFor = path => /^\/(admin|logistics)(\/|$)/.test(path) ? "/admin/login" : "/login";
  const logoutTarget = role => role === "담당자" ? "/login" : "/admin/login";
  const homeOf = role => ({ 담당자: "/orders/new", 관리자: "/admin" })[role];   // 담당자 첫 화면 = 주문하기(D-76). `/`는 `/orders/new`로 보낸다
  ```

- **관련 요구사항**: REQ-043, REQ-005
- **관련 화면**: SCR-001, SCR-005, SCR-035
- **관련 테스트**: TC-001, TC-007, TC-008, TC-009, TC-010, TC-014, TC-015, TC-016, TC-017, TC-023, TC-047, TC-369, TC-479, TC-490

### POL-057 담당자 사용 현황

- **규칙** (한 문장): 시스템은 담당자마다 **첫 로그인 완료 시각**(첫 로그인 동의 완료, SCR-049)과 **마지막 접속 시각**을 **반드시** 저장하고, 관리자 화면에서 `사용` 담당자를 **첫 로그인 전 · 장기 미접속 · 정상** 3가지로 나눠 보여 줘야 한다 (D-55, D-119 — 「초기 비밀번호 만료」 없앰).

  | 구분 | 조건 |
  |---|---|
  | 첫 로그인 전 | 첫 로그인 완료 시각이 없음 |
  | 장기 미접속 | 첫 로그인은 했고 마지막 접속이 **90일** 넘게 지남(「제안값」, OI-35) |
  | 정상 | 나머지 |

- **적용 시점**: 로그인 성공(마지막 접속 갱신), 세션으로 API를 호출할 때 마지막 갱신 후 **1시간**이 지났으면 갱신(「제안값」 — 담당자 세션이 30일이라 로그인만으로는 접속을 알 수 없음), 첫 로그인 동의 완료 `POST /api/auth/consent`(첫 로그인 완료 시각, 한 번만, POL-073), 관리자 담당자 사용 현황 `GET /api/admin/members/activity?status=&group=&q=&page=`
- **위반/실패 시 처리**
  - 차단 대상이 없다. 결과가 0건이면 「조건에 맞는 담당자가 없습니다.」를 보여 준다.
  - 화면에 보이는 값 — 요약 카드: 사용 중 담당자 수 · 첫 로그인 완료 {n}명({%}) · 결제 1번 이상 {n}명({%}) · 장기 미접속 {n}명 · 사용 중 담당자가 없는 그룹 {n}개(누르면 그룹 관리 SCR-023). 사용 중 담당자가 0명이면 비율은 「—」다 (spec-review 2026-12-03 #37). 표 열: 그룹 · 이름 · 휴대폰번호(가리지 않음, POL-037 예외) · 구분 · 등록일 · 첫 로그인 · 마지막 접속(「{n}일 전」 + 날짜, 없으면 「—」) · 마지막 결제일 · 텔레그램(연결/—) · 작업
  - 작업 메뉴: [텔레그램 연결 해제](POL-073의 확인 창·확인 메모·문구·처리 기록 그대로, D-123, D-129), [그룹 상세] → SCR-028. 시스템은 [텔레그램 연결 해제]를 텔레그램이 연결된 행에서만 누를 수 있게 **반드시** 해야 한다. 연결되지 않은 행에서는 흐리게(누를 수 없음, D-82 관례) 보인다 (spec-review 2026-12-03 #29). 시스템은 이 화면에 [임시 비밀번호 발급]을 **절대** 두어서는 안 된다 (D-119).
- **예외**
  - 사용 중지 담당자는 목록에 없다(사용자 관리에서 본다). 직원(관리자)은 이 화면에 없다.
  - 기본 정렬: 구분(첫 로그인 전 → 장기 미접속 → 정상) 다음 그룹 이름.
  - 엑셀 다운로드는 두지 않는다(「제안값」 — 휴대폰번호가 들어가므로).
  - 마지막 접속 갱신은 처리 기록에 남기지 않는다.
  - 등록 뒤 오래 연결되지 않은 휴대폰번호가 다른 사람에게 재배정되는 위험은 받아들인다. 관리자는 「첫 로그인 전」 목록으로 오래된 미연결 계정을 확인해 사용 중지한다 (D-130, PRD 리스크 20).
  - 「결제 1번 이상」은 결제 기록의 결제자(카드: 결제창을 연 담당자, 가상계좌: 발급한 담당자) 기준이며 POL-054 담당자 사용률과 같은 기준이다.
- **검증 의사코드**:

  ```js
  const LONG_IDLE_DAYS = 90, TOUCH_EVERY_MIN = 60;
  function touchLastSeen(u, { force = false } = {}) {                  // 로그인 성공·세션 API 호출마다
    if (force || !u.lastSeenAt || now() - u.lastSeenAt >= TOUCH_EVERY_MIN * 60e3) users.update(u.id, { lastSeenAt: now() });
  }
  function onConsent(u) { if (!u.firstLoginAt) users.update(u.id, { firstLoginAt: now() }); }   // 첫 로그인 동의 완료(POL-073)
  function activityClass(m) {
    if (!m.firstLoginAt) return "첫 로그인 전";
    return now() - m.lastSeenAt > LONG_IDLE_DAYS * 24 * 3600e3 ? "장기 미접속" : "정상";
  }
  const ORDER = ["첫 로그인 전", "장기 미접속", "정상"];   // D-119 — 「초기 비밀번호 만료」 없앰
  const ratio = (n, total) => (total === 0 ? "—" : percent(n, total));   // 사용 중 담당자 0명이면 「—」(#37)
  function listActivity(filter) {
    return users.find({ role: "담당자", status: "사용", ...filter })
      .map(m => ({ ...m, cls: activityClass(m), actions: [{ label: "텔레그램 연결 해제", enabled: !!m.telegramId }, { label: "그룹 상세", enabled: true }] }))   // 연결 안 된 행은 흐림(#29)
      .sort((a, b) => ORDER.indexOf(a.cls) - ORDER.indexOf(b.cls) || a.groupName.localeCompare(b.groupName));
  }
  ```

- **관련 요구사항**: REQ-048, REQ-006
- **관련 화면**: SCR-039, SCR-028, SCR-023
- **관련 테스트**: TC-018, TC-043, TC-044, TC-045, TC-254, TC-394, TC-397, TC-476

## 2. 콘텐츠/데이터 정책

### 2.1 주소록

### POL-009 수령인 입력 규칙

- **규칙** (한 문장): 수령인은 **유형(개별/모임집), 이름 1~20자, 연락처(POL-002 수령인 형식), 주소 검색으로 고른 우편번호·기본주소, 상세주소 0~100자, 구역(그룹 목록에서 선택), 구분 메모 0~30자**를 갖고, 같은 그룹 주소록 안에서 이름(공백 제거)과 연락처가 모두 같은 수령인은 둘일 수 없으며, 주소록은 그룹당 **2,000건**까지다(「제안값」 글자 수 상한·2,000건).
- **적용 시점**: 수령인 등록·수정 `POST/PUT /api/recipients`, 주문서에서 새 배송지 입력(REQ-018), 엑셀 일괄 등록(POL-010)
- **위반/실패 시 처리**
  - 필수 항목(유형·이름·연락처·우편번호·기본주소·구역)이 비면 차단한다. 문구: 「{항목}을(를) 입력해 주세요.」
  - 이름 20자·상세주소 100자·구분 메모 30자를 넘으면 차단한다. 문구: 「{항목}은(는) {n}자까지 쓸 수 있습니다.」 (예: 「상세주소는 100자까지 쓸 수 있습니다.」)
  - 우편번호·기본주소는 주소 검색 결과를 고른 값만 받는다. 직접 입력한 값이면 차단한다. 문구: 「[주소 검색]으로 주소를 골라 주세요.」
  - 구역이 같은 지역의 그룹이 아니면 차단한다. 문구: 「같은 지역의 그룹만 구역으로 고를 수 있습니다.」
  - 중복이면 차단한다. 문구: 「같은 이름과 연락처의 수령인이 이미 있습니다.」
  - 2,000건이 차면 차단한다. 문구: 「수령인은 2,000명까지 저장할 수 있습니다. 쓰지 않는 수령인을 지운 뒤 추가해 주세요.」
  - 수령인 동의 체크가 없으면 차단한다(POL-036).
- **예외**: 구역 칸의 값은 그룹 목록(POL-006)에서 그 담당자 그룹과 **지역이 같은 그룹**만 고르며, 기본값은 담당자 자기 그룹이다. 화면 라벨은 「구역」이다. 유형이 `모임집`이면 이름 칸에 모임집 이름(예: 안성 모임집)을 쓴다. 수령인은 그 그룹 담당자들에게만 보인다(POL-039).
- **검증 의사코드**:

  ```js
  function checkPol009(group, r, editingId = null) {
    for (const k of ["type", "name", "contact", "zip", "address", "zoneGroupId"]) if (!r[k]) return block("REQUIRED", { field: k });
    if (!["개별", "모임집"].includes(r.type)) return block("REQUIRED", { field: "type" });
    for (const [k, label, max] of [["name", "이름", 20], ["addressDetail", "상세주소", 100], ["memo", "구분 메모", 30]])
      if (String(r[k] ?? "").trim().length > max) return block("TOO_LONG", { status: 400, field: label, max });
    if (checkRecipientPhone(r.contact).failed) return block("CONTACT_INVALID");
    if (!addressToken.verify(r.addressToken, r.zip, r.address)) return block("ADDRESS_NOT_SELECTED");   // 주소 검색 결과만
    if (groups.get(r.zoneGroupId)?.region !== group.region) return block("ZONE_OTHER_REGION", { status: 400 });
    const dup = recipients.findByGroup(group.id).find(x => x.id !== editingId
      && normName(x.name) === normName(r.name) && x.contact === normPhone(r.contact));
    if (dup) return block("RECIPIENT_DUP", { status: 409 });
    if (!editingId && recipients.countByGroup(group.id) >= 2000) return block("RECIPIENT_LIMIT", { status: 409 });
    return ok();
  }
  const normName = s => String(s ?? "").replace(/\s/g, "");
  ```

- **관련 요구사항**: REQ-008, REQ-009
- **관련 화면**: SCR-008, SCR-009, SCR-013, SCR-014, SCR-015, SCR-018
- **관련 테스트**: TC-100, TC-101, TC-102, TC-103, TC-104, TC-105, TC-106, TC-107, TC-108, TC-111, TC-112, TC-113, TC-115, TC-119, TC-121, TC-129, TC-321, TC-322, TC-468

### POL-010 수령인 엑셀 일괄 등록

- **규칙** (한 문장): 수령인 엑셀은 **`.xlsx`, 5MB·500행 이하**이고(「제안값」), 행마다 POL-009로 검사하며, **주소 문자열은 주소 검색 결과가 정확히 1건일 때만** 우편번호·기본주소로 바꿔 등록하고, 정상 행만 자기 그룹 주소록에 등록한다.
- **적용 시점**: 담당자 주소록의 [엑셀로 등록] `POST /api/recipients/upload`
- **위반/실패 시 처리**
  - 업로드 전에 동의 체크(POL-036 일괄 문구)가 없으면 업로드 버튼이 눌리지 않는다.
  - 첫 행이 양식 열 이름(`유형`, `이름`, `연락처`, `주소`, `상세주소`, `구역`, `구분 메모`)과 다르면 파일 전체를 받지 않는다. 문구: 「양식이 맞지 않습니다. [양식 받기]로 받은 파일을 사용해 주세요.」
  - 형식·크기·행 수를 넘으면 파일 전체를 받지 않는다. 문구: 「엑셀(.xlsx) 파일, 5MB·500행 이하만 올릴 수 있습니다.」
  - 결과 문구: 「{성공}명 등록, {실패}명 오류」. 오류 행은 행 번호와 사유를 보여 주고 [오류 행 받기]로 오류 행과 사유 열만 담은 엑셀을 내려받게 한다.
  - 사유 문구: 「유형은 '개별' 또는 '모임집'으로 적어 주세요」, 「이름이 비어 있습니다」, 「연락처가 비어 있습니다」, 「{항목}은(는) {n}자까지 쓸 수 있습니다」(이름 20자·상세주소 100자·구분 메모 30자), 「연락처 형식이 맞지 않습니다」, 「주소를 찾을 수 없습니다」, 「주소가 여러 곳으로 검색됩니다. 도로명주소로 정확히 적어 주세요」, 「등록되지 않은 구역입니다: {구역}」, 「같은 지역의 그룹만 구역으로 적을 수 있습니다: {구역}」, 「이미 주소록에 있는 수령인입니다」, 「파일 안에 같은 수령인이 있습니다」, 「수령인은 2,000명까지 저장할 수 있습니다」
- **예외**: `구역` 칸에는 그룹 이름을 적는다. 비면 담당자 자기 그룹으로 넣는다. `구분 메모`·`상세주소`는 비어도 된다. 모바일·PC 모두 파일 선택으로 올릴 수 있다.
- **검증 의사코드**:

  ```js
  const HEADER = ["유형", "이름", "연락처", "주소", "상세주소", "구역", "구분 메모"];
  async function uploadRecipients(user, file, consentChecked) {
    const group = groups.get(user.groupId);
    if (!consentChecked) return block("CONSENT_REQUIRED");
    if (!file.name.endsWith(".xlsx") || file.size > 5 * 2 ** 20) return block("UPLOAD_LIMIT");
    const rows = readXlsx(file);
    if (!sameArray(rows.header, HEADER)) return block("UPLOAD_HEADER");
    if (rows.data.length > 500) return block("UPLOAD_LIMIT");
    const seen = new Set(), result = { ok: [], errors: [] };
    for (const [i, row] of rows.data.entries()) {
      const hits = await addressSearch(row.주소);               // 주소 검색 API
      if (hits.length === 0) { result.errors.push([i + 2, "ADDR_NOT_FOUND"]); continue; }
      if (hits.length > 1) { result.errors.push([i + 2, "ADDR_AMBIGUOUS"]); continue; }
      const zone = row.구역 ? groups.findByName(String(row.구역).trim())[0] : group;
      if (!zone) { result.errors.push([i + 2, "ZONE_UNKNOWN"]); continue; }
      const r = { type: row.유형, name: row.이름, contact: row.연락처, zip: hits[0].zip, address: hits[0].road,
                  addressDetail: row.상세주소, memo: row["구분 메모"], zoneGroupId: zone.id, addressToken: hits[0].token };
      const key = normName(r.name) + "|" + normPhone(r.contact);
      if (seen.has(key)) { result.errors.push([i + 2, "RECIPIENT_DUP_IN_FILE"]); continue; }
      const v = checkPol009(group, r);
      if (v.failed) { result.errors.push([i + 2, v.code]); continue; }
      seen.add(key); result.ok.push(recipients.create(group.id, r, { by: user.id }));
    }
    recordConsent(user, result.ok, "bulk");                    // POL-036
    return ok(result);
  }
  ```

- **관련 요구사항**: REQ-010
- **관련 화면**: SCR-015
- **관련 테스트**: TC-114, TC-115, TC-116, TC-117, TC-118, TC-119

### POL-011 주문 배송지 스냅샷·제출 후 수정

- **규칙** (한 문장): 주문을 제출하는 순간 배송지 행마다 수령인의 **유형·이름·연락처·우편번호·기본주소·상세주소·구역을 주문에 복사**하고, 그 뒤 주소록을 고치거나 지워도 주문의 배송지는 바뀌지 않으며, 제출된 배송지 행의 정보는 **송장 엑셀에 한 번도 포함되지 않은 동안 관리자만** 고칠 수 있다(「제안값」, 제출 후 수정 주체).
- **적용 시점**: 주문 제출(REQ-018), 수령인 수정·삭제(REQ-008), 관리자 주문 상세의 [배송지 수정]
- **위반/실패 시 처리**
  - 담당자가 제출된 주문의 배송지 정보를 바꾸려 하면 버튼이 없고 「배송지를 바꾸려면 관리자에게 문의해 주세요.」를 보여 준다.
  - 관리자가 송장 엑셀에 포함된 적이 있는 배송지 행을 고치려 하면 차단한다. 문구: 「송장 엑셀에 이미 들어간 배송지는 고칠 수 없습니다. 택배사에서 직접 바꿔 주세요.」
  - 관리자 수정은 POL-009 형식 검사를 그대로 하고, 사유(1~100자)를 받아 처리 기록(POL-035)에 남긴다. 사유가 비면 차단한다. 문구: 「수정 사유를 적어 주세요.」
- **예외**: 주문서에서 주소록에 없는 배송지를 새로 입력하면 POL-009 검사 후 그룹 주소록에도 저장된다(REQ-018). 저장이 실패하면(같은 이름·연락처 HTTP 409 `RECIPIENT_DUP`, 주소록 2,000명 HTTP 409 `RECIPIENT_LIMIT`) 시스템은 주문 제출을 **반드시** 막아야 하고, 저장을 건너뛰고 주문만 받아서는 **절대** 안 된다. 문구는 SCR-008 「에러: 주소록 중복」·「에러: 주소록 2,000건」이다 (D-98). 주문서(SCR-008)의 배송지 카드 [수정]은 수령인 수정 화면(SCR-014)을 `returnTo=/orders/new`로 열고, 저장하면 주문서로 돌아와 그 배송지에 바뀐 이름·연락처·주소를 보여 준다. 아직 제출 전이므로 제출할 때 바뀐 값이 복사된다(D-69). 수정 화면에서 [취소]·[←]를 누르면 바꾸지 않고 주문서로 돌아온다. 수정 검사는 POL-009 그대로이며, 실패하면 주문서로 돌아가지 않고 수정 화면에 그 문구를 보여 준다. 수령인을 지워도 과거 주문의 배송지 기록은 POL-038 보관 기간까지 남는다. 배송지 수정은 결제 금액을 바꾸지 않는다.
- **검증 의사코드**:

  ```js
  function snapshotDestination(recipient) {
    const { type, name, contact, zip, address, addressDetail, zoneGroupId } = recipient;
    return { type, name, contact, zip, address, addressDetail, zoneName: groups.get(zoneGroupId).name, recipientId: recipient.id };   // 값 복사
  }
  function adminEditDestination(admin, row, patch, reason) {
    if (row.exportedCount > 0) return block("DEST_ALREADY_EXPORTED", { status: 409 });
    const rc = checkReason(reason, 100, "DEST_REASON_REQUIRED"); if (rc.failed) return rc;
    const v = checkDestinationFormat({ ...row, ...patch }); if (v.failed) return v;   // POL-009 형식 검사만(중복·건수 검사는 주문 행에 적용하지 않음)
    orderRows.update(row.id, patch); audit("DEST_EDIT", { by: admin.id, row: row.id, reason });
    return ok();
  }
  ```

- **관련 요구사항**: REQ-008, REQ-018
- **관련 화면**: SCR-008, SCR-012, SCR-014, SCR-018
- **관련 테스트**: TC-109, TC-110, TC-121, TC-321, TC-322, TC-468

### 2.2 상품·판매

> **상품**은 마스터(카테고리·이름·단위·한 줄 소개·상세 설명·사진·영상·상품정보 제공고시)이고, **판매**는 상품 하나를 단가·판매 수량을 정해 여는 회차다 (D-44, D-45, D-46). 주문 줄은 판매를 가리킨다. 남은 수량·부족 처리·안내 문구는 모두 판매 단위로 계산한다. 담당자는 판매 단위로 상품 상세(POL-044)를 본다.

### POL-012 상품 입력 규칙(마스터·사진·영상)

- **규칙** (한 문장): 상품은 **카테고리(필수, POL-048 목록에서 1개), 상품명 1~40자(중복 불가), 판매 단위 1~10자, 한 줄 소개 0~60자, 상세 설명 0~3,000자(줄바꿈만 유지, 서식 없음), 사진 1~10장(jpg·png·webp, 장당 5MB 이하, 첫 장이 대표 사진, 순서 변경 가능 — 사진 없는 상품은 **절대** 저장해서는 안 된다), 영상 0~3개(유튜브 링크), 포장 중량(판매 단위 1개의 g, 1~10,000 정수 — 포장 방식 `무게` 카테고리(POL-059)는 필수, 그 밖은 선택), 상품정보 제공고시(POL-045)**를 갖고(「제안값」 한 줄 소개 60자·상세 설명 3,000자·사진 10장·영상 3개), **판매를 한 번이라도 연 상품은 판매 단위를 고칠 수 없다**(「제안값」) (D-36, D-44, D-45, D-87).
- **적용 시점**: 관리자 상품 등록·수정 `POST/PUT /api/admin/products`, 사진 올리기·순서 바꾸기·지우기 `POST/PUT/DELETE /api/admin/products/{id}/photos`, 영상 추가·지우기·순서 바꾸기 `POST/PUT/DELETE /api/admin/products/{id}/videos`, 상품 삭제
- **위반/실패 시 처리**
  - 필수값 누락·범위 초과는 차단한다. HTTP 400, 문구: 「{항목}을(를) 확인해 주세요. {범위}」. `{범위}`는 카테고리 「목록에서 하나를 골라 주세요.」, 상품명 「1자~40자입니다.」, 판매 단위 「1자~10자입니다.」, 한 줄 소개 「60자까지입니다.」, 상세 설명 「3,000자까지입니다.」 (예: 「판매 단위를 확인해 주세요. 1자~10자입니다.」)
  - 포장 중량이 범위를 벗어나거나 `무게` 카테고리 상품에 비어 있으면 차단한다. HTTP 400, 문구: 「포장 중량을 확인해 주세요. 1g~10,000g 사이 정수입니다.」 (POL-063)
  - 상품명 중복은 차단한다. HTTP 409, 문구: 「같은 이름의 상품이 있습니다.」
  - 사진 형식·크기가 맞지 않으면 그 파일을 받지 않는다. 문구: 「사진은 jpg·png·webp 파일, 장당 5MB까지 올릴 수 있습니다.」
  - 11장째를 올리려 하면 차단한다. HTTP 409, 문구: 「사진은 10장까지 올릴 수 있습니다.」
  - 유튜브 주소 형식이 아니면 차단한다. HTTP 400 `VIDEO_URL`, 문구: 「유튜브 영상 주소를 확인해 주세요. 예: https://youtu.be/영상ID」. 받는 형식은 `https://www.youtube.com/watch?v={ID}`, `https://youtu.be/{ID}`, `https://www.youtube.com/shorts/{ID}`(`m.youtube.com`·`youtube.com`·`http://` 포함)이고, `{ID}`는 `[A-Za-z0-9_-]` 11자다.
  - 4개째 영상을 넣으려 하면 차단한다. HTTP 409, 문구: 「영상은 3개까지 넣을 수 있습니다.」
  - 같은 영상을 두 번 넣으려 하면 차단한다. HTTP 409, 문구: 「이미 넣은 영상입니다.」
  - 영상 입력 칸 아래 안내 문구(관리자): 「영상은 유튜브에 '일부 공개'로 올린 뒤 주소를 붙여 넣으세요. '비공개' 영상은 재생되지 않습니다.」
  - 판매를 연 적이 있는 상품의 판매 단위를 바꾸려 하면 차단한다. HTTP 409, 문구: 「판매를 연 적이 있는 상품은 판매 단위를 바꿀 수 없습니다. 새 상품으로 등록해 주세요.」
  - 사진 없이 상품을 저장하려 하면 차단한다. HTTP 400 `PHOTO_REQUIRED`, 문구: 「사진을 1장 이상 올려 주세요.」 (D-87)
  - 시스템은 상품의 마지막 사진 1장을 지우는 요청을 **절대** 받아들여서는 안 된다 (D-87). HTTP 409 `PHOTO_LAST`, 문구: 「사진은 1장 이상 있어야 합니다. 다른 사진을 먼저 올린 뒤 지워 주세요.」
  - 판매가 하나라도 있는 상품을 지우려 하면 차단한다. HTTP 409, 문구: 「판매 기록이 있는 상품은 지울 수 없습니다.」
- **예외**: 영상은 넣지 않아도 되고, 넣지 않으면 상품 상세(POL-044)에 영상 칸이 보이지 않는다 (D-87, OI-44 해소). 카테고리·상품명·한 줄 소개·상세 설명·사진·영상·고시는 판매 중에도 고칠 수 있고, 이미 제출된 주문에는 제출 시점의 상품명이 남는다. 상세 설명은 HTML·마크다운을 해석하지 않고 글자 그대로(줄바꿈만 살려) 출력한다(스크립트 삽입 방지). 기존 "설명 0~500자"는 상세 설명으로 바뀐다. 사진은 긴 변 1,600px 이하로 줄여 저장하고, 목록용 축소본(긴 변 400px)을 따로 만든다(「제안값」, NFR-004). 영상 파일은 올리지 않는다 — 유튜브 영상 ID만 저장하고 화면은 `https://www.youtube-nocookie.com/embed/{ID}`로 넣는다(D-45). 사진·영상은 와일드오차드가 준비한다(D-36). 단가·판매 수량은 상품이 아니라 판매(POL-013)에 있다. 선교비율·포장 방식은 카테고리 속성이다(POL-059). 포장 중량은 판매 중에도 고칠 수 있고, 고친 값은 그 뒤 제출되는 주문의 박스 구성·배송비에만 쓴다(POL-063). 판매 단위의 kg/박스 계층은 OI-25에서 정한다.
- **검증 의사코드**:

  ```js
  const PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"], PHOTO_MAX = 10, PHOTO_BYTES = 5 * 2 ** 20, VIDEO_MAX = 3;
  const YT = /^https?:\/\/(?:(?:www\.|m\.)?youtube\.com\/(?:watch\?(?:.*&)?v=|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{11})(?:[?&#].*)?$/;
  function checkPol012(p, existing = null) {
    if (!categories.exists(p.categoryId)) return block("PRODUCT_FIELD", { status: 400, field: "카테고리" });
    if (!p.name?.trim() || p.name.trim().length > 40) return block("PRODUCT_FIELD", { status: 400, field: "상품명" });
    if (!p.unit?.trim() || p.unit.trim().length > 10) return block("PRODUCT_FIELD", { status: 400, field: "판매 단위" });
    if ((p.summary ?? "").length > 60) return block("PRODUCT_FIELD", { status: 400, field: "한 줄 소개" });
    if ((p.description ?? "").length > 3000) return block("PRODUCT_FIELD", { status: 400, field: "상세 설명" });
    const wOk = Number.isInteger(p.weightG) && p.weightG >= 1 && p.weightG <= 10_000;
    if (categories.get(p.categoryId).packing === "무게" ? !wOk : (p.weightG != null && !wOk)) return block("PRODUCT_FIELD", { status: 400, field: "포장 중량" });   // POL-063
    if (!existing && !(p.photos?.length >= 1)) return block("PHOTO_REQUIRED", { status: 400 });                         // D-87 — 등록 때 사진 1장 이상
    if (products.findByName(p.name.trim()).some(x => x.id !== existing?.id)) return block("PRODUCT_DUP_NAME", { status: 409 });
    if (existing && sales.everOpened(existing.id) && p.unit.trim() !== existing.unit) return block("UNIT_LOCKED", { status: 409 });
    return ok();
  }
  function addPhoto(product, file) {
    if (!PHOTO_TYPES.includes(file.type) || file.size > PHOTO_BYTES) return block("PHOTO_FORMAT", { status: 400 });
    if (product.photos.length >= PHOTO_MAX) return block("PHOTO_LIMIT", { status: 409 });
    return ok(photos.save(product.id, resize(file, 1600), resize(file, 400)));
  }
  function removePhoto(product, photoId) {
    if (product.photos.length === 1) return block("PHOTO_LAST", { status: 409 });                                          // D-87
    return ok(photos.delete(photoId));
  }
  function addVideo(product, url) {
    const m = String(url ?? "").trim().match(YT);
    if (!m) return block("VIDEO_URL", { status: 400 });
    if (product.videos.length >= VIDEO_MAX) return block("VIDEO_LIMIT", { status: 409 });
    if (product.videos.some(v => v.youtubeId === m[1])) return block("VIDEO_DUP", { status: 409 });
    return ok(videos.add(product.id, { youtubeId: m[1] }));          // embed: https://www.youtube-nocookie.com/embed/{ID}
  }
  ```

- **관련 요구사항**: REQ-011, REQ-035, REQ-039, REQ-054
- **관련 화면**: SCR-007, SCR-020, SCR-021, SCR-031
- **관련 테스트**: TC-048, TC-049, TC-050, TC-051, TC-052, TC-053, TC-054, TC-293, TC-413, TC-414

### POL-013 판매 상태·판매 오픈·마감

- **규칙** (한 문장): 판매는 상품 하나의 오픈 회차로 **단가(1~10,000,000원 정수)·판매 수량(0~1,000,000 정수)·판매 마감 일시(선택)·출고 안내(0~100자)**를 갖고, 상태는 **`준비` → `판매중` ⇄ `마감`**이며, **판매 수량 1 이상·단가 입력·상품 사진 1장 이상·상품 카테고리 지정·상품정보 제공고시 필수 항목 입력(POL-045)·배정 가능 재고 안의 판매 수량(POL-068)**이 갖춰진 판매만 `판매중`으로 열 수 있고, **한 상품에 `준비`·`판매중` 판매는 1개만** 둘 수 있으며, 담당자에게는 `판매중` 판매만 보인다(「제안값」 사진·카테고리·고시 조건, 상품당 1개, 상한) (D-04, D-42, D-44, D-46).
- **적용 시점**: 판매 관리 목록(SCR-045) `GET /api/admin/sales`, 판매 등록·수정 `POST/PUT /api/admin/sales`, [판매 오픈]·[마감]·[다시 열기]·[삭제] `POST /api/admin/sales/{id}/open|close|reopen`, `DELETE /api/admin/sales/{id}`, 자동 마감 작업(1분 주기), 담당자 상품 목록 `GET /api/products`, 주문 제출
- **위반/실패 시 처리**
  - 입력이 범위를 벗어나면 차단한다. HTTP 400, 문구: 「{항목}을(를) 확인해 주세요. {범위}」. `{범위}`는 단가 「1원~10,000,000원 사이 정수입니다.」, 판매 수량 「0~1,000,000 사이 정수입니다.」, 출고 안내 「100자까지입니다.」, 판매 마감 일시 「지금보다 뒤의 일시여야 합니다.」
  - 같은 상품에 `준비`·`판매중` 판매가 이미 있으면 새 판매 등록과 [다시 열기]를 차단한다. HTTP 409, 문구: 「이 상품에는 준비 중이거나 판매 중인 판매가 이미 있습니다. 그 판매를 마감한 뒤 새로 열어 주세요.」 구독 판매는 아래 예외(D-91)를 따른다. `준비` 판매의 판매 종류나 구독 월을 바꿔 저장할 때도 시스템은 같은 검사를 **반드시** 해야 한다(spec-review 2026-12-03 #6).
  - 구독 판매의 등록·[다시 열기]에서 같은 상품의 `준비`·`판매중` 판매가 일반 판매이거나, 같은 구독 월의 구독 판매이거나, 이미 2개이면 시스템은 **반드시** 차단해야 한다. HTTP 409 `SALE_LIVE_EXISTS`, 문구: 「이 상품에는 준비 중이거나 판매 중인 판매가 이미 있습니다. 구독 판매는 구독 월이 다르면 하나 더 둘 수 있습니다.」(「제안값」)
  - 오픈 조건이 안 되면 [판매 오픈]이 비활성이고, API는 차단한다. HTTP 409 `OPEN_CONDITION`, 문구: 「판매 수량과 단가를 입력하고 상품 사진을 1장 이상 올려야 판매를 열 수 있습니다.」 상품 쪽 조건이 빠졌으면 빠진 것마다 한 줄씩 덧붙인다: 「상품 카테고리를 정해 주세요.」, 「상품정보 제공고시의 필수 항목을 채워 주세요: {항목 목록}」, 「포장 중량을 입력해 주세요.」(포장 방식 `무게` 카테고리 상품, POL-063), 「카테고리 배송비 규칙을 정해 주세요.」(POL-069), 「재고가 부족합니다. 배정할 수 있는 재고 {n}{단위}」(POL-068)
  - 다른 관리자가 먼저 상태를 바꿔 지금 상태에서 할 수 없는 동작이면 차단한다. HTTP 409 `SALE_STATE`, 문구: 「판매 상태가 바뀌었습니다. 화면을 새로고침해 주세요.」
  - [판매 오픈]은 확인 창을 거친다. 문구: 「{상품명} {판매 수량}{단위}, {단가}원으로 판매를 엽니다. 연 뒤에는 단가를 바꿀 수 없습니다.」 [판매 열기] [취소]
  - `판매중`·`마감` 판매의 단가를 바꾸려 하면 차단한다. HTTP 409 `PRICE_LOCKED`, 문구: 「판매를 연 뒤에는 단가를 바꿀 수 없습니다. 이 판매를 마감하고 새 판매를 열어 주세요.」
  - 판매 마감 일시가 지난 판매를 [다시 열기]하면 차단한다. HTTP 409, 문구: 「판매 마감 일시가 지났습니다. 마감 일시를 바꾸거나 비운 뒤 다시 열어 주세요.」
  - 주문 제출 때 담긴 판매가 `판매중`이 아니면 주문 전체를 받지 않는다. HTTP 409 `SALE_NOT_ON_SALE`, 문구: 「판매가 마감된 상품이 있습니다: {상품명}」
  - `준비`가 아닌 판매를 지우려 하면 차단한다. HTTP 409, 문구: 「판매를 연 적이 있는 판매는 지울 수 없습니다. 마감해 주세요.」
- **예외**
  - 판매 마감 일시가 지나면 자동 마감 작업(1분 주기)이 5분 안에 `마감`으로 바꾼다. 처리자는 `system`으로 기록한다.
  - `마감` 판매는 [다시 열기]로 `판매중`이 된다(오픈 조건 동일). 마감해도 이미 제출된 주문은 그대로 진행된다.
  - `품절`은 상태가 아니라 `판매중`이면서 남은 수량이 0인 표시다(POL-014).
  - 새 판매의 판매 마감 일시는 **기본값 없이 비어 있다**. 비워 두면 관리자가 [마감]할 때까지 판매하며(계속 열어 두고 판매 수량만 바꾸는 운영), 간편 설정 버튼을 누를 때만 값이 들어간다(D-74).
  - 판매 수량은 재고에서 배정한다. 판매 등록·수정은 POL-068 `checkAllocation`(새로 배정할 수량 = 등록은 판매 수량, 수정은 늘어난 만큼)을 통과해야 하고 못 하면 `STOCK_NOT_ENOUGH`로 막는다. [다시 열기]는 남은 수량을 다시 배정하므로 같은 검사를 하되 `OPEN_CONDITION`에 재고 줄을 덧붙여 막는다. `준비` 판매는 등록 때 이미 배정되므로 [판매 오픈]이 재고로 막히는 일은 없다.
  - **판매 관리 목록**(SCR-045, D-74): 판매 1개 = 1행. 열: 판매 표기(0장) · 카테고리 · 상태 · 단가(할인 라벨, POL-061) · 판매 수량 · 남은 수량 · 판매 마감 일시(비면 「—」) · 오픈 일시. 기본 정렬은 상태(`판매중` → `준비` → `마감`) 다음 오픈 최근순(`준비`는 등록 최근순). 상태·카테고리·상품명 검색으로 거르고 `?product={id}`로 한 상품만 볼 수 있다. [새 판매]는 상품 고르기 창 → 판매 등록. 판매가 없으면 「등록된 판매가 없습니다.」
  - 출고 안내(예: 「월~화 결제분은 목요일 발송」, 「월 24시까지 결제하면 화요일 출고」, 「수요일 14시까지 결제하면 목요일 출고」(D-65))는 판매 중에도 고칠 수 있고, 담당자 상품 목록·주문서·판매 오픈 안내 문구(POL-032)·주문 상세에 보인다. 주문에는 제출 시점의 출고 안내가 남는다. 출고 마감의 기준 시각은 결제 완료 시각이다(D-40, POL-022).
  - 단가는 정가다. 기간 한정 할인가는 판매에 따로 두며 판매 중에도 바꿀 수 있다(POL-061).
  - 담당자 상품 보기·상품 고르기는 판매 오픈 일시가 최근인 판매부터 보이고 품절 판매는 맨 뒤다(「제안값」, POL-048). 마감된 판매도 주문 상세에는 계속 보인다.
  - 구독 판매는 구독 월이 서로 다르면 같은 상품에 `준비`·`판매중` 구독 판매를 2개까지 둘 **수 있다**(D-91 — 이번 달 판매가 열려 있는 동안 다음 달 판매를 준비하기 위해). 일반 판매와 구독 판매를 같은 상품에 함께 둘 수는 없다.
  - 같은 상품을 화·목 출고분으로 나눠 동시에 파는 방식은 1차에서 하지 않는다(상품당 판매 1개). 필요하면 출고 안내 문구로 결제 시각별 출고일을 안내한다.
- **검증 의사코드**:

  ```js
  function checkSale(s, existing = null) {
    if (!Number.isInteger(s.price) || s.price < 1 || s.price > 10_000_000) return block("SALE_FIELD", { status: 400, field: "단가" });
    if (!Number.isInteger(s.saleQty) || s.saleQty < 0 || s.saleQty > 1_000_000) return block("SALE_FIELD", { status: 400, field: "판매 수량" });
    if ((s.shipNote ?? "").length > 100) return block("SALE_FIELD", { status: 400, field: "출고 안내" });
    if (s.closeAt && s.closeAt <= now()) return block("SALE_FIELD", { status: 400, field: "판매 마감 일시" });
    if (!existing && liveConflict(s)) return block("SALE_LIVE_EXISTS", { status: 409 });   // 준비·판매중 — 구독 예외 D-91
    if (existing && (s.kind !== existing.kind || s.subscriptionMonth !== existing.subscriptionMonth) && liveConflict(s))
      return block("SALE_LIVE_EXISTS", { status: 409 });                         // 준비 판매의 종류·구독 월 변경도 검사(#6)
    if (existing && existing.status !== "준비" && s.price !== existing.price) return block("PRICE_LOCKED", { status: 409 });
    return ok();
  }
  function liveConflict(s) {                                                     // D-91
    const live = sales.findLive(s.productId).filter(x => x.id !== s.id);          // 준비·판매중
    if (s.kind !== "구독") return live.length > 0;
    return live.length >= 2 || live.some(x => x.kind !== "구독" || x.subscriptionMonth === s.subscriptionMonth);
  }
  function openSale(admin, s) {
    if (!["준비", "마감"].includes(s.status)) return block("SALE_STATE", { status: 409 });
    if (s.status === "마감" && liveConflict(s)) return block("SALE_LIVE_EXISTS", { status: 409 });
    if (s.closeAt && s.closeAt <= now()) return block("SALE_CLOSE_AT_PASSED", { status: 409 });
    const p = products.get(s.productId);
    const missing = [];
    if (!(s.saleQty >= 1 && s.price >= 1 && p.photos.length >= 1)) missing.push("SALE_QTY_PRICE_PHOTO");
    const reopenQty = s.status === "마감" ? remaining(s.id) : 0;                       // 준비 판매는 등록 때 이미 배정됨
    if (checkAllocation(p.id, reopenQty).failed) missing.push({ code: "STOCK", left: available(p.id) });   // POL-068
    if (categories.get(p.categoryId)?.packing === "무게" && !categories.get(p.categoryId).shipRuleId) missing.push("SHIP_RULE");   // POL-069
    if (!categories.exists(p.categoryId)) missing.push("CATEGORY");
    const lack = missingNoticeFields(p);                  // POL-045
    if (lack.length) missing.push({ code: "NOTICE", fields: lack });
    if (categories.get(p.categoryId)?.packing === "무게" && !p.weightG) missing.push("WEIGHT");   // POL-063
    if (missing.length) return block("OPEN_CONDITION", { status: 409, missing });
    sales.update(s.id, { status: "판매중", openedAt: now(), openedBy: admin.id });
    return ok();
  }
  function closeSale(actor, s) {
    if (s.status !== "판매중") return block("SALE_STATE", { status: 409 });
    sales.update(s.id, { status: "마감", closedAt: now(), closedBy: actor?.id ?? "system" });
    return ok();
  }
  function autoCloseJob() { for (const s of sales.find({ status: "판매중", closeAtLt: now() })) closeSale(null, s); }   // 1분마다
  const visibleToMember = s => s.status === "판매중";
  ```

- **관련 요구사항**: REQ-012, REQ-014, REQ-036, REQ-039, REQ-061
- **관련 화면**: SCR-007, SCR-008, SCR-020, SCR-021, SCR-029, SCR-031, SCR-045
- **관련 테스트**: TC-056, TC-058, TC-059, TC-060, TC-061, TC-062, TC-063, TC-064, TC-065, TC-066, TC-085, TC-099, TC-127, TC-292, TC-346, TC-348, TC-349, TC-359, TC-363, TC-364, TC-365, TC-445, TC-452

### POL-014 남은 수량 계산·초과 주문 차단

- **규칙** (한 문장): **남은 수량 = 판매의 판매 수량 − (취소되지 않은 모든 주문의 그 판매 수량 합계)**이고, 주문 제출 시 서버가 같은 트랜잭션 안에서 판매마다 남은 수량을 다시 검사해, **한 판매라도 넘으면 주문 전체를 받지 않는다** (D-04, D-34, NFR-005).
- **적용 시점**: 담당자 상품 보기·상품 상세·상품 고르기·주문서 표시, 주문 제출 `POST /api/orders`
- **위반/실패 시 처리**
  - 넘으면 차단한다. HTTP 409, 문구: 「남은 수량이 부족합니다: {상품명} (남은 수량 {n}{단위})」. 주문서 입력값은 그대로 둔다.
  - 남은 수량이 0이면 수량 대신 「품절」을 보여 준다. 상품 보기(SCR-007)·상품 고르기(SCR-040)에서는 큰 사진 카드 대신 작은 품절 카드(사진에 회색 「품절」, 상품명·가격, 「일시품절」 배지)로 보이고 **목록 맨 뒤**에 모인다(POL-048, D-78). 상품 고르기에서는 새로 넣을 수 없고, 그 배송지에 이미 넣은 수량이 있으면 「넣은 수량 {n}{단위}」와 [−]만 보여 줄이기만 할 수 있다. 상품 보기·상품 상세는 보기 전용이라 담는 버튼이 없다(POL-044).
  - 남은 수량이 **1~10**이면(단위와 무관) 남은 수량 표시 옆에 노란 칩 「소량 남음」을 붙인다. 상품 보기·상품 고르기·상품 상세에 같은 기준을 쓰고, 값은 화면을 열거나 새로고침한 시점의 남은 수량이다. 칩은 눈에 띄게 하는 표시일 뿐 담기·제출을 막지 않는다(디자인 규칙 D-18, 2026-11-29 결정 — 기준 10. 11/30 회의의 「약 10개 미만」 대신 1~10을 유지한다 — D-107).
- **예외**: 남은 수량이 일부만 있어도 수량을 자동으로 줄여 받지 않는다(REQ-015). "취소되지 않은 주문"은 상태가 `결제대기`·`결제완료`·`일부 발송`·`발송`인 주문과 `미수` 구독 주문(POL-070)이다. 주문하는 순간 확보하므로 결제 전(카드 결제창을 연 상태 포함) 주문도 수량을 잡고 있다(D-34). 화면 값은 열거나 새로고침한 시점의 서버 값이다(REQ-014).
- **검증 의사코드**:

  ```js
  const ACTIVE = ["결제대기", "결제완료", "일부 발송", "발송", "미수"];           // 미수 = 구독 주문(POL-070) · 제외: 취소
  function remaining(saleId) {
    const s = sales.get(saleId);
    return s.saleQty - orderLines.sumQty({ saleId, orderStatusIn: ACTIVE });
  }
  function reserve(tx, lines) {                       // lines: [{saleId, qty}] — 판매별 합계
    for (const l of lines) tx.lockSale(l.saleId);     // SELECT ... FOR UPDATE, saleId 오름차순으로 잠가 교착 방지
    for (const l of lines) {
      const left = remaining(l.saleId);
      if (l.qty > left) return block("STOCK_SHORT", { status: 409, sale: l.saleId, left });
    }
    return ok();                                       // 같은 트랜잭션에서 주문 저장
  }
  const LOW_STOCK_MAX = 10;
  const stockBadge = left => left <= 0 ? "일시품절" : left <= LOW_STOCK_MAX ? "소량 남음" : null;   // 화면 표시용, 담기를 막지 않음
  ```

- **관련 요구사항**: REQ-014, REQ-015, NFR-005
- **관련 화면**: SCR-007, SCR-008, SCR-020, SCR-021, SCR-029, SCR-031, SCR-040
- **관련 테스트**: TC-069, TC-070, TC-071, TC-072, TC-085, TC-127, TC-246, TC-270, TC-375, TC-376, TC-377, TC-448

### POL-015 판매 수량 변경

- **규칙** (한 문장): 관리자는 **사유(1~100자)를 적어야** 판매의 판매 수량을 0 이상 정수로 바꿀 수 있고, 새 값이 **취소되지 않은 주문 수량 합계보다 작으면 바로 저장하지 않고 출고 부족 처리(POL-016)로 넘긴다**.
- **적용 시점**: 관리자 판매 상세의 [판매 수량 변경] `POST /api/admin/sales/{id}/sale-qty`
- **위반/실패 시 처리**
  - 사유가 없으면 차단한다. 문구: 「판매 수량을 바꾸는 사유를 적어 주세요.」
  - 0 미만·정수가 아니면 차단한다. 문구: 「판매 수량은 0 이상 정수로 입력해 주세요.」
  - 새 값이 지금 판매 수량보다 크면 늘어난 만큼을 재고에서 배정한다. 배정 가능 재고를 넘으면 차단한다. HTTP 409 `STOCK_NOT_ENOUGH`, 문구: 「재고가 부족합니다. 배정할 수 있는 재고 {n}{단위}」(POL-068). 줄이면 줄인 만큼 재고로 돌아온다.
  - 새 값 < 주문 수량 합계면 부족 처리 미리보기로 이동한다. 문구: 「이미 주문된 수량({합계}{단위})보다 적습니다. 줄어들 주문을 확인해 주세요.」 주문 수량 합계에는 `미수` 구독 주문도 들어간다(D-84).
  - 구독 판매에서 새 값 < 주문 수량 합계면 시스템은 **반드시** 저장을 막아야 한다. HTTP 409 `SUBSCRIPTION_SALE_SHORTAGE`, 문구: 「구독 판매는 주문 현황의 구독 주문 탭에서 주문을 줄여 주세요.」 판매 상세(SCR-029)는 [구독 주문 탭으로]를 함께 보여 준다(「제안값」, POL-016 예외).
  - 저장되면 이력에 변경 전·후, 증감, 사유, 일시, 처리자를 남긴다(REQ-016).
- **예외**: 부족 처리로 넘어갈 때 **부족 처리 요청**(판매 ID·출고 가능 수량·사유·요청자·시각)을 저장하고, [부족 처리 확정]하거나 부족 처리 화면에서 [취소]하거나 그 판매의 판매 수량이 다시 저장되면 닫는다. 부족 처리 화면의 [취소]는 이 요청을 닫는 호출만 하고 판매 수량은 그대로 둔다. 열린 요청은 관리자 대시보드 「부족 처리 대기」로 센다(POL-053, 「제안값」). `준비`·`판매중`·`마감` 판매 모두 바꿀 수 있다. 판매 상세에는 판매 수량·결제대기 수량·결제완료 수량(`결제완료`·`일부 발송`·`발송` 주문)·발송 수량·남은 수량을 한 줄로 보여 준다.
- **검증 의사코드**:

  ```js
  function changeSaleQty(admin, s, newQty, reason) {
    const rc = checkReason(reason, 100, "SALE_QTY_REASON_REQUIRED"); if (rc.failed) return rc;
    if (!Number.isInteger(newQty) || newQty < 0) return block("SALE_QTY_INVALID");
    const ordered = orderLines.sumQty({ saleId: s.id, orderStatusIn: ACTIVE });
    if (newQty < ordered && s.kind === "구독") return block("SUBSCRIPTION_SALE_SHORTAGE", { status: 409 });   // POL-016 예외 — 구독 주문 탭에서 줄인다(D-84)
    if (newQty < ordered) {
      shortageRequests.open({ saleId: s.id, shipQty: newQty, reason, by: admin.id, at: now() });   // 대시보드 「부족 처리 대기」(POL-053)
      return redirectTo("shortagePreview", { saleId: s.id, shipQty: newQty, reason });              // POL-016
    }
    if (newQty > s.saleQty && s.status !== "마감") { const a = checkAllocation(s.productId, newQty - s.saleQty); if (a.failed) return a; }   // POL-068
    saleQtyHistory.add({ saleId: s.id, before: s.saleQty, after: newQty, reason, by: admin.id, at: now() });
    sales.update(s.id, { saleQty: newQty });
    return ok();
  }
  ```

- **관련 요구사항**: REQ-016, REQ-060
- **관련 화면**: SCR-022, SCR-029, SCR-043
- **관련 테스트**: TC-069, TC-073, TC-074, TC-075, TC-082, TC-245, TC-347, TC-350

### POL-068 입고·재고와 판매 수량 배정

- **규칙** (한 문장): 상품(마스터)마다 **입고(1~1,000,000 정수, 판매 단위)와 조정(0이 아닌 −1,000,000~1,000,000 정수, 사유 1~100자)**을 기록하고, **배정 가능 재고 = 입고 누계(조정 포함) − 판매 배정**(`준비`·`판매중` 판매의 판매 수량 + `마감` 판매의 판매된 수량)이며, **판매 수량을 정하거나 늘리거나 판매를 여는 모든 동작은 그 상품의 배정 가능 재고가 0 이상으로 남을 때만** 허용한다(「제안값」 계산식·범위) (D-74).
- **적용 시점**: 입고 관리(SCR-044) [입고 등록] `POST /api/admin/stock/receipts`, [조정] `POST /api/admin/stock/adjustments`, 재고 현황(SCR-043) `GET /api/admin/stock`, 판매 등록·수정 `POST/PUT /api/admin/sales`(POL-013), [판매 오픈]·[다시 열기](POL-013), 판매 수량 변경(POL-015), 부족 처리 확정(POL-016)
- **위반/실패 시 처리**
  - 입고 수량이 범위를 벗어나면 차단한다. HTTP 400 `STOCK_QTY`, 문구: 「입고 수량을 확인해 주세요. 1~1,000,000 사이 정수입니다.」
  - 입고일이 비었거나 오늘(KST)보다 뒤면 차단한다. HTTP 400 `STOCK_DATE`, 비었을 때는 0장 필수 입력 공통 문구 「입고일을 입력해 주세요.」, 미래면 「입고일은 오늘이나 그 전 날짜여야 합니다.」
  - 메모가 100자를 넘으면 0장 글자 수 초과 공통 문구 「메모는 100자까지 쓸 수 있습니다.」(`TOO_LONG`)
  - 조정 수량이 0이거나 범위를 벗어나면 차단한다. HTTP 400 `STOCK_ADJUST_QTY`, 문구: 「조정 수량을 확인해 주세요. 0이 아닌 −1,000,000~1,000,000 사이 정수입니다.」 사유가 없으면 「재고를 조정하는 사유를 적어 주세요.」(`STOCK_ADJUST_REASON_REQUIRED`, 0장 사유 칸 공통 규칙)
  - 조정 뒤 배정 가능 재고가 0보다 작아지면 차단한다. HTTP 409 `STOCK_NEGATIVE`, 문구: 「재고가 0보다 작아질 수 없습니다. 지금 배정 가능 재고 {n}{단위}」
  - 판매 등록·수정·판매 수량 변경·[판매 오픈]·[다시 열기]에서 새로 배정할 수량이 배정 가능 재고보다 크면 차단한다. HTTP 409 `STOCK_NOT_ENOUGH`, 문구: 「재고가 부족합니다. 배정할 수 있는 재고 {n}{단위}」. 판매 오픈 조건 안내(POL-013 `OPEN_CONDITION`)에도 같은 문구를 한 줄로 덧붙이고 [판매 오픈]을 비활성으로 둔다.
  - 입고 기록은 고치거나 지울 수 없다. 잘못 넣은 입고는 반대 수량의 조정으로 바로잡는다(화면에 수정·삭제 버튼이 없다).
- **예외**
  - 판매 배정: `준비`·`판매중` 판매는 판매 수량 전체를, `마감` 판매는 판매된 수량(취소되지 않은 주문의 그 판매 수량 합, POL-014)만 센다. 그래서 판매를 마감하면 남은 수량이 재고로 돌아오고, 마감 뒤 주문이 취소되면 그 수량도 재고로 돌아온다. `마감` 판매를 [다시 열기]할 때는 남은 수량(판매 수량 − 판매된 수량)을 다시 배정하므로 배정 가능 재고 검사를 한다.
  - 판매 수량을 줄이면(POL-015, 부족 처리 아님) 줄인 만큼 재고로 돌아온다. 부족 처리 확정(POL-016)은 실제로 없는 수량이므로 줄인 수량만큼 `조정`(−, 사유 「출고 부족 처리 — {판매 표기}」, 처리자 = 확정한 관리자)을 자동으로 남긴다.
  - 재고 현황 열(상품 1행): 상품명 · 카테고리 · 단위 · 입고 누계 · 판매 배정 · **배정 가능 재고** · 발송 누계(송장 등록된 배송지 행의 그 상품 수량 합) · 창고 재고(입고 누계 − 발송 누계). 배정 가능 재고가 0이면 「재고 없음」 라벨. 카테고리·상품명 검색으로 거르고 페이지당 25/50/100건(0장). 행을 누르면 그 상품의 입고 관리 목록으로 간다.
  - 입고 관리 목록 열(기록 1행, 최신순): 일시 · 구분(`입고`/`조정`) · 상품 · 수량(조정은 +/−) · 입고일 · 메모·사유 · 처리자. 상품·구분·기간(기록 일시 기준)으로 거른다. 조회 API는 `GET /api/admin/stock/ledger`(「제안값」). 부족 처리가 남긴 조정은 처리자 옆에 「부족 처리」 표시. 입고 등록·조정은 확인 창 없이 저장한다(되돌릴 때는 반대 조정).
  - 단위는 상품의 판매 단위다(입고 단위 = 판매 단위, 1차). 단위가 다른 품목(채소 kg ↔ 박스)은 OI-25에서 정한다.
  - 입고·조정은 처리 기록(POL-035)에 남긴다.
- **검증 의사코드**:

  ```js
  const STOCK_MAX = 1_000_000;
  const allocated = productId => sum(sales.find({ productId }).map(s =>
    s.status === "마감" ? orderLines.sumQty({ saleId: s.id, orderStatusIn: ACTIVE }) : s.saleQty));   // ACTIVE: POL-014
  const received = productId => sum(stockLedger.find({ productId }).map(r => r.qty));                // 입고(+)·조정(±)
  const available = productId => received(productId) - allocated(productId);
  function addReceipt(admin, r) {
    if (!r.receivedOn) return block("STOCK_DATE", { status: 400, required: true });
    if (r.receivedOn > todayKst()) return block("STOCK_DATE", { status: 400 });
    if (!Number.isInteger(r.qty) || r.qty < 1 || r.qty > STOCK_MAX) return block("STOCK_QTY", { status: 400 });
    if ((r.memo ?? "").length > 100) return block("TOO_LONG", { status: 400, field: "메모", max: 100 });
    stockLedger.add({ ...r, kind: "입고", by: admin.id, at: now() }); audit("stock.receipt", r); return ok();
  }
  function addAdjustment(admin, a) {
    if (!Number.isInteger(a.qty) || a.qty === 0 || Math.abs(a.qty) > STOCK_MAX) return block("STOCK_ADJUST_QTY", { status: 400 });
    const rc = checkReason(a.reason, 100, "STOCK_ADJUST_REASON_REQUIRED"); if (rc.failed) return rc;
    if (available(a.productId) + a.qty < 0) return block("STOCK_NEGATIVE", { status: 409, left: available(a.productId) });
    stockLedger.add({ ...a, kind: "조정", by: admin.id, at: now() }); audit("stock.adjust", a); return ok();
  }
  // 판매 등록·수정·수량 변경·오픈·다시 열기에서 부른다. extra = 새로 배정할 수량(늘어나는 만큼)
  function checkAllocation(productId, extra) {
    const left = available(productId);
    return extra > left ? block("STOCK_NOT_ENOUGH", { status: 409, left }) : ok();
  }
  ```

- **관련 요구사항**: REQ-060, REQ-012, REQ-016, REQ-061
- **관련 화면**: SCR-043, SCR-044, SCR-029, SCR-045, SCR-022
- **관련 테스트**: TC-341, TC-342, TC-343, TC-344, TC-345, TC-346, TC-347, TC-348, TC-349, TC-350, TC-351, TC-352, TC-365

### POL-016 출고 부족 처리

- **규칙** (한 문장): 판매의 출고 가능 수량이 주문 수량 합계보다 적으면 부족분을 **① `결제대기` 주문(접수 늦은 순) → ② `결제완료`·`일부 발송` 주문(결제 완료 시각 늦은 순, 같으면 주문번호 큰 순)** 순서로 줄이고, 송장번호가 등록된 배송지 행은 줄이지 않으며, 결제를 마친 주문의 줄어든 금액(POL-062 금액 재계산의 차액 — 예치금 몫은 POL-065대로 예치금으로 먼저 돌려줌)은 **POL-021과 같은 방법(카드 즉시 부분 취소 / 가상계좌 환불대기)으로 환불**한다 (D-09, D-22, D-38).
- **적용 시점**: POL-015에서 넘어온 부족 처리 미리보기 `POST /api/admin/sales/{id}/shortage/preview`, [부족 처리 확정] `POST .../shortage/commit`
- **위반/실패 시 처리**
  - 미리보기는 줄어들 주문마다 주문번호·그룹·주문자·현재 수량·줄어들 수량·바뀐 금액·결제수단·환불 금액·환불 방법(`카드 취소` / `가상계좌 환불(계좌 필요)` / `결제 전 — 환불 없음` / `예치금 반환` — 예치금 몫과 PG 몫이 모두 있으면 「예치금 반환 + 카드 취소」처럼 함께)과 예치금 반환 금액을 보여 준다.
  - 한 주문의 해당 판매 수량이 여러 배송지 행에 나뉘어 있으면, 시스템이 **배송지 행 순번이 큰 행부터** 줄이는 안을 채워 두고(「제안값」) 관리자가 행별로 바꿀 수 있다. 행별 감소 합이 그 주문의 감소량과 다르면 확정을 막는다. 문구: 「{주문번호}: 배송지별로 줄일 수량의 합계를 맞춰 주세요. (필요 {n}{단위} · 지금 {m}{단위})」
  - 송장 등록 행을 빼고 나머지로 부족분을 채우지 못하면 확정을 막는다. 문구: 「이미 발송된 수량을 빼면 {n}{단위} 모자랍니다. 출고 가능 수량을 다시 확인해 주세요.」
  - 미리보기 뒤 주문이 바뀌었으면(새 주문·취소·결제 완료) 확정을 막고 다시 계산한다. 문구: 「미리보기 이후 주문이 바뀌었습니다. 다시 확인해 주세요.」
  - [부족 처리 확정]은 확인 창을 거친다. 문구: 「{n}건의 주문 수량을 줄입니다. 카드 결제 {a}건은 바로 부분 취소되고, 가상계좌 결제 {b}건은 환불 계좌를 받아 환불해야 합니다.」 [부족 처리 확정] [취소]. 확인 창 본문 마지막 줄에 「줄인 {n}{단위}은(는) 재고 조정(−)으로 기록됩니다.」(0장 조사 표기, POL-068)를 붙인다. 예치금으로 돌려줄 주문이 있으면 「예치금 반환 {c}건 · {금액}원」, 묶음 수량이 깨지는 배송지가 있으면 POL-060 경고 줄을 덧붙인다.
  - 확정하면 판매 수량을 출고 가능 수량으로 바꾼다. 줄어든 수량이 그 주문의 해당 판매 전부면 그 줄을 빼고, 주문에 남은 줄이 없으면 주문 상태를 `취소`(사유 `재고 부족 취소`)로 바꾼다.
    - `결제대기` 주문: 금액만 바뀐다(결제 기한 그대로). 가상계좌를 받은 주문이면 발급을 취소하고 진행 표시를 `결제 전`으로 되돌린다(POL-042). 담당자는 바뀐 금액으로 다시 결제한다.
    - `결제완료`·`일부 발송` 주문: 카드면 줄어든 금액만큼 토스 결제 취소(부분 취소)를 요청해 성공하면 `환불완료`, 실패하면 `환불 실패`로 기록한다. 가상계좌면 `환불대기`로 기록한다(POL-021).
  - PG 취소가 일부 실패해도 수량 감소는 되돌리지 않는다. 결과 문구: 「부족 처리를 마쳤습니다. 카드 취소 {성공}건 완료, {실패}건 실패 — 실패한 건은 주문 현황의 [환불 실패] 탭에서 다시 시도해 주세요.」 (실패가 0건이면 「부족 처리를 마쳤습니다.」)
  - 담당자 주문 상세 문구(첫 문장 공통 「제주 출고 수량이 모자라 주문 수량이 줄었습니다. 취소된 수량: {상품명} {n}{단위}」 뒤에 붙임)
    - 카드 결제 주문: 「 · 카드 결제 {금액}원이 취소되었습니다.」
    - 가상계좌 결제 주문: 「 · 환불 금액 {금액}원 — 환불 받을 계좌를 관리자에게 알려 주세요.」
    - 결제 전 주문: 「 · 바뀐 결제 금액 {금액}원 — 다시 결제해 주세요.」
    - 예치금으로 돌려준 몫이 있으면 결제수단 문구 앞에 「 · 예치금 {n}원은 예치금으로 돌려드렸습니다.」를 넣는다. PG 환불이 0원이면 결제수단 문구는 뺀다(결제수단 `예치금` 주문 포함). (가상계좌를 받았던 주문은 「받은 가상계좌는 취소되었습니다.」를 이어 붙인다)
  - 담당자 주문 상세 문구 — `결제대기` 주문이 부족 처리로 통째로 `재고 부족 취소`된 경우(위 공통 첫 문장 대신 이 문구만 쓴다): 「제주 출고 수량이 모자라 주문이 취소되었습니다. 취소된 수량: {상품명} {n}{단위} · 결제 전이라 환불할 금액은 없습니다. 필요하면 다시 주문해 주세요.」 (가상계좌를 받았던 주문은 「받은 가상계좌는 취소되었습니다.」를 이어 붙인다). 결제를 마친 주문이 통째로 취소되면 공통 첫 문장 「제주 출고 수량이 모자라 주문 수량이 줄었습니다.」를 「제주 출고 수량이 모자라 주문이 취소되었습니다.」로 바꿔 쓰고 결제수단별 환불 문구는 위와 같다.
  - 영향받은 주문의 주문자에게 텔레그램 「부분 취소·환불」 알림을 보낸다(POL-040). 결제 전 주문이 통째로 취소되면 POL-040의 「결제 전 주문 전체 취소」 문구를 쓴다.
- **예외**: 구독 판매는 부족 처리의 대상이 아니다 (D-111). 구독 판매의 판매 수량을 줄여 주문이 판매 수량을 넘으면 시스템은 부족 처리 화면 대신 판매 상세(SCR-029)의 판매 수량 변경 자리에 「구독 판매는 주문 현황의 구독 주문 탭에서 주문을 줄여 주세요.」를 보여 주고 저장하지 않으며(POL-015, `SUBSCRIPTION_SALE_SHORTAGE`), 관리자가 POL-072로 줄인다. 확정하면 줄인 판매 수량(이전 판매 수량 − 출고 가능 수량)만큼 그 상품의 재고 `조정`(−)을 자동으로 남긴다. 사유 「출고 부족 처리 — {판매 표기}」(POL-068). 부족분이 0 이하면 부족 처리 없이 판매 수량만 바뀐다(POL-015). 판매 수량 이력에는 사유와 함께 「부족 처리」 표시가 남는다. 한꺼번에 많이 취소하면 토스가 정산 예정 금액 안에서만 취소를 받아 일부가 실패할 수 있다(POL-021 예외).
- **검증 의사코드**:

  ```js
  function planShortage(saleId, shipQty) {
    const shippedQty = orderRows.sumQty({ saleId, invoiceSet: true });
    const ordered = orderLines.sumQty({ saleId, orderStatusIn: ACTIVE });
    let short = ordered - shipQty;
    if (short <= 0) return ok({ plan: [] });
    if (ordered - shippedQty < short) return block("SHORTAGE_EXCEEDS_UNSHIPPED", { lack: short - (ordered - shippedQty) });
    const pending = orders.withSale(saleId, "결제대기").sort((a, b) => b.createdAt - a.createdAt);
    const paid = orders.withSale(saleId, ["결제완료", "일부 발송"])   // 제외: 결제대기(위 pending), 미수(구독은 부족 처리 대상 아님), 발송·취소
      .sort((a, b) => b.paidAt - a.paidAt || b.orderNo.localeCompare(a.orderNo));
    const plan = [];
    for (const o of [...pending, ...paid]) {
      if (short === 0) break;
      const cut = Math.min(short, o.unshippedQty(saleId));
      if (cut > 0) { plan.push({ orderId: o.id, cut, rows: defaultRowCuts(o, saleId, cut), refundMethod: refundMethodOf(o) }); short -= cut; }
    }
    return ok({ plan, snapshotVersion: orders.versionOf(saleId) });
  }
  function commitShortage(plan, version) {
    if (orders.versionOf(plan.saleId) !== version) return block("SHORTAGE_STALE", { status: 409 });
    for (const item of plan.items) if (sum(item.rows.map(r => r.cut)) !== item.cut) return block("SHORTAGE_ROW_SUM", { order: item.orderId });
    const results = plan.items.map(item => {
      const o = orders.get(item.orderId);
      const before = amounts(o);                                 // POL-062
      o.applyCuts(item.rows, { reason: "재고 부족 취소" });   // 빈 줄 제거, 빈 주문은 취소(재고 부족 취소)
      const r = recalcAfterCut(o, before); returnDeposit(tx, o, plan.adminId);                       // POL-062·POL-065 (결제대기도 예치금 반환)
      if (o.status === "결제대기" || o.paymentStatus === "결제 전") return reissueAfterAmountChange(o);   // POL-042 발급 취소
      return r.toPg > 0 ? refundFor(o, r.toPg, "재고 부족 취소") : ok();                              // POL-021
    });
    return ok({ failed: results.filter(r => r.status === "환불 실패").length });
  }
  ```

- **관련 요구사항**: REQ-017
- **관련 화면**: SCR-012, SCR-018, SCR-022, SCR-029, SCR-036, SCR-044, SCR-045
- **관련 테스트**: TC-076, TC-077, TC-078, TC-079, TC-080, TC-081, TC-082, TC-288, TC-350

### POL-044 상품 상세 표시

- **규칙** (한 문장): 담당자는 판매 단위로 상품 상세 `/sales/{id}`를 보며, 화면은 **사진 묶음 → 카테고리·상품명·남은 수량(또는 「품절」) → 가격 줄(할인율·가격·정가·「/ {단위} · {한 줄 소개}」)·할인 표시 → 출고 안내·판매 마감 일시 → 주문 안내 → 영상 → 상세 설명 → 상품 정보 제공 고시 → 하단 사업자 정보** 순서로 보여 주는 **보기 전용 화면**이고(수량 입력·[주문서에 담기]·주문서 바 없음, D-76), **`판매중`·`마감` 판매는 상세가 열리고 `준비` 판매·없는 ID는 「찾는 상품이 없습니다.」로 처리**한다(「제안값」 순서) (D-45, D-76).
- **적용 시점**: 담당자 상품 상세 화면 `/sales/{id}`, `GET /api/sales/{id}`, 상품 보기 카드·주문 상세 상품명에서 들어올 때
- **위반/실패 시 처리**
  - `준비` 판매이거나 없는 ID면 HTTP 404 `SALE_NOT_FOUND`, 문구: 「찾는 상품이 없습니다.」 (담당자에게 준비 중인 판매가 있다는 것을 드러내지 않는다)
  - `마감` 판매는 상세를 보여 주되 주문 안내 대신 「판매가 마감된 상품입니다.」를 판매 마감 알림 상자(연한 붉은 바탕, 디자인 규칙 2-8)로 보여 준다.
  - `판매중`이면서 남은 수량이 0이면 남은 수량 자리에 「품절」을 보여 준다(POL-014). 남은 수량이 1~10이면 「소량 남음」 칩을 붙인다(POL-014).
  - **주문 안내**(`판매중`일 때, 「제안값」 문구): 「주문은 [주문하기]에서 배송지를 고른 뒤 상품을 넣어 주세요.」 + [주문하기](→ SCR-008). 모바일은 화면 아래에 떠 있는 버튼 대신 본문 안 안내 상자다. 담는 API는 없다(예전 `POST /api/cart/lines` 폐지, POL-051).
  - 데스크톱은 본문 오른쪽 상자에 같은 주문 안내와 [주문하기]를 둔다.
  - 영상이 재생되지 않으면(비공개·삭제된 유튜브 영상) 유튜브 화면의 안내를 그대로 둔다. 시스템 문구는 없다.
- **예외**
  - 사진은 상세용(긴 변 1,600px)을 넘겨 보기로 보여 주고, 누르면 전체 화면으로 확대한다. 목록·카드에는 축소본(400px)을 쓴다(POL-012).
  - 상품은 사진이 1장 이상 있다(POL-012, D-87). 시스템은 영상이 없는 상품의 상세 화면에 영상 영역을 **절대** 보여서는 안 된다 (D-87). 상세 설명·고시가 비어 있어도 그 영역을 숨긴다.
  - 상세 설명은 글자 그대로 출력하고 줄바꿈만 살린다(POL-012). 영상은 `https://www.youtube-nocookie.com/embed/{ID}`를 `iframe`으로 넣는다(`allow="encrypted-media; picture-in-picture"`, `allowfullscreen`, 자동 재생 없음).
  - 주문 상세(SCR-012)의 상품명을 누르면 그 줄의 판매 상세로 간다. 그 판매가 `마감`이어도 상세는 열린다.
  - 관리자는 같은 화면을 볼 수 있다(미리보기). 주문 안내는 관리자에게 보이지 않는다(「제안값」).
- **검증 의사코드**:

  ```js
  function saleDetail(user, saleId) {
    const s = sales.get(saleId);
    if (!s || (s.status === "준비" && user.role === "담당자")) return block("SALE_NOT_FOUND", { status: 404 });
    const p = products.get(s.productId), left = remaining(s.id);       // POL-014
    return ok({
      photos: p.photos.map(x => x.large), category: categories.get(p.categoryId).name, name: p.name, summary: p.summary,
      price: s.price, unit: p.unit, remaining: left, soldOut: s.status === "판매중" && left <= 0, badge: stockBadge(left),   // POL-014 「일시품절」·「소량 남음」
      shipNote: s.shipNote, closeAt: s.closeAt, showOrderGuide: user.role === "담당자" && s.status === "판매중",   // 담기 없음(D-76)
      videos: p.videos.map(v => `https://www.youtube-nocookie.com/embed/${v.youtubeId}`),
      description: p.description /* 텍스트로만 출력 */, notice: noticeTable(p),   // POL-045
    });
  }
  ```

- **관련 요구사항**: REQ-035
- **관련 화면**: SCR-007, SCR-012, SCR-031
- **관련 테스트**: TC-054, TC-072, TC-083, TC-084, TC-085, TC-087, TC-370

### POL-045 상품정보 제공고시

- **규칙** (한 문장): 상품마다 **고시 유형(`농수산물` / `축산물`) 1개와 그 유형의 항목**을 입력하고(항목마다 0~200자, 「상세 설명 참조」 허용), **필수 항목이 다 채워져야 판매를 열 수 있으며**(POL-013), 담당자 상품 상세 하단에 「상품 정보 제공 고시」 표로 보여 준다(항목 목록 전체 「제안값 — 법무 확인」, OI-31) (D-46).

  | 항목 | 농수산물 | 축산물 |
  |---|---|---|
  | 포장 단위별 용량(중량)·수량·크기 | 필수 | 필수 |
  | 생산자 | 필수 | 필수 |
  | 원산지 | 필수 | 필수 |
  | 제조연월일(포장일 또는 생산연도) | 필수 | 필수 |
  | 소비기한 또는 품질유지기한 | 필수 | 필수 |
  | 보관 방법 또는 취급 방법 | 필수 | 필수 |
  | 소비자 상담 전화번호 | 필수(기본값 = 운영 설정 고객센터 전화, POL-034) | 필수(같음) |
  | 상품 구성 | 필수 | 필수 |
  | 관련 법상 표시사항 | 선택 | 선택 |
  | 축산물 이력번호 | — | 필수(「해당 없음」 입력 허용) |
  | 등급 | — | 선택 |

- **적용 시점**: 관리자 상품 등록·수정 `POST/PUT /api/admin/products`(고시 칸), [판매 오픈] 조건 검사(POL-013), 담당자 상품 상세 `GET /api/sales/{id}`
- **위반/실패 시 처리**
  - 항목이 200자를 넘으면 차단한다. HTTP 400, 공통 문구 「{항목}은(는) 200자까지 쓸 수 있습니다.」(`TOO_LONG`)
  - 고시 유형을 고르지 않으면 고시 항목 칸이 보이지 않는다. 저장은 되지만 판매를 열 수 없다(POL-013 문구 「상품정보 제공고시의 필수 항목을 채워 주세요: {항목 목록}」).
  - 고시 유형을 바꾸면 새 유형에 없는 항목(축산물 이력번호·등급)은 지운다. 확인 창 문구: 「고시 유형을 바꾸면 {항목 목록} 입력값이 지워집니다. 바꿀까요?」 [바꾸기] [취소]
  - `판매중` 판매가 있는 상품의 필수 항목을 비우려 하면 차단한다. HTTP 409, 문구: 「판매 중인 상품은 상품정보 제공고시의 필수 항목을 비울 수 없습니다.」
  - 상품 상세의 고시 표는 기본 펼침이고 [접기]로 접을 수 있다. 제목: 「상품 정보 제공 고시」
- **예외**: 소비자 상담 전화번호 칸이 비어 있으면 운영 설정의 고객센터 전화(POL-034)를 보여 주고, 그것도 비어 있으면 필수 항목 미입력으로 본다. 항목 이름·필수 여부는 농수산물·축산물 고시의 최신 기준으로 법무 확인 뒤 바뀔 수 있다(OI-31). 고시는 상품(마스터)에 붙고, 이미 제출된 주문에는 남기지 않는다(「제안값」).
- **검증 의사코드**:

  ```js
  const NOTICE_FIELDS = {
    농수산물: { required: ["용량", "생산자", "원산지", "제조연월일", "소비기한", "보관방법", "상담전화", "상품구성"], optional: ["법상표시"] },
    축산물:   { required: ["용량", "생산자", "원산지", "제조연월일", "소비기한", "보관방법", "상담전화", "상품구성", "이력번호"], optional: ["법상표시", "등급"] },
  };
  function missingNoticeFields(p) {                     // POL-013 오픈 조건에서 부른다
    const def = NOTICE_FIELDS[p.noticeType];
    if (!def) return ["고시 유형"];
    return def.required.filter(k => !String((k === "상담전화" ? (p.notice[k] || settings.business?.phone) : p.notice[k]) ?? "").trim());
  }
  function checkNotice(p, existing) {
    for (const [k, v] of Object.entries(p.notice ?? {})) if (String(v).length > 200) return block("TOO_LONG", { status: 400, field: k, max: 200 });
    if (existing && sales.existsOnSale(existing.id) && missingNoticeFields(p).length) return block("NOTICE_REQUIRED_ON_SALE", { status: 409 });
    return ok();
  }
  ```

- **관련 요구사항**: REQ-036
- **관련 화면**: SCR-021, SCR-029, SCR-031
- **관련 테스트**: TC-055, TC-056, TC-057

### POL-048 카테고리·검색

- **규칙** (한 문장): 카테고리는 운영 설정에서 **이름 1~10자(중복 불가), 최대 20개, 순서 변경 가능**으로 관리하고(초기 목록 육우 · 흑돼지 · 계란 · 채소 · 우유, 「제안값」 — 와일드오차드 확인, D-68), 상품이 쓰는 카테고리는 지울 수 없으며, 담당자 상품 보기(SCR-007, 보기 전용)와 상품 고르기(SCR-040)는 **「전체」 + `판매중` 판매가 있는 카테고리 탭**과 **검색(상품명·한 줄 소개 부분 일치, 공백·대소문자 무시, 1~20자)**으로 거르며, 검색 칸에 1자 이상 입력하면 **입력이 멈춘 뒤 0.3초에 후보(상품명 앞부분 일치 우선, 최대 8개)**를 칸 아래에 보여 준다(「제안값」 0.3초·8개) (D-48, D-68).
- **적용 시점**: 상품 카테고리 설정(SCR-046) `POST/PUT/DELETE /api/admin/categories`, 순서 바꾸기 `PUT /api/admin/categories/order`, 담당자 상품 보기·상품 고르기 `GET /api/products?category={id}&q={검색어}`
- **위반/실패 시 처리**
  - 이름이 비었거나 10자를 넘으면 차단한다. HTTP 400, 문구: 「카테고리 이름을 확인해 주세요. 1~10자입니다.」
  - 같은 이름이면 차단한다. HTTP 409, 문구: 「같은 이름의 카테고리가 있습니다.」
  - 21번째를 만들려 하면 차단한다. HTTP 409, 문구: 「카테고리는 20개까지 만들 수 있습니다.」
  - 상품이 쓰는 카테고리를 지우려 하면 차단한다. HTTP 409, 문구: 「이 카테고리를 쓰는 상품이 있어 지울 수 없습니다. 이름만 바꿀 수 있습니다.」
  - 검색어가 20자를 넘으면 입력 칸에서 막는다. 결과가 없으면 「찾는 상품이 없습니다.」를 보여 준다.
  - 후보 한 줄은 대표 사진 축소본 + 「{상품명} · {적용 단가}원/{단위}」(할인 중이면 할인가, POL-061)다. 후보를 누르면 상품 보기(SCR-007)에서는 상품 상세(SCR-031)로 가고, 상품 고르기(SCR-040)에서는 그 상품 줄로 스크롤해 수량 칸에 초점을 둔다. 후보가 없으면 「찾는 상품이 없습니다.」 한 줄이다. [Esc]·바깥 누르기로 닫는다.
- **예외**: 검색은 `판매중` 판매만 대상이다. 검색과 카테고리 탭은 함께 걸린다(탭 안에서 검색). 공백만 입력하면 검색하지 않고 전체를 보여 준다. 카테고리 이름을 바꾸면 모든 화면에 새 이름이 바로 보인다. 관리자 상품 관리(SCR-020)는 카테고리 열·필터를 갖는다. 상품 고르기(SCR-040)도 같은 카테고리 탭·검색·후보를 쓴다. 상품 보기(SCR-007)는 모바일 1열·데스크톱 3열(768~1023px 2열)의 큰 사진 카드이고 **보기 전용**이다 — 수량 버튼·주문서 바가 없고 카드를 누르면 상품 상세(SCR-031)로 간다(D-76). 상품 고르기(SCR-040)는 768px 이상 같은 카드 3열, 그보다 좁으면 한 줄 목록이고, 목록에서 바로 그 배송지 수량 [−][+]를 넣는다(D-68). **정렬**: 남은 수량이 있는 판매를 판매 오픈 최근순으로 먼저 보이고, **품절 판매(남은 수량 0)는 맨 뒤**에 작은 품절 카드로 모아 같은 오픈 최근순으로 보인다(D-78, 디자인 리뷰 R4 해소). 상품 고르기에서 품절 판매는 이미 넣은 수량을 [−]로 줄이기만 할 수 있다(POL-014). 카테고리 추가·이름 변경·삭제·순서 변경은 처리 기록에 남긴다(POL-035).
- **검증 의사코드**:

  ```js
  const CATEGORY_MAX = 20;
  function checkCategory(c, editingId = null) {
    const name = String(c.name ?? "").trim();
    if (!name || name.length > 10) return block("CATEGORY_NAME", { status: 400 });
    if (categories.findByName(name).some(x => x.id !== editingId)) return block("CATEGORY_DUP", { status: 409 });
    if (!editingId && categories.count() >= CATEGORY_MAX) return block("CATEGORY_LIMIT", { status: 409 });
    return ok(name);
  }
  function deleteCategory(id) {
    if (products.usesCategory(id)) return block("CATEGORY_IN_USE", { status: 409 });
    return categories.delete(id);
  }
  const norm = s => String(s ?? "").replace(/\s/g, "").toLowerCase();
  function listForMember(categoryId, q) {
    let rows = sales.find({ status: "판매중" });
    const tabs = ["전체", ...categories.ordered().filter(c => rows.some(s => s.product.categoryId === c.id))];
    if (categoryId) rows = rows.filter(s => s.product.categoryId === categoryId);
    if (norm(q)) rows = rows.filter(s => norm(s.product.name).includes(norm(q)) || norm(s.product.summary).includes(norm(q)));
    rows = [...rows.filter(s => remaining(s.id) > 0), ...rows.filter(s => remaining(s.id) <= 0)];   // 각각 오픈 최근순, 품절은 맨 뒤(D-78)
    return ok({ tabs, rows, emptyText: rows.length ? null : "찾는 상품이 없습니다." });
  }
  ```

- **관련 요구사항**: REQ-039, REQ-058
- **관련 화면**: SCR-007, SCR-020, SCR-021, SCR-040, SCR-046
- **관련 테스트**: TC-072, TC-088, TC-089, TC-090, TC-091, TC-098, TC-279, TC-316, TC-317, TC-318, TC-370, TC-375, TC-376

### POL-059 카테고리 주문·정산 속성

- **규칙** (한 문장): 카테고리마다 **선교비율(0~30%, 0.1% 단위)·포장 방식(`무게` / `묶음` / `없음`)·묶음 수량(포장 방식이 `묶음`일 때 필수, 1~99 정수)·배송비 규칙(포장 방식이 `무게`일 때, POL-069)**을 상품 카테고리 설정(SCR-046, D-73)에서 정하고, 바꾼 값은 **그 뒤에 제출되는 주문과 작성 중 주문서 계산에만** 적용한다. 초기값은 「제안값」이며 와일드오차드 확인 대상이다: 육우 3%·`무게` / 흑돼지 3%·`무게` / 계란 5%·`묶음` 6 / 채소 0%·`묶음` 1 / 우유 0%·`없음` (D-61, D-64, D-68). 선교비율 0%인 카테고리의 상품에는 선교비가 없다 (D-88). 예치금은 모든 상품에 쓰므로 「예치금 차감 대상」 속성은 없다 (D-85).
- **적용 시점**: 상품 카테고리 설정(SCR-046)의 추가·수정 `POST/PUT /api/admin/categories`(POL-048과 같은 API), 주문 금액 계산(POL-062), 박스 구성(POL-063), 배송지별 묶음 수량 검사(POL-060)
- **위반/실패 시 처리**
  - 선교비율이 범위를 벗어나면 차단한다. HTTP 400 `CATEGORY_RATE`, 문구: 「선교비율을 확인해 주세요. 0~30% 사이, 소수 첫째 자리까지입니다.」
  - 포장 방식이 `묶음`인데 묶음 수량이 없거나 범위를 벗어나면 차단한다. HTTP 400 `CATEGORY_BUNDLE`, 문구: 「묶음 수량을 확인해 주세요. 1~99 사이 정수입니다.」
  - 속성을 바꿀 때는 확인 창을 거친다. 문구: 「{카테고리} 설정을 바꿉니다. 이미 제출된 주문의 금액·박스는 바뀌지 않고, 작성 중 주문서와 새 주문부터 적용됩니다.」 [바꾸기] [취소]
  - 포장 방식을 `무게`로 바꿨는데 포장 중량(POL-012)이 없는 상품이 그 카테고리에 있으면 저장은 하고 경고한다. `warn("WEIGHT_MISSING")`, 문구: 「포장 중량이 없는 상품 {n}개는 판매를 열 수 없습니다. 상품 관리에서 포장 중량을 넣어 주세요.」
- **예외**
  - 주문을 제출하면 칸(판매×배송지)마다 그때의 선교비율, 배송지 행마다 그때의 포장 방식·묶음 수량으로 계산한 결과를 주문에 복사해 둔다. 그 뒤 카테고리 속성을 바꿔도 제출된 주문의 금액·박스는 바뀌지 않는다.
  - 채소·우유의 선교비율은 0%다. 표기는 「선교비」다 (D-112). 계란·채소의 배송비는 정해지지 않아(OI-02) 정해질 때까지 0원이다.
  - 새로 만든 카테고리의 기본값은 선교비율 0%·`없음`이다. 관리자는 선교비율을 바꾸지 않고 0%로 둘 **수 있다** (D-88).
  - 포장 중량이 없는 상품 중 `판매중` 판매가 있는 상품이 그 카테고리에 있으면 포장 방식을 `무게`로 바꾸지 못한다. HTTP 409 `WEIGHT_MISSING_ON_SALE`, 문구: 「포장 중량이 없는 판매 중 상품이 있어 바꿀 수 없습니다: {상품명}」
  - 속성 변경은 처리 기록(POL-035)에 바뀌기 전·후 값과 함께 남긴다.
- **검증 의사코드**:

  ```js
  const PACKING = ["무게", "묶음", "없음"];
  function checkCategoryAttrs(c) {
    const rate = Number(c.missionRate);
    if (!(rate >= 0 && rate <= 30) || Math.round(rate * 10) !== rate * 10) return block("CATEGORY_RATE", { status: 400 });
    if (!PACKING.includes(c.packing)) return block("CATEGORY_PACKING", { status: 400 });
    if (c.packing === "묶음" && !(Number.isInteger(c.bundleQty) && c.bundleQty >= 1 && c.bundleQty <= 99)) return block("CATEGORY_BUNDLE", { status: 400 });
    const missing = c.packing === "무게" ? products.count({ categoryId: c.id, weightG: null }) : 0;
    return missing ? warn("WEIGHT_MISSING", { n: missing }) : ok();
  }
  // 주문 제출 시 스냅샷: cell.missionRate = cat.missionRate, row.packingSnapshot = [{categoryId, packing, bundleQty}]
  ```

- **관련 요구사항**: REQ-059, REQ-050, REQ-054, REQ-055
- **관련 화면**: SCR-046, SCR-021
- **관련 테스트**: TC-271, TC-272, TC-273, TC-274, TC-292, TC-332, TC-359, TC-417

### POL-061 기간 한정 할인가

- **규칙** (한 문장): 관리자는 `준비`·`판매중` 판매에 **할인가(1원 이상, 정가(단가)보다 낮은 정수)와 할인 기간(시작·종료 일시, 종료 > 시작, 종료 > 지금)**을 언제든 넣고·바꾸고·끝낼 수 있으며, **주문 제출 시각이 할인 기간 안이면 할인가, 아니면 정가**가 그 주문의 **적용 단가**로 고정된다 (D-62). 할인가 입력 칸 옆에는 간편 할인 비율 선택(5~50%, 5% 단위)을 **반드시** 둔다 (D-88).
- **적용 시점**: 판매 상세의 할인 저장 `PUT /api/admin/sales/{id}/discount`, [할인 끝내기] `DELETE /api/admin/sales/{id}/discount`, 담당자 상품 목록·상품 상세·상품 고르기·주문서 표시, 주문 제출(적용 단가 결정), 판매 오픈 안내 문구(POL-032)
- **위반/실패 시 처리**
  - 할인가·시작 일시·종료 일시는 필수다. 하나라도 비운 채(입력칸 안 지우기 X로 비운 경우 포함) 저장하면 0장 필수 입력 공통 문구로 막는다(디자인 규칙 R1). 수정 화면의 [되돌리기]는 저장된 값으로 돌린다.
  - 할인가가 범위를 벗어나면 차단한다. HTTP 400 `DISCOUNT_PRICE`, 문구: 「할인가를 확인해 주세요. 1원 이상, 정가({단가}원)보다 낮은 정수입니다.」
  - 할인 기간이 맞지 않으면 차단한다. HTTP 400 `DISCOUNT_PERIOD`, 문구: 「할인 기간을 확인해 주세요. 종료 일시는 시작 일시와 지금보다 뒤여야 합니다.」
  - `마감` 판매에 할인을 넣으려 하면 POL-013 `SALE_STATE`로 차단한다.
  - 저장은 확인 창을 거친다. 문구: 「{상품명} 할인가 {할인가}원({할인율}% 할인)을 {시작 일시}부터 {종료 일시}까지 적용합니다. 이미 제출된 주문의 금액은 바뀌지 않습니다.」 [할인 저장] [취소]
  - [할인 끝내기]는 `할인 중`일 때만 보이며 확인 창을 거친다. 문구: 「지금부터 정가 {단가}원으로 팝니다.」 [할인 끝내기] [취소]. 종료 일시를 지금으로 바꿔 저장한다. `할인 예정`일 때는 대신 [할인 지우기]가 보이고, 확인 창 「예정된 할인을 지웁니다.」 [할인 지우기] [취소] 뒤 설정을 지운다.
  - **간편 할인 비율** 선택은 5% · 10% · 15% · 20% · 25% · 30% · 35% · 40% · 45% · 50% 10개다. 비율을 고르면 할인가 칸에 ⌊정가 × (100 − 비율) ÷ 100⌋원을 채우고, 저장은 하지 않는다 (D-88 — 예전 [정가의 20% 할인가 넣기] 버튼을 바꿈). 채운 값은 관리자가 고칠 수 있다.
  - 담당자 화면 표시(할인 기간 안, 디자인 규칙 D-1): 상품 보기·상품 고르기 카드는 가격 줄에 「{할인율}%」(빨강) · 「{할인가}원」(굵게) · 정가 취소선 「{단가}원」(작게) · 「/ {단위} · {한 줄 소개}」, 사진 위 빨간 띠에 「할인중」 + 「{종료 일시}까지」. 상품 상세는 같은 가격 줄 + 빨간 알약 「할인중 · {종료 일시}까지」. 주문서 상품별 합계는 정가 취소선 「{단가}원」 + 「{할인가}원」(굵게) + 「{할인율}% 할인 · {종료 일시}까지」. 할인 시작 전이나 끝난 뒤에는 정가만 보인다.
- **예외**
  - 정가(단가)는 판매를 연 뒤 바꿀 수 없다(POL-013 `PRICE_LOCKED`). 할인가는 정가와 따로 저장하므로 판매 중에도 바꿀 수 있다.
  - 판매 하나에 할인 설정은 하나다. 새로 저장하면 덮어쓰고, 바뀌기 전 값은 처리 기록(POL-035)에 남는다.
  - 할인율 = round((정가 − 할인가) ÷ 정가 × 100), 정수 %. 반올림해 0이면 할인율을 보이지 않고, 주문서는 「할인 · {종료 일시}까지」로 보인다. 할인 기간은 시작 일시 포함·종료 일시 미포함이다(종료 일시 정각부터 정가).
  - 선교비는 적용 단가(할인 중이면 할인가)에 매긴다(D-71, POL-062).
  - 작성 중 주문서(POL-051)의 금액은 볼 때마다 지금의 적용 단가로 다시 계산한다. 확인 화면을 본 뒤 제출 전에 할인이 끝나거나 시작되면 POL-062 `AMOUNT_CHANGED`로 막고 새 금액을 보여 준다.
  - 판매 오픈 안내 문구(POL-032)를 만들 때 할인 중인 판매는 단가 자리에 「{할인가}원(정가 {단가}원, {종료 일시}까지 할인)」을 넣는다.
  - 관리자 상품 관리·판매 상세에는 할인 상태를 `할인 예정`·`할인 중`·`할인 끝남` 글자 라벨로 보여 준다.
- **검증 의사코드**:

  ```js
  function checkDiscount(sale, d) {
    if (!["준비", "판매중"].includes(sale.status)) return block("SALE_STATE", { status: 409 });
    if (!Number.isInteger(d.price) || d.price < 1 || d.price >= sale.price) return block("DISCOUNT_PRICE", { status: 400, listPrice: sale.price });
    if (!(d.startAt < d.endAt && d.endAt > now())) return block("DISCOUNT_PERIOD", { status: 400 });
    return ok();
  }
  const discountActive = (sale, at) => !!sale.discount && sale.discount.startAt <= at && at < sale.discount.endAt;
  const appliedPrice = (sale, at) => discountActive(sale, at) ? sale.discount.price : sale.price;   // 제출 시 cell.unitPriceAtSubmit
  const discountRate = sale => Math.round((sale.price - sale.discount.price) / sale.price * 100);
  const QUICK_RATES = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50];                                     // D-88
  const quickPrice = (sale, rate) => Math.floor(sale.price * (100 - rate) / 100);                   // 칸만 채움(저장 안 함)
  function endDiscount(admin, sale) { return sales.update(sale.id, { discount: { ...sale.discount, endAt: now() } }); }
  ```

- **관련 요구사항**: REQ-051, REQ-012
- **관련 화면**: SCR-007, SCR-020, SCR-029, SCR-031, SCR-040
- **관련 테스트**: TC-279, TC-280, TC-281, TC-282, TC-283, TC-363, TC-381, TC-415, TC-416, TC-450

### 2.3 주문

### POL-017 주문 구성·금액

- **규칙** (한 문장): 한 주문은 **`판매중` 판매 1~20종, 배송지 행 1~50개**(「제안값」)로 이루어지고, 판매×배송지 칸의 수량은 **0~9,999 정수**이며, **모든 판매는 수량 합이 1 이상, 모든 배송지 행은 상품이 1개 이상 배정**돼야 하고, **주문 금액·결제 금액은 POL-062로 계산한다** (D-11, D-42, D-61).
- **적용 시점**: 주문서 제출 `POST /api/orders` (화면에서도 같은 검사로 [주문하기]를 막는다), 결제 요청(POL-041·POL-042)
- **위반/실패 시 처리**
  - 수량 합이 0인 상품이 있으면 차단한다. 문구: 「수량이 정해지지 않은 상품이 있습니다: {상품명}」
  - 배정된 상품이 없는 배송지 행이 있으면 차단한다. 문구: 「상품이 배정되지 않은 배송지가 있습니다: {수령인 이름}」
  - 상품 20종·배송지 50개를 넘으면 추가 버튼이 비활성이고, API는 차단한다. 문구: 「한 주문에 상품은 20종, 배송지는 50곳까지 넣을 수 있습니다. 나머지는 새 주문으로 넣어 주세요.」
  - 칸 수량이 범위를 벗어나면 차단한다. 문구: 「수량은 0~9,999 사이 숫자로 입력해 주세요.」
  - 같은 수령인이 두 배송지 행으로 들어 있으면 차단한다. 문구: 「같은 배송지가 두 번 들어 있습니다: {수령인 이름}」 (화면은 수령인 선택에서 이미 넣은 수령인을 고를 수 없게 막는다)
  - 위 차단은 모두 HTTP 400이다.
  - 배송지 행마다 배송 메시지(선택, 0~50자, 예: 「경비실에 맡겨 주세요」)를 받는다. 넘으면 입력 칸에서 막고, 서버는 `TOO_LONG` 「배송 메시지는 50자까지 쓸 수 있습니다.」로 차단한다. 배송 메시지는 송장 엑셀(POL-023)·박스별 품목표(POL-067)에 들어간다(D-67).
  - 배송지별 묶음 수량(POL-060)을 어기면 제출을 막는다.
  - 확인 화면에서 본 금액과 서버 금액이 다르면 POL-062 `AMOUNT_CHANGED`로 막는다.
  - 제출 전 확인 화면에 상품별·배송지별 수량, 배송지별 박스 수·배송비(POL-063), 금액 구성(POL-062)과 예치금 사용(POL-065), 결제 기한(「주문 후 {n}시간 안에 결제해 주세요.」)을 보여 주고 [주문하기]를 눌러야 제출된다.
  - 같은 주문서를 두 번 눌러 제출하면(같은 요청 키) 주문은 1건만 만든다(「제안값」, 중복 제출 방지).
  - 주문서 내용은 그룹 주문서로 서버에 저장되며, 제출에 성공하면 그 그룹 주문서를 비운다(POL-051).
- **예외**: 금액 구성(선교비·배송비·예치금)은 POL-062·POL-063·POL-065다. 계란·채소 배송비는 정해질 때까지 0원이다(OI-02). 같은 수령인을 두 배송지 행으로 넣을 수 없다(한 수령인 = 한 배송지 행). 남은 수량 검사는 POL-014, 판매 상태 검사는 POL-013이다. 화면에 보이는 결제할 금액과 토스에 요청하는 금액이 다르면 결제 요청을 보내지 않는다(PG 심사 요건, POL-043). 제출 검사 순서는 POL-013 판매 상태 → POL-017 구성·수량·배송 메시지 → POL-051 지워진 배송지 → POL-060 묶음 수량 → POL-014 남은 수량 → POL-062 금액(`AMOUNT_CHANGED`)이며, 먼저 걸린 것 하나만 돌려준다. 확인 화면 금액은 `POST /api/orders/preview`(같은 계산, 저장·확보 없음)로 받는다.
- **검증 의사코드**:

  ```js
  function checkPol017(order) {
    if (order.sales.length < 1 || order.sales.length > 20 || order.rows.length < 1 || order.rows.length > 50) return block("ORDER_SIZE", { status: 400 });
    if (new Set(order.rows.map(r => r.recipientKey)).size !== order.rows.length) return block("ORDER_DUP_DEST", { status: 400 });
    for (const c of order.cells) if (!Number.isInteger(c.qty) || c.qty < 0 || c.qty > 9999) return block("CELL_QTY", { status: 400 });
    for (const s of order.sales) if (sum(order.cells.filter(c => c.saleId === s.id).map(c => c.qty)) < 1) return block("PRODUCT_NO_QTY", { status: 400, product: s.productName });
    for (const r of order.rows) if (sum(order.cells.filter(c => c.rowKey === r.key).map(c => c.qty)) < 1) return block("ROW_NO_PRODUCT", { status: 400, name: r.name });
    if (order.rows.some(r => (r.deliveryMessage ?? "").length > 50)) return block("TOO_LONG", { status: 400, field: "배송 메시지", max: 50 });
    return checkBundles(order);                         // POL-060
  }
  // 금액은 POL-062 amounts() · orderAmount() · payAmount()
  ```

- **관련 요구사항**: REQ-018, REQ-042, REQ-050, REQ-058
- **관련 화면**: SCR-007, SCR-008, SCR-009, SCR-010, SCR-040
- **관련 테스트**: TC-086, TC-120, TC-122, TC-123, TC-124, TC-125, TC-126, TC-127, TC-128, TC-129, TC-319, TC-326

### POL-060 배송지별 묶음 수량

- **규칙** (한 문장): 포장 방식이 `묶음`인 카테고리(POL-059)는 **배송지 행(배송지)마다 그 카테고리 상품 수량의 합이 0이거나 묶음 수량의 배수**여야 하며, 같은 카테고리 상품끼리 섞어 맞출 수 있다(예: 계란 묶음 수량 6 — 일반란 4줄 + 재래란 2줄 = 6줄) (D-64).
- **적용 시점**: 주문서 배송지 카드 표시, 주문 제출 `POST /api/orders`, 담당자 주문 수정 `PUT /api/orders/{id}`(POL-020, D-83), 관리자 취소(POL-021)·부족 처리(POL-016)의 확인 창
- **위반/실패 시 처리**
  - 주문서 배송지 카드에서 배수가 아니면 그 카드 안에 안내를 보여 준다(제출 전 표시, 차단 아님). 문구: 「{카테고리} {m}{단위} — {n}{단위} 단위까지 {k}{단위} 더 담아 주세요.」 (`k` = n − (m mod n))
  - 제출 때 배수가 아닌 배송지가 있으면 주문 전체를 받지 않는다. HTTP 400 `BUNDLE_MULTIPLE`, 문구: 「{카테고리}은(는) 배송지마다 {n}{단위} 단위로 담아 주세요. 같은 카테고리 상품끼리 섞어 맞출 수 있습니다. {수령인 이름}: 지금 {m}{단위}」 (해당 배송지가 여럿이면 첫 번째만 문구에 넣고, 화면은 모든 해당 카드에 위 안내를 띄운다)
  - 담당자가 주문을 고쳐 배수가 깨지면 차단한다. HTTP 400 `BUNDLE_MULTIPLE`, 문구: 「{카테고리}은(는) 배송지마다 {n}{단위} 단위여야 합니다. {수령인 이름}: 고친 뒤 {m}{단위}」 (D-83)
  - `{단위}`는 그 배송지에 담긴 해당 카테고리 상품들의 판매 단위가 모두 같으면 그 단위(예: 「줄」), 다르면 「개」다.
- **예외**
  - 관리자 취소(POL-021)와 부족 처리(POL-016)는 운영상 필요하므로 막지 않는다. 처리 뒤 배수가 깨지는 배송지가 있으면 확인 창에 한 줄씩 덧붙인다: 「{수령인 이름}의 {카테고리}이(가) {m}{단위}로 줄어 {n}{단위} 단위가 아니게 됩니다.」
  - 묶음 수량이 1이면 언제나 통과한다(채소 10kg 박스 = 1).
  - 재주문(POL-047)으로 채운 수량은 담을 때 검사하지 않고 제출할 때 검사한다.
  - 검사 기준은 제출 시점의 카테고리 묶음 수량이다(POL-059 스냅샷).
- **검증 의사코드**:

  ```js
  function checkBundles(order, ctx = "submit") {
    for (const row of order.rows) {
      for (const cat of categoriesOf(row).filter(c => c.packing === "묶음" && c.bundleQty > 1)) {
        const cells = row.cells.filter(c => c.categoryId === cat.id);
        const m = sum(cells.map(c => c.qty));
        if (m % cat.bundleQty !== 0) {
          const units = new Set(cells.map(c => c.unit)); const unit = units.size === 1 ? [...units][0] : "개";
          if (ctx === "admin") { order.warnings.push({ code: "BUNDLE_BROKEN", name: row.name, cat: cat.name, m, n: cat.bundleQty, unit }); continue; }
          return block("BUNDLE_MULTIPLE", { status: 400, cat: cat.name, n: cat.bundleQty, name: row.name, m, unit });
        }
      }
    }
    return ok();
  }
  ```

- **관련 요구사항**: REQ-055, REQ-018, REQ-020
- **관련 화면**: SCR-008, SCR-040, SCR-012, SCR-018, SCR-022
- **관련 테스트**: TC-275, TC-276, TC-277, TC-278

### POL-062 주문 금액 구성(상품 금액·선교비·배송비·예치금)

- **규칙** (한 문장): **주문 금액(화면 「합계 금액」) = 상품 금액 − 선교비 + 배송비**, **결제 금액(화면 「결제할 금액」) = 주문 금액 − 예치금 사용액**이고, 상품 금액 = Σ(칸의 적용 단가 × 수량), **선교비 = Σ 칸(판매×배송지)마다 ⌊칸 상품 금액 × 카테고리 선교비율⌋(원 미만 버림)**, 배송비 = Σ 배송지 행 배송비(POL-063)이며, **토스에 요청하고 대조하는 금액은 결제 금액**이다 (D-59, D-61, D-64, D-70, D-71).
- **적용 시점**: 주문서 표시·확인 화면·제출 `POST /api/orders`, 결제 안내(POL-027), 카드 승인(POL-041), 가상계좌 발급(POL-042), 결제 확인(POL-029), 담당자 주문 수정(POL-020), 구독 신청·묶음 결제(POL-070·071), 관리자 취소(POL-021), 부족 처리(POL-016), 거래명세서(POL-049), 정산표(POL-050), 주문 엑셀(POL-058), 운영 통계(POL-054)
- **위반/실패 시 처리**
  - 금액 표시 — 주문서 확인 화면·결제 화면·주문 상세(담당자·관리자)·거래명세서에 아래 순서로 줄마다 보여 준다.
    - 「상품 금액 {a}원」
    - 「선교비 −{b}원」(0원이면 「선교비 0원」, 보조 문구 없음) + 보조 문구 「{카테고리} {율}%」를 「 · 」로 이은 것(주문에 담긴 카테고리 중 선교비율이 0보다 큰 것만, 예: 「육우 3% · 계란 5%」)
    - 「배송비 {c}원」 (0원이어도 보인다)
    - 「합계 금액 {d}원」 (굵게)
    - 예치금 사용액이 0보다 크면 이어서 「예치금 사용 −{e}원」, 「결제할 금액 {f}원」(굵게, 가장 크게). 0이면 이 두 줄은 없고 합계 금액이 곧 결제할 금액이다.
  - 상품 보기·상품 상세·상품 고르기에는 적용 단가만 보여 주고 선교비를 빼지 않는다(D-61).
  - 전체 취소된 주문의 주문 상세는 취소 직전 금액 구성을 보여 주고 그 위에 「취소된 주문입니다」를 둔다.
  - 제출할 때 확인 화면에서 본 결제 금액(요청 본문 `expectedPayAmount`)과 서버가 계산한 결제 금액이 다르면 주문을 받지 않는다. HTTP 409 `AMOUNT_CHANGED`, 문구: 「할인 기간이 바뀌어 금액이 달라졌습니다. 바뀐 금액을 확인하고 다시 주문해 주세요.」 (예치금은 제출 때 쓰지 않는다, D-85) 화면은 새 금액으로 확인 화면을 다시 보여 준다.
  - **금액 재계산**(제출 뒤 수량이 줄 때 — POL-016·POL-021·POL-072. 결제 전 수정 POL-020은 최종 주문 내용으로 다시 계산한다, D-92): 남은 칸으로 상품 금액·선교비를 다시 계산하고(적용 단가·선교비율은 제출 때 값), 배송지 행 배송비는 다시 구성한 값과 원래 값 중 **작은 값**으로 한다(감액으로 배송비가 늘지 않는다). **환불 금액 = 바뀌기 전 주문 금액 − 바뀐 뒤 주문 금액**이며, 그중 예치금으로 돌려줄 몫은 POL-065, 나머지가 PG 환불(POL-021)이다.
- **예외**
  - 선교비는 할인이 아니다. 담당자는 구성원에게 상품 금액을 받고 선교비를 뺀 금액을 와일드오차드에 낸다(D-61).
  - 카드 수수료는 따로 받지 않는다. 와일드오차드가 부담하고 가격에 반영한다(D-59). 결제수단에 따라 금액이 달라지지 않는다.
  - 칸 단위로 버리므로 배송지별 금액(정산표, POL-050)의 합은 주문 금액과 같다.
  - **배송지별 금액**(담당자 주문 상세 SCR-012의 배송지 카드, D-77): 카드마다 품목 줄 「{상품명} {수량}{단위} · {적용 단가 × 수량}원」, 「배송비 {배송지 행 배송비}원」, 「배송지 합계 {상품 금액 + 배송비}원」(굵게)을 보여 준다. 배송지 합계는 담당자가 그 수령인에게 받을 금액이며 선교비를 빼기 전 금액이다(D-61). 확인식: Σ 배송지 합계 − 선교비 = 주문 금액(합계 금액). 수량은 지금 수량(취소분 뺀 값)이고 취소(관리자 취소·부족 처리)로 수량이 0이 된 배송지 행은 「취소됨」으로 금액 줄 없이 보인다. 결제 전 수정(POL-020)에서 뺀 배송지 행은 지워져 보이지 않는다.
  - 제출 때 칸마다 적용 단가·선교비율·선교비, 배송지 행마다 배송비·박스 구성을 주문에 복사해 둔다. 이후 할인·카테고리 속성이 바뀌어도 그 주문은 바뀌지 않는다.
  - 계란·채소 배송비는 정해질 때까지 0원이고(OI-02), 채소·우유 선교비율은 0%다(D-112).
  - PG 심사 요건 「화면 금액 = 결제 금액」(D-42): 결제창을 여는 화면의 「결제할 금액」과 토스 요청 금액이 같아야 하고, 다르면 결제 요청을 보내지 않는다(POL-041).
  - 예시: 고기 10,000원 1팩(500g) → 상품 금액 10,000원, 선교비 −300원(3%), 배송비 9,000원(4kg 이하), 합계 금액 18,700원. 계란 1줄 9,900원 → 선교비 −495원(5%), 합계 금액 9,405원.
- **검증 의사코드**:

  ```js
  const missionOf = c => Math.floor(c.unitPriceAtSubmit * c.qty * c.missionRate / 100);   // 칸 단위 버림
  function amounts(order) {
    const goods   = sum(order.cells.map(c => c.unitPriceAtSubmit * c.qty));
    const mission = sum(order.cells.map(missionOf));
    const ship    = sum(order.rows.map(r => r.shippingFee));                                  // POL-063
    const total   = goods - mission + ship;
    const perDest = order.rows.map(r => { const g = sum(r.cells.map(c => c.unitPriceAtSubmit * c.qty)); return { rowId: r.id, goods: g, ship: r.shippingFee, total: g + r.shippingFee }; });   // 배송지 합계(D-77)                                                   // 주문 금액 = 합계 금액
    const deposit = order.depositUsed ?? 0;                                                   // POL-065
    const rates = [...new Map(order.cells.filter(c => c.missionRate > 0).map(c => [c.categoryName, c.missionRate])).entries()];   // 보조 문구 「육우 3% · 계란 5%」
    return { goods, mission, ship, total, deposit, pay: total - deposit, rates, perDest };             // pay = 결제 금액(토스)
  }
  const orderAmount = o => amounts(o).total;                                                  // 주문 금액(합계 금액)
  const payAmount   = o => amounts(o).pay;                                                    // 결제 금액(토스 요청·대조)
  function submitAmountCheck(serverOrder, expectedPayAmount) {
    return amounts(serverOrder).pay === expectedPayAmount ? ok() : block("AMOUNT_CHANGED", { status: 409, latest: amounts(serverOrder) });
  }
  function recalcAfterCut(order, before) {                                                    // POL-016·020·021에서 호출
    for (const r of order.rows) r.shippingFee = Math.min(r.shippingFee, composeBoxes(r).fee); // 배송비는 늘지 않음
    const delta = before.total - amounts(order).total;                                         // 환불 금액(≥ 0)
    const toDeposit = depositReturnOf(order);                                                  // POL-065
    return { refundTotal: delta, toDeposit, toPg: delta - toDeposit };
  }
  ```

- **관련 요구사항**: REQ-050, REQ-018, REQ-020, REQ-021, REQ-022, REQ-017
- **관련 화면**: SCR-008, SCR-010, SCR-012, SCR-018, SCR-022, SCR-034
- **관련 테스트**: TC-274, TC-282, TC-283, TC-284, TC-285, TC-286, TC-287, TC-288, TC-305, TC-306, TC-327, TC-328, TC-360, TC-366, TC-373, TC-374, TC-450, TC-453

### POL-063 고기 배송비·박스 자동 구성

- **규칙** (한 문장): 배송지 행마다 ① 포장 방식 `무게` 상품은 포장 하나하나(상품의 포장 중량짜리 수량 개)를 같은 배송비 규칙(POL-069)을 쓰는 카테고리끼리 **무거운 것부터 차례로 규칙의 박스 최대 중량 이하 박스에 채워**(First-Fit Decreasing) 박스를 만들고 박스마다 담긴 중량으로 **규칙의 구간 금액**(초기 「고기류 배송비」: 4kg 이하 9,000원 · 4kg 초과 8kg 이하 8,000원 · 8kg 초과 10kg 이하 7,000원)을 매겨 더한 값이 그 배송지의 배송비이며, ② `묶음` 상품은 카테고리마다 묶음 수량당 1박스(배송비 0원, OI-02), ③ `없음` 상품은 그 배송지의 첫 박스에 함께 넣는다(박스가 없으면 1박스) (D-64, D-67, D-79).
- **적용 시점**: 주문서 배송지 카드 표시, 주문 제출(배송비·박스 구성 저장), 금액 재계산(POL-062), 출고 목록 박스 수(POL-022), 박스별 품목표(POL-067), 상품 포장 중량 입력(POL-012), 판매 오픈(POL-013)
- **위반/실패 시 처리**
  - 포장 중량은 `무게` 카테고리 상품에 필수이고 범위를 벗어나면 저장하지 않는다. HTTP 400 `PRODUCT_FIELD`, 문구: 「포장 중량을 확인해 주세요. 1g~10,000g 사이 정수입니다.」
  - 포장 중량이 없는 `무게` 카테고리 상품의 판매는 열 수 없다. POL-013 `OPEN_CONDITION`에 한 줄 덧붙인다: 「포장 중량을 입력해 주세요.」
  - 주문서 배송지 카드 표시(무게 상품이 있을 때): 「{무게 카테고리 이름들을 ·로 이음} {w}kg · 박스 {k}개 · 배송비 {c}원」 (`k`는 `무게` 박스 수다 — 계란 등 `묶음` 박스는 확인 화면의 배송지별 박스 수(POL-017)에만 더한다. `w`·kg 표기는 소수 첫째 자리까지 반올림하고 정수면 소수점을 쓰지 않는다(「12kg」, 「4.5kg」 — POL-066·POL-067도 같다). 예: 「육우·흑돼지 12kg · 박스 2개 · 배송비 16,000원」)
  - 주문서 배송비 정책 카드(배송지가 1곳 이상이면 늘 보임, 디자인 규칙 D-20): **배송비 규칙(POL-069)을 읽어 만든다**(D-79). 주문서에 담긴 `무게` 카테고리가 쓰는 규칙마다 카드 하나 — 제목 「{규칙 이름} 정책」(초기 「고기류 배송비 정책」), 표 「박스당 중량 | 가격」(구간마다 「{앞 구간 상한}kg 초과 ~ {상한}kg 이하 | {금액}원」, 첫 구간은 「{상한}kg 이하」), 그 아래 「{박스 최대 중량}kg 초과 주문 — {박스 최대 중량}kg 배송비 + 초과 중량 박스 배송비」, 「배송지마다 박스 무게로 매깁니다. 무료배송은 없습니다.」 담긴 `무게` 상품이 없으면 초기 규칙 카드를 보여 준다. 모바일은 위쪽만 보이고 [더 보기]/[접기]로 펼친다.
- **예외**
  - 배송비는 배송지 행마다 따로 매긴다. 모임집 한 곳에 모아 받으면 배송비가 줄고, 그 배송비를 어떻게 나눌지는 구역·교회가 정한다(11/25 내부 논의).
  - 최소 주문중량은 두지 않는다. 배송비 안내의 「최소 주문중량 2kg」과 회의의 「500g 1개 주문 가능」이 맞지 않아 확인 중이다(OI-37). 2kg 이하도 9,000원이다.
  - 박스 무게는 상품 포장 중량의 합이며 포장재 무게는 넣지 않는다. 실제 포장이 계산과 다르면 관리자가 박스 수를 고칠 수 있지만 배송비는 바뀌지 않는다(POL-022).
  - 배송비 구간 금액·박스 최대 중량은 관리자가 배송비 규칙(POL-069)으로 바꾼다(D-79). 바꾼 값은 그 뒤 제출되는 주문과 작성 중 주문서에만 적용된다.
  - 제출 때 박스 구성(박스별 품목·중량)과 배송비를 배송지 행에 저장한다. 감액 뒤에는 다시 구성하되 배송비는 늘지 않는다(POL-062). 결제 전 수정(POL-020)은 최종 주문 내용으로 다시 구성하고 배송비도 새로 계산한다(D-92).
  - 예시: 500g 24팩(12kg) → 10kg + 2kg → 7,000 + 9,000 = 16,000원 · 18kg → 10kg + 8kg → 7,000 + 8,000 = 15,000원 · 20kg → 10kg + 10kg → 14,000원 · 4kg → 9,000원 · 4.5kg → 8,000원 · 3kg 4팩(12kg) → 9kg + 3kg → 7,000 + 9,000 = 16,000원.
- **검증 의사코드**:

  ```js
  // rule = 그 카테고리의 배송비 규칙(POL-069). 규칙이 다르면 박스도 따로 — 규칙마다 아래를 반복해 합친다
  function composeBoxes(row, rule = shipRules.default()) {
    const BOX_CAP_G = rule.boxMaxKg * 1000;
    const packs = row.cells.filter(c => c.packing === "무게" && c.shipRuleId === rule.id)
      .flatMap(c => Array.from({ length: c.qty }, () => ({ saleId: c.saleId, g: c.weightG })))
      .sort((a, b) => b.g - a.g);
    const weightBoxes = [];
    for (const p of packs) {
      const box = weightBoxes.find(b => b.g + p.g <= BOX_CAP_G);
      box ? (box.g += p.g, box.items.push(p)) : weightBoxes.push({ kind: "무게", g: p.g, items: [p] });
    }
    const bundleBoxes = [];
    for (const cat of categoriesOf(row).filter(c => c.packing === "묶음")) {
      const units = row.cells.filter(c => c.categoryId === cat.id).flatMap(c => Array.from({ length: c.qty }, () => ({ saleId: c.saleId })));
      for (let i = 0; i < units.length; i += cat.bundleQty) bundleBoxes.push({ kind: "묶음", items: units.slice(i, i + cat.bundleQty) });
    }
    const boxes = [...weightBoxes, ...bundleBoxes];
    const loose = row.cells.filter(c => c.packing === "없음" && c.qty > 0);
    if (loose.length) (boxes[0] ?? (boxes.push({ kind: "기타", items: [] }), boxes[0])).items.push(...loose.map(c => ({ saleId: c.saleId, qty: c.qty })));
    return { boxes, fee: sum(weightBoxes.map(b => feeOf(rule, b.g))) };   // feeOf: POL-069
  }
  ```

- **관련 요구사항**: REQ-054, REQ-057, REQ-011, REQ-062
- **관련 화면**: SCR-008, SCR-021, SCR-026, SCR-041, SCR-042, SCR-046
- **관련 테스트**: TC-284, TC-287, TC-289, TC-290, TC-291, TC-292, TC-293, TC-294, TC-310, TC-313, TC-319, TC-323, TC-353, TC-360, TC-361, TC-362

### POL-069 배송비 규칙 설정

- **규칙** (한 문장): 관리자는 상품 카테고리 설정에서 **배송비 규칙(이름 1~20자, 박스 최대 중량 1~30kg·0.5kg 단위, 구간 1~5개 — 구간 상한 kg 오름차순·마지막 상한 = 박스 최대 중량, 금액 0~100,000원 정수)**을 만들고 포장 방식 `무게` 카테고리마다 규칙 하나를 연결하며, 바꾼 규칙은 **그 뒤에 제출되는 주문과 작성 중 주문서 계산에만** 적용한다(「제안값」 범위) (D-79).
- **적용 시점**: 상품 카테고리 설정(SCR-046) 배송비 규칙 섹션 `GET/POST/PUT/DELETE /api/admin/shipping-rules`, 카테고리 속성 저장(POL-059 — `무게` 카테고리의 규칙 연결), 주문서 배송비 계산·배송비 정책 카드(POL-063), 판매 오픈 조건(POL-013)
- **위반/실패 시 처리**
  - 이름이 비었거나 20자를 넘으면 차단한다. HTTP 400 `SHIP_RULE_NAME`, 문구: 「규칙 이름을 확인해 주세요. 1~20자입니다.」 같은 이름이면 HTTP 409, 「같은 이름의 배송비 규칙이 있습니다.」
  - 박스 최대 중량이 범위를 벗어나면 차단한다. HTTP 400 `SHIP_RULE_BOX`, 문구: 「박스 최대 중량을 확인해 주세요. 1~30kg, 0.5kg 단위입니다.」
  - 구간이 0개이거나 6개 이상, 상한이 오름차순이 아니거나 마지막 상한이 박스 최대 중량과 다르면 차단한다. HTTP 400 `SHIP_RULE_TIERS`, 문구: 「배송비 구간을 확인해 주세요. 1~5개, 무게 상한은 작은 것부터, 마지막 상한은 박스 최대 중량({w}kg)과 같아야 합니다.」
  - 구간 금액이 범위를 벗어나면 차단한다. HTTP 400 `SHIP_RULE_FEE`, 문구: 「배송비를 확인해 주세요. 0~100,000원 사이 정수입니다.」
  - 저장은 확인 창을 거친다. 문구: 「{규칙 이름} 규칙을 바꿉니다. 이미 제출된 주문의 배송비·박스는 바뀌지 않고, 작성 중 주문서와 새 주문부터 적용됩니다.」 [바꾸기] [취소]. 새 규칙 추가는 확인 창 없이 저장한다. 삭제는 확인 창 「{규칙 이름} 규칙을 지울까요?」 [지우기] [취소]를 거친다(「제안값」)
  - 카테고리가 쓰는 규칙을 지우려 하면 차단한다. HTTP 409 `SHIP_RULE_IN_USE`, 문구: 「이 배송비 규칙을 쓰는 카테고리가 있어 지울 수 없습니다: {카테고리 목록}」
  - 포장 방식 `무게` 카테고리에 규칙을 고르지 않고 저장하면 저장은 하고 경고한다. `warn("SHIP_RULE_MISSING")`, 문구: 「배송비 규칙이 없는 카테고리의 상품은 판매를 열 수 없습니다.」 그 카테고리 상품의 [판매 오픈]은 POL-013 `OPEN_CONDITION`에 「카테고리 배송비 규칙을 정해 주세요.」 한 줄을 덧붙여 막는다.
- **예외**
  - 같은 규칙을 쓰는 `무게` 카테고리 상품끼리 한 배송지의 박스에 함께 담는다(육우·흑돼지 합포장). 규칙이 다르면 박스도 따로다(POL-063).
  - 규칙 목록은 만든 순서이고, 구간 무게 상한은 0.5kg 단위로 입력한다(「제안값」).
  - 초기 규칙(「제안값」 이름, 금액은 D-64): 「고기류 배송비」 — 박스 최대 10kg, 구간 「4kg 이하 9,000원 · 8kg 이하 8,000원 · 10kg 이하 7,000원」, 육우·흑돼지 연결.
  - 포장 방식 `묶음`·`없음` 카테고리는 규칙을 고르지 않는다. 계란·채소 배송비는 OI-02가 정해질 때까지 0원이다.
  - 박스 최대 중량은 상품 포장 중량(POL-012, 최대 10,000g)보다 작으면 안 된다. 그 규칙을 쓰는 카테고리에 박스 최대 중량보다 무거운 포장 중량의 상품이 있으면 HTTP 409 `SHIP_RULE_BOX_TOO_SMALL`, 문구: 「박스 최대 중량보다 무거운 상품이 있습니다: {상품명}」
  - 규칙 추가·수정·삭제·카테고리 연결 변경은 처리 기록(POL-035)에 바뀌기 전·후 값과 함께 남긴다. 주문을 제출하면 배송지 행마다 그때의 규칙(구간·박스 최대 중량)을 복사해 둔다(POL-059와 같은 스냅샷).
- **검증 의사코드**:

  ```js
  function checkShipRule(r, editingId = null) {
    const name = String(r.name ?? "").trim();
    if (!name || name.length > 20) return block("SHIP_RULE_NAME", { status: 400 });
    if (shipRules.findByName(name).some(x => x.id !== editingId)) return block("SHIP_RULE_DUP", { status: 409 });
    if (!(r.boxMaxKg >= 1 && r.boxMaxKg <= 30 && Number.isInteger(r.boxMaxKg * 2))) return block("SHIP_RULE_BOX", { status: 400 });
    const t = r.tiers ?? [];
    const asc = t.every((x, i) => i === 0 || x.upToKg > t[i - 1].upToKg);
    if (t.length < 1 || t.length > 5 || !asc || t[t.length - 1].upToKg !== r.boxMaxKg) return block("SHIP_RULE_TIERS", { status: 400, w: r.boxMaxKg });
    if (t.some(x => !Number.isInteger(x.fee) || x.fee < 0 || x.fee > 100_000)) return block("SHIP_RULE_FEE", { status: 400 });
    const heavy = editingId ? products.find({ shipRuleId: editingId }).filter(p => p.weightG > r.boxMaxKg * 1000) : [];
    if (heavy.length) return block("SHIP_RULE_BOX_TOO_SMALL", { status: 409, product: heavy[0].name });
    return ok();
  }
  function deleteShipRule(id) {
    const using = categories.find({ shipRuleId: id });
    return using.length ? block("SHIP_RULE_IN_USE", { status: 409, categories: using.map(c => c.name) }) : shipRules.delete(id);
  }
  const feeOf = (rule, g) => rule.tiers.find(x => g <= x.upToKg * 1000).fee;   // g ≤ 박스 최대 중량
  ```

- **관련 요구사항**: REQ-062, REQ-054, REQ-059
- **관련 화면**: SCR-046, SCR-008
- **관련 테스트**: TC-284, TC-289, TC-290, TC-291, TC-353, TC-354, TC-355, TC-356, TC-357, TC-358, TC-359, TC-360, TC-361, TC-362

### POL-018 주문번호·박스 번호·토스 주문 ID

- **규칙** (한 문장): 주문번호는 **`YYMMDD-NNNN`**(접수 일자 KST + 그날 접수 순 4자리 일련번호, 0001부터), 박스 번호는 **`{주문번호}-{NN}`**(주문서의 배송지 행 순번 01~50), 토스에 보내는 주문 ID는 **`{주문번호}_P{시도번호}`**(카드 결제창을 열 때마다·가상계좌를 발급할 때마다 1부터 +1)이며, 셋 다 한 번 매기면 바뀌지 않고 다시 쓰지 않는다(「제안값」 형식).
- **적용 시점**: 주문 접수(REQ-018), 출고 목록·송장 엑셀(REQ-026, REQ-027), 송장 업로드 매칭(REQ-028), 카드 결제 시작(POL-041), 가상계좌 발급(POL-042), 웹훅·결제 조회(POL-029)
- **위반/실패 시 처리**: 시스템이 매기는 값이라 사용자 입력 오류가 없다. 일련번호가 9999를 넘으면 그날은 5자리(`YYMMDD-NNNNN`)로 늘린다. 중복이 생기면 저장하지 않고 다시 매긴다(내부 오류, 사용자 문구 「잠시 후 다시 시도해 주세요.」). 웹훅·결제 조회로 받은 주문 ID가 시스템에 없으면 반영하지 않고 처리 기록에 남긴다(POL-029).
- **예외**: 취소된 주문·빠진 배송지 행의 번호도 결번으로 남긴다. 배송지 행 순번은 제출 시 주문서에 나온 순서다. 토스 주문 ID는 박스 번호(`-NN`)와 헷갈리지 않게 밑줄(`_P`)을 쓴다. 토스에 보내는 주문명은 「{첫 상품명}」(1종), 「{첫 상품명} 외 {n}건」(2종 이상, n = 종 수 − 1)이다(「제안값」).
- **검증 의사코드**:

  ```js
  function nextOrderNo(tx, at) {
    const day = formatKst(at, "YYMMDD");
    const seq = tx.incrementDailySeq(day);                // 원자적 증가
    return `${day}-${String(seq).padStart(seq > 9999 ? 5 : 4, "0")}`;
  }
  const boxNo = (orderNo, rowIndex) => `${orderNo}-${String(rowIndex + 1).padStart(2, "0")}`;
  const isBoxNo = s => /^\d{6}-\d{4,5}-\d{2}$/.test(s);
  function nextTossOrderId(tx, order) {
    const n = tx.increment("orders", order.id, "paymentAttempt");   // 원자적 증가
    return `${order.orderNo}_P${n}`;                                  // 예: 261124-0001_P1
  }
  const orderIdToOrderNo = id => (/^(\d{6}-\d{4,5})_P\d+$/.exec(id) ?? [])[1] ?? null;
  const orderName = o => o.sales.length === 1 ? o.sales[0].productName : `${o.sales[0].productName} 외 ${o.sales.length - 1}건`;
  ```

- **관련 요구사항**: REQ-018, REQ-026, REQ-031, REQ-032
- **관련 화면**: SCR-008, SCR-010, SCR-022, SCR-026
- **관련 테스트**: TC-120, TC-136, TC-137, TC-212

### POL-019 주문 상태 전이

- **규칙** (한 문장): 주문 상태는 아래 표의 전이만 일어나며, 시스템은 표에 없는 전이 요청을 **반드시** 막아야 한다 (D-83, D-84).

  | 지금 상태 | 다음 상태 | 일으키는 주체·조건 | 근거 |
  |---|---|---|---|
  | (없음) | 결제대기 | 담당자 일반 주문 제출 | POL-017 |
  | (없음) | 미수 | 담당자 구독 신청 — 수량이 있는 주차마다 1건 | POL-070 |
  | 결제대기 | 결제완료 | 카드 승인 성공, 가상계좌 입금 확인(토스 조회로 재확인), 또는 예치금으로 결제할 금액이 0원이 됨 | POL-029, POL-041, POL-042, POL-065 |
  | 미수 | 결제완료 | 묶음 결제 확인(카드·가상계좌), 또는 예치금으로 그 주문의 결제할 금액이 0원이 됨 | POL-071, POL-065 |
  | 결제대기 | 취소(담당자 취소) | 같은 그룹 담당자 전체 취소 | POL-020 |
  | 결제완료 | 취소(담당자 취소) | 같은 그룹 담당자 전체 취소 — 일반 주문이고 모든 배송지 행에 송장번호가 없을 때만 | POL-020 (D-83) |
  | 결제대기 | 취소(기한 초과 자동 취소) | 시스템, 결제 기한 경과 | POL-028 |
  | 결제대기·결제완료·일부 발송 | 취소(관리자 취소) | 관리자, 송장 없는 행만 | POL-021 |
  | 미수·결제완료(구독) | 취소(관리자 취소) | 관리자, 송장 없는 행을 모두 0으로 바꿈 | POL-072 |
  | 결제대기·결제완료·일부 발송 | 취소(재고 부족 취소) | 부족 처리로 줄이 모두 빠짐(일반 주문만) | POL-016 |
  | 결제완료 | 일부 발송 / 발송 | 송장번호 등록(일부 / 전부) — 일반 주문만 | POL-024 |
  | 일부 발송 | 발송 | 남은 행 송장 등록, 또는 남은 행 취소 | POL-024, POL-021 |

- **적용 시점**: 주문 상태를 바꾸는 모든 API, 웹훅 반영, 자동 취소 작업
- **위반/실패 시 처리**: 표에 없는 전이는 HTTP 409, 문구: 「주문 상태가 바뀌었습니다. 화면을 새로고침해 주세요.」 (다른 사람이 먼저 처리한 경우가 대부분이다). 웹훅·자동 작업에서 생긴 표 밖 전이는 문구 없이 처리 기록에 남긴다.
- **예외**
  - `취소`·`발송` 주문은 다른 상태로 가지 않는다. 취소된 주문에 결제가 확인되면 되살리지 않고 환불한다(POL-030). 송장번호 수정은 POL-025다.
  - 결제 진행 표시 `결제 전` / `가상계좌 입금 대기`는 주문 상태가 아니다. `결제대기` 주문과 `미수` 구독 주문 안에서 쓴다. 가상계좌를 발급하면 `가상계좌 입금 대기`, 금액 변경·입금 기한 만료로 발급이 끝나면 `결제 전`이 된다(POL-042, POL-071).
  - 구독 주문은 `미수`·`결제완료`·`취소`만 쓴다. 시스템은 구독 주문을 `일부 발송`·`발송`으로 **절대** 바꿔서는 안 되고, 배송 진행은 배송지 행의 출고 단계(`출고 전`·`포장 대기`·`발송`, POL-066)로 보인다(「제안값」, D-84).
  - `일부 발송`은 송장이 있는 배송지 행과 없는 행이 섞인 상태다. 환불 상태(`환불대기`·`환불완료`·`환불 실패`)는 주문 상태와 별도로 환불 기록마다 붙는다(POL-021).
  - 결제완료 주문의 담당자 취소(D-83 ③)는 D-10(결제 후 취소는 관리자만)을 바꾼 것이다. 담당자의 결제 후 부분 취소는 백로그다(D-83 ④).
- **검증 의사코드**:

  ```js
  const ORDER_TRANSITIONS = {
    "결제대기": ["결제완료", "취소"], "결제완료": ["일부 발송", "발송", "취소"],
    "일부 발송": ["발송", "취소"], "취소": [], "발송": [],
  };
  const SUBSCRIPTION_TRANSITIONS = { "미수": ["결제완료", "취소"], "결제완료": ["취소"], "취소": [] };   // D-84
  function transition(order, to, ctx) {
    const table = order.kind === "구독" ? SUBSCRIPTION_TRANSITIONS : ORDER_TRANSITIONS;
    if (!(table[order.status] ?? []).includes(to)) return block("ORDER_STATE_CHANGED", { status: 409 });
    if (ctx.cancelReason === "담당자 취소" && order.status !== "결제대기"
        && (order.kind === "구독" || order.rows.some(r => r.invoiceNo))) return block("CANCEL_HAS_INVOICE", { status: 409 });   // POL-020
    return orders.updateIfVersion(order.id, order.version, { status: to, ...ctx });   // 낙관적 잠금
  }
  ```

- **관련 요구사항**: REQ-018 ~ REQ-024, REQ-028, REQ-031, REQ-032, REQ-063, REQ-064, REQ-065
- **관련 화면**: SCR-010, SCR-011, SCR-012, SCR-017, SCR-018, SCR-022, SCR-027, SCR-047, SCR-048
- **관련 테스트**: TC-120, TC-138, TC-139, TC-140, TC-143, TC-145, TC-146, TC-220, TC-225, TC-261, TC-301, TC-403, TC-425, TC-432, TC-444, TC-451, TC-461, TC-471

### POL-020 담당자 주문 수정·취소

- **규칙** (한 문장): 담당자는 자기 그룹의 일반 주문을 **`결제대기`·`결제 전`이면 고치고(칸 더하기·수량 늘리기·줄이기·배송지 더하기·빼기) 전체 취소**할 수 있고, **`가상계좌 입금 대기`이면 전체 취소만**, **`결제완료`이고 모든 배송지 행에 송장번호가 없으면 전체 취소만** 할 수 있으며, 시스템은 그 밖의 수정·취소 요청을 **반드시** 막아야 한다 (D-83 — D-10을 바꿈, D-35).
- **적용 시점**: 담당자 주문 상세(SCR-012)의 [주문 고치기] → 수정 화면 저장 `PUT /api/orders/{id}`, [주문 취소] `POST /api/orders/{id}/cancel`
- **위반/실패 시 처리**
  - [주문 고치기]는 결제 진행 표시가 `결제 전`인 `결제대기` 주문에만 보인다. 수정 화면은 주문서(SCR-008)와 같은 배치이고, 상품은 배송지 카드의 [상품 추가](SCR-040)로 더한다. 수정 화면의 버튼은 [그만두기] [저장]이다(「제안값」).
  - 결제 전 수정으로 줄이거나 뺀 칸은 취소가 아니다. 시스템은 이것을 주문 상세의 「취소·환불 내역」에 남겨서는 **절대** 안 되고, 모든 칸이 0이 된 배송지 행은 지운다(「취소됨」으로 남기지 않음, POL-062). 바꾼 전후 수량은 처리 기록(POL-035)에만 남긴다(「제안값」).
  - 저장은 확인 창을 거친다. 문구: 「주문을 고칠까요? 바뀐 합계 금액 {d}원」 [고치기] [닫기]. 바뀐 금액은 POL-062·POL-063 계산으로 미리 보여 준다. 돌려줄 예치금이 생기면 「예치금 {n}원은 바로 돌려받습니다.」를 덧붙인다(POL-065).
  - 시스템은 늘리거나 더한 수량이 남은 수량을 넘으면 **반드시** 저장을 막아야 한다. HTTP 409, 문구는 POL-014와 같다: 「남은 수량이 부족합니다: {상품명} (남은 수량 {n}{단위})」. 이 주문이 이미 잡은 수량은 남은 수량에 더해 계산한다. 시스템은 늘린 양을 판매별로 모두 더해(칸 여러 개를 함께 늘린 경우 포함) 남은 수량과 **반드시** 비교해야 한다(spec-review 2026-12-03 #3). 문구의 `{n}`은 지금 남은 수량이다(이 주문이 잡은 수량을 더하지 않은 값, 「제안값」).
  - `판매중`이 아닌 판매의 칸을 더하거나 늘리면 차단한다. HTTP 409 `SALE_NOT_ON_SALE`, 문구: 「판매가 마감된 상품은 더하거나 늘릴 수 없습니다: {상품명}」. 줄이기와 빼기는 된다.
  - 고친 결과가 배송지별 묶음 수량(POL-060)을 어기면 POL-060 문구로 차단한다.
  - 모든 칸을 0으로 만들면 저장 대신 전체 취소 확인 창으로 바뀐다.
  - 고친 뒤 결제할 금액(합계 금액 − 예치금 사용액)이 0원이면 시스템은 그 주문을 결제수단 `예치금`·`결제완료`로 **반드시** 바꿔야 한다. 결제 완료 시각은 저장 시각이고, 결제 완료 알림(POL-040)과 거래명세서(POL-049)는 예치금 전액 결제(POL-065)와 같다(「제안값」, spec-review 2026-12-03 #26).
  - 시스템은 담당자의 구독 주문 수정·취소 요청을 **절대** 받아들여서는 안 된다. HTTP 409 `SUBSCRIPTION_LOCKED`, 문구: 「구독 주문은 관리자에게 변경을 요청해 주세요.」(화면 문구와 같음, 「제안값」, POL-072)
  - 시스템은 `가상계좌 입금 대기` 주문의 수정 요청을 **절대** 받아들여서는 안 된다. HTTP 409 `EDIT_AFTER_VACCOUNT`, 문구: 「가상계좌를 받은 주문은 고칠 수 없습니다. 주문을 취소하고 다시 주문해 주세요.」 (화면은 [주문 고치기] 대신 이 문구를 보여 준다)
  - 시스템은 `결제완료` 이후 주문의 수정·일부 취소 요청을 **절대** 받아들여서는 안 된다 (D-83 ④, 백로그). HTTP 409 `PARTIAL_CANCEL_AFTER_PAID`, 문구: 「결제가 끝난 주문은 일부만 취소할 수 없습니다. 전체를 취소하거나 관리자에게 요청해 주세요.」
  - [주문 취소] 확인 창 문구는 결제 단계에 따라 다르다.
    - `결제 전`: 「주문을 취소할까요? 취소하면 되돌릴 수 없습니다.」 [주문 취소] [닫기]
    - `가상계좌 입금 대기`: 「주문을 취소할까요? 받은 가상계좌도 함께 취소되어 입금할 수 없게 됩니다.」
    - `결제완료`·카드: 「결제한 주문을 취소할까요? 카드 결제 {금액}원이 바로 취소됩니다. 취소하면 되돌릴 수 없습니다.」
    - `결제완료`·가상계좌: 「결제한 주문을 취소할까요? 환불 받을 계좌를 넣어 주세요. 관리자가 확인한 뒤 {금액}원을 보내 드립니다.」 + 환불 계좌 입력 칸(은행·계좌번호·예금주 모두 필수, 형식과 문구는 POL-021)
    - `결제완료`·결제수단 `예치금`: 「결제한 주문을 취소할까요? 예치금 {n}원을 바로 돌려받습니다.」
    - 예치금 사용액이 있는 주문(`결제 전`·`가상계좌 입금 대기`·카드·가상계좌)이면 문구 끝에 「예치금 {n}원은 바로 돌려받습니다.」를 덧붙인다. `{금액}`은 PG 몫이다.
  - 결제완료 주문의 배송지 행에 송장번호가 하나라도 있으면(`일부 발송`·`발송` 포함) 차단한다. HTTP 409 `CANCEL_HAS_INVOICE`, 문구: 「송장이 등록된 주문은 취소할 수 없습니다. 관리자에게 문의해 주세요.」 주문 상세에는 [주문 취소] 대신 이 문구를 보여 준다.
  - 카드 결제 취소가 토스에서 실패하면 주문은 취소하고 환불 기록을 `환불 실패`로 남긴다(POL-021 흐름, 관리 알림 POL-056). 문구: 「주문을 취소했습니다. 카드 결제 취소가 처리되지 않아 관리자가 확인한 뒤 환불합니다.」
  - 가상계좌 결제 주문은 취소와 함께 환불 기록 `환불대기`(받은 환불 계좌 포함)를 만들어 관리자 「환불 대기」 탭(POL-031)에 올린다. 시스템은 이때 토스 환불을 바로 요청해서는 **절대** 안 된다(D-83 ③ — 관리자 환불 목록으로 감). 성공 문구: 「주문을 취소했습니다. 관리자가 확인한 뒤 {금액}원을 넣어 주신 계좌로 보내 드립니다.」
  - 카드 성공 문구: 「주문을 취소했습니다. 카드 결제 {금액}원이 취소되었습니다.」
  - 가상계좌 발급 취소가 토스에서 실패하면 주문을 취소하지 않는다. HTTP 502, 문구: 「가상계좌를 취소하지 못했습니다: {토스 오류 메시지} 잠시 후 다시 시도해 주세요.」 토스 조회 결과 그사이 입금이 끝났으면 결제 완료를 반영하고(POL-029) 문구: 「그사이 입금이 확인되었습니다. 주문 상세를 다시 열어 주세요.」
  - 그사이 상태가 바뀌었으면(관리자 취소 등) POL-019 `ORDER_STATE_CHANGED`로 막는다. 그사이 송장이 등록되었으면 시스템은 `ORDER_STATE_CHANGED` 대신 위의 `CANCEL_HAS_INVOICE`와 그 문구로 **반드시** 막아야 한다(「제안값」 — 담당자가 막힌 이유와 할 일을 알 수 있게).
  - 담당자가 `결제 전` 화면을 열어 둔 사이 다른 창에서 결제가 끝났어도, 시스템은 그 화면의 [주문 취소]를 막아서는 **절대** 안 된다. 시스템은 요청 때의 상태(`결제완료`)로 취소를 **반드시** 처리해야 한다(D-93). 카드는 바로 결제를 취소하고 카드 성공 문구를 보여 준다. 가상계좌는 환불 계좌 없이 환불 기록 `환불대기`를 만들고(관리자 「환불 계좌 필요」, POL-053) 문구: 「주문을 취소했습니다. 그사이 결제가 확인되어 환불 금액 {금액}원은 환불 받을 계좌를 관리자에게 알려 주시면 보내 드립니다.」(「제안값」). 송장이 있으면 `CANCEL_HAS_INVOICE`로 막는다.
  - 화면은 [주문 취소] 요청에 화면을 열 때 본 결제 진행 표시(`seenPaymentStatus`)를 담는다. 시스템은 환불 계좌 없는 가상계좌 결제완료 주문의 취소를 `seenPaymentStatus`가 `결제 전`일 때만 받아들여야 하고, 그 밖에는 환불 계좌를 **반드시** 요구해야 한다. 계좌가 없으면 HTTP 400 `REFUND_ACCOUNT_REQUIRED`, 문구: 「환불 받을 계좌를 넣어 주세요.」(「제안값」, spec-review 2026-12-03 #21)
- **예외**
  - 같은 그룹의 다른 담당자가 낸 주문도 고치고 취소할 수 있다(POL-039).
  - 이미 있던 칸은 제출 때의 적용 단가를 그대로 쓰고, 새로 더한 칸은 저장 시각의 적용 단가(POL-061)를 쓴다(「제안값」). 선교비·박스 구성·배송비는 고친 뒤의 최종 주문 내용에 배송 정책(POL-063 박스 구성·POL-069 배송비 규칙)을 적용해 **반드시** 다시 계산해야 한다. 배송비는 늘 수도 줄 수도 있다. POL-062의 「감액으로 배송비가 늘지 않는다」는 결제 전 수정에 적용하지 않는다(D-92).
  - 결제 기한은 바뀌지 않는다. 새로 더한 배송지도 배송지 스냅샷 규칙(POL-011)을 따른다. 배송지 추가는 이 문서가 처음 정한 값이다(「제안값」 — D-83은 품목 추가·수량 늘리기·줄이기를 정함).
  - 카드 결제창을 연 채로 고치거나 취소하면 그 뒤 들어온 카드 승인은 금액이 달라 승인하지 않는다(POL-041).
  - 구독 주문(`미수`·구독 `결제완료`)은 담당자가 고치거나 취소할 수 없다. 화면에는 「구독 주문은 관리자에게 변경을 요청해 주세요.」를 보여 준다(POL-072, D-109).
  - 결제완료 주문의 담당자 취소는 취소 사유 `담당자 취소`, 처리자는 그 담당자다. 포장 묶음에 든 배송지 행은 묶음에서 빠지고 묶음 화면에 경고가 뜬다(POL-066).
  - 그룹마다 작성 중 주문서는 1개이고 `결제대기` 주문은 여러 건일 수 있다(D-48). 「결제하지 않은 주문은 1건만 연다」로 바꾸지 않는다 (D-110).
- **검증 의사코드**:

  ```js
  function editOrder(user, order, next) {                                 // PUT /api/orders/{id} — 판매 잠금 트랜잭션 안
    if (order.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });            // POL-039
    if (order.kind === "구독") return block("SUBSCRIPTION_LOCKED", { status: 409 });            // POL-072
    if (order.status !== "결제대기") return block("PARTIAL_CANCEL_AFTER_PAID", { status: 409 });
    if (order.paymentStatus === "가상계좌 입금 대기") return block("EDIT_AFTER_VACCOUNT", { status: 409 });
    if (totalQty(next) === 0) return requireConfirm("FULL_CANCEL");
    const inc = {};                                                       // 판매별 늘린 양 합계(#3)
    for (const c of next.cells) {
      const before = order.cell(c.key)?.qty ?? 0, sale = sales.get(c.saleId);
      if (c.qty > before && sale.status !== "판매중") return block("SALE_NOT_ON_SALE", { status: 409 });
      inc[sale.id] = (inc[sale.id] ?? 0) + (c.qty - before);
      if (!order.cell(c.key)) c.unitPriceAtSubmit = appliedPrice(sale, now());               // 새 칸만 지금 단가(POL-061)
    }
    for (const id of Object.keys(inc)) if (inc[id] > remaining(id)) return block("OVER_STOCK", { status: 409 });   // POL-014
    order.replaceCells(next);                                             // 빈 줄·빈 배송지 행 제거, 새 배송지는 POL-011 스냅샷
    const b = checkBundles(order); if (b.failed) return b;                // POL-060 (트랜잭션 되돌림)
    recalcAll(order); returnDeposit(tx, order, user.id, { recordRefund: false });   // POL-062·063, POL-065 — 취소·환불 내역에 남기지 않음
    if (amounts(order).pay === 0) transition(order, "결제완료", { paidAt: now(), method: "예치금" });   // POL-065 — 결제할 금액 0원(#26)
    return ok({ amount: orderAmount(order) });                            // 남은 수량은 POL-014 계산식으로 자동 반영
  }
  async function cancelByMember(user, order, refundAccount, seenPaymentStatus) {   // POST /api/orders/{id}/cancel
    if (order.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    if (order.kind === "구독") return block("SUBSCRIPTION_LOCKED", { status: 409 });
    const ctx = { cancelReason: "담당자 취소", cancelledBy: user.id, cancelledAt: now() };
    if (order.status === "결제대기") {
      if (order.paymentStatus === "가상계좌 입금 대기") { const r = await cancelVirtualAccount(order); if (r.failed) return r; }   // POL-042
      const t = transition(order, "취소", ctx);
      if (!t.failed) returnDeposit(tx, order, user.id);                  // POL-065 사용액 전부 반환
      return t;
    }
    if (order.status !== "결제완료" || order.rows.some(r => r.invoiceNo)) return block("CANCEL_HAS_INVOICE", { status: 409 });
    if (order.method === "가상계좌") {
      if (refundAccount) { const v = checkRefundAccount(refundAccount); if (v.failed) return v; }   // POL-021 형식
      else if (seenPaymentStatus !== "결제 전") return block("REFUND_ACCOUNT_REQUIRED", { status: 400 });
      // 결제 전 화면에서 눌렀으면(D-93) 계좌 없이 → 계좌 없는 환불대기(관리자 「환불 계좌 필요」) (#21)
    }
    const t = transition(order, "취소", ctx); if (t.failed) return t;
    returnDeposit(tx, order, user.id);                                    // 예치금 몫 먼저(POL-065)
    const pg = paidAmount(order) - refundedAmount(order);                 // 남은 PG 몫
    let refundFailed = false;
    if (pg > 0 && order.method === "카드") refundFailed = (await refundByCard(order, pg)).failed;   // POL-021 — 실패면 `환불 실패`
    if (pg > 0 && order.method === "가상계좌") refunds.create({ orderId: order.id, amount: pg, status: "환불대기", account: refundAccount ?? null });   // 관리자 [환불 요청]
    notify("CANCELLED", order, { reason: "담당자 취소", refundFailed });  // POL-040 — 실패면 실패 안내(#13)
    return ok();
  }
  ```

- **관련 요구사항**: REQ-020, REQ-053
- **관련 화면**: SCR-012, SCR-040
- **관련 테스트**: TC-139, TC-140, TC-141, TC-142, TC-143, TC-144, TC-277, TC-287, TC-304, TC-349, TC-374, TC-400, TC-401, TC-402, TC-403, TC-404, TC-405, TC-406, TC-407, TC-446, TC-448, TC-453, TC-455, TC-456, TC-461

### POL-021 관리자 취소·환불(PG 취소)

- **규칙** (한 문장): 관리자는 **송장번호가 없는 배송지 행**에 한해 어떤 상태의 주문이든 **사유(1~200자)를 적고** 전부 또는 일부 취소할 수 있고, 결제를 마친 주문의 취소 금액(POL-062 금액 재계산의 차액에서 예치금 반환 몫(POL-065)을 뺀 PG 몫)은 **카드면 토스 결제 취소(부분 취소 `cancelAmount`)로 바로 환불, 가상계좌면 환불 계좌를 받아 토스 결제 취소로 환불**하며, 결과를 환불 기록(**`환불대기` / `환불완료` / `환불 실패`**)으로 남긴다 (D-10, D-39).
- **적용 시점**: 관리자 주문 상세의 [관리자 취소] `POST /api/admin/orders/{id}/cancel`, [환불 계좌 입력] `POST /api/admin/refunds/{id}/account`, [다시 시도] `POST /api/admin/refunds/{id}/retry`, [직접 환불로 처리] `POST /api/admin/refunds/{id}/manual`, 부족 처리 확정(POL-016), 기한 후 결제(POL-030)
- **위반/실패 시 처리**
  - 사유가 없으면 차단한다. 문구: 「취소 사유를 적어 주세요.」
  - 시스템은 관리자 취소 창(SCR-018 [11])의 사유 칸 아래에 「적은 사유는 담당자에게 보입니다.」를 **반드시** 보여야 한다 (D-99).
  - 송장번호가 있는 행을 취소하려 하면 차단한다. 문구: 「이미 발송된 배송지는 취소할 수 없습니다.」
  - 확인 창 문구는 결제 상태에 따라 다르다.
    - `결제대기`: 「주문 수량을 줄입니다. 결제 전 주문이라 환불은 없습니다.」 (가상계좌를 받은 주문이면 「받은 가상계좌는 취소됩니다.」를 이어 붙인다)
    - 카드 결제: 금액 줄 「카드 결제 취소 {금액}원」과 마지막 줄 「취소하면 되돌릴 수 없습니다.」(굵게) (D-95 — 디자인 규칙 R10)
    - 가상계좌 결제: 「{금액}원을 환불해야 합니다. 환불 받을 계좌를 지금 넣거나, 나중에 주문 현황의 [환불 대기] 탭에서 넣어 주세요.」 (확인 창에 환불 계좌 입력 칸을 선택으로 둔다)
    - 예치금으로 돌려줄 몫이 있으면 금액 줄 상자로 보인다: 첫 줄 「취소 금액 {합계}원」(굵게, POL-062 금액 재계산 차액), 그 아래 「− 카드 결제 취소 {금액}원」(카드이고 PG 몫이 0원보다 클 때, `{금액}` = PG 몫)과 「− 예치금으로 돌려줌 {n}원」(POL-065). 가상계좌 결제면 상자 아래에 가상계좌 문구(`{금액}` = PG 몫)를 둔다(「제안값」). 묶음 수량이 깨지는 배송지가 있으면 POL-060 경고 줄(빨간 글자)을 금액 줄 아래에 둔다. 카드 결제·예치금 반환 상자의 마지막 줄은 늘 「취소하면 되돌릴 수 없습니다.」다 (D-95).
  - 환불 계좌는 은행(토스가 지원하는 은행 목록에서 선택), 계좌번호(하이픈 제거 후 숫자 6~20자리), 예금주(1~20자)다. 맞지 않으면 차단한다. HTTP 400, 문구: 「환불 계좌를 확인해 주세요. 계좌번호는 숫자 6~20자리, 예금주는 1~20자입니다.」
  - 토스 결제 취소가 실패하면 환불 기록을 `환불 실패`로 두고 사유에 토스 오류 메시지를 남긴다. 주문 수량 감소는 되돌리지 않는다. 문구: 「환불하지 못했습니다: {토스 오류 메시지} 주문 현황의 [환불 실패] 탭에서 다시 시도하거나 직접 환불로 처리해 주세요.」
  - [직접 환불로 처리]는 확인 창을 거친다. 문구: 「토스 결제는 취소되지 않습니다. 직접 이체한 뒤에만 처리해 주세요.」 환불일(필수)·메모(0~200자)를 받아 `환불완료`(방법 `직접 환불`)로 바꾼다. 환불일이 비었거나 취소일보다 이르거나 오늘보다 늦으면 차단한다. 문구: 「환불일을 확인해 주세요.」
  - 성공 문구: 카드 「카드 결제 {금액}원을 취소했습니다.」, 가상계좌 「{금액}원 환불을 요청했습니다.」
- **예외**
  - 구독 주문의 변경·취소는 POL-072를 따르고, 묶음 결제(POL-071)로 결제한 주문의 환불은 그 묶음 결제의 토스 결제를 이 주문 몫만큼 부분 취소한다. 담당자가 결제 후 전체 취소한 가상계좌 주문(POL-020)의 `환불대기` 기록은 환불 계좌가 이미 들어 있어 「환불 대기」 탭에서 [환불 요청]만 누르면 된다.
  - `결제대기` 주문을 관리자가 취소·감액하면 환불 기록은 생기지 않는다. 가상계좌를 받은 주문이면 발급을 취소하고(POL-042), 일부 감액이면 진행 표시를 `결제 전`으로 되돌려 담당자가 새 금액으로 다시 결제한다.
  - 같은 환불 기록의 취소 요청·[다시 시도]에는 같은 멱등 키를 쓴다(중복 환불 방지). 한 결제의 취소 금액 합계는 결제 금액을 넘을 수 없다.
  - 토스는 정산 예정 금액 안에서만 취소를 받으므로, 한꺼번에 많이 환불하면 일부가 `환불 실패`가 될 수 있다. 이때 [다시 시도] 또는 [직접 환불로 처리]로 마무리한다.
  - 결제수단 `예치금` 주문(결제 금액 0원)과 PG 몫이 0원인 취소는 PG 취소 없이 예치금으로만 돌려준다(환불 기록 방법 `예치금 반환`, POL-065).
  - 환불 기록은 지우지 않는다. 취소 사유 분류는 `관리자 취소`다. 시스템은 관리자가 적은 사유 원문을 담당자 주문 상세의 「취소·환불 내역」과 취소·환불 알림(POL-040)의 `{취소 사유}`에 「관리자 취소: {사유 원문}」으로 **반드시** 보여야 한다 (D-99). 주문 요약 줄(SCR-012 [2])·내 주문 카드(SCR-011)·거래명세서(POL-049)의 사유는 분류 「관리자 취소」만 보인다 (D-115). 환불 처리 담당은 와일드오차드 관리자(조엘 님)다(D-39).
  - 환불 계좌 원문은 환불이 끝나면 계좌번호 뒤 4자리만 남기고 지운다(「제안값」). 처리 기록에도 뒤 4자리만 남긴다(POL-035).
- **검증 의사코드**:

  ```js
  function adminCancel(admin, order, cuts, reason, refundAccount = null) {   // cuts: [{rowId, saleId, qty}]
    const rc = checkReason(reason, 200, "CANCEL_REASON_REQUIRED"); if (rc.failed) return rc;
    for (const c of cuts) if (order.row(c.rowId).invoiceNo) return block("ROW_SHIPPED", { status: 409 });
    const before = amounts(order);                                          // POL-062
    if (order.status === "결제대기" && order.paymentStatus === "가상계좌 입금 대기") {
      const r = cancelVirtualAccount(order); if (r.failed) return r;          // POL-042
    }
    order.applyCuts(cuts, { reason: "관리자 취소", memo: reason, by: admin.id });   // 담당자 화면·알림 표기 「관리자 취소: {memo}」(D-99)
    checkBundles(order, "admin");                                           // POL-060 경고만
    const r = recalcAfterCut(order, before);                                // POL-062
    returnDeposit(tx, order, admin.id);                                     // POL-065 예치금 몫 먼저
    if (order.status === "결제대기" || order.paidAmount == null || r.toPg <= 0) return ok({ refund: 0, toDeposit: r.toDeposit });
    return refundFor(order, r.toPg, reason, refundAccount);
  }
  function refundFor(order, amount, reason, account = null) {
    const r = refunds.create({ orderId: order.id, amount, reason, method: order.method === "카드" ? "카드 취소" : "가상계좌 환불",
                               status: "환불대기", idemKey: uuid() });
    if (order.method === "가상계좌" && !account) {                          // 계좌 입력 대기
      notify("PARTIAL_CANCEL", order, { amount, method: r.method, refundId: r.id }); return ok(r);   // POL-040
    }
    const res = requestPgCancel(r, account);
    if (!res.failed) notify("PARTIAL_CANCEL", order, { amount, method: r.method, refundId: r.id, refundFailed: res.code === "REFUND_FAILED" });   // 결과를 보고 알림(#13)
    return res;
  }
  function requestPgCancel(r, account = null) {
    if (account && !(/^\d{6,20}$/.test(normDigits(account.number)) && account.holder?.trim().length >= 1 && account.holder.trim().length <= 20 && tossBanks.has(account.bank)))
      return block("REFUND_ACCOUNT_INVALID", { status: 400 });
    const order = orders.get(r.orderId);
    const res = toss.cancel(order.paymentKey, { cancelReason: r.reason, cancelAmount: r.amount,
                                                refundReceiveAccount: account ?? undefined }, { idempotencyKey: r.idemKey });
    if (res.failed) { refunds.update(r.id, { status: "환불 실패", failMessage: res.message }); return warn("REFUND_FAILED", { message: res.message }); }
    refunds.update(r.id, { status: "환불완료", refundedAt: now(), accountLast4: account ? last4(account.number) : null });
    return ok(r);
  }
  function manualRefund(admin, r, refundDate, memo) {
    if (!refundDate || refundDate < dateOf(r.createdAt) || refundDate > today()) return block("REFUND_DATE");
    refunds.update(r.id, { status: "환불완료", method: "직접 환불", refundDate, memo: (memo ?? "").slice(0, 200), by: admin.id });
    return ok();
  }
  ```

- **관련 요구사항**: REQ-017, REQ-021
- **관련 화면**: SCR-012, SCR-018, SCR-017, SCR-022
- **관련 테스트**: TC-076, TC-081, TC-182, TC-183, TC-184, TC-185, TC-186, TC-187, TC-188, TC-189, TC-192, TC-197, TC-278, TC-288, TC-305, TC-311, TC-349, TC-383, TC-394, TC-395, TC-399, TC-453, TC-455, TC-456, TC-469

### POL-047 재주문(지난 주문 다시 담기)

- **규칙** (한 문장): 담당자는 자기 그룹의 지난 주문(상태 무관, 취소 주문 포함)에서 [다시 담기]를 눌러 **그 주문의 상품·배송지·수량을 그룹 주문서(POL-051)에 덮어쓰며**, 각 상품 줄은 **같은 상품의 지금 `판매중` 판매**(없으면 뺌, 단가는 지금 판매 단가)로, 각 배송지 행은 **그 수령인이 그룹 주소록에 아직 있으면 지금 주소록 값**(없으면 뺌)으로, 수량은 **지난 주문의 현재 수량(취소분 뺀 값)**으로 담는다(「제안값」 덮어쓰기) (D-48).
- **적용 시점**: 담당자 주문 상세(SCR-012)와 내 주문 목록 항목(SCR-011)의 [다시 담기] `POST /api/orders/{id}/reorder`
- **위반/실패 시 처리**
  - 그룹 주문서가 비어 있지 않으면 확인 창을 띄운다. 문구: 「작성 중인 주문서가 있습니다. 지난 주문 내용으로 바꿀까요?」 [바꾸기] [취소]
  - 담은 뒤 주문서 화면(SCR-008)으로 가서 문구를 보여 준다: 「지난 주문을 주문서에 담았습니다.」 빠진 게 있으면 이어서 「판매가 끝난 상품 {n}개, 주소록에 없는 배송지 {m}곳은 빠졌습니다.」 (0인 쪽은 그 구절을 뺀다)
  - 담을 게 하나도 없으면(판매중 판매가 하나도 없거나 남은 배송지 행이 없음) 주문서를 바꾸지 않는다. HTTP 409 `REORDER_EMPTY`, 문구: 「다시 담을 수 있는 상품이 없습니다. 지금 판매 중인 상품이 아닙니다.」
  - 다른 그룹의 주문이면 HTTP 403 `FORBIDDEN`(POL-033).
- **예외**: 재주문은 재고를 확보하지 않는다(POL-051). 남은 수량을 넘는 수량도 그대로 담고, 제출 때 POL-014로 검사한다. 지금 수량이 0이 된 판매 줄·배송지 행(모두 취소된 것)은 담지 않는다. 판매 단가가 지난 주문과 달라도 지금 단가를 쓰고 따로 알리지 않는다(「제안값」). 배송지가 50곳·상품이 20종을 넘을 수 없으므로(POL-017) 지난 주문 범위 안에서는 넘지 않는다.
- **검증 의사코드**:

  ```js
  function reorder(user, orderId, confirmOverwrite) {
    const o = orders.get(orderId);
    if (o.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    const cart = carts.ofGroup(user.groupId);
    if (!cart.isEmpty() && !confirmOverwrite) return requireConfirm("REORDER_OVERWRITE");
    let droppedSales = 0, droppedRows = 0;
    const saleMap = new Map();
    for (const line of o.lines.filter(l => l.currentQty > 0)) {
      const live = sales.findOnSale(line.productId);              // 같은 상품의 지금 판매중 판매
      if (live) saleMap.set(line.saleId, live.id); else droppedSales++;
    }
    const rows = [];
    for (const r of o.rows.filter(r => r.currentQty > 0)) {
      const rc = recipients.findInGroup(user.groupId, r.recipientId);
      if (!rc) { droppedRows++; continue; }
      const cells = r.cells.filter(c => c.qty > 0 && saleMap.has(c.saleId)).map(c => ({ saleId: saleMap.get(c.saleId), qty: c.qty }));
      if (cells.length) rows.push({ recipientId: rc.id, cells });
    }
    if (rows.length === 0) return block("REORDER_EMPTY", { status: 409 });
    carts.replace(user.groupId, { rows, by: user.id });           // POL-051 버전 +1
    return ok({ droppedSales, droppedRows });
  }
  ```

- **관련 요구사항**: REQ-038
- **관련 화면**: SCR-008, SCR-011, SCR-012
- **관련 테스트**: TC-148, TC-149, TC-150, TC-151, TC-371

### POL-051 주문서 서버 저장(그룹 공유)

- **규칙** (한 문장): **그룹마다 작성 중 주문서는 1개**이고 같은 그룹 담당자가 함께 보고 고치며, 담기·수량 변경·수령인 변경 때 **입력이 멈춘 뒤 1초에 자동 저장**하고, **재고는 확보하지 않으며**, **버전 번호로 동시 편집을 검사**하고, **마지막 수정 후 14일이 지나거나 주문이 제출되면 비운다**(「제안값」 1초·14일) (D-48).
- **적용 시점**: 그룹 주문서 조회 `GET /api/cart`(담당자 첫 화면 = 주문하기 `/orders/new`, D-76), 저장 `PUT /api/cart`(본문에 `version`), 주문 제출 `POST /api/orders`(성공 시 비움), 재주문(POL-047), 비우기 작업(매일 03:30 KST, 「제안값」)
- **위반/실패 시 처리**
  - 주문서 상단에 늘 보여 준다: 「담아 둔 상품은 주문하기 전까지 수량이 확보되지 않습니다.」
  - 저장할 때 보낸 `version`이 서버 값과 다르면 저장하지 않고 최신 내용을 돌려준다. HTTP 409 `CART_CONFLICT`, 문구: 「다른 담당자가 주문서를 바꿨습니다. 최신 내용을 불러왔습니다.」 화면은 최신 내용으로 바꾼다.
  - 담긴 판매가 `마감`이 되었거나 품절이면 그 줄에 「판매 마감」/「품절」 표시를 붙인다. 제출하면 POL-013 「판매가 마감된 상품이 있습니다: {상품명}」 / POL-014 「남은 수량이 부족합니다: {상품명} (남은 수량 {n}{단위})」로 차단한다.
  - 담긴 수령인이 주소록에서 지워졌으면 그 배송지 행에 「주소록에서 지워진 배송지」 표시를 붙이고, 제출 전에 빼야 한다(「제안값」). 제출하면 차단한다. HTTP 400 `CART_DEST_REMOVED`, 문구: 「주소록에서 지워진 배송지가 있습니다: {수령인 이름}. 빼고 주문해 주세요.」
  - 상품은 **배송지 카드의 [상품 추가] → 상품 고르기(SCR-040)에서만** 담는다. 상품 보기(SCR-007)·상품 상세(SCR-031)에는 담기 버튼·주문서 바가 없다(D-76). 그래서 배송지가 정해지지 않은 「미배정」 수량과 「배송지를 정하지 않은 상품」 영역은 없다(예전 `POST /api/cart/lines`·`CART_UNASSIGNED` 폐지). 주문서에 이미 20종이면 상품 고르기의 21종째 [+]는 비활성이고 POL-017 문구를 보여 준다.
  - 아래 탭(데스크톱 위 메뉴) [주문하기]는 늘 이 주문서로 온다. 주문서가 비어 있으면 「배송지를 먼저 골라 주세요. 한 곳(예: 안성교회)만 골라도 됩니다.」와 [배송지 추가]만 보인다.
  - 저장이 네트워크 오류로 실패하면 화면에 「저장하지 못했습니다. 연결을 확인해 주세요.」를 보여 주고 다음 입력 때 다시 저장한다.
- **예외**: 주문서는 **배송지를 먼저 고르는 순서**로 보여 준다(D-66, D-76). 배송지 카드가 위에 오고, 카드마다 [상품 추가]로 상품 고르기(SCR-040)를 열어 그 배송지의 상품·수량을 담는다. 배송지가 0곳이면 배송지 자리에 위 안내와 [배송지 추가]만 보이고 [상품 추가]는 없다. 판매 20종 상한은 배송지 카드 전체의 서로 다른 판매 수로 센다. 주문서 크기 상한은 POL-017과 같다(판매 20종·배송지 50곳). 그룹을 옮긴 담당자는 새 그룹의 주문서를 본다. POL-001의 `sessionStorage` 복원은 이 정책으로 대체한다. 주문서 저장은 처리 기록(POL-035)에 남기지 않는다. 배송지 카드 X를 누르면 시스템은 확인 창(제목 「배송지를 뺄까요?」, [취소] [배송지 빼기], 문구는 SCR-008 [25])을 **반드시** 먼저 띄워야 하고, [배송지 빼기]를 눌렀을 때만 그 카드를 빼야 한다 (D-104 — 디자인 규칙 R3).
- **검증 의사코드**:

  ```js
  const CART_TTL_DAYS = 14, AUTOSAVE_DEBOUNCE_MS = 1000;
  function saveCart(user, body) {
    const cart = carts.ofGroup(user.groupId);
    if (body.version !== cart.version) return block("CART_CONFLICT", { status: 409, latest: cart });
    const v = checkCartShape(body);                       // POL-017 크기·수량 범위만 (판매 상태·남은 수량은 제출 때)
    if (v.failed) return v;
    carts.update(user.groupId, { ...body, version: cart.version + 1, updatedAt: now(), updatedBy: user.id });
    return ok({ version: cart.version + 1 });
  }
  function cartView(user) {
    const cart = carts.ofGroup(user.groupId);
    return cart.lines.map(l => ({ ...l, flag: sales.get(l.saleId).status !== "판매중" ? "판매 마감" : remaining(l.saleId) <= 0 ? "품절" : null }));
  }
  function purgeCartsJob() { carts.deleteWhere({ updatedAtLt: now() - CART_TTL_DAYS * 864e5 }); }   // 매일 03:30
  // 주문 제출 성공 트랜잭션 안에서: carts.clear(order.groupId)
  ```

- **관련 요구사항**: REQ-042, REQ-018, REQ-058
- **관련 화면**: SCR-007, SCR-008, SCR-031, SCR-040
- **관련 테스트**: TC-086, TC-120, TC-123, TC-130, TC-131, TC-132, TC-134, TC-135, TC-148, TC-317, TC-319, TC-340, TC-369, TC-370, TC-371, TC-376, TC-472

### POL-070 구독 판매·구독 신청

- **규칙** (한 문장): 관리자는 판매를 등록할 때 **판매 종류 `구독`과 구독 월(YYYY-MM)·수령 요일(금요일 / 토요일)**을 정할 수 있고, 담당자가 `판매중`인 구독 판매에 **배송지별·주차별 수량(0 또는 묶음 수량의 배수)**을 넣고 신청하면 시스템은 **수량이 있는 주차마다 주문 1건(종류 `구독`, 상태 `미수`)**을 한 트랜잭션으로 만들어 남은 수량을 잡아야 하며, 구독 판매를 일반 주문에 담게 해서는 **절대** 안 된다 (D-84).
- **적용 시점**: 판매 등록·수정(SCR-029) `POST/PUT /api/admin/sales`(판매 종류·구독 월·수령 요일), 담당자 구독 화면(SCR-047) `GET /api/subscriptions`, 구독 신청 `POST /api/subscriptions/{saleId}/apply`, 상품 보기·상품 고르기·작성 중 주문서·재주문(POL-048, POL-051, POL-047), 일반 주문 제출(POL-017)
- **위반/실패 시 처리**
  - 판매 종류 기본값은 `일반`이다. `구독`을 고르면 구독 월·수령 요일 칸이 나오고 둘 다 필수다(0장 필수 입력 공통 문구).
  - 구독 월이 지난 달이면 차단한다. HTTP 400 `SUBSCRIPTION_MONTH`, 문구: 「구독 월을 확인해 주세요. 이번 달이나 그 뒤 달이어야 합니다.」
  - 판매를 연 뒤 판매 종류·구독 월·수령 요일을 바꾸려 하면 차단한다(「제안값」). HTTP 409 `SUBSCRIPTION_FIELDS_LOCKED`, 문구: 「판매를 연 뒤에는 판매 종류·구독 월·수령 요일을 바꿀 수 없습니다.」
  - 구독 화면은 주차마다 「{k}주차 · {수령일} 수령 · {출고일} 출고」를 보여 준다. 주차 k = 구독 월에서 k번째 수령 요일 날짜, 출고일 = 수령일 − 1일이다(D-84 — 금요일 수령은 목요일, 토요일 수령은 금요일 발송).
  - 출고일이 오늘이거나 지난 주차는 입력 칸이 잠기고 「지난 주차」로 보인다. 서버도 막는다. HTTP 409 `WEEK_CLOSED`, 문구: 「출고일이 지난 주차에는 수량을 넣을 수 없습니다: {k}주차」(「제안값」)
  - 수량이 묶음 수량의 배수가 아니면 POL-060 문구로 차단한다.
  - 모든 칸이 0이면 [신청하기]를 누를 수 없다.
  - 모든 주차 수량의 합이 남은 수량을 넘으면 시스템은 POL-014 문구로 **반드시** 막아야 하고, 주문을 하나도 만들어서는 **절대** 안 된다.
  - 시스템은 화면과 같은 입력 검사를 서버에서도 **반드시** 해야 한다: 배송지 1 ~ 50곳, 같은 수령인 두 번 금지, 수량은 0 ~ 9,999 정수(음수 금지), 주차는 그 구독 월의 주차(1 ~ 4 또는 1 ~ 5)만. 어기면 HTTP 400 `SUBSCRIPTION_INPUT`, 문구: 「신청 내용을 확인해 주세요. 화면을 새로 고친 뒤 다시 넣어 주세요.」(화면 검사를 거치지 않은 요청에만 나온다, 「제안값」, spec-review 2026-12-03 #4·#30)
  - 같은 그룹이 같은 구독 판매에 이미 신청했으면(취소되지 않은 구독 주문이 있으면) 시스템은 신청을 **반드시** 막아야 한다 (D-109). HTTP 409 `SUBSCRIPTION_EXISTS`, 문구: 「이 구독은 이미 신청했습니다. 바꾸려면 관리자에게 요청해 주세요.」 시스템은 이 검사를 판매 잠금 안에서 **반드시** 다시 해야 한다 — 두 담당자가 동시에 신청하거나 응답을 받지 못해 다시 보내도 주문은 한 번만 생긴다. 막힌 화면은 구독 화면을 다시 불러 만들어진 주문을 보여 준다(「제안값」, spec-review 2026-12-03 #22).
  - `판매중`이 아닌 구독 판매에 신청하면 POL-013의 판매 상태 문구로 차단한다.
  - 신청은 확인 창을 거친다. 문구: 「{상품명} {구독 월} 구독을 신청할까요? 주문 {n}건 · 합계 금액 {d}원. 신청한 뒤에는 관리자에게 요청해야 바꿀 수 있습니다.」 [신청하기] [닫기]
  - 신청 요청에는 확인 창의 합계 금액 `{d}`를 담는다. 서버가 신청 시각 값으로 다시 계산한 합계 금액이 다르면 시스템은 주문을 하나도 만들지 않고 **반드시** 막아야 한다. HTTP 409 `AMOUNT_CHANGED`, 문구: 「할인 기간이 바뀌어 금액이 달라졌습니다. 바뀐 금액을 확인하고 다시 신청해 주세요.」 화면은 미리보기를 새 값으로 다시 그린다(「제안값」, POL-062와 같은 방식, spec-review 2026-12-03 #31).
  - 성공 문구: 「구독을 신청했습니다. 주문 {n}건이 만들어졌습니다. 받은 뒤 [결제하기]에서 원하는 주차를 골라 결제해 주세요.」
- **예외**
  - 구독 판매는 상품 보기(SCR-007)·상품 상세(SCR-031)·상품 고르기(SCR-040)·작성 중 주문서·재주문에 나오지 않는다. 일반 주문 제출 API에 구독 판매 ID가 오면 HTTP 409 `SUBSCRIPTION_SALE`, 문구: 「구독 상품은 구독 화면에서 신청해 주세요.」
  - 구독 주문의 배송지 행·박스 번호·주문번호는 일반 주문과 같은 규칙(POL-011, POL-018)을 따른다. 금액은 신청 시각의 적용 단가·카테고리 선교비율·배송비 규칙으로 POL-062대로 계산한다.
  - 구독 주문에는 결제 기한이 없다. 시스템은 구독 주문을 자동 취소해서는 **절대** 안 된다(POL-028). 상태는 `미수` → `결제완료`, 또는 `취소`만 쓴다(POL-019). 결제는 POL-071이다.
  - 구독 판매도 판매 수량·남은 수량·판매 마감(POL-013·014·015)을 따른다. 판매 마감 일시가 지나면 신청할 수 없다. 출고 부족 처리(POL-016)의 대상은 아니다(POL-072, D-111).
  - 시스템은 담당자의 구독 주문 수정·취소를 **절대** 받아들여서는 안 된다(POL-020 `SUBSCRIPTION_LOCKED`, POL-072, D-109).
  - 금요일 수령과 토요일 수령은 상품을 나눠 만든다(D-84 ②, D-94 — 같은 구독 월의 구독 판매는 한 상품에 1개뿐이라서, POL-013). 한 그룹은 두 판매를 각각 신청할 수 있다.
  - 구독 화면은 같은 그룹 담당자 누구나 보고 신청할 수 있다(POL-039). 신청한 담당자가 주문자다.
  - 재래란 보류·계란 포장 단위가 바뀌면 상품·카테고리 설정으로 반영한다(OI-51).
- **검증 의사코드**:

  ```js
  const WEEKDAY = { 금요일: 5, 토요일: 6 };
  function weeksOf(sale) {                                                // [{ week, receiveDate, shipDate }] — KST
    const [y, m] = sale.subscriptionMonth.split("-").map(Number);
    const days = datesOfMonth(y, m).filter(d => d.getDay() === WEEKDAY[sale.receiveDay]);
    return days.map((d, i) => ({ week: i + 1, receiveDate: d, shipDate: addDays(d, -1) }));   // 4주 또는 5주
  }
  function applySubscription(user, sale, rows, shownTotal) {              // rows: [{ recipientId, qty: { [week]: n } }]
    if (sale.kind !== "구독") return block("NOT_SUBSCRIPTION", { status: 400 });
    if (sale.status !== "판매중") return block("SALE_STATE", { status: 409 });                         // POL-013
    const weeks = weeksOf(sale), bundle = categories.get(sale.categoryId).bundleQty ?? 1;
    const ids = rows.map(r => r.recipientId);
    if (rows.length < 1 || rows.length > 50 || new Set(ids).size !== ids.length) return block("SUBSCRIPTION_INPUT", { status: 400 });   // #30
    for (const r of rows) for (const [w, q] of Object.entries(r.qty)) {
      if (!Number.isInteger(q) || q < 0 || q > 9999 || !weeks[w - 1]) return block("SUBSCRIPTION_INPUT", { status: 400 });   // 음수·없는 주차(#4·#30)
      if (q === 0) continue;
      if (weeks[w - 1].shipDate <= today()) return block("WEEK_CLOSED", { status: 409, week: w });
      if (q % bundle !== 0) return block("BUNDLE_MULTIPLE", { status: 400 });                               // POL-060
    }
    return db.tx(t => {
      t.lockSale(sale.id);                                                // 판매 잠금 안에서 중복 재검사(#22) — (그룹, 구독 판매) 유일
      if (orders.exists({ saleId: sale.id, groupId: user.groupId, kind: "구독", statusNot: "취소" }, t)) return block("SUBSCRIPTION_EXISTS", { status: 409 });
      const total = sum(rows.flatMap(r => Object.values(r.qty)));
      if (total === 0) return block("EMPTY", { status: 400 });
      if (total > remaining(sale.id, t)) return block("OVER_STOCK", { status: 409 });                  // POL-014, 판매 잠금
      const created = [];
      for (const wk of weeks) {
        const cells = rows.filter(r => r.qty[wk.week] > 0)
          .map(r => ({ saleId: sale.id, recipientId: r.recipientId, qty: r.qty[wk.week], unitPriceAtSubmit: appliedPrice(sale, now()) }));
        if (cells.length) created.push(orders.create({ kind: "구독", status: "미수", paymentStatus: "결제 전", groupId: user.groupId,
          ownerId: user.id, week: wk.week, receiveDate: wk.receiveDate, shipDate: wk.shipDate, cells }, t));   // POL-011·018·062
      }
      if (sum(created.map(o => amounts(o).total)) !== shownTotal) return block("AMOUNT_CHANGED", { status: 409 });   // 트랜잭션 되돌림(#31)
      return ok({ orders: created.map(o => o.id) });
    });
  }
  ```

- **관련 요구사항**: REQ-063, REQ-012
- **관련 화면**: SCR-047, SCR-029, SCR-011
- **관련 테스트**: TC-423, TC-424, TC-425, TC-426, TC-427, TC-428, TC-429, TC-430, TC-449, TC-450, TC-452, TC-457, TC-464

### POL-072 구독 주문 관리(관리자)

- **규칙** (한 문장): 관리자는 주문 현황(SCR-017)의 **「구독 주문」 탭**에서 구독 주문을 거르고 미수 건수·금액을 보며, **결제와 관계없이 구독 주문의 배송지 행을 출고·송장 단계로 넘길 수 있고**, 송장번호가 없는 배송지 행은 **사유(1~100자)를 적고 수량을 바꾸거나 취소할 수 있으며**(결제완료 주문은 줄이기만, D-109), 시스템은 미수를 **반드시** 「미수」 표시로 보여야 한다 (D-84 ③⑦).
- **적용 시점**: 주문 현황 `GET /api/admin/orders?tab=subscription`, 관리자 주문 상세(SCR-018)의 [구독 수량 변경] `POST /api/admin/orders/{id}/subscription-change`, 관리자 취소(POL-021), 출고 목록(POL-022)·포장 묶음(POL-066)·송장 엑셀(POL-023)·송장 업로드(POL-024)
- **위반/실패 시 처리**
  - 탭 필터: 구독 월(기본 이번 달) · 구독 판매 · 그룹·지역 · 주차 · 결제 상태(`미수`·`결제완료`·`취소`). 열: 주문번호 · 그룹 · 구독 판매(수령 요일) · 주차·수령일 · 출고일 · 수량 · 합계 금액 · 결제 상태 · 결제 완료 시각 · 출고 단계. 기본 정렬은 수령일 → 그룹 이름 순이다. 0건이면 「구독 주문이 없습니다.」
  - `미수`는 빨간 글자와 「미수」 배지로 함께 표시한다(색만으로 구분하지 않음, NFR-002). 탭 머리에는 거른 조건의 「미수 {n}건 · {금액}원」(미수 주문의 결제할 금액 합)을 보여 준다.
  - 사유가 비었으면 「변경 사유를 적어 주세요.」로 막는다(0장 사유 칸 공통 규칙, 상한 100자).
  - 송장번호가 있는 행을 바꾸려 하면 POL-021 문구 「이미 발송된 배송지는 취소할 수 없습니다.」로 막는다.
  - 수량 늘리기는 `미수` 주문만 된다. 남은 수량을 넘으면 POL-014 문구로, 묶음 수량을 어기면 POL-060 문구로 막는다. 시스템은 늘린 양을 판매별로 모두 더해 남은 수량과 **반드시** 비교해야 한다(spec-review 2026-12-03 #3).
  - 시스템은 `취소`·`발송` 구독 주문의 변경 요청을 **절대** 받아들여서는 안 된다. HTTP 409 `ORDER_STATE_CHANGED`(POL-019 문구, spec-review 2026-12-03 #5)
  - 미수 주문을 줄여 결제할 금액이 0원이 되면(이미 쓴 예치금 ≥ 새 합계 금액) 시스템은 그 주문을 결제수단 `예치금`·`결제완료`로 **반드시** 바꿔야 한다(POL-020과 같음, 「제안값」, spec-review 2026-12-03 #26).
  - 결제완료 구독 주문의 수량을 늘리려 하면 차단한다 (D-109). HTTP 409 `PAID_SUBSCRIPTION_INCREASE`, 문구: 「결제가 끝난 구독 주문은 수량을 늘릴 수 없습니다. 늘릴 수량은 새 주문으로 받아 주세요.」
  - `가상계좌 입금 대기` 구독 주문을 바꾸려 하면 차단한다. HTTP 409 `SUBSCRIPTION_VACCOUNT_WAIT`, 문구: 「가상계좌 입금을 기다리는 주문은 바꿀 수 없습니다. 입금되거나 입금 기한이 지난 뒤 바꿔 주세요.」
  - 확인 창: 미수 주문은 「{주문번호} 수량을 {전}{단위}에서 {후}{단위}로 바꿉니다. 결제 전 주문이라 환불은 없습니다.」, 결제완료 주문의 감액은 POL-021의 결제수단별 확인 문구(`{금액}` = 이 주문 감액분의 PG 몫)를 쓴다. [바꾸기] [닫기]
  - 성공 문구: 「바꿨습니다.」
- **예외**
  - 미수 주문의 감액·취소는 환불이 없다. 일부 쓴 예치금은 POL-065대로 돌려준다. 모든 행을 0으로 만들면 주문이 `취소`(사유 `관리자 취소`)가 된다.
  - 구독 주문의 관리자 주문 상세(SCR-018)에는 [관리자 취소]를 두지 않는다. 구독 주문 취소는 [구독 수량 변경]에서 모든 행을 0으로 해서 한다(「제안값」).
  - 관리자의 [결제 상태 확인](POL-031)은 묶음 결제(POL-071)면 토스 결제 1건을 조회해 연결 주문 모두에 반영한다(「제안값」).
  - 결제완료 구독 주문의 감액·취소는 POL-021대로 환불한다. 묶음 결제(POL-071)면 그 묶음 결제의 토스 결제를 이 주문 감액분만 부분 취소한다.
  - 변경은 처리 기록(POL-035)에 전후 수량·사유와 함께 남긴다. 주문자에게 결제완료 주문의 감액과 주문 전체 취소는 POL-040 「취소·환불」 알림(`{취소 사유}` = 「관리자 취소: {사유 원문}」, D-115)을, 미수 주문의 수량 변경(늘리기·줄이기)은 POL-040 「구독 수량 변경」 알림을 보낸다(「제안값」, spec-review 2026-12-03 #27). 구독 주문은 구독 판매 1개의 주문이므로 확인 창과 「구독 수량 변경」 알림의 `{전}`·`{후}`는 그 주문의 모든 배송지 행 수량 합이다(여러 행을 한 번에 바꿔도 한 줄로 쓴다, 「제안값」, TC 명세 확인 #91).
  - 구독 판매는 출고 부족 처리(POL-016)의 대상이 아니다 (D-111). 구독 판매 수량이 모자라면 관리자가 이 정책으로 주문을 줄인다. 운영 지침: `미수` 구독 주문부터 줄이고, 그래도 모자라면 `결제완료` 구독 주문을 줄인다(환불 발생).
  - 출고 목록·포장 묶음은 `미수` 구독 주문의 행도 보여 준다(POL-022, POL-066). 송장 업로드(POL-024)는 구독 주문의 주문 상태를 바꾸지 않고 배송지 행의 출고 단계만 `발송`으로 바꾼다.
  - 「전체 주문」 탭에도 구독 주문이 나오고 상태 옆에 「구독」 표시를 붙인다(「제안값」, POL-031).
  - 담당자 화면에서 구독 주문은 수정·취소 버튼이 없고 「구독 주문은 관리자에게 변경을 요청해 주세요.」를 보여 준다(POL-020). 시스템은 담당자가 구독 주문을 바꾸는 기능을 **절대** 두어서는 안 된다 (D-109).
- **검증 의사코드**:

  ```js
  function changeSubscription(admin, order, rowChanges, reason) {        // POST /api/admin/orders/{id}/subscription-change
    const r = checkReason(reason, 100, "SUBSCRIPTION_REASON"); if (r.failed) return r;
    if (order.kind !== "구독") return block("NOT_SUBSCRIPTION", { status: 400 });
    if (order.paymentStatus === "가상계좌 입금 대기") return block("SUBSCRIPTION_VACCOUNT_WAIT", { status: 409 });
    if (!["미수", "결제완료"].includes(order.status)) return block("ORDER_STATE_CHANGED", { status: 409 });   // POL-019(#5) · 제외: 취소, 발송·일부 발송·결제대기(구독 주문에 없음)
    const wasPaid = order.status === "결제완료", inc = {};
    for (const c of rowChanges) {
      const row = order.row(c.rowId);
      if (row.invoiceNo) return block("INVOICE_EXISTS", { status: 409 });                              // POL-021
      if (c.qty > row.qty && wasPaid) return block("PAID_SUBSCRIPTION_INCREASE", { status: 409 });
      inc[row.saleId] = (inc[row.saleId] ?? 0) + (c.qty - row.qty);
    }
    for (const id of Object.keys(inc)) if (inc[id] > remaining(id)) return block("OVER_STOCK", { status: 409 });   // POL-014 — 판매별 합계(#3)
    const before = amounts(order);
    order.applyRowQty(rowChanges);
    const b = checkBundles(order); if (b.failed) return b;                                              // POL-060
    recalcAll(order); returnDeposit(tx, order, admin.id);                                               // POL-062·065
    if (totalQty(order) === 0) transition(order, "취소", { cancelReason: "관리자 취소", reason, cancelledBy: admin.id });
    else if (!wasPaid && amounts(order).pay === 0) transition(order, "결제완료", { paidAt: now(), method: "예치금" });   // POL-065(#26)
    if (wasPaid) refundCut(order, before, admin);                                                       // POL-021 — 묶음 결제 부분 취소
    const log = audit("SUBSCRIPTION_CHANGE", { orderId: order.id, rowChanges, reason, by: admin.id });
    if (wasPaid || totalQty(order) === 0) notify("CUT", order, { reason: `관리자 취소: ${reason}`, changeId: log.id });   // POL-040 (D-115)
    else notify("SUBSCRIPTION_CHANGED", order, { changeId: log.id });                                  // 미수 수량 변경(#27) — 키는 처리 기록 ID(#28)
    return ok();
  }
  ```

- **관련 요구사항**: REQ-065, REQ-026, REQ-021
- **관련 화면**: SCR-017, SCR-018, SCR-026, SCR-041, SCR-011, SCR-012
- **관련 테스트**: TC-437, TC-438, TC-439, TC-440, TC-441, TC-442, TC-443, TC-444, TC-448, TC-451, TC-461, TC-462, TC-463

### 2.4 배송

### POL-022 출고 목록·박스 수·출고 마감

- **규칙** (한 문장): 출고 목록에는 **상태가 `결제완료`·`일부 발송`·`발송`인 주문과 구독 주문(`미수`·`결제완료`)의 취소되지 않은 배송지 행**만 1행씩 나오고(D-84), **출고 마감 필터는 결제 완료 시각이 지정한 일시 이하인 행만** 보이며 (D-40), 박스 수는 **1~99 정수, 기본값은 박스 자동 구성(POL-063)의 박스 수**이고(「제안값」 상한 99), 송장번호가 등록되기 전까지 관리자가 고칠 수 있으며 고친 배송지는 「직접 구성」으로 표시된다 (D-18, D-67).
- **적용 시점**: 출고 목록(관리자) `GET /api/logistics/rows`, 박스 수 저장 `PUT /api/logistics/rows/{id}/box-count`
- **위반/실패 시 처리**
  - 박스 수가 범위를 벗어나면 차단한다. 문구: 「박스 수는 1~99 사이 숫자로 입력해 주세요.」
  - 송장번호가 있는 행의 박스 수를 바꾸려 하면 차단한다. 문구: 「송장이 등록된 배송지는 박스 수를 바꿀 수 없습니다.」
  - 박스 수를 자동 구성 값과 다르게 저장하면 그 행에 「직접 구성」 표시를 붙이고, 박스별 품목표(POL-067)는 그 배송지를 합계 1장으로 인쇄한다. 자동 구성 값으로 되돌리면 표시가 사라진다. 배송비는 바뀌지 않는다.
  - 출고 마감 일시가 비어 있으면 결제 완료된 행 전부를 보여 준다. 필터를 켜면 목록 위에 「{출고 마감 일시}까지 결제된 주문 {n}건 · 배송지 {m}곳」을 보여 준다.
- **예외**: 구독 주문 행에는 「구독」 표시를, 미수 구독 행에는 「미수」 표시를 **반드시** 붙인다(색과 글자, D-84). 출고 마감 필터는 일반 주문 행에만 적용하고, 구독 행은 「출고일」 필터(POL-070의 출고일)로 거른다. 정렬에서 결제 순번이 없는 미수 구독 행은 결제 완료 행 뒤에 출고일 → 주문번호 순으로 둔다(「제안값」). 기본 정렬은 결제 순번(POL-029) 오름차순, 같은 주문 안에서는 박스 번호 순이다. 기본 필터는 「출고 대기」(송장번호 없는 행)다. 상품(판매)·그룹·지역·결제 완료일로 거를 수 있다. `결제대기` 주문은 나오지 않는다. 출고 마감 일시는 예를 들어 고기 화요일 출고분이면 「월요일 24:00」, 목요일 출고분이면 「수요일 14:00」(D-65)처럼 관리자가 고르며, 판매의 출고 안내(POL-013)와 맞춰 운영한다. 계란(안성 3PL)·고기용 출고 엑셀을 나눌지는 OI-30이다. 출고 단계 열(`출고 전`·`포장 대기`·`발송`)과 필터가 있고, 고른 행으로 포장 묶음을 만든다(POL-066). 「출고 대기」는 송장번호가 없는 행(출고 단계 `출고 전`·`포장 대기`)이다. 박스 수를 직접 바꾼 행은 감액으로 박스를 다시 구성해도 관리자가 정한 박스 수와 「직접 구성」 표시를 그대로 둔다.
- **검증 의사코드**:

  ```js
  function logisticsRows(filter) {
    return orderRows.find({ orderStatusIn: ["결제완료", "일부 발송", "발송", "미수"], cancelled: false,   // 미수 = 구독 주문(D-84) · 제외: 결제대기(결제 전 출고 안 함), 취소
                            invoiceSet: filter.onlyPending ? false : undefined,
                            paidAtLte: filter.shipCutoff ?? undefined,          // 출고 마감: 일반 행만
                            shipDate: filter.shipDate ?? undefined,              // 출고일: 구독 행만(POL-070)
                            ...filter })
      .sort(byPayNoThenBoxNo);
  }
  function byPayNoThenBoxNo(a, b) {                                              // 미수 구독 행은 결제 완료 행 뒤, 출고일 → 주문번호(「제안값」)
    return (a.paidAt == null) - (b.paidAt == null) || (a.paidAt ?? 0) - (b.paidAt ?? 0)
        || (a.shipDate ?? 0) - (b.shipDate ?? 0) || a.orderNo.localeCompare(b.orderNo) || a.boxNo.localeCompare(b.boxNo);
  }
  function setBoxCount(row, n) {
    if (row.invoiceNo) return block("BOX_LOCKED", { status: 409 });
    if (!Number.isInteger(n) || n < 1 || n > 99) return block("BOX_COUNT");
    return orderRows.update(row.id, { boxCount: n, boxCountManual: n !== row.boxComposition.boxes.length });   // 「직접 구성」
  }
  ```

- **관련 요구사항**: REQ-026, REQ-054, REQ-056
- **관련 화면**: SCR-026, SCR-041
- **관련 테스트**: TC-212, TC-213, TC-214, TC-215, TC-219, TC-294, TC-314, TC-323, TC-324

### POL-023 송장 엑셀 내보내기

- **규칙** (한 문장): 송장 엑셀은 **관리자가 고른 `출고 대기` 배송지 행 1행 = 엑셀 1행**이고, 송장번호 칸은 비우며, 열 구성은 **택배사 업로드 양식을 따른다**(택배사 미정, OI-03).
- **적용 시점**: 출고 목록의 [송장 엑셀 다운로드] `POST /api/logistics/export`, 포장 묶음(SCR-041)의 [송장 엑셀 다운로드] `POST /api/logistics/export`(본문 `{ packingId }`, 그 묶음의 송장 없는 행 전부, POL-066)
- **위반/실패 시 처리**
  - 고른 행이 0개면 버튼이 비활성이다.
  - 고른 행 중 그사이 취소·송장 등록된 행이 있으면 그 행을 빼고 만든 뒤 알린다. 문구: 「취소되었거나 이미 송장이 등록된 {n}건은 빼고 만들었습니다.」
  - 내려받은 시각·사람·포함된 박스 번호를 처리 기록(POL-035)에 남기고, 행마다 `exportedCount`를 1 올린다.
- **예외**
  - 택배사 양식이 정해지기 전 기본 열(「제안값」): `박스 번호`, `받는 분`, `연락처`, `우편번호`, `주소`, `상세주소`, `박스 수`, `품목`, `배송 메시지`, `송장번호`(빈칸). `품목`은 「유정란 12줄, 당근 1박스」 형식이다.
  - 수령인 연락처·주소는 마스킹하지 않은 원문을 넣는다(POL-037 예외).
  - 값이 `=`·`+`·`-`·`@`로 시작하는 칸은 앞에 `'`를 붙여 수식으로 해석되지 않게 한다(엑셀 수식 주입 방지).
  - 파일 이름: `송장_{YYMMDD-HHmm}.xlsx`(포장 묶음에서 받으면 `송장_{묶음 번호}.xlsx`). 같은 행을 다시 내보낼 수 있다.
  - 택배사 파일이 상자당 1행 형식으로 정해지면(OI-03, 11/25 대표 설명) 박스 수만큼 같은 배송지 행을 반복하고 `박스 수` 대신 `박스 순번`을 넣는다. 배송지별 요약 형식(조엘 님 설명)이면 지금 열 그대로다.
- **검증 의사코드**:

  ```js
  const DEFAULT_COLUMNS = ["박스 번호", "받는 분", "연락처", "우편번호", "주소", "상세주소", "박스 수", "품목", "배송 메시지", "송장번호"];   // OI-03 확정 전
  const safeCell = v => /^[=+\-@]/.test(String(v)) ? "'" + v : v;
  function exportInvoices(user, rowIds) {
    if (rowIds.length === 0) return block("EXPORT_EMPTY");
    const rows = orderRows.getMany(rowIds);
    const valid = rows.filter(r => !r.cancelled && !r.invoiceNo);
    const sheet = valid.map(r => courierTemplate(settings.courier ?? DEFAULT_COLUMNS, r).map(safeCell));
    valid.forEach(r => orderRows.increment(r.id, "exportedCount"));
    audit("INVOICE_EXPORT", { by: user.id, boxNos: valid.map(r => r.boxNo) });
    return ok({ file: xlsx(sheet), skipped: rows.length - valid.length });
  }
  ```

- **관련 요구사항**: REQ-027, REQ-056
- **관련 화면**: SCR-026, SCR-041
- **관련 테스트**: TC-216, TC-217, TC-218, TC-219, TC-325

### POL-024 송장번호 업로드·자동 매핑

- **규칙** (한 문장): 택배사 회신 파일(**`.xlsx`·`.xls`·`.csv`, 5MB·2,000행 이하**, 「제안값」)을 올리면 **박스 번호 열과 송장번호 열을 관리자가 고르고**, 박스 번호가 정확히 같은 배송지 행에 송장번호(하이픈 제거 후 숫자 9~14자리, 「제안값」, 택배사 확정 시 조정)를 넣는다.
- **적용 시점**: 출고 목록의 [송장 업로드] `POST /api/logistics/invoices/upload`
- **위반/실패 시 처리**
  - 파일 형식·크기·행 수를 넘으면 전체를 받지 않는다. 문구: 「엑셀(.xlsx, .xls) 또는 CSV 파일, 5MB·2,000행 이하만 올릴 수 있습니다.」
  - 반영한 행은 송장번호가 들어가고 출고 상태가 `발송`이 된다. 주문의 모든 배송지 행에 송장이 있으면 주문 `발송`, 일부면 `일부 발송`(POL-019).
  - 반영하지 않은 행은 엑셀 행 번호와 사유를 보여 준다. 사유 문구: 「박스 번호가 없습니다」, 「등록되지 않은 박스 번호입니다」, 「취소된 배송지입니다」, 「이미 다른 송장번호가 있습니다」, 「송장번호 형식이 맞지 않습니다」, 「파일 안에 같은 박스 번호가 다른 송장번호로 두 번 있습니다」
  - 결과 문구: 「{성공}건 반영, {실패}건 실패」. 업로드한 사람·시각·결과 수를 기록한다(POL-035).
- **예외**: 구독 주문은 송장번호가 들어가도 주문 상태가 바뀌지 않고 배송지 행의 출고 단계만 `발송`이 된다(「제안값」, POL-019·POL-072). 미수 구독 주문의 행도 같은 규칙으로 맞춘다. 이미 같은 송장번호가 들어 있는 행은 실패로 세지 않고 「변경 없음」으로 센다. 고른 열 위치는 다음 업로드의 기본값으로 기억한다. 택배사가 정해지면 열 위치 고정을 검토한다(OI-03).
- **검증 의사코드**:

  ```js
  const normInvoice = s => String(s ?? "").replace(/[\s\-]/g, "");
  function applyInvoices(user, rows, boxCol, invCol) {
    if (rows.length > 2000) return block("UPLOAD_LIMIT");
    const seen = new Map(), res = { ok: 0, same: 0, errors: [] };
    rows.forEach((row, i) => {
      const box = String(row[boxCol] ?? "").trim(), inv = normInvoice(row[invCol]);
      if (!box) return res.errors.push([i + 2, "NO_BOX"]);
      if (!/^\d{9,14}$/.test(inv)) return res.errors.push([i + 2, "BAD_INVOICE"]);
      if (seen.has(box) && seen.get(box) !== inv) return res.errors.push([i + 2, "DUP_IN_FILE"]);
      seen.set(box, inv);
      const r = orderRows.findByBoxNo(box);
      if (!r) return res.errors.push([i + 2, "UNKNOWN_BOX"]);
      if (r.cancelled) return res.errors.push([i + 2, "CANCELLED"]);
      if (r.invoiceNo === inv) return res.same++;
      if (r.invoiceNo) return res.errors.push([i + 2, "ALREADY_SET"]);
      orderRows.update(r.id, { invoiceNo: inv, shippedAt: now(), shipStage: "발송" });
      if (r.orderKind !== "구독") refreshOrderStatus(r.orderId);          // 구독 주문은 주문 상태를 바꾸지 않는다(POL-024 예외, D-84)
      res.ok++;
    });
    audit("INVOICE_UPLOAD", { by: user.id, ok: res.ok, failed: res.errors.length });
    return ok(res);
  }
  ```

- **관련 요구사항**: REQ-028
- **관련 화면**: SCR-027
- **관련 테스트**: TC-220, TC-221, TC-222, TC-223, TC-312

### POL-025 송장번호 수동 수정

- **규칙** (한 문장): 이미 등록된 송장번호는 **관리자가 출고 목록에서 사유(1~100자)를 적어야** 고칠 수 있고, 새 값도 POL-024의 송장번호 형식을 지켜야 한다.
- **적용 시점**: 출고 목록 행의 [송장번호 수정] `PUT /api/logistics/rows/{id}/invoice`
- **위반/실패 시 처리**
  - 사유가 없으면 차단한다. 문구: 「송장번호를 고치는 사유를 적어 주세요.」
  - 형식이 맞지 않으면 차단한다. 문구: 「송장번호 형식이 맞지 않습니다. 숫자 9~14자리입니다.」
  - 변경 전·후 값, 사유, 처리자, 일시를 처리 기록(POL-035)에 남긴다.
- **예외**: 송장번호를 지워 `출고 대기`로 되돌리는 것은 관리자만 할 수 있다(「제안값」). 지운 행이 포장 묶음에 들어 있으면 출고 단계는 `포장 대기`, 아니면 `출고 전`이 되고, 그 묶음이 `완료`였으면 `열림`으로 돌아간다(POL-066). 이때 주문 상태는 POL-019에 따라 `일부 발송` 또는 `결제완료`로 다시 계산한다(상태 재계산이며 표의 전이 제한을 받지 않는다).
- **검증 의사코드**:

  ```js
  function editInvoice(user, row, newInv, reason) {
    const rc = checkReason(reason, 100, "INVOICE_REASON_REQUIRED"); if (rc.failed) return rc;
    const inv = normInvoice(newInv);
    if (inv === "" && user.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    if (inv !== "" && !/^\d{9,14}$/.test(inv)) return block("BAD_INVOICE");
    audit("INVOICE_EDIT", { by: user.id, row: row.id, before: row.invoiceNo, after: inv, reason });
    orderRows.update(row.id, { invoiceNo: inv || null }); refreshOrderStatus(row.orderId);
    return ok();
  }
  ```

- **관련 요구사항**: REQ-028
- **관련 화면**: SCR-026
- **관련 테스트**: TC-224, TC-225

### POL-026 배송 조회 링크

- **규칙** (한 문장): 송장번호가 있는 배송지 행의 [배송 조회]는 운영 설정의 **택배사 조회 URL 틀에서 `{invoice}`를 송장번호로 바꾼 주소**를 새 창으로 연다 (REQ-029, 택배사 미정, OI-03).
- **적용 시점**: 담당자 주문 상세의 배송지 행, 관리자 주문 상세
- **위반/실패 시 처리**
  - 조회 URL 틀이 설정되지 않았으면 [배송 조회] 버튼을 숨기고 송장번호와 [송장번호 복사]만 보여 준다.
  - 송장번호가 없는 행은 「출고 준비 중」을 보여 준다.
- **예외**: 링크는 `target="_blank" rel="noopener noreferrer"`로 연다. URL 틀은 `https://`로 시작하고 `{invoice}`를 꼭 1번 포함해야 저장된다(POL-034).
- **검증 의사코드**:

  ```js
  function trackingUrl(invoiceNo) {
    const t = settings.trackingUrlTemplate;
    if (!invoiceNo) return { label: "출고 준비 중" };
    if (!t) return { invoiceNo, url: null };
    return { invoiceNo, url: t.replace("{invoice}", encodeURIComponent(invoiceNo)) };
  }
  ```

- **관련 요구사항**: REQ-029
- **관련 화면**: SCR-012, SCR-018, SCR-025
- **관련 테스트**: TC-226, TC-227

### POL-066 포장 묶음·포장 리스트

- **규칙** (한 문장): 관리자는 출고 목록에서 **`결제완료`·`일부 발송` 주문과 구독 주문(`미수`·`결제완료`, D-84) 중 송장이 없고 다른 열린 묶음에 들지 않은 배송지 행**을 골라 **출고일(필수, 오늘이나 그 뒤)**을 정해 **포장 묶음**(번호 `PK-{출고일 YYMMDD}-{NN}`, 그 출고일의 순번 01부터)을 만들고, 묶은 행의 출고 단계는 `포장 대기`가 되며, 묶음에서 **포장 리스트 엑셀**·박스별 품목표(POL-067)·송장 엑셀(POL-023)을 받고, 묶음에 남은 행이 모두 송장 등록되면 묶음은 `완료`가 된다 (D-65, D-67).
- **적용 시점**: 출고 목록(SCR-026)의 [포장 대기로 묶기] `POST /api/logistics/packings`, 포장 묶음(SCR-041)의 [포장 리스트 받기] `GET /api/logistics/packings/{id}/packing-list.xlsx`, [묶음에서 빼기] `DELETE /api/logistics/packings/{id}/rows/{rowId}`, 관리자 취소(POL-021)·부족 처리(POL-016)·송장 업로드(POL-024) 반영
- **위반/실패 시 처리**
  - 고른 행이 0개면 [포장 대기로 묶기]가 비활성이다.
  - 출고일이 비었거나 오늘보다 앞이면 차단한다. HTTP 400 `PACKING_DATE`, 문구: 「출고일을 확인해 주세요. 오늘이나 그 뒤 날짜여야 합니다.」
  - 고른 행 중 다른 열린 묶음에 든 행이 있으면 묶음을 만들지 않는다. HTTP 409 `PACKING_ROW_TAKEN`, 문구: 「이미 다른 포장 묶음에 들어 있는 배송지가 있습니다: {박스 번호} ({묶음 번호})」 (화면은 그런 행의 체크 칸을 비활성으로 두고 묶음 번호를 보여 준다)
  - 고른 사이 취소되었거나 송장이 등록된 행은 빼고 만든 뒤 알린다. 문구: 「취소되었거나 이미 송장이 등록된 {n}건은 빼고 묶었습니다.」 빼고 나니 남는 행이 없으면 묶음을 만들지 않는다. HTTP 409 `PACKING_NOTHING_LEFT`, 문구: 「고른 배송지가 모두 취소되었거나 이미 송장이 등록되어 묶을 배송지가 없습니다.」
  - 성공 문구(토스트): 「포장 묶음 {묶음 번호}을(를) 만들었습니다. 배송지 {m}곳」 → 포장 묶음 화면(SCR-041)으로 간다.
  - 묶은 뒤 관리자 취소·부족 처리·구독 수량 변경(POL-072)으로 수량이 바뀐 행이 있으면 묶음 화면 위에 경고한다. 문구: 「묶은 뒤 바뀐 배송지가 {n}곳 있습니다. 포장 리스트와 박스별 품목표를 다시 받아 주세요.」 `{n}`은 수량이 바뀌었거나(구독 주문의 늘리기 포함, spec-review 2026-12-03 #29) 박스 수를 직접 바꾼(POL-022) 행 수이며, 마지막 변경 뒤 포장 리스트와 박스별 품목표(인쇄 또는 엑셀)를 모두 다시 받으면 경고가 사라진다. 통째로 취소된 행은 `{n}`에 넣지 않고 묶음에서 자동으로 빠져 「취소되어 빠짐」 표시로 남는다. 남은 행이 0곳이 되면(빼기·취소) 묶음은 `완료`가 되고 「남은 배송지가 없습니다.」를 보여 준다.
  - [묶음에서 빼기]는 확인 창을 거친다. 문구: 「{박스 번호}을(를) 이 묶음에서 뺍니다. 출고 단계가 「출고 전」으로 돌아갑니다.」 [빼기] [취소]. 송장이 등록된 행은 뺄 수 없다. HTTP 409, 문구: 「송장이 등록된 배송지는 뺄 수 없습니다.」
- **예외**
  - **출고 단계**(`출고 전` · `포장 대기` · `발송`)는 배송지 행에 붙는 표시이며 주문 상태(POL-019)가 아니다. 송장이 등록되면 `발송`이다. 담당자 화면에는 보이지 않는다(「제안값」). 예외: 구독 주문은 결제와 상관없이 출고되므로(D-84) 담당자의 묶음 결제 화면(SCR-048, POL-071)은 주문마다 출고 단계를 보여 준다(「제안값」, spec-review 2026-12-03 #18).
  - **포장 리스트 엑셀** 열(「제안값」 — 와일드오차드 현행 양식을 받으면 바꾼다, OI-30): `출고일` · `묶음 번호` · `카테고리` · `상품명` · `판매 단위` · `수량 합계` · `포장 중량 합계(kg)`(`무게` 상품만, kg 표기는 POL-063 — 정수면 소수점 없이) · `배송지 수`. 1행 = 상품(판매) 1개, 카테고리 순서(POL-048) → 상품명 순. 맨 아래 `합계` 행은 `상품명` 칸 「합계」, `배송지 수` 칸에 묶음의 배송지 수, `수량 합계` 칸에 「박스 {n}개」(총 박스 수)다. 냉동고에서 꺼낼 양을 보는 표이며 재고 현황이 아니다. 파일 이름: `포장리스트_{묶음 번호}.xlsx`.
  - 묶음 번호는 다시 쓰지 않는다. 출고일은 묶음의 이름표이며 출고 마감 필터(POL-022)와 따로다. 예: 목요일 출고 고기는 출고 마감 필터 「수요일 14:00」(D-65)로 거른 뒤 출고일 목요일로 묶는다.
  - 한 주문의 배송지 행을 여러 묶음에 나눠 넣을 수 있다.
  - 묶음 만들기·빼기·엑셀 다운로드는 처리 기록(POL-035)에 남는다. 엑셀 칸은 POL-023의 수식 주입 방지(`safeCell`)를 따른다.
  - 묶음 목록은 출고 목록의 [포장 묶음] 탭에 `열림`(최근 출고일 순)·`완료`로 나눠 보인다.
- **검증 의사코드**:

  ```js
  function createPacking(user, rowIds, shipDate) {
    if (rowIds.length === 0) return block("PACKING_EMPTY");
    if (!shipDate || shipDate < today()) return block("PACKING_DATE", { status: 400 });
    return tx(t => {
      const rows = t.lockOrderRows(rowIds);
      const taken = rows.find(r => r.packingId && packings.get(r.packingId).status === "열림");
      if (taken) return block("PACKING_ROW_TAKEN", { status: 409, boxNo: taken.boxNo, packingNo: packings.get(taken.packingId).no });
      const valid = rows.filter(r => !r.cancelled && !r.invoiceNo && ["결제완료", "일부 발송", "미수"].includes(r.orderStatus));   // 미수 = 구독(D-84) · 제외: 결제대기, 발송(송장 있음), 취소
      const seq = t.incrementDailySeq(`PK${formatKst(shipDate, "YYMMDD")}`);
      const pk = packings.create({ no: `PK-${formatKst(shipDate, "YYMMDD")}-${String(seq).padStart(2, "0")}`, shipDate, status: "열림", by: user.id }, t);
      valid.forEach(r => orderRows.update(r.id, { packingId: pk.id, shipStage: "포장 대기" }, t));
      audit("PACKING_CREATE", { by: user.id, packing: pk.no, boxNos: valid.map(r => r.boxNo) });
      return ok({ packing: pk, skipped: rows.length - valid.length });
    });
  }
  function packingList(pk) {
    const rows = orderRows.find({ packingId: pk.id, cancelled: false });
    return groupBy(rows.flatMap(r => r.cells.filter(c => c.qty > 0)), c => c.saleId).map(cells => ({
      category: cells[0].categoryName, product: cells[0].productName, unit: cells[0].unit, qty: sum(cells.map(c => c.qty)),
      kg: cells[0].packing === "무게" ? round1(sum(cells.map(c => c.qty * c.weightG)) / 1000) : "", dests: new Set(cells.map(c => c.rowId)).size }));
  }
  function onInvoiceSet(row) { const pk = packings.get(row.packingId); if (pk && orderRows.find({ packingId: pk.id, cancelled: false, invoiceNo: null }).length === 0) packings.update(pk.id, { status: "완료" }); }
  ```

- **관련 요구사항**: REQ-056, REQ-026
- **관련 화면**: SCR-026, SCR-041
- **관련 테스트**: TC-307, TC-308, TC-309, TC-310, TC-311, TC-312, TC-325, TC-331, TC-463

### POL-067 박스별 품목표

- **규칙** (한 문장): 포장 묶음의 박스별 품목표는 **박스 1개 = 인쇄 1장 = 엑셀 1행**이고, 각 박스에 **묶음 번호 · 박스 번호 · 박스 순번({b}/{그 배송지 박스 수}) · 받는 분 · 연락처(가운데 마스킹) · 우편번호·주소·상세주소 · 배송 메시지 · 담긴 품목과 수량 · 박스 무게(`무게` 박스만)**를 넣으며, 관리자가 박스 수를 직접 바꾼 배송지(POL-022 「직접 구성」)는 박스 구성 대신 **배송지 품목 합계 1장**에 「박스 {n}개 — 직접 구성」을 표시한다 (D-67).
- **적용 시점**: 포장 묶음(SCR-041)의 [박스별 품목표 인쇄] → SCR-042(`/logistics/packings/{id}/labels`, 데이터 `GET /api/logistics/packings/{id}/labels`, 브라우저 인쇄·PDF 저장), [박스별 품목표 엑셀] `GET /api/logistics/packings/{id}/box-labels.xlsx`
- **위반/실패 시 처리**
  - 묶음에 남은 행이 0개면 두 버튼이 비활성이다.
  - 품목 표기: 「{상품명} {수량}{단위}」를 「, 」로 잇는다(예: 「흑돈 삼겹살 20팩, 육우 불고기 4팩」). 박스 무게는 「{w}kg」(kg 표기는 POL-063 — 소수 첫째 자리, 정수면 소수점 없이).
  - 배송 메시지가 없으면 그 칸은 「—」이다.
  - 박스 구성 기준(POL-063)이 제출 뒤 바뀌어 다시 구성된 행(감액)은 지금 구성을 쓴다.
- **예외**
  - 인쇄 배치는 A4 한 장에 박스 2개(위·아래), 사이에 자르는 점선(「제안값」). 정렬은 결제 순번 → 박스 번호 → 박스 순번이다. 결제 순번이 없는 미수 구독 행은 POL-022처럼 결제 완료 행 뒤에 출고일 → 주문번호 순으로 둔다(「제안값」).
  - 연락처는 POL-037대로 가운데를 가린다(상자 안에 넣는 종이이기 때문). 택배사에 보내는 송장 엑셀(POL-023)은 원문이다.
  - 엑셀 열: `묶음 번호` · `박스 번호` · `박스 순번` · `받는 분` · `연락처` · `우편번호` · `주소` · `상세주소` · `배송 메시지` · `품목` · `박스 무게(kg)`. 파일 이름: `박스별품목표_{묶음 번호}.xlsx`. 수식 주입 방지(`safeCell`)를 따른다.
  - 박스 번호(`{주문번호}-{NN}`)는 배송지 행 번호다(POL-018). 한 배송지의 여러 박스는 박스 순번으로 나눈다.
  - 엑셀 다운로드와 SCR-042의 [인쇄] 누름은 처리 기록(POL-035)에 남는다(브라우저 인쇄 완료는 알 수 없어 누른 시점에 남긴다). 박스별 요약 문서(박스 수만 모은 표)는 박스별 품목표 엑셀로 대신한다(「제안값」).
- **검증 의사코드**:

  ```js
  function boxLabels(pk) {
    const rows = orderRows.find({ packingId: pk.id, cancelled: false }).sort(byPayNoThenBoxNo);
    return rows.flatMap(r => {
      const base = { packingNo: pk.no, boxNo: r.boxNo, name: r.name, contact: maskContact(r.contact), zip: r.zip,
                     address: r.address, addressDetail: r.addressDetail, message: r.deliveryMessage || "—" };
      if (r.boxCountManual) return [{ ...base, seq: `1/1`, items: itemsText(r.cells), note: `박스 ${r.boxCount}개 — 직접 구성` }];
      const { boxes } = r.boxComposition;                                       // POL-063 (제출·감액 때 저장)
      return boxes.map((b, i) => ({ ...base, seq: `${i + 1}/${boxes.length}`, items: itemsText(b.items), kg: b.kind === "무게" ? round1(b.g / 1000) : "" }));
    });
  }
  ```

- **관련 요구사항**: REQ-057
- **관련 화면**: SCR-041, SCR-042
- **관련 테스트**: TC-313, TC-314, TC-315

## 3. 결제/과금 정책

> 결제는 **토스페이먼츠 선결제(카드 + 일반 가상계좌)**만 받는다. 법인 통장으로 직접 입금받지 않으므로 은행 입금내역 대조·관리자 수동 확인은 없다 (D-32). 주문하는 순간 재고를 잡고, 결제가 완료된 주문만 출고한다(D-34). 결제 기한은 주문 접수 후 24시간이다(D-33). 결제자는 제한하지 않는다(D-41). 고정 가상계좌(그룹 전용 계좌)·에스크로는 1차에 쓰지 않는다(D-32, OI-23). 카드 수수료 부담(OI-22)·현금영수증 명의(OI-24)는 미결이다. 토스 시크릿 키는 서버 환경 변수로만 두고 브라우저에는 클라이언트 키만 내보낸다(NFR-006).

### POL-027 결제 안내·결제수단 선택

- **규칙** (한 문장): 주문 제출 직후의 결제 화면과 `결제대기` 주문 상세에 **결제할 금액·결제 기한·결제수단 버튼([카드로 결제]·[가상계좌로 결제])**을 보여 주고, 가상계좌를 받은 뒤에는 **은행·계좌번호·입금하실 금액·입금 기한**을 보여 주며, 결제는 주문한 담당자 본인이 아니어도 된다 (D-32, D-41).
- **적용 시점**: 주문 완료·결제 화면, 담당자 주문 상세(REQ-019), `GET /api/orders/{id}/payment`
- **위반/실패 시 처리**: 차단할 입력이 없다. 화면 문구는 아래와 같다.
  - 진행 표시 `결제 전`
    - 금액 구성 줄(POL-062) 뒤에 「결제하실 금액 {결제 금액}원」(크게). 결제 안내(진행 표시 `결제 전`·`가상계좌 입금 대기` 모두)에서는 금액 구성의 마지막 줄(「합계 금액」 또는 「결제할 금액」 중 결제 금액과 같은 줄)을 생략하고 「결제하실 금액」·「입금하실 금액」 줄이 대신한다.
    - 「{결제 기한}까지 결제해 주세요. 지나면 주문이 자동으로 취소됩니다.」
    - 「카드나 가상계좌로 결제할 수 있습니다. 담당자 본인이 아니어도(교회·구역 카드, 회계 담당 입금) 결제할 수 있습니다.」
    - 버튼 [카드로 결제] [가상계좌로 결제]. 그룹 예치금 잔액이 0원보다 크면 [예치금으로 결제]와 「예치금 잔액 {잔액}원」도 **반드시** 보인다(POL-065, D-85).
  - 진행 표시 `가상계좌 입금 대기`
    - 「입금하실 금액 {결제 금액}원」 (예치금을 쓴 주문이면 아래에 「예치금 {e}원을 빼고 남은 금액입니다.」)
    - 「{은행} {계좌번호}」 [계좌번호 복사]
    - 「{결제 기한}까지 입금해 주세요. 지나면 이 계좌로 입금할 수 없고 주문이 자동 취소됩니다.」
    - 「금액이 정확히 같아야 입금됩니다. 입금하는 사람 이름은 상관없습니다.」
  - 복사 버튼을 누르면 「복사되었습니다」를 보여 준다.
  - 결제 금액이 0원인 주문(예치금으로 전액, POL-065)은 결제 안내 대신 「예치금으로 결제가 끝났습니다. 남은 예치금 {잔액}원」을 보여 준다.
  - `결제완료` 이후 주문 상세에는 결제 안내 대신 「결제 완료 {결제 완료 시각} · {결제수단} {금액}원」을 보여 준다. `{금액}`은 결제 금액이며, 결제수단 `예치금` 주문은 예치금 사용액을 쓴다(「… · 예치금 56,430원」).
- **예외**: 금액이 바뀌면(POL-016, POL-020, POL-021) 안내 금액도 바뀐다. 가상계좌를 받은 주문의 금액이 바뀌면 발급을 취소하고 `결제 전` 안내로 돌아간다(POL-042). 결제 기한은 그대로다. 결제 화면은 같은 그룹 담당자 누구나 열 수 있다(POL-039). 결제 기한이 지난 주문에는 결제 버튼을 보이지 않는다.
- **검증 의사코드**:

  ```js
  function paymentView(order) {
    if (order.status !== "결제대기") return { done: order.status !== "취소", paidAt: order.paidAt, method: order.method, amount: order.paidAmount };
    const base = { breakdown: amounts(order), amount: payAmount(order), deadline: order.deadlineAt, canPay: now() < order.deadlineAt };   // POL-062
    if (order.paymentStatus === "가상계좌 입금 대기") {
      const va = order.virtualAccount;
      return { ...base, step: "가상계좌 입금 대기", bank: va.bankName, accountNumber: va.accountNumber };
    }
    return { ...base, step: "결제 전", methods: ["카드", "가상계좌"] };
  }
  ```

- **관련 요구사항**: REQ-022
- **관련 화면**: SCR-010, SCR-012, SCR-018
- **관련 테스트**: TC-154, TC-156, TC-164, TC-165, TC-177, TC-196, TC-286, TC-301, TC-302

### POL-028 결제 기한·자동 취소

- **규칙** (한 문장): **결제 기한 = 주문 접수 시각 + 24시간**(D-33, 운영 설정값)이고, 결제 기한이 지난 `결제대기` 주문은 1분마다 도는 자동 취소 작업이 **기한 후 5분 안에 토스 결제 상태를 조회해 결제되지 않았으면** 취소(사유 `기한 초과 자동 취소`)해 확보 수량을 돌려놓는다(「제안값」 1분 주기·5분 이내).
- **적용 시점**: 주문 접수(기한 계산·저장), 자동 취소 작업, 운영 설정 변경(POL-034)
- **위반/실패 시 처리**
  - 자동 취소된 주문의 담당자 주문 상세 문구: 「결제 기한({결제 기한})까지 결제되지 않아 자동 취소되었습니다. 필요하면 다시 주문해 주세요.」 관리자 주문 상세(SCR-018) 문구: 「결제 기한({결제 기한})까지 결제되지 않아 자동 취소됨」 (D-104 — 디자인 규칙 R9)
  - 주문자에게 텔레그램 「자동 취소」 알림을 보낸다(POL-040).
  - 예치금을 쓴 주문이면 사용액 전부를 예치금으로 돌려준다(POL-065, 처리자 `system`).
  - 취소 직전 조회 결과가 결제 완료면 취소하지 않고 결제 완료로 반영한다(POL-029).
  - 토스 조회가 실패하면 그 주문은 이번 주기에 취소하지 않고 다음 주기에 다시 조회한다. **3번 연속** 실패하면 취소하고(「제안값」), 뒤늦게 결제 완료가 확인되면 POL-030으로 환불한다. 조회 실패는 처리 기록에 남긴다.
  - 토스 결제를 시도한 적이 없는 주문(토스 주문 ID 없음)은 조회 없이 취소한다.
- **예외**
  - 구독 주문(`미수`, POL-070)은 결제 기한이 없다. 시스템은 구독 주문을 기한 초과로 **절대** 자동 취소해서는 안 되고, 기한 임박 알림도 보내지 않는다 (D-84 ⑤ — D-33의 예외).
  - 기한 값을 바꾸면 **바꾼 뒤 접수된 주문부터** 적용한다. 이미 접수된 주문의 기한은 그대로다.
  - 부분 취소·부족 처리로 금액이 바뀌어도 기한은 그대로다.
  - 가상계좌 입금 기한은 그 주문의 결제 기한과 같다(POL-042). 그래서 기한 뒤에는 은행에서 입금이 되지 않으며, 자동 취소 때 가상계좌를 따로 취소하지 않는다.
  - 카드 결제창을 열었다가 끝내지 않은 주문도 결제 기한까지 수량을 잡고 있다. 시스템은 이 수량을 결제 기한보다 먼저 풀어서는 **절대** 안 된다 (D-102).
  - 결제 기한 6시간 전 알림은 POL-040이다.
  - 담당자 화면(SCR-010 주문 완료·SCR-011 내 주문·SCR-012 주문 상세)은 결제 기한까지 **6시간 이하** 남은 `결제대기` 주문의 결제 기한 표시에 빨간 「기한 임박」 배지를 **반드시** 붙여야 한다. 기준은 관리자 주문 현황(POL-031)과 같다 (D-113 — 디자인 규칙 R7). 화면을 열어 둔 동안 시스템은 남은 시간과 배지를 1분마다 **반드시** 다시 계산해야 한다. 결제 기한이 지나면(자동 취소 전) 배지를 떼고 각 화면의 기한 지남 문구(SCR-010 「결제 기한이 지난 주문입니다.」, SCR-012 「결제 기한이 지났습니다.」)만 보인다 (D-117).
- **검증 의사코드**:

  ```js
  const deadlineOf = (createdAt) => createdAt + hours(settings.paymentDeadlineHours ?? 24);   // 접수 시 저장
  async function autoCancelJob() {                      // 1분마다
    for (const o of orders.find({ status: "결제대기", deadlineAtLt: now() })) {
      if (o.tossOrderIds.length > 0) {
        const r = await toss.getPaymentByOrderId(o.lastTossOrderId);
        if (r.failed) { o.lookupFails += 1; audit("AUTO_CANCEL_LOOKUP_FAIL", { order: o.id }); if (o.lookupFails < 3) continue; }
        else if (r.status === "DONE") { applyPayment(o, r); continue; }      // POL-029
      }
      transition(o, "취소", { cancelReason: "기한 초과 자동 취소", cancelledAt: now() });   // 남은 수량은 POL-014 식으로 즉시 복원
      returnDeposit(tx, o, "system");                                                         // POL-065
      notify("AUTO_CANCEL", o, { deadline: o.deadlineAt });
    }
  }
  ```

- **관련 요구사항**: REQ-023
- **관련 화면**: SCR-010, SCR-012, SCR-018, SCR-025
- **관련 테스트**: TC-174, TC-175, TC-176, TC-178, TC-230, TC-304, TC-473, TC-474

### POL-029 결제 완료 처리·결제 순번

- **규칙** (한 문장): 주문은 **카드 승인 API가 성공했거나, 가상계좌 입금 웹훅을 받아 토스 결제 조회 API로 상태가 결제 완료이고 금액이 결제 금액(POL-062, 주문 금액 − 예치금 사용액)과 같음을 다시 확인했을 때만** `결제완료`가 되고, **같은 결제의 같은 상태 알림은 한 번만 반영**하며, **결제 순번은 결제 완료 시각 오름차순(같으면 주문번호 오름차순)**이다 (D-32, D-34, D-40).
- **적용 시점**: 카드 승인(POL-041), 토스 웹훅 `POST /api/payments/webhook`, 관리자 주문 상세의 [결제 상태 확인] `POST /api/admin/orders/{id}/payment-sync`, 자동 취소 직전 조회(POL-028), 주문 현황·출고 목록 정렬, 부족 처리(POL-016)
- **위반/실패 시 처리**
  - 웹훅은 받은 내용을 저장한 뒤 **10초 안에 HTTP 200**으로 응답하고, 반영은 그 뒤 작업으로 한다. 저장에 실패해 200을 못 주면 토스가 다시 보낸다.
  - 반영 전 토스 결제 조회 API로 상태와 금액을 다시 확인한다. 웹훅 본문만 믿고 바꾸지 않는다.
  - 조회한 금액이 결제 금액과 다르면 `결제완료`로 바꾸지 않고 처리 기록에 남기며, 관리자 주문 상세·주문 현황(해당 행·환불 탭)에 경고를 보여 준다. 문구: 「토스 결제 금액이 결제할 금액과 다릅니다. 토스 관리자 화면에서 확인해 주세요. (토스 {토스 결제 금액}원 · 결제할 금액 {결제 금액}원)」
  - 주문 ID가 시스템에 없거나 이미 같은 상태로 반영된 알림이면 바꾸지 않는다(처리 기록만).
  - 주문이 이미 `취소`면 POL-030으로 처리한다.
  - [결제 상태 확인] 결과 문구: 바뀐 게 있으면 「토스 결제 상태: {토스 상태}. 결제 완료를 반영했습니다.」, 없으면 「토스 결제 상태: {토스 상태}. 바뀐 것이 없습니다.」, 조회 실패면 「토스에서 결제 상태를 가져오지 못했습니다: {토스 오류 메시지}」
  - `결제완료`가 되면 주문자에게 텔레그램 「결제 완료」 알림을 보낸다(POL-040).
- **예외**
  - 구독 묶음 결제(POL-071)는 결제 1건이 확인되면 연결된 주문을 모두 같은 결제 완료 시각으로 `결제완료`로 바꾼다. 토스 금액 대조는 묶음 결제 금액으로 한다. 예치금으로 결제할 금액이 0원이 된 주문은 토스 확인 없이 `결제완료`(결제수단 `예치금`)가 된다(POL-065).
  - 결제 완료 시각은 토스가 돌려준 승인 시각(카드)·입금 완료 시각(가상계좌)이다. 결제 순번은 저장하지 않고 정렬할 때 계산한다. 시스템은 결제 순번을 **지금 조회 범위(필터 결과 전체 — 페이지가 아님) 안의** `결제완료`·`일부 발송`·`발송` 주문에만 결제 완료 시각 오름차순(같으면 주문번호 오름차순)으로 1부터 **반드시** 매겨야 한다. `결제대기`·`미수`·`취소` 주문은 순번 자리에 「—」를 보이고 번호를 세지 않는다. 엑셀(POL-058)도 같은 범위로 매긴다 (D-100). 관리자 주문 상세(SCR-018)·출고 목록(SCR-026)·박스별 품목표의 결제 순번은 필터와 관계없이 **전체 주문**을 범위로 매긴 번호이고, 출고 목록 정렬은 결제 완료 시각 순(`paymentSeq`)이다. 엑셀에서 번호가 없는 주문의 칸은 「—」다 (D-116).
  - 결제 금액이 0원인 주문(결제수단 `예치금`)은 토스를 거치지 않고 제출 때 바로 `결제완료`가 된다(POL-065). 결제 완료 시각은 제출 시각이다.
  - 관리자가 결제를 손으로 완료 처리하는 기능은 없다(시스템 밖 입금이 없음, D-32). 토스 관리자 화면에서 결제가 확인되는데 시스템에 반영되지 않았으면 [결제 상태 확인]을 누른다.
  - 웹훅 진위는 결제 조회 재확인으로 보장한다. 가상계좌 웹훅의 비밀 값을 발급 때 받은 값과 대조하는 방법을 함께 써도 된다(구현 선택).
  - 결제 시 `결제대기` 주문의 결제 기한이 지났더라도 아직 취소 전이면 결제 완료로 반영한다(수량이 잡혀 있다).
- **검증 의사코드**:

  ```js
  function onTossWebhook(req) {                         // 10초 안에 200
    webhookInbox.insert({ body: req.body, receivedAt: now() });
    queue.push("applyWebhook", req.body);
    return http200();
  }
  async function applyWebhook(body) {
    const orderNo = orderIdToOrderNo(body.data?.orderId ?? body.orderId);   // POL-018
    const order = orderNo && orders.findByNo(orderNo);
    if (!order) return audit("WEBHOOK_UNKNOWN_ORDER", { body });
    const p = await toss.getPaymentByOrderId(body.data?.orderId ?? body.orderId);   // 재확인
    if (p.failed) return queue.retryLater("applyWebhook", body);
    return applyPayment(order, p);
  }
  function applyPayment(order, p) {
    const key = `${p.paymentKey}:${p.status}`;
    if (paymentEvents.exists(key)) return ok("same");     // 멱등
    paymentEvents.insert(key);
    if (p.status !== "DONE") return ok("not-done");
    if (p.totalAmount !== payAmount(order)) { audit("PAYMENT_AMOUNT_MISMATCH", { order: order.id, paid: p.totalAmount }); return warn("PAYMENT_AMOUNT_MISMATCH"); }
    if (order.status === "취소") return handlePaidAfterCancel(order, p);   // POL-030
    const r = transition(order, "결제완료", { paymentKey: p.paymentKey, method: p.method === "카드" ? "카드" : "가상계좌",
                                              paidAt: p.approvedAt, paidAmount: p.totalAmount });
    if (!r.failed) notify("PAID", order, { amount: p.totalAmount, method: order.method });
    return r;
  }
  const paymentSeq = (a, b) => a.paidAt - b.paidAt || a.orderNo.localeCompare(b.orderNo);   // 결제 순번 정렬
  const SEQ_STATES = ["결제완료", "일부 발송", "발송"];   // 결제 순번 대상(D-100) · 제외: 결제대기·미수(결제 전), 취소
  function numberPaymentSeq(rows) {                       // rows = 지금 조회 범위(필터 결과 전체)
    const seq = new Map();
    rows.filter(o => SEQ_STATES.includes(o.status)).sort(paymentSeq).forEach((o, i) => seq.set(o.id, i + 1));
    return rows.map(o => ({ ...o, paymentSeqNo: seq.get(o.id) ?? "—" }));
  }
  ```

- **관련 요구사항**: REQ-024, NFR-009
- **관련 화면**: SCR-012, SCR-017, SCR-018, SCR-026
- **관련 테스트**: TC-155, TC-161, TC-169, TC-170, TC-171, TC-172, TC-173, TC-174, TC-180, TC-181, TC-191, TC-459, TC-470

### POL-030 기한 후 결제 처리

- **규칙** (한 문장): 이미 `취소`된 주문에 결제 완료가 확인되면(웹훅·조회) **주문을 되살리지 않고** 결제 금액 전부를 환불한다 — **카드는 즉시 토스 결제 취소, 가상계좌는 `환불대기`(환불 계좌 필요)**로 기록한다 (D-33).
- **적용 시점**: POL-029의 반영 단계, 관리자 [결제 상태 확인]
- **위반/실패 시 처리**
  - 환불 기록 사유는 「취소된 주문의 결제」다. 처리 기록에 남긴다.
  - 관리자 주문 상세·주문 현황(해당 행·환불 탭)에 표시: 「취소된 주문에 결제가 들어와 환불 대상으로 기록했습니다.」
  - 담당자 주문 상세 문구: 「주문이 취소된 뒤 결제가 확인되어 {금액}원을 환불합니다.」 가상계좌면 「환불 받을 계좌를 관리자에게 알려 주세요.」를 이어 붙인다.
  - 카드 취소가 실패하면 `환불 실패`로 두고 POL-021의 [다시 시도]·[직접 환불로 처리]로 마무리한다.
- **예외**: 일반 가상계좌는 입금 기한(= 결제 기한) 뒤에는 입금이 막히므로, 이 경우는 자동 취소 작업의 조회와 웹훅이 엇갈리는 짧은 순간이나 조회 3회 실패 뒤 취소(POL-028)에서만 생긴다. 수량을 다시 잡거나 일부만 되살리지 않는다(「제안값」). 담당자가 필요하면 새로 주문한다.
- **검증 의사코드**:

  ```js
  function handlePaidAfterCancel(order, p) {
    orders.update(order.id, { paymentKey: p.paymentKey, method: p.method === "카드" ? "카드" : "가상계좌", paidAmount: p.totalAmount });
    audit("PAID_AFTER_CANCEL", { order: order.id, amount: p.totalAmount });
    return refundFor(order, p.totalAmount, "취소된 주문의 결제");      // POL-021 — 카드 즉시 취소, 가상계좌 환불대기
  }
  ```

- **관련 요구사항**: REQ-023, REQ-024
- **관련 화면**: SCR-012, SCR-018, SCR-017
- **관련 테스트**: TC-179

### POL-031 주문 현황 결제대기·환불 탭

- **규칙** (한 문장): 결제대기부터 결제완료·발송·취소·환불까지 **주문은 관리자 주문 현황(SCR-017) 하나에서** 보고, 주문 현황은 **탭 「전체 주문」(상태·환불 상태 필터) · 「구독 주문」(POL-072) · 「환불 대기」(생성 이른 순) · 「환불 실패」(생성 이른 순)**로 나누며(별도 결제·환불 현황 메뉴 없음, D-80), 환불 탭마다 건수와 금액 합계를 보여 주고 목록에서 바로 처리하며, 결제 기한까지 **6시간 이하** 남은 `결제대기` 주문에 「기한 임박」 표시를 붙인다(「제안값」 6시간·탭 이름) (D-75, D-80). 환불 탭의 `환불 금액`은 PG 몫이고, 방법 `예치금 반환` 환불 기록은 바로 `환불완료`라 환불 탭에 나오지 않는다.
- **적용 시점**: 관리자 주문 현황 `GET /api/admin/orders?tab=all|subscription|refund-waiting|refund-failed`(전체 주문은 상태 `결제대기` 필터·기한 임박 표시), 탭별 [엑셀 다운로드], 환불 탭 행별 [환불 계좌 입력]·[환불 요청]·[다시 시도]·[직접 환불로 처리](POL-021)
- **위반/실패 시 처리**: 차단 대상이 없다. 환불 탭에 건이 없으면 「처리할 건이 없습니다.」를 보여 준다. 금액 불일치 경고(POL-029)·취소된 주문의 결제(POL-030)가 있는 행은 「확인 필요」 표시를 붙인다.
- **예외**
  - **「전체 주문」 탭**: 상태 필터 `결제대기`·`미수`·`결제완료`·`일부 발송`·`발송`·`취소`(구독 주문은 상태 옆에 「구독」 표시, 「제안값」), 환불 상태 필터 `환불대기`·`환불 실패`·`환불완료`, 그룹·지역·접수일로 거른다. 목록 열은 주문번호 · 그룹 · 주문자 · 상태(결제대기는 진행 표시 `결제 전`/`가상계좌 입금 대기` 함께) · 금액(합계 금액, 예치금을 썼으면 아래 작게 결제할 금액) · 결제 시각(결제 전이면 「기한 {결제 기한}」과 남은 시간) 중심이다. 상태를 `결제대기`로 거르면 결제 기한 이른 순이다. 「기한 임박」은 색과 글자로 함께 표시한다. 엑셀은 POL-058이다.
  - **「환불 대기」·「환불 실패」 탭**: 탭 이름 옆에 건수(「환불 대기 {n}」), 목록 머리 줄 왼쪽에 「{n}건 · 합계 {금액}원」. 그룹·지역과 주문번호·주문자 검색으로 거른다. 열: 주문번호 · 그룹 · 결제수단 · 환불 금액 · 취소일 · 사유 · (환불 실패 탭만) 실패 사유 · 행 버튼. 행을 누르면 주문 상세(SCR-018)로 간다. 대시보드 카드(POL-053)는 해당 탭을 연 주문 현황으로 온다.
  - 엑셀 — 환불 탭: `GET /api/admin/orders.xlsx?tab=refund-waiting|refund-failed`, 파일 이름 `주문현황_{환불대기|환불실패}_{YYMMDD}-{HHmm}.xlsx`(「제안값」). 열: `주문번호`, `그룹`, `결제수단`, `환불 금액`, `취소일`, `사유`, `실패 사유`(환불 실패 탭만). 수령인 정보와 환불 계좌는 넣지 않는다.
  - 관리자가 결제대기 주문을 대신 결제하거나 결제 완료로 바꾸는 버튼은 없다.
  - `tab` 값이 없거나 모르는 값이면 「전체 주문」 탭을 연다. 탭 이름 옆 숫자 `{n}`은 필터와 상관없이 그 탭의 전체 건수이고(할 일 개수), 요약 줄 「{n}건 · 합계」는 지금 필터를 따른다(「제안값」).
  - 예전 결제·환불 현황 화면(SCR-019)과 `GET /api/admin/payments`·`/api/admin/payments.xlsx`는 없앴다(D-80). 화면 주소 `/admin/payments`로 들어오면 `?tab=refund-failed`가 붙은 경우만 「환불 실패」 탭, 그 밖(쿼리 없음·`?tab=pending` 등)은 「환불 대기」 탭으로 보낸다. 없앤 API는 HTTP 404다(「제안값」).
- **검증 의사코드**:

  ```js
  const URGENT_HOURS = 6;
  function ordersBoard(filter) {                               // 주문 현황(SCR-017) — 결제대기로 거르면 기한 이른 순·기한 임박(D-75)
    const rows = orders.find(filter).map(o => ({ ...o, urgent: o.status === "결제대기" && o.deadlineAt - now() <= hours(URGENT_HOURS) }));
    return filter.status === "결제대기" ? rows.sort((a, b) => a.deadlineAt - b.deadlineAt) : rows.sort((a, b) => b.createdAt - a.createdAt);
  }
  function refundTab(tab, filter) {                            // 주문 현황 환불 탭(SCR-017, D-80) — tab: "환불대기" | "환불 실패"
    const rows = refunds.find({ status: tab, ...filter }).sort((a, b) => a.createdAt - b.createdAt);   // "환불대기" | "환불 실패"
    return { rows, count: rows.length, total: sum(rows.map(r => r.amount)) };
  }
  ```

- **관련 요구사항**: REQ-021, REQ-025
- **관련 화면**: SCR-017, SCR-018, SCR-036
- **관련 테스트**: TC-171, TC-183, TC-193, TC-194, TC-195, TC-244, TC-249, TC-366, TC-367, TC-368, TC-382, TC-383, TC-384, TC-385, TC-395, TC-455

### POL-041 카드 결제

- **규칙** (한 문장): 카드 결제는 **토스 결제창(클라이언트 키)**으로 인증받고, 성공 URL로 돌아온 **`paymentKey`·`orderId`·`amount`**를 서버가 주문과 대조해 **`orderId`가 그 주문의 마지막 토스 주문 ID이고 `amount`가 결제 금액(POL-062)과 같으며 주문이 `결제대기`일 때만** 토스 결제 승인 API를 멱등 키와 함께 호출하고, 승인이 성공하면 `결제완료`로 바꾼다 (D-32, D-34).
- **적용 시점**: 결제 화면·주문 상세의 [카드로 결제] `POST /api/orders/{id}/card/start`(토스 주문 ID 발급, 결제창 값 응답), 성공 URL `/orders/{id}/pay/result?paymentKey=…&orderId=…&amount=…` → `POST /api/orders/{id}/card/confirm`, 실패 URL `/orders/{id}/pay/result?code=…&message=…`
- **위반/실패 시 처리**
  - 결제 시작 차단(HTTP 409)
    - 주문이 `결제대기`가 아니면: 「이미 결제되었거나 취소된 주문입니다.」
    - 가상계좌를 받은 주문이면: 「가상계좌를 받은 주문은 카드로 결제할 수 없습니다. 받은 계좌로 입금하거나, 주문을 취소하고 다시 주문해 주세요.」
    - 결제 기한이 지났으면: 「결제 기한이 지난 주문입니다.」
  - 승인 중 화면(로딩): 「결제를 마무리하고 있습니다. 이 화면을 닫지 마세요.」
  - `orderId`·`amount`가 맞지 않으면 승인하지 않는다. HTTP 400, 문구: 「결제 금액이 결제할 금액과 달라 결제하지 않았습니다. 다시 시도해 주세요.」 처리 기록에 남긴다.
  - 그사이 주문이 취소되거나 금액이 바뀌었으면 승인하지 않는다. HTTP 409, 문구: 「그사이 주문이 바뀌어 결제하지 않았습니다. 주문 상세를 확인해 주세요.」 (인증만 되고 승인되지 않은 결제는 청구되지 않는다)
  - 승인 API가 실패하면: 「카드 결제가 완료되지 않았습니다: {토스 오류 메시지} 다시 시도하거나 가상계좌로 결제해 주세요.」 주문은 `결제대기` 그대로다. 화면은 [확인] 하나만 있는 알림 창으로 알린다(아래 「알림 창」).
  - 승인 응답이 시간 초과로 결과를 모르면 토스 결제 조회로 확인한다. 화면 문구: 「결제 결과를 확인하고 있습니다. 잠시만 기다려 주세요.」 조회 결과가 완료면 `결제완료`, 아니면 위 승인 실패 문구.
  - 실패 URL로 돌아오면(사용자가 결제창을 닫은 경우 포함): 「카드 결제를 마치지 않았습니다. {결제 기한}까지 다시 결제할 수 있습니다.」 화면은 아래 「알림 창」으로 알린다.
  - **알림 창**(결제창 닫음·승인 실패, 모바일·데스크톱 같음, 디자인 규칙 2-13): 어두운 배경 위 가운데 창. 제목 「카드 결제를 마치지 않았습니다」(결제창 닫음·실패 URL) / 「카드 결제가 완료되지 않았습니다」(승인 실패), 승인 실패면 빨간 사유 한 줄({토스 오류 메시지}), 노란 결제 기한 표시 「{결제 기한}까지」, 안내 문구(위 문구), [확인] 하나. [확인]을 누르면 창을 닫고 결제 화면(결제 전) 그대로 둔다. 금액 불일치·주문 변경 등 다른 결과는 이 창을 쓰지 않는다.
  - 성공하면 「결제가 완료되었습니다.」를 보여 주고 주문 상세로 보낸다.
- **예외**
  - 토스 규정상 결제 승인은 결제창 인증 뒤 10분 안에 요청해야 한다. 넘으면 토스가 승인을 거절하며 위 승인 실패 문구로 처리한다.
  - 카드 결제자는 제한하지 않는다(D-41). 할부 등 결제창 옵션은 토스 기본 설정을 따른다.
  - 승인 요청과 담당자 취소·관리자 감액이 동시에 들어오면 주문 행을 잠가 한쪽만 처리한다. 취소·감액이 먼저면 승인하지 않는다.
  - 승인된 카드 결제를 되돌리는 방법은 관리자 취소(POL-021)뿐이다.
  - 결제창을 연 뒤 끝내지 않아도 수량은 결제 기한까지 잡혀 있다(D-102).
- **검증 의사코드**:

  ```js
  function startCard(user, order) {
    if (order.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    if (order.status !== "결제대기") return block("ORDER_NOT_PAYABLE", { status: 409 });
    if (order.paymentStatus === "가상계좌 입금 대기") return block("CARD_AFTER_VACCOUNT", { status: 409 });
    if (now() >= order.deadlineAt) return block("PAYMENT_DEADLINE_PASSED", { status: 409 });
    const tossOrderId = nextTossOrderId(db, order);                       // POL-018
    orders.update(order.id, { lastTossOrderId: tossOrderId, lastTossAmount: payAmount(order) });
    return ok({ clientKey: env.TOSS_CLIENT_KEY, method: "CARD", orderId: tossOrderId, orderName: orderName(order),
                amount: payAmount(order), customerName: user.name,
                successUrl: `${settings.serviceUrl}/orders/${order.id}/pay/result`, failUrl: `${settings.serviceUrl}/orders/${order.id}/pay/result` });
  }
  async function confirmCard(user, order, { paymentKey, orderId, amount }) {
    return db.tx(async tx => {
      tx.lockOrder(order.id);
      if (order.status !== "결제대기" || payAmount(order) !== order.lastTossAmount) return block("ORDER_CHANGED", { status: 409 });
      if (orderId !== order.lastTossOrderId || Number(amount) !== payAmount(order)) {
        audit("CARD_AMOUNT_MISMATCH", { order: order.id, orderId, amount }); return block("AMOUNT_MISMATCH", { status: 400 });
      }
      const r = await toss.confirm({ paymentKey, orderId, amount: Number(amount) }, { idempotencyKey: `confirm:${orderId}` });
      if (r.timeout) return applyPayment(order, await toss.getPaymentByOrderId(orderId));   // 결과 모름 → 조회
      if (r.failed) return block("CARD_CONFIRM_FAILED", { status: 402, message: r.message });
      return applyPayment(order, r);                                       // POL-029
    });
  }
  ```

- **관련 요구사항**: REQ-031, NFR-009
- **관련 화면**: SCR-010, SCR-012
- **관련 테스트**: TC-155, TC-156, TC-157, TC-158, TC-159, TC-160, TC-161, TC-162, TC-163, TC-177, TC-286, TC-379, TC-458

### POL-042 가상계좌 발급

- **규칙** (한 문장): `결제대기`이고 가상계좌가 없는 주문에서 담당자가 은행을 고르면 **토스 일반 가상계좌를 금액 = 결제 금액(POL-062), 입금 기한 = 그 주문의 결제 기한으로 1개** 발급하고, 발급된 주문은 진행 표시가 **`가상계좌 입금 대기`**가 되어 **주문 수정·예치금 사용·카드 결제를 할 수 없으며**(「제안값」, D-83 ②), 금액이 바뀌거나 주문이 취소되면 발급을 취소한다 (D-32, D-33).
- **적용 시점**: 결제 화면·주문 상세의 [가상계좌로 결제] → 은행 선택 → `POST /api/orders/{id}/virtual-account`, 발급 취소(담당자 전체 취소 POL-020, 관리자 취소·감액 POL-021, 부족 처리 POL-016), 입금 웹훅(POL-029)
- **위반/실패 시 처리**
  - 주문이 `결제대기`가 아니거나 결제 기한이 지났으면 POL-041의 결제 시작 차단 문구와 같게 차단한다. HTTP 409.
  - 이미 가상계좌를 받은 주문이면 새로 발급하지 않고 기존 계좌를 보여 준다. HTTP 409, 문구: 「이미 가상계좌를 받은 주문입니다.」
  - 결제 기한까지 **10분** 미만이면 발급하지 않는다(「제안값」). HTTP 409, 문구: 「결제 기한까지 10분이 남지 않아 가상계좌를 받을 수 없습니다. 카드로 결제해 주세요.」
  - 발급이 실패하면: HTTP 502, 문구: 「가상계좌를 받지 못했습니다: {토스 오류 메시지} 다른 은행을 고르거나 카드로 결제해 주세요.」
  - 발급되면 POL-027의 `가상계좌 입금 대기` 안내를 보여 주고, 주문자에게 텔레그램 「가상계좌 발급」 알림을 보낸다(POL-040).
  - 발급 취소(토스 결제 취소 API)가 실패하면 그 원인 동작(주문 취소·감액·부족 처리의 그 주문)을 진행하지 않는다. 문구: 「가상계좌를 취소하지 못했습니다: {토스 오류 메시지} 잠시 후 다시 시도해 주세요.」 토스 조회 결과 그사이 입금이 끝났으면 결제 완료를 반영하고(POL-029) 관리자 화면 문구: 「그사이 입금이 확인되었습니다. 결제완료 주문으로 다시 처리해 주세요.」 (담당자 화면 문구는 POL-020)
- **예외**
  - 구독 묶음 결제(POL-071)의 가상계좌는 금액 = 고른 주문의 결제할 금액 합, 입금 기한 = 발급 시각 + 24시간(「제안값」)이다. 기한이 지나면 주문들은 `결제 전`으로 돌아간다.
  - 발급 방식(토스 결제창의 가상계좌 / 서버의 가상계좌 발급 API)은 구현에서 고른다. 화면 동작·문구는 같다. 은행 목록은 토스가 지원하는 가상계좌 은행이다.
  - 고정 가상계좌(그룹 전용 계좌)는 추가 계약이 필요해 1차에 쓰지 않는다(D-32).
  - 금액이 정확히 같아야 입금된다(은행이 다른 금액을 받지 않음). 입금자 이름은 상관없다(D-41).
  - 에스크로는 쓰지 않는다(OI-23). 현금영수증은 토스 기본 동작을 따르며 명의는 OI-24에서 정한다.
  - 발급 기록에 발급한 담당자·은행·계좌번호·입금 기한을 남긴다. 계좌번호는 같은 그룹 담당자 누구나 주문 상세에서 볼 수 있다(POL-039).
  - 발급을 취소해 `결제 전`으로 돌아간 주문은 다시 [가상계좌로 결제]나 [카드로 결제]를 할 수 있다(새 토스 주문 ID, POL-018).
- **검증 의사코드**:

  ```js
  const VA_MIN_MINUTES = 10;
  async function issueVirtualAccount(user, order, bank) {
    if (order.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    if (order.status !== "결제대기") return block("ORDER_NOT_PAYABLE", { status: 409 });
    if (order.paymentStatus === "가상계좌 입금 대기") return block("VACCOUNT_EXISTS", { status: 409, existing: order.virtualAccount });
    if (now() >= order.deadlineAt) return block("PAYMENT_DEADLINE_PASSED", { status: 409 });
    if (order.deadlineAt - now() < VA_MIN_MINUTES * 60e3) return block("VACCOUNT_TOO_LATE", { status: 409 });
    const tossOrderId = nextTossOrderId(db, order);
    const r = await toss.issueVirtualAccount({ orderId: tossOrderId, orderName: orderName(order), amount: payAmount(order),
                                              bank, customerName: user.name, dueDate: order.deadlineAt });   // 발급 방식은 구현 선택
    if (r.failed) return block("VACCOUNT_ISSUE_FAILED", { status: 502, message: r.message });
    orders.update(order.id, { paymentStatus: "가상계좌 입금 대기", lastTossOrderId: tossOrderId, paymentKey: r.paymentKey,
                              virtualAccount: { bankName: r.bankName, accountNumber: r.accountNumber, dueDate: order.deadlineAt, issuedBy: user.id } });
    notify("VACCOUNT_ISSUED", order, { bank: r.bankName, account: r.accountNumber, amount: payAmount(order), deadline: order.deadlineAt });
    return ok();
  }
  async function cancelVirtualAccount(order) {
    const r = await toss.cancel(order.paymentKey, { cancelReason: "주문 변경" }, { idempotencyKey: `va-cancel:${order.lastTossOrderId}` });
    if (r.failed) {
      const p = await toss.getPaymentByOrderId(order.lastTossOrderId);
      if (p.status === "DONE") { applyPayment(order, p); return block("PAID_IN_BETWEEN", { status: 409 }); }
      return block("VACCOUNT_CANCEL_FAILED", { status: 502, message: r.message });
    }
    orders.update(order.id, { paymentStatus: "결제 전", virtualAccount: null, paymentKey: null });
    return ok();
  }
  const reissueAfterAmountChange = order => order.paymentStatus === "가상계좌 입금 대기" ? cancelVirtualAccount(order) : ok();
  ```

- **관련 요구사항**: REQ-032, NFR-009
- **관련 화면**: SCR-010, SCR-012, SCR-018
- **관련 테스트**: TC-077, TC-163, TC-164, TC-166, TC-167, TC-168, TC-189, TC-190, TC-191, TC-458, TC-459, TC-460

### POL-049 결제 영수증·거래명세서

- **규칙** (한 문장): **결제가 한 번이라도 완료된 주문**(`결제완료`·`일부 발송`·`발송`, 그리고 결제 완료 뒤 전부 취소된 `취소` 주문)의 담당자·관리자 주문 상세에 **[결제 영수증]**(토스가 주는 영수증 주소를 새 창으로)과 **[거래명세서]**(인쇄용 화면 `/orders/{id}/statement`)를 두고, 거래명세서의 **합계 = 결제 때 합계 금액(결제 전 수정을 반영한 값, 결제 금액 + 예치금 사용액) − 결제 완료 뒤 생긴 환불완료 금액(예치금 반환 포함)**이다 (D-49, D-61, D-83).
- **적용 시점**: 담당자 주문 상세(SCR-012)·관리자 주문 상세(SCR-018) 버튼 표시, 영수증 주소 `GET /api/orders/{id}/receipt`, 거래명세서 화면 `/orders/{id}/statement`·`GET /api/orders/{id}/statement`
- **위반/실패 시 처리**
  - `결제대기` 주문과 결제 없이 취소된 주문에는 두 버튼이 없다. API는 HTTP 409 `NOT_PAID`, 문구: 「결제가 완료된 주문만 영수증과 거래명세서를 볼 수 있습니다.」
  - [결제 영수증]: 결제 완료 때 토스 응답에 담긴 영수증 주소(카드 매출전표 / 가상계좌 입금 영수증)를 새 창으로 연다(`target="_blank" rel="noopener noreferrer"`). 주소가 없으면 토스 결제 조회로 다시 받아 오고, 그래도 없으면 「영수증을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.」를 보여 준다.
  - [거래명세서]: A4 세로 인쇄용 화면. 위에 [인쇄] 버튼(브라우저 인쇄 — PDF 저장 가능, 인쇄물에는 버튼을 숨긴다). 내용은 아래 순서다.
    - 제목 「거래명세서」, 발행일(화면을 연 날, `2026년 11월 24일`), 주문번호
    - 공급자: 운영 설정 사업자 정보의 상호·대표자·사업자등록번호·주소·전화(POL-034). 빈 항목은 숨긴다.
    - 공급받는 자: 그룹 이름·지역, 주문자 이름(주문 스냅샷)
    - 품목 표: 상품명·단위·수량·단가·금액(지금 수량 기준, 취소분 뺀 값). 수량이 0이 된 줄은 넣지 않는다.
    - 취소·환불 줄: 결제 완료 뒤 생긴 환불완료 환불 기록마다(결제 전 감액·반환은 `amountsAtPayment`에 이미 들어 있어 넣지 않는다, spec-review 2026-12-03) 「환불 {환불 완료일} {사유} ({방법})」(`{사유}`는 취소 사유 분류 — 관리자 취소면 「관리자 취소」이고 사유 원문은 넣지 않는다, D-115)와 음수 금액(방법: `카드 취소`·`가상계좌 환불`·`직접 환불`·`예치금 반환`). `환불대기`·`환불 실패`는 넣지 않는다.
    - 금액 구성(POL-062): 상품 금액 · 선교비(−) · 배송비 · 합계 금액 · 예치금 사용(−, 있을 때) · 결제할 금액. 금액은 `결제완료`가 된 때의 값(`amountsAtPayment` — 결제 전 수정(D-83)을 반영한 값, 고치지 않은 주문은 제출 때 값과 같다)이고, 예치금 사용은 `결제완료`가 된 때의 예치금 사용액(그때까지 쓴 합계에서 결제 전에 돌려준 몫을 뺀 값)다(나중에 감액·취소로 돌려줘도 바꾸지 않는다, D-85, 「제안값」, spec-review 2026-12-03 #7·#8).
    - 합계: 결제 때 합계 금액 − 결제 완료 뒤 생긴 환불완료 금액(예치금 반환 포함). 결제수단·결제 완료 시각.
    - 하단: 「이 문서는 세금계산서가 아닙니다.」
  - 결제수단 `예치금` 주문(토스 결제 없음, POL-065)에는 [결제 영수증]이 없고 [거래명세서]만 있다.
  - 다른 그룹 주문이면 HTTP 403 `FORBIDDEN`(POL-033).
- **예외**: 구독 묶음 결제(POL-071)는 결제 1건에 거래명세서 1장(`/payments/{묶음 결제 ID}/statement`)이며, 머리에 연결된 주문번호를 모두 적고 품목을 주문(주차)별로 묶어 보인다. 각 구독 주문 상세의 [거래명세서]는 이 묶음 결제 거래명세서를 연다 (D-84 ⑥). 예치금만으로 결제한 구독 주문(POL-071 [예치금으로 결제])은 묶음 결제 기록이 없으므로 주문마다 `/orders/{id}/statement`를 쓴다(spec-review 2026-12-03 #10). 시스템은 결제 완료 알림(POL-040)에 붙일 거래명세서 PDF(인쇄 화면과 같은 내용, A4 세로, 파일 이름 `거래명세서_{주문번호 또는 묶음 결제 ID}.pdf`)를 **반드시** 서버에서 만들어야 한다 (D-86). 부가세(면세) 표기, 공급가액·세액 구분은 OI-32에서 정한다(그 전에는 금액만 쓴다). 거래명세서는 저장된 문서가 아니라 열 때마다 지금 데이터로 만든다(「제안값」). 금액은 천 단위 쉼표다. 수령인 이름·주소·연락처는 넣지 않는다.
- **검증 의사코드**:

  ```js
  const wasPaid = o => !!o.paidAt;                      // 결제 완료 시각이 있으면 한 번은 결제된 주문
  function receiptUrl(user, o) {
    if (!canSee(user, o)) return block("FORBIDDEN", { status: 403 });
    if (!wasPaid(o)) return block("NOT_PAID", { status: 409 });
    return ok(o.tossReceiptUrl ?? toss.getPayment(o.paymentKey).receipt?.url ?? null);   // null이면 화면이 실패 문구
  }
  function statement(user, o) {
    if (!canSee(user, o)) return block("FORBIDDEN", { status: 403 });
    if (!wasPaid(o)) return block("NOT_PAID", { status: 409 });
    const lines = o.lines.filter(l => l.currentQty > 0).map(l => ({ name: l.productName, unit: l.unit, qty: l.currentQty, price: l.unitPriceAtSubmit, amount: l.currentQty * l.unitPriceAtSubmit }));
    const refunds = o.refunds.filter(r => r.status === "환불완료" && r.createdAt >= o.paidAt).map(r => ({ label: `환불 ${fmtDate(r.completedAt)} ${r.reason}`, amount: -r.amount }));
    return ok({ issuedAt: today(), orderNo: o.orderNo, supplier: settings.business, buyer: { group: o.groupName, region: o.regionName, name: o.ownerName },
                lines, refunds, breakdown: o.amountsAtPayment, total: o.amountsAtPayment.total - sum(refunds.map(r => -r.amount)), method: o.method, paidAt: o.paidAt,   // amountsAtPayment: 결제완료 때 저장(#7)
                footer: "이 문서는 세금계산서가 아닙니다." });
  }
  // canSee(user, order)는 POL-039 정의를 쓴다
  ```

- **관련 요구사항**: REQ-040
- **관련 화면**: SCR-012, SCR-018, SCR-034
- **관련 테스트**: TC-198, TC-199, TC-200, TC-327, TC-453, TC-454, TC-461

### POL-050 수령인별 정산표

- **규칙** (한 문장): 담당자 주문 상세의 **[정산표 받기]**는 취소되지 않은 주문(결제 상태 무관)을 **배송지 행 1개 = 1행**인 엑셀 `정산표_{주문번호}.xlsx`로 내려주고, 열은 **`배송지`, `유형`, `구역`, `구분 메모`, 상품마다 `{상품명}({단위})` 수량, `상품 금액`(Σ 적용 단가 × 수량), `선교비`(음수), `배송비`, `합계 금액`**이며 맨 아래 **`합계` 행 = 주문 금액**이고, **연락처·주소는 넣지 않는다**(「제안값」 개인정보 최소화) (D-49).
- **적용 시점**: 담당자 주문 상세(SCR-012)의 [정산표 받기] `GET /api/orders/{id}/settlement.xlsx`
- **위반/실패 시 처리**
  - `취소` 주문에는 버튼이 없다. API는 HTTP 409 `ORDER_CANCELLED`, 문구: 「취소된 주문은 정산표를 받을 수 없습니다.」
  - 다른 그룹 주문이면 HTTP 403 `FORBIDDEN`(POL-033).
  - 내려받기에 성공하면 화면 문구는 없다(브라우저 다운로드). 실패하면 「정산표를 만들지 못했습니다. 잠시 후 다시 시도해 주세요.」
- **예외**: 수량·금액은 지금 수량 기준(취소분 뺀 값)이다. 수량이 0이 된 배송지 행은 넣지 않는다. 선교비는 칸 단위로 버려 계산하므로(POL-062) 배송지별 합계 금액의 합이 주문 금액과 같다. 배송비는 그 배송지 행의 배송비다(모임집 묶음 배송비를 구성원에게 나누는 일은 구역·교회가 정한다). 예치금은 배송지별로 나누지 않고 `합계` 아래 「예치금 사용」 행(음수)으로만 넣는다. 값이 `=`·`+`·`-`·`@`로 시작하는 칸은 앞에 `'`를 붙인다(POL-023 `safeCell`과 같음, 엑셀 수식 주입 방지). 시트 이름은 주문번호, 첫 줄은 열 이름이다. 관리자 화면에는 이 버튼이 없다(「제안값」).
- **검증 의사코드**:

  ```js
  function settlementXlsx(user, o) {
    if (user.role !== "담당자" || o.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    if (o.status === "취소") return block("ORDER_CANCELLED", { status: 409 });
    const lines = o.lines.filter(l => l.currentQty > 0);
    const header = ["배송지", "유형", "구역", "구분 메모", ...lines.map(l => `${l.productName}(${l.unit})`), "상품 금액", "선교비", "배송비", "합계 금액"];
    const rows = o.rows.filter(r => r.currentQty > 0).map(r => {
      const qtys = lines.map(l => r.qtyOf(l.saleId));
      const goods = sum(lines.map((l, i) => qtys[i] * l.unitPriceAtSubmit)), mission = sum(r.cells.map(missionOf));   // POL-062
      return [r.name, r.type, r.groupName, r.memo ?? "", ...qtys, goods, -mission, r.shippingFee, goods - mission + r.shippingFee];
    });
    const a = amounts(o);
    const total = ["합계", "", "", "", ...lines.map(l => l.currentQty), a.goods, -a.mission, a.ship, a.total];
    const dep = a.deposit > 0 ? [["예치금 사용", "", "", "", ...lines.map(() => ""), "", "", "", -a.deposit]] : [];
    return ok(xlsx([header, ...rows, total, ...dep].map(row => row.map(safeCell)), { sheet: o.orderNo, file: `정산표_${o.orderNo}.xlsx` }));
  }
  ```

- **관련 요구사항**: REQ-041, REQ-050
- **관련 화면**: SCR-012
- **관련 테스트**: TC-151, TC-152, TC-153, TC-285, TC-328

### POL-064 그룹 예치금 기록

- **규칙** (한 문장): 예치금은 **그룹마다 잔액 1개(0원 이상 정수)**이고, **관리자만** [충전 기록](금액 1~10,000,000원 정수, 받은 날 필수, 메모 0~100자)과 [정정](더하기·빼기, 금액 1~10,000,000원 정수, 사유 1~100자)으로 바꿀 수 있으며, 모든 증감은 **지우거나 고칠 수 없는 예치금 내역**으로 남는다 (D-63, D-70).
- **적용 시점**: 관리자 그룹 상세 예치금 섹션 [충전 기록] `POST /api/admin/groups/{id}/deposit/charges`, [정정] `POST /api/admin/groups/{id}/deposit/adjustments`, 내역 조회 `GET /api/admin/groups/{id}/deposit/history`, 담당자 내 정보 `GET /api/me/deposit`
- **위반/실패 시 처리**
  - 금액이 범위를 벗어나면 차단한다. HTTP 400 `DEPOSIT_AMOUNT`, 문구: 「금액을 확인해 주세요. 1원~10,000,000원 사이 정수입니다.」
  - 받은 날이 비었거나 오늘보다 뒤면 차단한다. HTTP 400 `DEPOSIT_DATE`, 문구: 「받은 날을 확인해 주세요. 오늘이나 그 전 날짜여야 합니다.」
  - 정정 사유가 비면 차단한다(사유 칸 공통 규칙, 상한 100자). 문구: 「정정 사유를 적어 주세요.」
  - 빼는 정정이 잔액보다 크면 차단한다. HTTP 409 `DEPOSIT_NEGATIVE`, 문구: 「잔액보다 많이 뺄 수 없습니다. 지금 잔액 {잔액}원」
  - [충전 기록]은 확인 창을 거친다. 문구: 「{그룹 이름} 예치금에 {금액}원을 충전으로 기록합니다. 기록은 지울 수 없고, 잘못 넣었으면 정정으로 바로잡아야 합니다.」 [기록] [취소]
  - [정정]은 확인 창을 거친다. 문구: 「{그룹 이름} 예치금을 {+/−}{금액}원 정정합니다. 정정 뒤 잔액 {잔액}원」 [정정] [취소]
  - 담당자가 관리 API를 부르면 HTTP 403(POL-033). 담당자는 자기 그룹의 잔액·내역만 읽는다(POL-039).
  - 성공 문구(토스트): 「예치금을 기록했습니다. 잔액 {잔액}원」
- **예외**
  - 돈은 시스템 밖(지금처럼 계좌 입금 등)에서 받고, 시스템은 기록만 한다(D-70). 토스 충전 기능은 없다.
  - 지금 남아 있는 지역별 선입금 잔액을 옮길 때는 [충전 기록]에 메모 「이관」을 적는다.
  - 내역 구분: `충전` · `정정` · `주문 사용` · `주문 취소 반환`(POL-065). 관리자 내역 열: 일시 · 구분 · 금액(+/−) · 잔액 · 주문번호(주문 관련만) · 처리자(`system` 포함) · 받은 날 · 메모·사유. 담당자 내역 열(내 정보): 일시 · 구분 · 금액 · 잔액 · 주문번호. 최근 것부터 20건씩, [더 보기]로 20건 더(`GET /api/me/deposit?cursor=`).
  - 잔액은 내역 금액의 합과 언제나 같다. 기록·사용·반환은 그룹 잔액을 잠근 트랜잭션 안에서 한다.
  - 남은 예치금을 현금으로 돌려주는 일은 시스템 밖에서 하고, 시스템에는 빼는 [정정](사유 「현금 반환」 등)으로 남긴다.
  - 그룹을 사용 중지해도 잔액과 내역은 남는다. 담당자가 그룹을 옮기면 새 그룹의 잔액을 본다.
  - 충전 기록·정정은 처리 기록(POL-035)에도 남는다.
- **검증 의사코드**:

  ```js
  const DEPOSIT_MAX = 10_000_000;
  function chargeDeposit(admin, group, { amount, receivedOn, memo }) {
    if (!Number.isInteger(amount) || amount < 1 || amount > DEPOSIT_MAX) return block("DEPOSIT_AMOUNT", { status: 400 });
    if (!receivedOn || receivedOn > today()) return block("DEPOSIT_DATE", { status: 400 });
    if ((memo ?? "").length > 100) return block("TOO_LONG", { status: 400, field: "메모", max: 100 });
    return depositLedger.append(group.id, { kind: "충전", amount, receivedOn, memo, by: admin.id });   // 잔액 잠금 + 내역 추가
  }
  function adjustDeposit(admin, group, { sign, amount, reason }) {
    if (!Number.isInteger(amount) || amount < 1 || amount > DEPOSIT_MAX) return block("DEPOSIT_AMOUNT", { status: 400 });
    const rc = checkReason(reason, 100, "DEPOSIT_REASON_REQUIRED"); if (rc.failed) return rc;
    return tx(t => {
      const bal = t.lockGroupDeposit(group.id);
      if (sign < 0 && amount > bal) return block("DEPOSIT_NEGATIVE", { status: 409, balance: bal });
      return depositLedger.append(group.id, { kind: "정정", amount: sign * amount, memo: reason, by: admin.id }, t);
    });
  }
  ```

- **관련 요구사항**: REQ-052
- **관련 화면**: SCR-023, SCR-028, SCR-016
- **관련 테스트**: TC-295, TC-296, TC-297, TC-298, TC-299, TC-300, TC-333

### POL-065 예치금 결제 사용·반환

- **규칙** (한 문장): 담당자가 결제 화면(SCR-010)·`결제대기` 주문 상세(SCR-012, POL-027)나 묶음 결제 화면(SCR-048)에서 **[예치금으로 결제]를 누르고 확인 팝업에서 [예치금 사용]을 누를 때만** 시스템은 **예치금 사용액 = min(그룹 잔액, 결제할 금액)**을 그 자리에서 잔액에서 빼야 하고, 결제할 금액이 0원이 되면 토스 결제 없이 바로 `결제완료`(결제수단 `예치금`)로 하며, 금액이 줄거나 취소되면 **사용액이 새 합계 금액을 넘는 만큼을 먼저 예치금으로 돌려주고 나머지만 PG로 환불**한다; 시스템은 주문 제출 때 예치금을 **절대** 자동으로 빼서는 안 된다 (D-63, D-70 ①②, D-85 — D-70 ③을 바꿈).
- **적용 시점**: [예치금으로 결제] `POST /api/orders/{id}/deposit`(그룹 잔액 잠금), 묶음 결제의 예치금 사용(POL-071), 담당자 수정·취소(POL-020), 기한 초과 자동 취소(POL-028), 관리자 취소(POL-021, POL-072), 부족 처리(POL-016), 기한 후 결제 환불(POL-030)
- **위반/실패 시 처리**
  - [예치금으로 결제]는 그룹 잔액이 0원보다 크고, 결제 진행 표시가 `결제 전`이고, 결제할 금액이 0원보다 클 때만 보인다. 버튼 위에 「예치금 잔액 {잔액}원」을 보여 준다.
  - 누르면 확인 팝업을 한 번 띄운다 (D-85). 문구: 「예치금 {사용액}원을 사용합니다. 남는 예치금은 {남는 잔액}원입니다.」 [예치금 사용] [닫기]. `{남는 잔액}` = 잔액 − 사용액.
  - 팝업을 연 뒤 잔액이나 결제할 금액이 바뀌어 사용액이 팝업 값과 다르면 차단한다. HTTP 409 `DEPOSIT_CHANGED`, 문구: 「예치금 잔액이나 결제할 금액이 바뀌었습니다. 다시 확인해 주세요.」 화면은 새 값으로 팝업을 다시 띄운다.
  - 쓴 뒤 결제할 금액이 0원이면 결제 안내 대신 「예치금으로 결제가 끝났습니다. 남은 예치금 {잔액}원」을 보여 준다.
  - 쓴 뒤 결제할 금액이 남으면 「예치금 {사용액}원을 썼습니다. 남은 {결제할 금액}원을 카드나 가상계좌로 결제해 주세요.」와 결제수단 버튼을 보여 준다.
  - 예치금을 돌려주면 주문 상세에 「예치금 {n}원을 돌려받았습니다. 남은 예치금 {잔액}원」을 보여 준다.
  - 관리자 취소·구독 수량 변경 확인 창(POL-021·072)에서 돌려줄 예치금이 있으면 금액 줄 「− 예치금으로 돌려줌 {n}원」을 둔다. PG 환불액이 0원이면 「− 카드 결제 취소」 줄과 결제수단별 문구 없이 「취소 금액 {합계}원」, 이 줄, 마지막 줄 「취소하면 되돌릴 수 없습니다.」만 보인다(D-95). 부족 처리 확정 창은 POL-016 문구를 쓴다.
- **예외**
  - 예치금은 상품 카테고리와 관계없이 합계 금액 전체(상품 금액 − 선교비 + 배송비, POL-062)에 쓴다 (D-85). 카테고리 속성 「예치금 차감 대상」은 없다(POL-059).
  - `결제 전` 주문은 [예치금으로 결제]를 여러 번 쓸 수 있고 사용액은 더해진다(예: 주문을 고쳐 금액이 늘어난 뒤). 가상계좌를 받은 주문은 금액이 고정돼 예치금을 쓸 수 없다(POL-042).
  - 예치금을 쓴 `결제 전` 주문도 POL-020대로 고칠 수 있다. 고친 뒤 합계 금액이 사용액보다 작으면 넘는 몫을 즉시 돌려준다.
  - 반환 몫 = max(0, 사용액 − 새 합계 금액). 주문 전체 취소면 사용액 전부를 돌려준다. 반환은 즉시이며 환불 기록(POL-021)에 방법 `예치금 반환`, 상태 `환불완료`로 남는다. 단 결제 전 수정(POL-020)으로 돌려준 몫은 취소가 아니므로 시스템은 환불 기록을 만들어서는 **절대** 안 되고, 예치금 내역(POL-064)에만 `주문 취소 반환`과 주문번호로 남긴다(「제안값」, spec-review 2026-12-03). 남은 환불 금액(PG 몫)은 결제수단대로 처리한다.
  - 결제수단 `예치금` 주문: 결제 완료 시각 = 예치금을 쓴 시각이며, 결제 순번은 이 시각으로 정렬해 계산한다(POL-029). 토스 영수증은 없고 거래명세서(POL-049)만 있다.
  - 결제 일부를 예치금으로 낸 주문(결제수단 `카드`·`가상계좌`)은 결제 화면·주문 상세에 「예치금 사용 −{e}원」 줄이 있다.
  - 같은 그룹이 동시에 예치금을 써도 잔액을 잠그고 차례로 빼므로 잔액이 0원 아래로 내려가지 않는다.
  - 문구의 「남은 예치금 {잔액}원」은 그 사용·반환으로 생긴 예치금 내역 행의 잔액(그 시점 잔액)이다.
  - 사용·반환은 예치금 내역(POL-064)에 `주문 사용`·`주문 취소 반환`과 주문번호로 남는다. 처리자는 예치금을 쓴 담당자, 자동 취소면 `system`, 관리자 취소·부족 처리면 그 관리자다.
- **검증 의사코드**:

  ```js
  const orderPayable = order => amounts(order).total;                     // 합계 금액(POL-062) — 카테고리와 관계없음(D-85)
  function useDeposit(user, order, shownUse) {                            // POST /api/orders/{id}/deposit
    if (order.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
    if (!["결제대기", "미수"].includes(order.status) || order.paymentStatus !== "결제 전") return block("ORDER_STATE_CHANGED", { status: 409 });   // 제외: 결제완료·일부 발송·발송(이미 결제), 취소
    return db.tx(t => {
      const bal = t.lockGroupDeposit(order.groupId);
      const use = Math.min(bal, amounts(order).pay);                     // pay = 합계 금액 − 이미 쓴 예치금
      if (use <= 0 || use !== shownUse) return block("DEPOSIT_CHANGED", { status: 409 });
      order.depositUsed += use;
      depositLedger.append(order.groupId, { kind: "주문 사용", amount: -use, orderId: order.id, by: user.id }, t);
      if (amounts(order).pay === 0) {                                     // 결제 완료 알림(POL-040)도 보낸다
        transition(order, "결제완료", { method: "예치금", paidAt: now() });   // POL-019. 결제 순번은 정렬 때 계산(POL-029)
        t.afterCommit(() => notify("PAID", order, { method: "예치금", depositUsed: order.depositUsed }));
      }
      return ok({ use, pay: amounts(order).pay });
    });
  }
  const depositReturnOf = order => order.status === "취소" ? order.depositUsed : Math.max(0, order.depositUsed - orderPayable(order));
  function returnDeposit(t, order, by, { recordRefund = true } = {}) {    // 결제 전 수정은 recordRefund: false(POL-020)
    const back = depositReturnOf(order);
    if (back <= 0) return ok(0);
    order.depositUsed -= back;
    depositLedger.append(order.groupId, { kind: "주문 취소 반환", amount: back, orderId: order.id, by }, t);
    if (recordRefund) refunds.create({ orderId: order.id, amount: back, method: "예치금 반환", status: "환불완료", refundedAt: now(), reason: order.lastCutReason });   // 담당자 수정·취소·기한 초과 자동 취소·관리자 취소·재고 부족 취소
    return ok(back);
  }
  ```

- **관련 요구사항**: REQ-053, REQ-020, REQ-021, REQ-022, REQ-023, REQ-064
- **관련 화면**: SCR-010, SCR-012, SCR-016, SCR-018, SCR-017, SCR-022, SCR-048
- **관련 테스트**: TC-286, TC-301, TC-302, TC-303, TC-304, TC-305, TC-306, TC-327, TC-330, TC-383, TC-408, TC-409, TC-410, TC-411, TC-412, TC-447, TC-453, TC-454, TC-461

### POL-071 구독 묶음 결제

- **규칙** (한 문장): 담당자는 자기 그룹의 `미수` 구독 주문 중 결제 진행 표시가 `결제 전`인 주문을 1건 이상 골라(처음에는 **반드시** 모두 선택된 상태) 카드·가상계좌는 **묶음 결제 1건**으로, 예치금은 고른 주문에 나눠 채워 결제할 수 있고, 시스템은 결제가 확인되면 **고른 주문을 모두 같은 결제 완료 시각으로 `결제완료`**로 바꿔야 하며, 구독 주문에 결제 기한을 두거나 결제하지 않았다고 취소해서는 **절대** 안 된다 (D-84 ④⑤, D-85).
- **적용 시점**: 묶음 결제 화면(SCR-048) `GET /api/subscriptions/payable`, 묶음 결제 시작 `POST /api/subscriptions/payments`(고른 주문 ID·화면 금액·결제수단), 예치금 사용 `POST /api/subscriptions/payments/deposit`, 카드 승인(POL-041)·가상계좌 발급(POL-042)·입금 웹훅(POL-029), 묶음 결제 거래명세서(POL-049), 결제 완료 알림(POL-040) · 묶음 결제 거래명세서 `/payments/{id}/statement`·`GET /api/payments/{id}/statement`(POL-049) · 관리자 [결제 상태 확인](POL-031)
- **위반/실패 시 처리**
  - 화면은 주문마다 체크 칸 · 구독 판매(수령 요일) · 주차·수령일 · 주문번호 · 수량 · 결제할 금액 · 출고 단계(`출고 전`·`포장 대기`·`발송`)를 주차 이른 순으로 보여 준다. 아래 고정 줄에 「선택 {n}건 · 결제할 금액 {합}원」과 [카드로 결제] [가상계좌로 결제], 예치금 잔액이 0원보다 크면 [예치금으로 결제]를 둔다.
  - 고른 주문이 0건이면 결제 버튼을 누를 수 없다. 미수 주문이 없으면 「결제할 구독 주문이 없습니다.」를 보여 준다.
  - 결제를 시작할 때 고른 주문 중 하나라도 `미수`·`결제 전`이 아니거나 금액이 화면과 다르면 차단한다. HTTP 409 `AMOUNT_CHANGED`, 문구: 「주문 금액이나 상태가 바뀌었습니다. 목록을 다시 확인해 주세요.」 화면은 목록을 다시 불러온다. 시스템은 고른 주문을 잠근 뒤 이 검사를 **반드시** 해야 한다 — 가상계좌는 발급 때 주문을 `가상계좌 입금 대기`로 잡으므로 같은 주문으로 동시에 가상계좌를 받으려 하면 먼저 잠근 쪽만 진행되고 다른 쪽은 이 문구로 막힌다. 카드는 결제를 시작해도 주문을 잡지 않는다 — 두 창에서 카드 결제창을 함께 열 수 있지만 먼저 승인된 쪽만 결제되고, 다른 쪽은 아래 승인 직전 재확인에서 막힌다(「제안값」, spec-review 2026-12-03 #23, TC 명세 확인 #90). [예치금으로 결제]도 같은 검사(그룹·종류·상태)를 거친다(#1).
  - [예치금으로 결제]: 확인 팝업과 문구는 POL-065와 같고, 사용액 = min(잔액, 고른 주문의 결제할 금액 합)이다. 시스템은 사용액을 고른 주문에 **주차 이른 순(같으면 주문번호 순)**으로 채운다. 결제할 금액을 다 채운 주문은 바로 `결제완료`(결제수단 `예치금`)가 되고, 일부만 채운 주문은 그 사용액을 가진 채 `미수`로 남는다. 성공 문구: 남은 주문이 없으면 「예치금으로 {n}건 결제가 끝났습니다. 남은 예치금 {잔액}원」, 남으면 「예치금으로 {n}건 결제했습니다. 남은 {m}건 {금액}원을 카드나 가상계좌로 결제해 주세요.」 `{n}` = 이번에 `결제완료`가 된 주문 수, `{m}` = 고른 주문 중 `미수`로 남은 주문 수, `{금액}` = 그 주문들의 남은 결제할 금액 합이다(「제안값」).
  - 카드: 결제창 금액 = 고른 주문의 결제할 금액 합이다. 토스 주문 ID는 묶음 결제마다 1개(`SP-{YYMMDD}-{NNNN}`, 「제안값」)다. 결제창을 닫거나 승인이 실패하면 아무것도 바뀌지 않는다(문구는 POL-041). 카드 승인을 요청하기 직전에 시스템은 고른 주문이 모두 아직 `미수`·`결제 전`인지 **반드시** 다시 확인해야 하고, 아니면 승인하지 않고 위 `AMOUNT_CHANGED` 문구를 보여 준다(그사이 다른 창에서 가상계좌를 받았거나 관리자가 바꾼 경우, 「제안값」, spec-review 2026-12-03 #23).
  - 가상계좌: 입금 기한 = 발급 시각 + 24시간(「제안값」)이다. 발급되면 고른 주문의 결제 진행 표시가 `가상계좌 입금 대기`가 되어 다른 묶음에 고를 수 없고, 묶음 결제 화면 위에 은행·계좌번호·입금하실 금액·입금 기한·[계좌번호 복사]를 보여 준다. 입금 기한이 지나면 묶음 결제는 `만료`, 주문들은 `결제 전`으로 돌아가고 화면에 「가상계좌 입금 기한이 지났습니다. 다시 골라 결제해 주세요.」를 보여 준다.
  - 가상계좌 발급이 실패하면 묶음 결제 기록은 `발급 실패`로 남고 주문은 `결제 전` 그대로다. 문구: 「가상계좌를 받지 못했습니다: {토스 오류 메시지} 다른 은행을 고르거나 카드로 결제해 주세요.」(SCR-048, POL-042, 「제안값」, spec-review 2026-12-03 #25)
  - 입금 기한이 지나 만료할 때 시스템은 토스 결제 상태를 먼저 **반드시** 조회해야 한다. 입금이 끝났으면 만료 대신 결제 완료로 반영한다. 묶음 결제가 이미 `결제완료`·`만료`이면 다시 처리하지 않고, 주문이 그 묶음 결제에 연결되어 있을 때만 `결제 전`으로 되돌린다(「제안값」, spec-review 2026-12-03 #24).
  - 시스템은 결제 완료를 연결 주문 전체에 한 트랜잭션으로 **반드시** 반영해야 한다(일부 주문만 `결제완료`가 되는 일이 없다). 반영하지 못하면 처리 기록 `BUNDLE_APPLY_FAILED`를 남기고 관리자가 [결제 상태 확인](POL-072)으로 다시 반영한다(「제안값」, #23).
  - 결제가 끝나면 「결제가 끝났습니다. 주문 {n}건 · {금액}원」과 [결제 영수증] [거래명세서]를 보여 준다.
- **예외**
  - 묶음 결제 기록은 ID·그룹·금액·결제수단·상태(`결제 대기`·`결제완료`·`만료`·`실패`·`발급 실패`)·토스 결제 키·결제 완료 시각·연결 주문 ID 목록을 갖고, 각 주문은 묶음 결제 ID를 갖는다(결제 1건 = 주문 여러 건, D-84 ④ — D-11의 구독 예외). 결제 순번은 주문마다 결제 완료 시각 → 주문번호 순으로 매긴다(POL-029).
  - 묶음 결제한 주문 하나를 관리자가 취소·감액하면 그 묶음 결제의 토스 결제를 그 주문의 감액분만 부분 취소한다(POL-021, POL-072).
  - 결제 기한·기한 임박 알림·자동 취소는 없다(POL-028, POL-040). 주문하자마자 결제하면 선결제, 나중에 하면 후결제다(D-84).
  - 같은 그룹 담당자 누구나 결제할 수 있다(POL-039, D-41). 결제 완료 알림은 묶음 결제를 시작한 담당자에게 간다(POL-040).
  - 관리자 화면·미수 표시는 POL-072다.
  - [예치금으로 결제]는 묶음 결제 기록을 만들지 않는다. 다 채운 주문은 주문마다 결제수단 `예치금`으로 `결제완료`가 되고, 결제 완료 알림(POL-040 「결제 완료」)과 거래명세서(`/orders/{id}/statement`, POL-049)도 주문마다다(「제안값」, spec-review 2026-12-03 #10).
- **검증 의사코드**:

  ```js
  function checkBundleOrders(user, list) {                                 // 카드·가상계좌·예치금 공통(#1)
    if (!list.length) return block("EMPTY", { status: 400 });
    for (const o of list) {
      if (o.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });
      if (o.kind !== "구독" || o.status !== "미수" || o.paymentStatus !== "결제 전") return block("AMOUNT_CHANGED", { status: 409 });
    }
    return ok();
  }
  function startBundle(user, orderIds, shownTotal, method) {               // POST /api/subscriptions/payments
    return db.tx(t => {
      const list = t.lockOrders(orderIds);                                  // 주문 잠금(ID 오름차순) — 동시 시작 차단(#23)
      const c = checkBundleOrders(user, list); if (c.failed) return c;
      const total = sum(list.map(o => amounts(o).pay));
      if (total !== shownTotal) return block("AMOUNT_CHANGED", { status: 409 });
      const bp = bundlePayments.create({ id: nextId("SP"), groupId: user.groupId, orderIds, amount: total, method, status: "결제 대기", ownerId: user.id }, t);   // groupId: 알림(#11)
      if (method === "가상계좌") {
        const v = issueVirtualAccount(bp, { amount: total, dueAt: now() + hours(24) });   // POL-042
        if (v.failed) { bundlePayments.update(bp.id, { status: "발급 실패" }, t); return v; }   // 주문은 `결제 전` 그대로(#25)
        list.forEach(o => orders.update(o.id, { paymentStatus: "가상계좌 입금 대기", bundlePaymentId: bp.id }, t));
      }
      return ok({ tossOrderId: bp.id, amount: total });
    });
  }
  function confirmBundleCard(bp, paymentKey, amount) {                      // 카드 승인 요청 직전(POL-041)
    return db.tx(t => {
      const list = t.lockOrders(bp.orderIds);
      if (amount !== bp.amount || list.some(o => o.status !== "미수" || o.paymentStatus !== "결제 전")) {
        bundlePayments.update(bp.id, { status: "실패" }, t); return block("AMOUNT_CHANGED", { status: 409 });   // 승인하지 않는다(#23)
      }
      const r = toss.confirm(paymentKey, bp.id, amount); if (r.failed) return r;   // POL-041
      return onBundlePaid(bp, r.approvedAt, t);
    });
  }
  function onBundlePaid(bp, paidAt, t) {                                    // 카드 승인 성공 또는 입금 확인(POL-029) — 한 트랜잭션
    const cur = t.lockBundle(bp.id); if (cur.status === "결제완료") return ok("dup");
    for (const o of orders.getMany(bp.orderIds, t)) transition(o, "결제완료", { paidAt, method: bp.method, bundlePaymentId: bp.id }, t);
    bundlePayments.update(bp.id, { status: "결제완료", paidAt }, t);
    t.afterCommit(() => notify("BUNDLE_PAID", bp, {}));                     // POL-040·049 — PDF는 notify가 만든다
    return ok();
  }
  function onBundleExpired(bp) {                                            // 가상계좌 입금 기한 경과(#24)
    return db.tx(t => {
      const cur = t.lockBundle(bp.id);
      if (cur.status !== "결제 대기") return ok("skip");                     // 이미 결제완료·만료
      const pay = toss.getPayment(bp.id);                                   // 만료 직전 입금이 웹훅보다 먼저 왔는지
      if (pay.status === "DONE") return onBundlePaid(cur, pay.approvedAt, t);
      bundlePayments.update(bp.id, { status: "만료" }, t);
      for (const o of t.lockOrders(bp.orderIds))
        if (o.bundlePaymentId === bp.id) orders.update(o.id, { paymentStatus: "결제 전", bundlePaymentId: null }, t);
      return ok();
    });
  }
  function depositForBundle(user, orderIds, shownUse) {
    return db.tx(t => {
      const bal = t.lockGroupDeposit(user.groupId);
      const list = t.lockOrders(orderIds).sort(byWeekThenOrderNo);
      const c = checkBundleOrders(user, list); if (c.failed) return c;      // 그룹·종류·상태(#1)
      let left = Math.min(bal, sum(list.map(o => amounts(o).pay)));
      if (left <= 0 || left !== shownUse) return block("DEPOSIT_CHANGED", { status: 409 });
      for (const o of list) {
        const use = Math.min(left, amounts(o).pay); if (use <= 0) break;
        o.depositUsed += use; left -= use;
        depositLedger.append(o.groupId, { kind: "주문 사용", amount: -use, orderId: o.id, by: user.id }, t);
        if (amounts(o).pay === 0) {
          transition(o, "결제완료", { paidAt: now(), method: "예치금" });   // POL-065 — 묶음 결제 기록 없음(#10)
          t.afterCommit(() => notify("PAID", o, { method: "예치금", depositUsed: o.depositUsed }));   // POL-040 주문마다
        }
      }
      return ok();
    });
  }
  ```

- **관련 요구사항**: REQ-064, REQ-053, REQ-040
- **관련 화면**: SCR-047, SCR-048, SCR-034
- **관련 테스트**: TC-431, TC-432, TC-433, TC-434, TC-435, TC-436, TC-447, TC-454, TC-458, TC-459, TC-460

## 4. 알림 정책

> 시스템은 **텔레그램 봇으로 주문을 낸 담당자에게** 주문·결제 알림을 보낸다 (D-43, POL-040). SMS·카카오 알림톡·푸시·메일은 없다(문자·알림톡은 병행하지 않는다, D-86). 판매 오픈 안내는 시스템이 만든 문구를 관리자가 복사해 텔레그램 먹거리 소통방에 직접 올린다(D-13, POL-032). 사이트 안 공지·팝업은 관리자가 올리고 담당자 화면에 보여 준다(D-47, POL-046).

### POL-032 판매 오픈 안내 문구

- **규칙** (한 문장): 관리자가 `판매중` 판매를 1개 이상 고르면 시스템이 아래 틀로 안내 문구를 만들고, [복사]를 누르면 문구 전체가 클립보드에 들어간다(「제안값」 문구 틀).

  ```text
  [와일드오차드 판매 안내]
  · {상품명} {단가}원/{단위} — {판매 수량}{단위} 판매 ({출고 안내})
  · {상품명} {단가}원/{단위} — {판매 수량}{단위} 판매
  주문: {서비스 주소}
  주문 후 {결제 기한 시간}시간 안에 카드나 가상계좌로 결제해 주세요. 지나면 자동 취소됩니다.
  결제가 먼저 끝난 주문부터 출고됩니다.
  ```

- **적용 시점**: [판매 오픈] 완료 직후의 안내 창, 관리자 상품 관리의 [안내 문구 만들기]
- **위반/실패 시 처리**
  - 고른 판매가 0개면 [문구 만들기]가 비활성이다.
  - `판매중`이 아닌 판매는 고를 수 없다.
  - 복사에 성공하면 「복사되었습니다」, 브라우저가 복사를 막으면 「복사하지 못했습니다. 문구를 길게 눌러 직접 복사해 주세요.」를 보여 준다.
- **예외**: 문구는 고른 순서대로 상품 줄을 넣는다. 출고 안내가 비어 있으면 괄호째 뺀다. 금액은 천 단위 쉼표를 넣는다(예: 12,000원). 게시 여부는 시스템이 확인하지 않는다. `{서비스 주소}`·`{결제 기한 시간}`은 운영 설정값이다(POL-034).
- **검증 의사코드**:

  ```js
  function noticeText(saleList) {
    if (saleList.length === 0 || saleList.some(s => s.status !== "판매중")) return block("NOTICE_SELECTION");
    const won = n => n.toLocaleString("ko-KR");
    const lines = saleList.map(s => `· ${s.productName} ${won(s.price)}원/${s.unit} — ${won(s.saleQty)}${s.unit} 판매`
                                    + (s.shipNote ? ` (${s.shipNote})` : ""));
    return ok(["[와일드오차드 판매 안내]", ...lines, `주문: ${settings.serviceUrl}`,
      `주문 후 ${settings.paymentDeadlineHours}시간 안에 카드나 가상계좌로 결제해 주세요. 지나면 자동 취소됩니다.`,
      "결제가 먼저 끝난 주문부터 출고됩니다."].join("\n"));
  }
  ```

- **관련 요구사항**: REQ-013
- **관련 화면**: SCR-020, SCR-025, SCR-029
- **관련 테스트**: TC-067, TC-068

### POL-040 텔레그램 알림

- **규칙** (한 문장): 시스템은 **주문을 제출한 담당자가 텔레그램을 연결해 둔 경우에만** 아래 7가지 이벤트마다 봇 메시지를 1번 보내고(결제 완료·구독 묶음 결제 완료는 거래명세서 PDF를 **반드시** 붙인다, D-86), 실패하면 **1·5·15분 뒤 최대 3번** 다시 보내며, 알림 실패는 주문·결제 처리에 영향을 주지 않는다(「제안값」 문구·재시도·임박 시각) (D-43, D-125).

  | 이벤트 | 보내는 때 | 문구 |
  |---|---|---|
  | 가상계좌 발급 | 발급 직후 | 「[와일드오차드] 주문 {주문번호} 가상계좌가 발급되었습니다.<br>{은행} {계좌번호}<br>입금하실 금액 {금액}원<br>{결제 기한}까지 입금해 주세요. 지나면 주문이 자동 취소됩니다.」 |
  | 결제 기한 임박 | 결제 기한 6시간 전, 그때 `결제대기`면 1번 | 「[와일드오차드] 주문 {주문번호}이(가) 아직 결제되지 않았습니다. {결제 기한}이 지나면 자동 취소됩니다.」 |
  | 결제 완료 | `결제완료`가 된 직후 | 「[와일드오차드] 주문 {주문번호} 결제가 완료되었습니다. {금액}원 · {결제수단}<br>거래명세서를 함께 보내 드립니다.」 + 거래명세서 PDF |
  | 구독 묶음 결제 완료 | 묶음 결제가 확인된 직후(POL-071) | 「[와일드오차드] 구독 결제가 완료되었습니다. 주문 {n}건({첫 주문번호} 외 {n−1}건) · {금액}원 · {결제수단}<br>거래명세서를 함께 보내 드립니다.」 + 거래명세서 PDF |
  | 자동 취소 | 자동 취소 직후 | 「[와일드오차드] 주문 {주문번호}이(가) 결제 기한({결제 기한})까지 결제되지 않아 자동 취소되었습니다. 필요하면 다시 주문해 주세요.」 |
  | 구독 수량 변경 | 관리자가 `미수` 구독 주문의 수량을 바꾼 직후(늘리기·줄이기, 전체 취소 제외, POL-072) | 「[와일드오차드] 구독 주문 {주문번호}의 수량이 바뀌었습니다({상품명} {전}{단위} → {후}{단위}). 바뀐 결제할 금액은 {금액}원입니다.」(「제안값」, spec-review 2026-12-03 #27) |
| 취소·환불 | 관리자 취소·부족 처리 확정·기한 후 결제·담당자의 결제 후 취소(POL-020)·구독 수량 변경 중 결제완료 감액과 전체 취소(POL-072) 직후 | 「[와일드오차드] 주문 {주문번호}에서 {상품명} {n}{단위}이(가) 취소되었습니다({취소 사유}). {환불 안내}」 |

  취소·환불 알림의 `{취소 사유}`는 관리자 취소면 「관리자 취소: {관리자가 적은 사유}」다 (D-99, POL-021). 결제 완료 알림의 `{금액}`은 합계 금액(예치금 사용액 포함)이고 `{결제수단}`은 `카드`·`가상계좌`·`예치금`이다. 예치금을 일부 쓴 카드·가상계좌 결제면 `{결제수단}` 뒤에 「(예치금 {e}원 사용)」을 붙인다(예: 「75,130원 · 카드(예치금 20,000원 사용)」). 둘째 줄 「거래명세서를 함께 보내 드립니다.」와 PDF는 결제수단 `예치금`에도 **반드시** 붙인다(D-86). PDF를 만들지 못하면 둘째 줄도 빼야 한다(아래 예외). 취소·환불·자동 취소 알림은 예치금을 돌려줬으면 문구 끝에 「예치금 {n}원을 돌려드렸습니다.」를 붙인다(「제안값」).

  `{환불 안내}`: 카드 「카드 결제가 {금액}원 취소되었습니다.」(토스 결제 취소가 실패해 환불 기록이 `환불 실패`이면 「카드 결제 취소가 처리되지 않아 관리자가 확인한 뒤 환불합니다.」, spec-review 2026-12-03 #13) / 가상계좌 「환불 금액 {금액}원 — 환불 받을 계좌를 관리자에게 알려 주세요.」(담당자가 환불 계좌를 넣고 취소한 주문은 「환불 금액 {금액}원 — 관리자가 확인한 뒤 넣어 주신 계좌로 보내 드립니다.」) / 결제 전 「바뀐 결제 금액은 {금액}원입니다. 다시 결제해 주세요.」 (`<br>`는 줄바꿈). 여러 상품이 줄면 「{상품명} {n}{단위}, {상품명} {n}{단위}」로 잇는다. 주문 전체가 취소되면 「주문 {주문번호}이(가) 취소되었습니다({취소 사유}). {환불 안내}」를 쓴다. 단 **결제 전 주문 전체 취소**(부족 처리·관리자 취소로 `결제대기` 주문이 통째로 취소)는 `{환불 안내}` 대신 「결제 전이라 환불할 금액은 없습니다. 필요하면 다시 주문해 주세요.」를 쓴다(가상계좌를 받았던 주문은 「받은 가상계좌는 취소되었습니다.」를 이어 붙인다). 예: 「[와일드오차드] 주문 261124-0007이 취소되었습니다(재고 부족 취소). 결제 전이라 환불할 금액은 없습니다. 필요하면 다시 주문해 주세요.」 자동 취소·결제 전 주문 전체 취소 알림에도 돌려준 예치금이 있으면 끝에 「 예치금 {n}원을 돌려드렸습니다.」를 붙인다.

- **적용 시점**: 위 이벤트가 일어나는 처리(POL-016·021·028·029·030·042·065), 기한 임박 작업(1분 주기), 담당자 텔레그램 로그인(채팅 ID 저장 — 봇 메시지 권한이 있을 때만, POL-073, D-131), 관리자의 텔레그램 연결 해제 `DELETE /api/admin/members/{id}/telegram`(POL-073), 봇 웹훅 `POST /api/telegram/webhook`(관리자 알림 연결, POL-056), 발송 작업(보내기 직전 알림 채팅 ID 조회, spec-review 2026-12-03 #3)
- **위반/실패 시 처리**
  - **담당자 채팅 ID**: 시스템은 담당자가 텔레그램으로 로그인할 때 토큰 응답의 `scope`에 `telegram:bot_access`가 있을 때만 텔레그램 사용자 ID를 알림 채팅 ID로 **반드시** 저장해야 한다 (D-125, D-131, POL-073). 없으면 시스템은 알림 채팅 ID를 **반드시** 비워야 한다. 이때도 로그인은 그대로 진행한다 (D-131). 시스템은 담당자에게 [텔레그램 연결]·[연결 해제]와 연결 코드 흐름을 **절대** 제공해서는 안 된다 (D-125). 담당자 내 정보는 읽기 전용 「텔레그램 연결됨 · {텔레그램 이름}」과 안내 「알림은 이 텔레그램으로 갑니다.」를 보여 준다. 텔레그램 이름이 비어 있으면 「텔레그램」으로 보인다(POL-073 #35). 알림 채팅 ID가 없으면 안내 대신 「텔레그램 연결됨 · {텔레그램 이름}」 아래 「알림이 꺼져 있습니다. 다시 로그인할 때 메시지 받기를 허용해 주세요.」를 보여 준다 — 메시지 받기를 거절한 경우(D-131)와 봇 차단으로 채팅 ID가 지워진 경우(spec-review 2026-12-03 #33)가 같다. 관리자가 [텔레그램 연결 해제](POL-073)를 하면 채팅 ID도 지워지고, 다음 텔레그램 로그인 때 다시 저장된다.
  - **관리자 알림 연결**(POL-056에서 쓴다, D-106): 관리자가 내 정보에서 [텔레그램 연결]을 누르면 32자 연결 코드(30분 유효)를 만들고 링크 `https://t.me/{봇 이름}?start={연결 코드}`를 연다. 봇이 `/start {연결 코드}`를 받으면 채팅 ID를 그 계정에 저장하고 봇으로 답한다(답장 문구는 POL-056). 만료·없는 코드면 봇이 답한다: 「연결 시간이 지났습니다. 내 정보에서 [텔레그램 연결]을 다시 눌러 주세요.」 [연결 해제]는 채팅 ID를 지우고 「텔레그램 연결을 해제했습니다」를 보여 준다.
  - 보낼 때 텔레그램이 봇이 차단됐다고 응답하면 다시 보내지 않고 알림 채팅 ID를 지운다. 이때 시스템은 그 채팅 ID를 가진 모든 계정(담당자·직원)의 알림 채팅 ID를 **반드시** 지워야 한다 — 겸직자는 두 계정이 같은 채팅 ID를 쓴다 (spec-review 2026-12-03 #34). 관리자의 담당자 연결 해제(POL-073)는 담당자 계정의 채팅 ID만 지운다. 처리 기록에 남긴다. 담당자의 채팅 ID는 다음 텔레그램 로그인에서 메시지 받기를 허용할 때 다시 저장된다(D-125, D-131).
  - 3번 다시 보내도 실패하면 처리 기록(POL-035)에 남기고 멈춘다. 화면 문구는 없다.
  - 알림 채팅 ID가 없는 담당자에게는 보내지 않는다(주문 상세 문구로만 안내).
  - 알림 큐에는 받을 계정 ID만 저장한다. 시스템은 발송 작업에서 보내기 직전에 그 계정의 현재 알림 채팅 ID를 **반드시** 읽어야 한다. 없으면 시스템은 보내지 않고 처리 기록 `NOTIFY_SKIPPED_NO_CHAT`을 남긴다(재시도하지 않음, spec-review 2026-12-03 #3). 해제·번호 수정·봇 차단 전에 큐에 쌓인 알림도 이 규칙을 따른다.
- **예외**
  - 수령인 이름·주소·연락처는 메시지에 넣지 않는다.
  - 같은 이벤트는 (주문 ID, 이벤트, 기준 값) 키로 한 번만 보낸다. 기준 값은 부분 취소·환불이면 환불 기록 ID, 구독 수량 변경(POL-072)이면 그 변경의 처리 기록 ID, 나머지는 주문 ID다(spec-review 2026-12-03 #28).
  - 결제 기한 임박 알림은 결제 기한이 6시간 이하로 설정돼 접수 순간 이미 6시간 안이면 보내지 않는다.
  - 주문자가 사용 중지되었거나 그룹을 옮겼으면 보내지 않는다. 알림은 주문자에게만 가며 같은 그룹의 다른 담당자에게는 가지 않는다(「제안값」).
  - 금액은 천 단위 쉼표, 시각은 0장 표기 형식이다. 봇 토큰과 봇 웹훅 비밀 토큰은 서버 환경 변수로만 둔다(NFR-006). 관리자는 관리 알림(POL-056)용으로 연결할 수 있고, 관리자에게는 이 표의 담당자 알림을 보내지 않는다.
  - 담당자 채팅 ID는 텔레그램 로그인 때 받는다 (D-125 — D-106의 담당자 몫을 바꿈). 관리자 채팅 ID는 위 관리자 알림 연결 흐름으로 받는다 (D-106). 시스템은 문자(SMS)·알림톡을 **절대** 보내서는 안 된다 (D-86).
  - 결제 완료·구독 묶음 결제 완료 알림은 거래명세서 PDF(POL-049) 파일에 문구를 설명(caption)으로 붙여 보낸다. PDF를 만들지 못하면 둘째 줄 「거래명세서를 함께 보내 드립니다.」를 뺀 첫 줄만 글 메시지로 보내고 처리 기록에 `STATEMENT_PDF_FAILED`로 남긴다(「제안값」, spec-review 2026-12-03 #14). 묶음 결제 알림의 중복 키 기준 값은 묶음 결제 ID다.
  - 시스템은 구독 주문(`미수`)에 결제 기한 임박·자동 취소 알림을 **절대** 보내서는 안 된다(POL-028).
- **검증 의사코드**:

  ```js
  const RETRY_MIN = [1, 5, 15], URGENT_BEFORE_H = 6, LINK_TTL_MIN = 30;
  function notify(event, order, vars) {
    const u = users.get(order.ownerId);
    if (!u?.telegramChatId || u.status !== "사용" || u.groupId !== order.groupId) return ok("skip");
    const key = `${order.id}:${event}:${vars.refundId ?? vars.changeId ?? order.id}`;   // changeId: 구독 수량 변경 처리 기록(#28)
    if (notifications.exists(key)) return ok("dup");
    const file = ["PAID", "BUNDLE_PAID"].includes(event) ? tryStatementPdf(order) : null;   // D-86 — 실패면 null + STATEMENT_PDF_FAILED
    notifications.insert({ key, userId: u.id, text: render(event, order, { ...vars, withPdf: !!file }), file, tries: 0 });   // 받을 계정 ID만 저장(spec-review 2026-12-03 #3), file 저장(#12), 둘째 줄은 withPdf일 때만(#14)
    return ok();
  }
  async function sendWorker(n) {
    const chatId = users.get(n.userId)?.telegramChatId;              // 보내기 직전에 현재 알림 채팅 ID를 읽음(#3)
    if (!chatId) { notifications.done(n.key); return audit("NOTIFY_SKIPPED_NO_CHAT", { key: n.key, target: n.userId }); }   // 보내지 않음, 재시도 없음(#3)
    const r = n.file ? await telegram.sendDocument(chatId, n.file, n.text) : await telegram.sendMessage(chatId, n.text);   // D-86 거래명세서 PDF
    if (r.ok) return notifications.done(n.key);
    if (r.blocked) { users.clearChatId(chatId); return audit("TELEGRAM_BLOCKED", { key: n.key }); }   // 그 채팅 ID를 가진 모든 계정(담당자·직원)의 채팅 ID를 지움(#34) — 담당자는 다음 텔레그램 로그인 때 다시 저장(D-125, D-131)
    if (n.tries >= RETRY_MIN.length) return audit("TELEGRAM_FAILED", { key: n.key });
    notifications.retryAt(n.key, now() + RETRY_MIN[n.tries] * 60e3);
  }
  function urgentJob() {                                  // 1분마다
    for (const o of orders.find({ status: "결제대기", deadlineAtLte: now() + hours(URGENT_BEFORE_H) }))
      if (o.deadlineAt - o.createdAt > hours(URGENT_BEFORE_H)) notify("DEADLINE_SOON", o, { deadline: o.deadlineAt });
  }
  function onBotStart(req, code, chatId) {                // 관리자 알림 연결만(POL-056) — 담당자는 POL-073
    if (req.headers["x-telegram-bot-api-secret-token"] !== env.TELEGRAM_WEBHOOK_SECRET) return http401();
    const link = telegramLinks.find(code);
    if (!link || link.createdAt + LINK_TTL_MIN * 60e3 < now()) return telegram.sendMessage(chatId, MSG.LINK_EXPIRED);
    users.update(link.userId, { telegramChatId: chatId }); telegramLinks.delete(code);
    return telegram.sendMessage(chatId, MSG.LINKED(users.get(link.userId)));
  }
  ```

- **관련 요구사항**: REQ-033, REQ-047, REQ-040, REQ-064
- **관련 화면**: SCR-016, SCR-028
- **관련 테스트**: TC-155, TC-164, TC-169, TC-170, TC-175, TC-182, TC-189, TC-202, TC-203, TC-204, TC-205, TC-206, TC-330, TC-418, TC-419, TC-420, TC-453, TC-454, TC-455, TC-459, TC-461, TC-462, TC-469, TC-488

### POL-056 관리자 텔레그램 알림

- **규칙** (한 문장): 텔레그램을 연결한 `사용` 관리자는 아래 **6가지 운영 이벤트**를 알림으로 받고, 관리자마다 이벤트별로 켜고 끌 수 있으며(기본 모두 켬), 보내기·재시도·중복 방지는 POL-040과 같다(「제안값」 문구·이벤트 목록) (D-54).

  | 이벤트 | 보내는 때 | 문구 |
  |---|---|---|
  | 환불 실패 | PG 환불 요청이 실패한 직후(POL-021) | 「[와일드오차드 관리] 환불 실패 — 주문 {주문번호} {금액}원 ({실패 사유}). 주문 현황의 환불 실패 탭에서 처리해 주세요.」 |
  | 환불 계좌 필요 | 가상계좌 결제 주문에 환불대기가 생긴 직후(관리자 취소·부족 처리·기한 후 결제) | 「[와일드오차드 관리] 환불 계좌 입력 필요 — 주문 {주문번호} {금액}원 ({그룹}). 담당자에게 환불 계좌를 받아 입력해 주세요.」 |
  | 결제 확인 필요 | 승인 금액 불일치·모르는 주문 웹훅(POL-029) | 「[와일드오차드 관리] 결제 확인 필요 — {내용}」 |
  | 취소된 주문의 결제 | 취소된 주문에 결제가 들어온 직후(POL-030) | 「[와일드오차드 관리] 취소된 주문에 결제가 들어왔습니다 — 주문 {주문번호} {금액}원. 주문 현황에서 확인해 주세요.」 |
  | 자동 작업 실패 | 자동 취소·자동 마감·파기 작업이 실패한 직후 | 「[와일드오차드 관리] 자동 작업 실패 — {작업 이름} {시각}. 처리 기록을 확인해 주세요.」 |
  | 판매 매진 | `판매중` 판매의 남은 수량이 0이 된 직후 | 「[와일드오차드 관리] {상품명} {MM/DD} 오픈 판매 남은 수량이 0이 되었습니다(판매 수량 {n}{단위}).」 |

  `{내용}`: 「주문 {주문번호} 승인 금액이 결제할 금액과 다릅니다({토스 금액}원 / {결제 금액}원)」 또는 「모르는 주문의 웹훅을 받았습니다(토스 주문 ID {토스 주문 ID})」. `{작업 이름}`: `자동 취소` / `자동 마감` / `파기`.

- **적용 시점**: 위 이벤트가 일어나는 처리(POL-013·014·021·028·029·030·038) 안(알림 생성은 같은 트랜잭션, 발송은 별도 작업), 관리자 텔레그램 연결 `POST /api/me/telegram/link`(관리자만 — 담당자는 텔레그램 로그인 때 연결, POL-073), 연결 해제 `DELETE /api/me/telegram`, 알림 설정 `PUT /api/me/admin-alerts`, 봇 웹훅 `POST /api/telegram/webhook`
- **위반/실패 시 처리**
  - 연결 방법은 POL-040과 같다(32자 코드·30분). 봇 답장 문구만 다르다: 「와일드오차드 관리 알림이 연결되었습니다. {이름} 님(관리자)」. 만료·없는 코드 문구와 [연결 해제] 문구는 POL-040과 같다.
  - 담당자가 관리 알림 설정 API를 부르면 POL-033의 HTTP 403 `FORBIDDEN`.
  - 발송 실패 재시도(1·5·15분 뒤 최대 3번)·봇 차단 시 연결 해제·처리 기록은 POL-040과 같다.
  - 판매 매진은 같은 판매에 대해 **1시간에 1번**까지만 보낸다(취소로 다시 늘었다가 0이 되는 경우, 「제안값」). 나머지 이벤트의 중복 키는 (이벤트, 대상 ID — 환불 기록 ID / 주문 ID / 웹훅 이벤트 ID / 작업 실행 ID, 관리자 ID)다.
  - 알림 설정을 바꾸면 바로 저장하고 「저장되었습니다」를 보여 준다.
- **예외**
  - 수령인 이름·주소·연락처는 넣지 않는다.
  - 연결된 관리자가 없으면 보내지 않는다(대시보드 시스템 경고로만 보임, POL-053).
  - 관리자가 사용 중지되면 그 관리자의 텔레그램 연결을 해제한다.
  - 알림 끄기는 그 관리자에게만 적용된다.
  - 담당자 알림(POL-040)과 같은 봇을 쓴다. 관리자에게는 POL-040의 담당자 알림을 보내지 않는다.
- **검증 의사코드**:

  ```js
  const ADMIN_EVENTS = ["REFUND_FAILED", "REFUND_ACCOUNT_NEEDED", "PAYMENT_CHECK", "PAID_AFTER_CANCEL", "JOB_FAILED", "SOLD_OUT"];
  const SOLD_OUT_GAP_MIN = 60;
  function notifyAdmins(ev, ref, vars) {                    // ref: 환불 기록 ID / 주문 ID / 웹훅 이벤트 ID / 작업 실행 ID / 판매 ID
    if (ev === "SOLD_OUT") {
      if (lastSoldOutAlertAt(ref) > now() - SOLD_OUT_GAP_MIN * 60e3) return ok("throttled");
      setLastSoldOutAlertAt(ref, now());
    }
    for (const a of users.find({ role: "관리자", status: "사용" })) {
      if (!a.telegramChatId || a.adminAlerts?.[ev] === false) continue;   // 기본 켬
      const key = ev === "SOLD_OUT" ? `${ev}:${ref}:${now()}:${a.id}` : `${ev}:${ref}:${a.id}`;
      if (notifications.exists(key)) continue;
      notifications.insert({ key, userId: a.id, text: renderAdmin(ev, vars), tries: 0 });   // 받을 계정 ID만(POL-040 #3) — 발송·재시도는 POL-040 sendWorker
    }
    return ok();
  }
  function setAdminAlerts(user, prefs) {
    if (user.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    users.update(user.id, { adminAlerts: pick(prefs, ADMIN_EVENTS) });
    return ok();
  }
  function onStaffChange(u) { if (u.role !== "관리자" || u.status !== "사용") users.update(u.id, { telegramChatId: null }); }
  ```

- **관련 요구사항**: REQ-047
- **관련 화면**: SCR-016, SCR-036
- **관련 테스트**: TC-171, TC-172, TC-179, TC-183, TC-187, TC-207, TC-208, TC-209, TC-210, TC-211

### POL-046 공지·팝업

- **규칙** (한 문장): 관리자는 공지를 **제목 1~40자, 본문 0~2,000자(줄바꿈만), 이미지 0~1장(jpg·png·webp, 5MB 이하), 게시 시작·종료 일시(종료는 시작 뒤, 비우면 계속), [팝업으로 보이기], [위에 고정]**으로 올리고, 대상은 **담당자 전체**이며(그룹 지정 없음, 「제안값」, OI-33), 담당자가 첫 화면인 주문하기(SCR-008)를 열 때 **게시 중인 팝업 공지를 최근 순으로 최대 3개** 차례로 보여 준다(「제안값」 3개) (D-47).
- **적용 시점**: 관리자 공지 관리(SCR-033) `GET/POST/PUT/DELETE /api/admin/notices`, 담당자 공지 목록·상세 `GET /api/notices`, `GET /api/notices/{id}`, 담당자 주문하기(SCR-008) 진입 시 팝업 `GET /api/notices/popups`, 주문하기·상품 보기 공지 띠
- **위반/실패 시 처리**
  - 제목이 비었거나 40자를 넘으면 차단한다. HTTP 400, 문구: 「제목을 확인해 주세요. 1~40자입니다.」 본문이 2,000자를 넘으면 공통 문구 「본문은 2,000자까지 쓸 수 있습니다.」(`TOO_LONG`)
  - 이미지 형식·크기가 맞지 않으면 받지 않는다. 문구: 「이미지는 jpg·png·webp 파일, 5MB까지 올릴 수 있습니다.」 2장째는 올릴 수 없다(기존 이미지를 바꾼다).
  - 게시 시작은 필수다. 비운 채 저장하면 「게시 시작을 입력해 주세요.」(0장 필수 입력 공통 문구)로 막는다. 게시 시작·종료 칸 모두 값이 있으면 칸 안 지우기 X가 보이고, 수정 화면에는 저장된 값으로 돌리는 [되돌리기]가 있다(디자인 규칙 3-3·R1).
  - 게시 종료 일시가 시작 일시보다 앞이거나 같으면 차단한다. HTTP 400, 문구: 「게시 종료 일시는 시작 일시보다 뒤여야 합니다.」
  - 공지 상태는 저장값이 아니라 시각으로 계산한다: 시작 전 `게시 예정`, 시작~종료 `게시 중`, 종료 뒤 `게시 종료`.
  - 삭제는 확인 창을 거친다. 문구: 「{제목} 공지를 지울까요? 지운 공지는 되돌릴 수 없습니다.」 [지우기] [취소]
  - 팝업: 주문하기(첫 화면)를 열 때 `게시 중`이면서 [팝업으로 보이기]인 공지를 게시 시작 최근 순으로 최대 3개, 하나씩 띄운다. 버튼은 [닫기] [오늘 하루 보지 않기]. [오늘 하루 보지 않기]를 누르면 그 기기 브라우저에 공지 ID별로 그날 23:59(KST)까지 기억하고 다시 띄우지 않는다(「제안값」, 브라우저 저장소). [닫기]는 같은 날 주문하기를 다시 열면 또 뜬다.
  - 공지 목록(SCR-032): `게시 중` 공지만, [위에 고정] 먼저 → 게시 시작 최근 순. 없으면 「공지가 없습니다.」
  - 공지 띠(주문하기·상품 보기 맨 위, 「제안값」 — 11/30 회의 「공지가 너무 아래 있다」): 가장 최근 고정 공지(없으면 가장 최근 공지)의 제목 1줄. 누르면 공지 상세. 게시 중 공지가 없으면 띠를 숨긴다.
  - `게시 예정`·`게시 종료` 공지나 없는 ID를 담당자가 열면 HTTP 404, 문구: 「찾는 공지가 없습니다.」
- **예외**: 공지 진입 경로는 주문하기·상품 보기 공지 띠와 내 정보의 [공지사항] 메뉴다. 본문은 글자 그대로 출력하고 줄바꿈만 살린다(스크립트 삽입 방지). 이미지는 긴 변 1,600px로 줄여 저장한다(POL-012와 같은 방식). 관리자는 [미리보기]로 담당자 화면 모습을 본다. 공지 등록·수정·삭제는 처리 기록에 남긴다(POL-035). 그룹·지역별 대상 지정은 OI-33에서 판단한다.
- **검증 의사코드**:

  ```js
  const POPUP_MAX = 3;
  function checkAnnouncement(n) {
    const t = String(n.title ?? "").trim();
    if (!t || t.length > 40) return block("NOTICE_TITLE", { status: 400 });
    if ((n.body ?? "").length > 2000) return block("TOO_LONG", { status: 400, field: "본문", max: 2000 });
    if (n.endAt && n.startAt && n.endAt <= n.startAt) return block("NOTICE_PERIOD", { status: 400 });
    return ok();
  }
  const noticeState = (n, t = now()) => t < n.startAt ? "게시 예정" : (!n.endAt || t <= n.endAt) ? "게시 중" : "게시 종료";
  function popupsFor(member, dismissedToday /* 브라우저가 보낸 오늘 숨긴 공지 ID */) {
    return notices.all().filter(n => noticeState(n) === "게시 중" && n.popup && !dismissedToday.includes(n.id))
      .sort((a, b) => b.startAt - a.startAt).slice(0, POPUP_MAX);
  }
  function listForMember() {
    return notices.all().filter(n => noticeState(n) === "게시 중")
      .sort((a, b) => (b.pinned - a.pinned) || (b.startAt - a.startAt));
  }
  ```

- **관련 요구사항**: REQ-037
- **관련 화면**: SCR-007, SCR-008, SCR-016, SCR-032, SCR-033
- **관련 테스트**: TC-092, TC-093, TC-094, TC-095, TC-096, TC-097, TC-372, TC-380

## 5. 권한/등급 정책

| 역할 | 설명 | 주요 권한 |
|---|---|---|
| 비로그인 | 로그인하지 않은 사람 | 로그인, 로그인 도움말, 약관·정책 보기 |
| 담당자 | 지역·구역 그룹에 속한 먹거리 담당자 (모바일·PC 반응형) | 자기 그룹의 판매중 상품 보기, 주소록, 주문 작성·조회·결제·결제 전 수정·송장 전 취소, 구독 신청·묶음 결제, 배송 조회, 같은 그룹 담당자 추가 |
| 관리자 | 와일드오차드 직원 (PC) | 모든 기능. 상품·판매, 그룹·담당자·사용자 관리, 결제·환불, 취소, 구독 주문 관리, 운영 설정, 출고 목록·박스 수·포장 묶음·송장 (D-89 — 역할 `물류` 없앰) |

### POL-033 역할별 접근 권한

- **규칙** (한 문장): 모든 API는 아래 표의 역할만 호출할 수 있고, **담당자는 자기 그룹의 주문·수령인만** 다룰 수 있으며(POL-039), **자기 자신의 상태는 바꿀 수 없다**. 역할은 `담당자`·`관리자` 둘이며, 시스템은 역할 `물류`를 만들거나 고를 수 있게 해서는 **절대** 안 된다 (D-89).

  | 기능 | 담당자 | 관리자 |
  |---|---|---|
  | 판매중 상품 보기·남은 수량·상품 상세·카테고리·검색(보기 전용) | ○ | ○ |
  | 공지 목록·상세·팝업 보기 | ○ | ○ |
  | 그룹 주문서 저장·상품 고르기·재주문 | ○ | — |
  | 결제 영수증·거래명세서(자기 그룹 주문·묶음 결제) | ○ | ○ |
  | 수령인별 정산표(자기 그룹 주문) | ○ | — |
  | 주소록(자기 그룹) | ○ | — |
  | 주문 작성·결제(카드·가상계좌·예치금)·그룹 주문 조회·결제 전 수정·송장 전 전체 취소(POL-020) | ○ | — |
  | 구독 신청·구독 묶음 결제(자기 그룹, POL-070·071) | ○ | — |
  | 같은 그룹 담당자 보기·추가 | ○ | — |
  | 텔레그램 연결·해제 | — (로그인 때 연결, POL-073) | ○ (관리 알림, POL-056) |
  | 관리 알림 켜기·끄기 | — | ○ |
  | 내 정보 | ○ | ○ |
  | 비밀번호 변경 | — | ○ (D-124) |
  | 전체 주문 조회·관리자 취소·배송지 수정·결제 상태 확인 | — | ○ |
  | 구독 주문 탭·구독 수량 변경(POL-072) | — | ○ |
  | 상품·사진·영상·고시·포장 중량 등록, 판매 관리 목록, 판매 등록(구독 판매 포함)·오픈·마감·할인가, 판매 수량 변경, 부족 처리, 안내 문구 | — | ○ |
  | 입고 등록·재고 조정, 재고 현황 | — | ○ |
  | 그룹 예치금 잔액·내역 보기(자기 그룹) | ○ | ○ |
  | 그룹 예치금 충전 기록·정정 | — | ○ |
  | 공지 관리(등록·수정·삭제·미리보기) | — | ○ |
  | 주문 현황 환불 대기·환불 실패 탭, 환불 계좌 입력, 환불 다시 시도·직접 환불 | — | ○ |
  | 그룹 관리, 담당자 등록·엑셀 일괄·그룹 이동·사용 중지, 직원 등록, 임시 비밀번호(직원 계정), 텔레그램 연결 해제(담당자 계정, POL-073) | — | ○ |
  | 출고 목록·박스 수·송장 엑셀·송장 업로드·송장 수정 | — | ○ |
  | 포장 묶음 만들기·빼기, 포장 리스트·박스별 품목표 받기 | — | ○ |
  | 송장번호 지우기(출고 대기로 되돌리기) | — | ○ |
  | 운영 설정, 상품 카테고리 설정(카테고리 목록·속성·배송비 규칙) | — | ○ |
  | 대시보드·운영 통계·처리 기록 조회·담당자 사용 현황·주문 엑셀 | — | ○ |

- **적용 시점**: 모든 `/api/*` 요청(POL-001·POL-008 다음), 역할별 메뉴 표시
- **위반/실패 시 처리**
  - 권한 없는 기능은 메뉴에 나오지 않는다. API는 HTTP 403, `{"code":"FORBIDDEN","message":"접근 권한이 없습니다."}`. 화면 URL로 들어오면 「접근 권한이 없습니다.」와 [첫 화면으로] 버튼을 보여 준다.
  - 담당자가 다른 그룹의 주문·수령인 ID로 요청하면 같은 403이다(존재 여부를 드러내지 않도록 404가 아닌 403으로 통일).
  - 자기 상태를 바꾸려 하면 차단한다. 문구: 「자기 계정의 상태는 바꿀 수 없습니다. 다른 관리자에게 요청해 주세요.」
- **예외**: 첫 배포 때 배포 설정 `BOOTSTRAP_ADMIN`(이름·휴대폰번호)으로 관리자 계정 1개를 만들고 초기 비밀번호를 서버 콘솔에 1번 출력한다(「제안값」). 관리자 계정은 관리자가 사용자 관리에서 등록하며(초기 비밀번호, POL-005), 직원 계정은 그룹이 없다. 담당자 계정은 그룹 관리·그룹 상세·내 정보에서만 만든다. 직원 역할이 `관리자` 하나뿐이라 역할 변경 기능은 없고, 직원 등록 화면에 역할 선택 칸이 없다 (D-89 — D-02의 물류 화면을 바꿈). 담당자를 직원으로, 직원을 담당자로 바꾸지 않는다. 같은 사람이 관리자와 그룹 담당자를 함께 맡으면 같은 휴대폰번호로 직원 계정 1개와 담당자 계정 1개를 따로 만든다 — 두 계정은 로그인 경로(직원 `/admin/login` 비밀번호, 담당자 텔레그램)와 세션이 서로 섞이지 않는다 (D-126). 자기 상태는 바꿀 수 없으므로 관리자는 최소 1명 남는다. 첫 화면: 담당자 주문하기(`/orders/new`, D-76 — `/`는 여기로), 관리자 대시보드(`/admin`, POL-053). 직원은 직원 로그인(`/admin/login`), 담당자는 담당자 로그인(`/login`)으로만 들어온다(POL-052). 직원 등록 `POST /api/admin/users` 요청에 `role` 값이 있어도 시스템은 그 값을 무시하고 `관리자`로 만든다(「제안값」, D-89).
- **검증 의사코드**:

  ```js
  const PERMS = {
    "sales.read": ["담당자", "관리자"], "recipients.group": ["담당자"], "orders.group": ["담당자"], "members.group": ["담당자"],
    "telegram.self": ["관리자"], "password.self": ["관리자"], "admin.alerts": ["관리자"], "me": ["담당자", "관리자"],   // 담당자 텔레그램은 로그인 때 연결(D-125), 비밀번호 없음(D-119)
    "notices.read": ["담당자", "관리자"], "cart.group": ["담당자"], "statement": ["담당자", "관리자"], "settlement.group": ["담당자"],   // statement의 그룹 범위는 POL-049 canSee
    "notices.admin": ["관리자"],
    "orders.admin": ["관리자"], "products.admin": ["관리자"], "payments.admin": ["관리자"], "users.admin": ["관리자"],
    "logistics": ["관리자"], "invoice.clear": ["관리자"], "settings": ["관리자"],
    "dashboard": ["관리자"], "stats": ["관리자"], "audit.read": ["관리자"], "members.activity": ["관리자"], "orders.export": ["관리자"],
    "deposit.group": ["담당자"], "deposit.admin": ["관리자"], "packings": ["관리자"],
    "subscription.group": ["담당자"], "subscription.admin": ["관리자"],
  };
  function checkPol033(user, perm, resource) {
    if (!PERMS[perm]?.includes(user.role)) return block("FORBIDDEN", { status: 403 });
    if (perm.endsWith(".group") && resource && resource.groupId !== user.groupId) return block("FORBIDDEN", { status: 403 });   // POL-039
    return ok();
  }
  // 역할 변경 API는 없다 — 직원 역할은 `관리자` 하나뿐이다 (D-89)
  ```

- **관련 요구사항**: REQ-007, REQ-063, REQ-064, REQ-065, REQ-030, REQ-035, REQ-037, REQ-038, REQ-039, REQ-040, REQ-041, REQ-042, REQ-043 ~ REQ-049, REQ-052, REQ-056
- **관련 화면**: SCR-001, SCR-005, SCR-006, SCR-007, SCR-008, SCR-009, SCR-010, SCR-011, SCR-012, SCR-013, SCR-014, SCR-015, SCR-016, SCR-017, SCR-018, SCR-020, SCR-021, SCR-022, SCR-023, SCR-024, SCR-025, SCR-026, SCR-027, SCR-028, SCR-029, SCR-031, SCR-032, SCR-033, SCR-034, SCR-035, SCR-036, SCR-037, SCR-038, SCR-039, SCR-040, SCR-041, SCR-042, SCR-047, SCR-048
- **관련 테스트**: TC-008, TC-016, TC-022, TC-033, TC-035, TC-036, TC-037, TC-038, TC-041, TC-045, TC-046, TC-047, TC-101, TC-147, TC-151, TC-210, TC-242, TC-300, TC-352, TC-384, TC-385, TC-392, TC-397, TC-421, TC-422

### POL-039 그룹 데이터 공유 범위

- **규칙** (한 문장): **주소록(수령인)과 주문은 그룹 소유**이고 같은 그룹의 `사용` 담당자는 모두 같은 범위를 보고 다루며, 주문에는 **제출한 담당자(주문자)와 그룹 이름·지역을 제출 시점 값으로** 남기고, 담당자가 그룹을 옮기면 그 뒤로는 **새 그룹의 데이터만** 본다 (D-35).
- **적용 시점**: 주소록·주문·결제·취소 API 전부, 주문 제출, 그룹 이동(POL-008)
- **위반/실패 시 처리**
  - 다른 그룹의 주문·수령인에 접근하면 HTTP 403 `FORBIDDEN`(POL-033). 그룹을 옮긴 뒤 예전 그룹 주문 주소로 들어오면 「접근 권한이 없습니다.」 화면(SCR-006)을 보여 준다.
  - 담당자 화면 머리와 내 정보에 「{그룹 이름} · {지역}」을 보여 준다. 주문 목록·주문 상세에 「주문자 {이름}」을 보여 준다.
- **예외**: 결제는 주문자가 아니어도 같은 그룹 담당자 누구나 할 수 있다(D-41). 텔레그램 알림은 주문자에게만 간다(POL-040). 그룹 이름을 바꾸면 화면의 그룹 이름은 새 이름이고, 주문에 남은 그룹 이름은 그대로다. 안성전체 그룹은 구역 그룹의 주문·주소록을 보지 않는다(다른 그룹과 같음, 부담당자 권한 없음, D-103). 관리자는 모든 그룹 데이터를 본다.
- **검증 의사코드**:

  ```js
  function submitOrderOwnership(user, order) {
    const g = groups.get(user.groupId);
    return { ...order, groupId: g.id, groupNameAtSubmit: g.name, regionAtSubmit: g.region, ownerId: user.id, ownerName: user.name };
  }
  const canSee = (user, resource) => user.role === "관리자" || (user.role === "담당자" && resource.groupId === user.groupId);
  ```

- **관련 요구사항**: REQ-007, REQ-008, REQ-019
- **관련 화면**: SCR-007, SCR-008, SCR-009, SCR-010, SCR-011, SCR-012, SCR-013, SCR-014, SCR-015, SCR-016, SCR-028
- **관련 테스트**: TC-032, TC-038, TC-039, TC-101, TC-140, TC-145, TC-300, TC-447, TC-457

## 6. 운영/어뷰징 정책

### POL-034 운영 설정(결제 기한·연락처·사업자 정보·약관 본문·카테고리)

- **규칙** (한 문장): 관리자는 **결제 기한 시간(1~168 정수, 기본 24), 관리자 연락처(0~50자), 서비스 주소(`https://`로 시작), 택배사 조회 URL 틀, 사업자 정보(상호·대표자 각 0~30자, 사업자등록번호 숫자 10자리 또는 빈칸, 통신판매업 신고번호 0~30자, 주소 0~100자, 고객센터 전화 POL-002 수령인 형식 또는 빈칸), 약관·정책 본문 3종(이용약관·개인정보처리방침·배송·환불 정책, 각 0~20,000자), 카테고리 목록(POL-048)·카테고리 속성(선교비율·포장 방식·묶음 수량, POL-059)**을 설정한다(「제안값」 글자 수·범위) (D-33, D-42, D-48).
- **적용 시점**: 관리자 운영 설정(SCR-025) `PUT /api/admin/settings`. 카테고리 목록·속성·배송비 규칙은 별도 화면 상품 카테고리 설정(SCR-046, D-73)에서 다룬다(규칙은 POL-048·POL-059·POL-069)
- **위반/실패 시 처리**
  - 형식·범위를 벗어나면 차단한다. HTTP 400, 문구: 「{항목}을(를) 확인해 주세요. {범위}」. `{범위}`는 결제 기한 「1~168 사이 정수(시간)입니다.」, 관리자 연락처 「50자까지입니다.」, 서비스 주소 「https://로 시작하는 주소입니다.」, 상호·대표자 「30자까지입니다.」, 사업자등록번호 「숫자 10자리입니다.」, 통신판매업 신고번호 「30자까지입니다.」, 주소 「100자까지입니다.」, 고객센터 전화 「0으로 시작하는 9~11자리 숫자입니다.」, 약관·정책 본문 「20,000자까지입니다.」
  - 택배사 조회 URL 틀이 `https://`로 시작하지 않거나 `{invoice}`가 정확히 1번 들어 있지 않으면 차단한다. 문구: 「조회 주소는 https://로 시작하고 {invoice}를 한 번 넣어 주세요.」
  - 설정 변경은 변경 전·후 값과 처리자를 처리 기록(POL-035)에 남긴다. 약관·정책 본문은 전·후 전문 대신 글자 수와 변경 일시만 남긴다.
- **예외**: 결제 기한 변경은 그 뒤 접수된 주문부터 적용한다(POL-028). 사업자 정보·약관 본문은 로그인 없이 공개된다(POL-043). 비어 있는 사업자 정보 항목은 화면 하단에서 숨긴다. 그룹 목록은 운영 설정이 아니라 그룹 관리(POL-006)에서 관리한다. 카테고리 목록은 운영 설정 화면의 「카테고리」 섹션에서 관리하며 입력 규칙·삭제 제한은 POL-048을 따른다. 고객센터 전화는 상품정보 제공고시의 소비자 상담 전화번호 기본값으로도 쓴다(POL-045). 토스 키·텔레그램 봇 토큰은 설정 화면에 두지 않는다(서버 환경 변수, NFR-006). 본문 원문은 와일드오차드가 준비한다(OI-29).
- **검증 의사코드**:

  ```js
  function checkSettings(s) {
    if (!Number.isInteger(s.paymentDeadlineHours) || s.paymentDeadlineHours < 1 || s.paymentDeadlineHours > 168) return block("SETTING", { field: "결제 기한" });
    if ((s.adminContact ?? "").length > 50) return block("SETTING", { field: "관리자 연락처" });
    if (!String(s.serviceUrl ?? "").startsWith("https://")) return block("SETTING", { field: "서비스 주소" });
    const b = s.business ?? {};
    for (const [k, label, max] of [["name", "상호", 30], ["ceo", "대표자", 30], ["mailOrderNo", "통신판매업 신고번호", 30], ["address", "주소", 100]])
      if ((b[k] ?? "").length > max) return block("SETTING", { field: label });
    if (b.bizNo && !/^\d{10}$/.test(normPhone(b.bizNo))) return block("SETTING", { field: "사업자등록번호" });
    if (b.phone && checkRecipientPhone(b.phone).failed) return block("SETTING", { field: "고객센터 전화" });
    for (const k of ["terms", "privacy", "refund"]) if ((s.policies?.[k] ?? "").length > 20000) return block("SETTING", { field: "약관·정책 본문" });
    if (s.trackingUrlTemplate && !(s.trackingUrlTemplate.startsWith("https://") && s.trackingUrlTemplate.split("{invoice}").length === 2)) return block("TRACKING_TEMPLATE");
    return ok();
  }
  ```

- **관련 요구사항**: REQ-013, REQ-022, REQ-023, REQ-029, REQ-034, REQ-039
- **관련 화면**: SCR-001, SCR-004, SCR-025, SCR-030
- **관련 테스트**: TC-024, TC-227, TC-228, TC-229, TC-230, TC-231

### POL-035 처리 기록

- **규칙** (한 문장): 아래 이벤트는 **누가·언제·무엇을·전후 값·사유**를 처리 기록에 남기고, 기록은 수정·삭제할 수 없으며 **5년** 보관한다(「제안값」 5년). 기록에는 수령인 이름·주소·연락처를 넣지 않고 ID만 넣으며, 환불 계좌는 계좌번호 뒤 4자리만 넣는다.
  - 계정: 직원 로그인 실패·잠금, 직원 로그인 성공(POL-052, 「제안값」), 그룹 등록·수정·삭제, 담당자·직원 등록, 엑셀 일괄 등록·조정, 사용 중지·다시 사용, 그룹 이동, 역할 변경, 임시·초기 비밀번호 발급(직원 계정), 텔레그램 연결(`TELEGRAM_LINKED`)·연결 해제(`TELEGRAM_UNLINKED`, 관리자 ID·확인 메모 — 번호 수정 때 자동 해제는 메모 없음, D-129), 텔레그램 번호 자동 변경(`PHONE_CHANGED_BY_TELEGRAM`, 대상 계정만, 번호 없음 — spec-review 2026-12-03 #16), 텔레그램 로그인 거부(`PHONE_NOT_REGISTERED`·`TG_ALREADY_LINKED`·`TG_PHONE_TAKEN`·`TG_AUTH_FAILED` — 대상 계정을 찾은 `TG_ALREADY_LINKED`·`TG_PHONE_TAKEN`은 대상 계정 ID, #17) (POL-073). 휴대폰번호는 어떤 기록에도 남기지 않는다(REQ-046)
  - 상품·판매: 상품 등록·수정·사진·영상·고시 변경, 카테고리 추가·이름 변경·삭제·순서 변경·속성 변경(POL-059), 포장 중량 변경, 할인가 설정·끝내기(POL-061), 판매 오픈·마감·자동 마감, 판매 수량 변경(이력), 부족 처리 확정, 입고 등록·재고 조정(부족 처리 자동 조정 포함, POL-068), 배송비 규칙 추가·수정·삭제·카테고리 연결 변경(POL-069)
  - 공지: 공지 등록·수정·삭제
  - 결제: 카드 결제 시작·승인 결과·금액 불일치, 가상계좌 발급·발급 취소, 웹훅 수신·반영(금액 불일치·모르는 주문 포함), 결제 상태 확인, 자동 취소(조회 실패 포함), 기한 후 결제, 관리자 취소, PG 취소 요청·결과, 환불 계좌 입력, 직접 환불, 배송지 수정, 예치금 충전 기록·정정·주문 사용·반환(POL-064·POL-065)
  - 배송·운영: 포장 묶음 만들기·빼기, 포장 리스트·박스별 품목표 받기(POL-066·POL-067), 송장 엑셀 내보내기, 송장 업로드, 송장번호 수정, 운영 설정 변경, 자동 작업 실패(자동 취소·자동 마감·파기), 텔레그램 발송 실패·봇 차단·채팅 ID가 없어 보내지 않음(`NOTIFY_SKIPPED_NO_CHAT`, spec-review 2026-12-03 #3)(담당자 알림 POL-040·관리 알림 POL-056 모두), 관리자 연락처 보기, 주문 엑셀(배송지 단위) 내려받기(POL-058), 처리 기록 엑셀 내려받기(POL-055)
- **적용 시점**: 위 이벤트가 일어나는 API·작업 처리 안(같은 트랜잭션). 외부 호출(토스·텔레그램) 결과는 응답을 받은 직후 기록한다.
- **위반/실패 시 처리**: 기록 저장에 실패하면 원래 처리도 되돌린다(같은 트랜잭션). 사용자 문구: 「잠시 후 다시 시도해 주세요.」 단 토스 승인·취소처럼 외부에서 이미 끝난 처리는 되돌릴 수 없으므로 기록을 다시 시도하고 실패를 서버 로그에 남긴다.
- **예외**: 모든 기록은 관리자 처리 기록 화면(SCR-038, POL-055)에서 볼 수 있다. 판매 수량 이력·주문 처리 내역은 각 상세 화면에도 보인다. 경고 종류 기록은 관리자 대시보드 시스템 경고에도 보인다(POL-053). 5년 보관이 법적 의무 기간과 맞는지는 OI-36에서 확인한다. 그룹 주문서 저장(POL-051)·재주문·정산표·거래명세서 열람은 기록하지 않는다(「제안값」).
- **검증 의사코드**:

  ```js
  function audit(type, detail, tx = currentTx()) {
    if (containsRecipientPII(detail) || containsFullAccountNumber(detail)) throw new Error("audit must not contain PII");
    tx.insert("audit_log", { type, actorId: detail.by ?? "system", at: now(), detail });   // UPDATE/DELETE 권한 없음
  }
  const AUDIT_RETENTION_YEARS = 5;
  ```

- **관련 요구사항**: REQ-002, REQ-006, REQ-016, REQ-021, REQ-024, REQ-027, REQ-028, REQ-031, REQ-032, REQ-033, REQ-037, REQ-039, REQ-043, REQ-046, REQ-047, REQ-049
- **관련 화면**: SCR-018, SCR-021, SCR-022, SCR-025, SCR-029, SCR-033, SCR-036, SCR-038
- **관련 테스트**: TC-003, TC-008, TC-021, TC-040, TC-110, TC-216, TC-220, TC-225, TC-230, TC-236, TC-237, TC-238, TC-241, TC-258, TC-262, TC-271, TC-295, TC-341, TC-344, TC-353, TC-462, TC-481

### POL-053 관리자 대시보드 집계

- **규칙** (한 문장): 대시보드는 **오늘 할 일 · 판매 중 현황 · 오늘·이번 주 실적 · 시스템 경고** 4개 영역을 **화면을 연 시각 기준**으로 집계해 보여 주고, 각 숫자는 같은 조건의 목록 화면으로 이어지며, 시각·기간은 KST다 (D-51).
- **적용 시점**: 관리자 대시보드 `GET /api/admin/dashboard`(영역별로 나눠 호출해도 된다: `/api/admin/dashboard/todo`, `/sales`, `/summary`, `/alerts`), [새로고침]
- **위반/실패 시 처리**
  - 차단 대상이 없다. 영역 하나를 불러오지 못하면 그 영역에만 「불러오지 못했습니다.」 + [다시 시도]를 보여 주고, 나머지 영역은 보인다.
  - 담당자가 `/admin`에 오면 POL-033의 403이다.
  - **영역 ① 오늘 할 일** — 카드 6개. 0건이면 회색·숫자 「0」, 1건 이상이면 강조색이다.

    | 카드 | 세는 것 | 누르면 |
    |---|---|---|
    | 결제대기 | 상태 `결제대기` 주문 수. 아래 줄 「가상계좌 입금 대기 {n} · 기한 임박 {m}」(기한 임박 = 결제 기한까지 6시간 이하, POL-031) | SCR-017 주문 현황(상태 `결제대기`로 거른 목록, D-75) |
    | 환불 계좌 필요 | `환불대기` 중 환불 계좌가 없는 가상계좌 환불 수 | SCR-017 주문 현황 「환불 대기」 탭 |
    | 환불 실패 | `환불 실패` 수 | SCR-017 주문 현황 「환불 실패」 탭 |
    | 확인 필요 결제 | 금액 불일치 경고(POL-029)가 있는데 아직 `결제완료`로 반영되지 않은 `결제대기` 주문 + 취소된 주문의 결제(POL-030)로 생긴 환불이 아직 `환불완료`가 아닌 주문의 수(「제안값」 — 경고를 닫는 별도 버튼이 없으므로 이 조건이 풀리면 빠진다) | SCR-017 (「확인 필요」 칩 주문) |
    | 부족 처리 대기 | 판매 수량 변경(POL-015)에서 새 판매 수량이 주문 수량 합계보다 적어 부족 처리로 넘어갔는데, 아직 부족 처리를 확정하지 않은 판매 수. 셀 수 있도록 POL-015가 부족 처리로 넘길 때 **부족 처리 요청**(판매 ID·출고 가능 수량·사유·요청자·시각)을 저장하고, [부족 처리 확정]하거나 부족 처리 화면에서 [취소]하거나 그 판매의 판매 수량이 다시 저장되면 닫는다(「제안값」) | SCR-045 판매 관리 (해당 판매가 1건이면 SCR-022) |
    | 송장 미등록 | 출고 목록(POL-022)에 나오는 배송지 행 중 송장번호가 없는 행 수(취소된 행 제외). 출고 마감 필터는 적용하지 않는다 | SCR-026 |

  - **영역 ② 판매 중 현황** — `판매중` 판매 전부, 마감 이른 순(마감 시각이 없으면 맨 뒤). 열: 판매(0장 판매 표기 「{상품명} {MM/DD} 오픈 판매」) · 판매 수량 · 결제완료 수량 · 결제 전 수량(`결제대기` 주문과 `미수` 구독 주문의 수량 합, D-96) · 남은 수량 · 판매율 · 마감까지
    - 판매율 = (결제완료 + 결제 전 수량) ÷ 판매 수량 × 100, 소수 첫째 자리에서 반올림한 정수 %(「제안값」). 막대로도 보인다.
    - 남은 수량은 POL-014 계산과 같다. 0이면 「매진」 라벨을 붙인다.
    - 마감까지: 「{d}일 {h}시간」, 24시간 안이면 「{h}시간 {m}분」, 마감 시각이 없으면 「마감 시각 없음」
    - 행을 누르면 SCR-029 판매 상세로 간다. `판매중` 판매가 없으면 「지금 판매 중인 상품이 없습니다.」 + [판매 관리로](→ SCR-045)
  - **영역 ③ 오늘·이번 주 실적** — 두 열: 오늘 / 이번 주(월요일 00:00 ~ 지금)
    - 주문 접수: 그 기간에 접수된 주문 수(이후 취소된 주문 포함)
    - 결제 완료: 그 기간에 `결제완료`가 된 결제 건수와 금액
    - 환불 완료: 그 기간에 환불이 완료된 금액(카드 PG 취소 완료·가상계좌 환불 완료 시각, 직접 환불은 환불일 기준)
    - 결제대기 금액: 기간과 상관없이 지금 `결제대기` 주문 금액 합(한 칸으로 표시, 「지금 기준」)
  - **영역 ④ 시스템 경고** — 최근 7일, 최신순 최대 10건(「제안값」). 처리 기록(POL-035) 중 종류가 웹훅 금액 불일치·모르는 주문 웹훅·자동 작업 실패(자동 취소·자동 마감·파기)·텔레그램 발송 실패·봇 차단·토스 결제 조회 실패인 것. 행: 시각 · 종류 · 대상(주문번호·판매 표기 등) · [보기] → SCR-038(그 기록을 펼친 상태). 아래 [처리 기록 전체 보기] → SCR-038(경고 종류 필터). 0건이면 「최근 7일 동안 경고가 없습니다.」
- **예외**
  - 자동 새로고침은 없다(「제안값」). 머리에 「{YYYY-MM-DD HH:mm} 기준」 + [새로고침]을 둔다.
  - 경고를 읽음·확인 처리하는 기능은 없다(「제안값」).
  - 금액은 천 단위 쉼표 + 「원」이다. 수령인 정보는 어디에도 나오지 않는다.
  - 응답 시간은 NFR-010을 따른다.
- **검증 의사코드**:

  ```js
  const URGENT_H = 6, ALERT_DAYS = 7, ALERT_MAX = 10;
  const ALERT_TYPES = ["WEBHOOK_AMOUNT_MISMATCH", "WEBHOOK_UNKNOWN_ORDER", "JOB_FAILED", "TELEGRAM_FAILED", "TELEGRAM_BLOCKED", "TOSS_LOOKUP_FAILED"];
  function todo() {
    const pending = orders.find({ status: "결제대기" });
    return {
      pending: { n: pending.length, va: pending.filter(o => o.progress === "가상계좌 입금 대기").length,
                 urgent: pending.filter(o => o.deadlineAt - now() <= hours(URGENT_H)).length },
      refundAccountNeeded: refunds.count({ status: "환불대기", method: "가상계좌", account: null }),
      refundFailed: refunds.count({ status: "환불 실패" }),
      paymentCheck: orders.count(o => (o.status === "결제대기" && o.amountMismatch) ||
                                      (o.paidAfterCancel && o.refunds.some(r => r.status !== "환불완료"))),
      shortagePending: shortageRequests.count({ open: true }),
      invoiceMissing: logisticsRows({ cutoff: null }).filter(r => !r.invoiceNo && !r.canceled).length,   // POL-022 출고 목록, 마감 필터 없음
    };
  }
  function salesNow() {
    return sales.find({ status: "판매중" }).map(s => {
      const paid = s.qtyIn(["결제완료", "일부 발송", "발송"]), pend = s.qtyIn(["결제대기", "미수"]);   // 결제 전 수량(D-96) · 제외: paid는 결제대기·미수·취소, pend는 결제완료·일부 발송·발송·취소
      return { ...s, paid, pend, left: remainingQty(s), rate: s.saleQty ? Math.round((paid + pend) / s.saleQty * 100) : 0 };   // POL-014
    }).sort((a, b) => (a.closeAt ?? Infinity) - (b.closeAt ?? Infinity));
  }
  function summary(from) {                                  // from: 오늘 00:00 또는 이번 주 월요일 00:00 (KST)
    return { received: orders.count({ createdAtGte: from }),
             paid: payments.sumAndCount({ paidAtGte: from }),
             refunded: refunds.sum({ status: "환불완료", doneAtGte: from }),
             pendingAmount: orders.sum({ status: "결제대기" }) };
  }
  const alerts = () => audit_log.find({ typeIn: ALERT_TYPES, atGte: now() - ALERT_DAYS * 24 * 3600e3 }).latest(ALERT_MAX);
  ```

- **관련 요구사항**: REQ-044
- **관련 화면**: SCR-036, SCR-017, SCR-020, SCR-022, SCR-026, SCR-029, SCR-038
- **관련 테스트**: TC-075, TC-242, TC-244, TC-245, TC-246, TC-247, TC-248, TC-249, TC-266, TC-367, TC-368

### POL-054 운영 통계 집계

- **규칙** (한 문장): 통계는 고른 기간(시작일 00:00 ~ 종료일 23:59:59 KST, **최대 366일**)으로 집계하고, **매출은 돈이 움직인 시각 기준**(결제 = 결제 완료 시각, 환불 = 환불 완료 시각·직접 환불일)으로 세며, **순매출 = 결제 금액 − 환불 금액**이다 (D-52).
- **적용 시점**: 운영 통계 `GET /api/admin/stats/{sales|products|groups|kpi}?from=&to=&unit=`, 엑셀 `GET /api/admin/stats/{tab}.xlsx?…`
- **위반/실패 시 처리** (기간 입력 검사 — 화면에서 막고 API는 HTTP 400)
  - 시작일 > 종료일: 「시작일이 종료일보다 늦습니다.」 (`STATS_RANGE_ORDER`)
  - 366일 초과: 「기간은 최대 366일까지 고를 수 있습니다.」 (`STATS_RANGE_TOO_LONG`)
  - 종료일이 오늘 이후: 날짜 선택에서 고를 수 없다. API는 「오늘 이후 날짜는 고를 수 없습니다.」 (`STATS_RANGE_FUTURE`)
  - 일 단위인데 92일 초과: 「기간이 92일보다 길면 일 단위로 볼 수 없습니다. 주나 월 단위를 골라 주세요.」 (`STATS_DAILY_TOO_LONG`)
  - 기본 기간: 이번 달 1일 ~ 오늘. 빠른 선택: 이번 주 · 이번 달 · 지난달 · 최근 3개월
- **탭별 집계**
  - **탭 1 매출 추이** (`sales`): 단위 일 / 주(월요일 시작) / 월. 기간 칸마다 결제 건수 · 결제 금액 · 환불 금액 · 순매출 · 카드 금액 · 가상계좌 금액. 위에 합계 4칸(결제 금액 · 환불 금액 · 순매출 · 카드:가상계좌 비율 %). 막대(결제·환불) 그래프 + 표. 기간 안 결제가 0건이면 「이 기간에 결제가 없습니다.」
    - 다른 기간에 결제된 주문을 이 기간에 환불하면 이 기간의 환불로 센다(현금 기준). 그래서 순매출이 음수일 수 있다.
    - 결제 금액·환불 금액은 토스로 오간 돈이다. 예치금 사용·반환(POL-065)은 넣지 않고 표 오른쪽 `예치금 사용` 열(사용 − 반환)에 따로 보인다. 결제수단 `예치금`(결제 금액 0원) 주문도 결제 건수에 넣는다.
  - **탭 2 상품·판매별 실적** (`products`): 대상 = **판매 오픈 시각이 기간 안**인 판매. 판매 표 열: 상품명 · 오픈일 · 상태 · 판매 수량 · 판매된 수량(`결제완료`·`일부 발송`·`발송` 주문의 남은 수량 합) · 판매율(판매된 수량 ÷ 판매 수량, 정수 %) · 매출(그 판매 줄의 결제 금액 − 환불 금액) · 재고 부족 취소 수량(POL-016) · 담당자·관리자 취소 수량. 아래 상품별 합계 표: 상품명 · 판매 횟수 · 판매된 수량 합 · 매출 합. 기본 정렬은 매출 큰 순
  - **탭 3 그룹·지역별 실적** (`groups`): 대상 = 기간 안에 `결제완료`가 된 주문(결제 완료 시각 기준). 열: 순위 · 그룹 · 지역 · 주문 수 · 결제 금액 · 환불 금액(그 주문들의 환불, 환불 시각과 무관 — 그룹 탭만 주문 기준, 「제안값」) · 순매출 · 배송지 행 수 · 마지막 결제일. 기본 정렬은 순매출 큰 순. 지역 합계 표(지역 · 그룹 수 · 주문 수 · 순매출). [주문 없는 그룹 보기] 토글: 기간 안 결제완료 주문이 0건인 `사용` 그룹 목록(그룹 · 지역 · 마지막 결제일 또는 「없음」)
    - 그룹 이름은 지금 이름으로 묶는다(그룹 ID 기준). 주문에 남은 옛 이름은 쓰지 않는다.
  - **탭 4 성공 기준 지표** (`kpi`, 00-brief.md 6장과 같은 이름)
    - 결제 기한 내 결제율 = 분자 ÷ 분모. 분모 = 기간 안에 **접수**된 주문 중 결제가 끝났거나(`결제완료` 이후 상태, 결제 후 취소 포함) 자동 취소된 주문, 분자 = 그중 결제 기한 안에 결제 완료된 주문. 결제 전에 담당자·관리자·재고 부족으로 취소된 주문과 아직 기한이 남은 결제대기 주문은 빠진다. 기한 후 결제(POL-030)는 분자에서 빠진다. 분모가 0이면 「—」
    - 결제 후 재고 부족 건수 = 기간 안에 부족 처리 확정(POL-016)으로 줄어든 주문 중 결제를 마친 주문 수, 그 수량 합, 환불 금액 합
    - 담당자 사용률 = (지금 `사용` 담당자 중 첫 로그인을 마치고 결제를 1번 이상 한 담당자) ÷ 지금 `사용` 담당자 수. **기간과 상관없는 지금 기준**이며 「지금 기준」을 표시한다. 「결제를 한 담당자」는 결제 기록의 결제자(카드: 결제창을 연 담당자, 가상계좌: 발급한 담당자) 기준이다. 함께 첫 로그인 완료율을 보여 준다(POL-057).
    - 오배송 건수: 시스템이 집계하지 않는다. 칸에 「관리자 집계 — 시스템 집계 없음」
- **예외**
  - 결제 금액·환불 금액은 원 단위 정수, 천 단위 쉼표다. 카드:가상계좌 비율은 금액 기준 정수 %다.
  - 엑셀 파일 이름 `운영통계_{매출추이|상품판매|그룹지역|성공지표}_{YYMMDD}-{YYMMDD}.xlsx`. 열은 화면 표와 같고 첫 줄에 기간을 적는다. 0건이면 [엑셀 다운로드]는 비활성이다.
  - 수령인·담당자 연락처는 어떤 탭에도 없다. 통계 조회·엑셀 다운로드는 처리 기록에 남기지 않는다(「제안값」, 개인정보 없음).
  - 응답 시간은 NFR-010을 따른다.
- **검증 의사코드**:

  ```js
  const MAX_RANGE_DAYS = 366, MAX_DAILY_DAYS = 92;
  function checkRange(from, to, unit) {                    // from·to: YYYY-MM-DD (KST)
    if (to > todayKst()) return block("STATS_RANGE_FUTURE", { status: 400 });
    if (from > to) return block("STATS_RANGE_ORDER", { status: 400 });
    const days = daysBetween(from, to) + 1;
    if (days > MAX_RANGE_DAYS) return block("STATS_RANGE_TOO_LONG", { status: 400 });
    if (unit === "day" && days > MAX_DAILY_DAYS) return block("STATS_DAILY_TOO_LONG", { status: 400 });
    return ok({ start: startOfDay(from), end: endOfDay(to) });
  }
  function salesTrend(r, unit) {
    return buckets(r, unit /* 주는 월요일 시작 */).map(b => {
      const paid = payments.find({ paidAtIn: b }), refunded = refunds.find({ status: "환불완료", doneAtIn: b });   // 직접 환불은 환불일
      const p = sum(paid, "amount"), f = sum(refunded, "amount");
      return { bucket: b.label, count: paid.length, paid: p, refunded: f, net: p - f,
               card: sum(paid.filter(x => x.method === "카드"), "amount"), va: sum(paid.filter(x => x.method === "가상계좌"), "amount") };
    });
  }
  function onTimeRate(r) {
    const base = orders.find({ createdAtIn: r }).filter(o => o.paidAt || o.cancelReason === "기한 초과 자동 취소");
    const hit = base.filter(o => o.paidAt && o.paidAt <= o.deadlineAt && !o.paidAfterCancel);
    return base.length ? Math.round(hit.length / base.length * 100) : null;   // null → 「—」
  }
  function memberUsage() {                                 // 지금 기준
    const ms = users.find({ role: "담당자", status: "사용" });
    const used = ms.filter(m => m.firstLoginAt && payments.exists({ payerId: m.id, status: "결제완료" }));
    return { rate: ms.length ? Math.round(used.length / ms.length * 100) : null,
             firstLoginRate: ms.length ? Math.round(ms.filter(m => m.firstLoginAt).length / ms.length * 100) : null };
  }
  ```

- **관련 요구사항**: REQ-045, NFR-010
- **관련 화면**: SCR-037
- **관련 테스트**: TC-250, TC-251, TC-252, TC-253, TC-254, TC-255, TC-256, TC-266

### POL-055 처리 기록 조회

- **규칙** (한 문장): 관리자는 처리 기록을 **기간(한 번에 최대 92일, 기본 최근 7일)·종류 묶음·처리자·대상**으로 찾아 **최신순 50건씩** 볼 수 있고, 기록을 고치거나 지우는 기능은 없다 (D-53).
- **적용 시점**: 처리 기록 조회 `GET /api/admin/audit?from=&to=&category=&type=&actor=&target=&page=`, 엑셀 `GET /api/admin/audit.xlsx?…`
- **위반/실패 시 처리**
  - 기간이 92일을 넘으면 차단한다. HTTP 400 `AUDIT_RANGE_TOO_LONG`, 문구: 「한 번에 92일까지 찾을 수 있습니다. 기간을 나눠 찾아 주세요.」
  - 시작일 > 종료일이면 POL-054와 같은 문구 「시작일이 종료일보다 늦습니다.」로 차단한다. HTTP 400.
  - 결과가 0건이면 「조건에 맞는 기록이 없습니다.」를 보여 준다.
  - 엑셀은 10,000행까지다. 넘으면 차단한다. HTTP 400 `AUDIT_EXPORT_TOO_MANY`, 문구: 「10,000건이 넘습니다. 기간이나 조건을 좁혀 주세요.」
- **조회 조건과 표시**
  - 종류 묶음(POL-035 목록 그대로): 계정 · 상품·판매 · 공지 · 결제 · 배송·운영 · 알림(텔레그램) · 경고(대시보드 시스템 경고와 같은 종류, POL-053). 묶음을 고르면 그 안의 세부 종류를 하나 더 고를 수 있다.
  - 처리자: 이름 부분 일치, 또는 「시스템(자동 작업)」·「토스 웹훅」·「텔레그램 봇」 선택
  - 대상: 주문번호(`YYMMDD-NNNN`) · 상품명(그 상품의 판매 기록) · 사용자 이름 · 그룹 이름 부분 일치. 판매 대상 행은 0장 판매 표기로 보여 준다
  - 행: 일시(초까지) · 종류(한글 이름) · 처리자(이름 · 역할, 또는 시스템 이름) · 대상(주문번호면 SCR-018 링크, 판매면 SCR-029, 그룹이면 SCR-028) · 요약 한 줄. [자세히]를 누르면 그 자리에서 펼쳐 바뀐 항목별 「전 → 후」 표와 사유를 보여 준다.
- **예외**
  - 기록에는 원래 수령인 이름·주소·연락처가 없다(POL-035). 담당자·직원 휴대폰번호는 기록 상세에 나오지 않고 사용자 ID·이름만 나온다.
  - **처리 기록 엑셀 다운로드는 처리 기록에 남긴다**(누가·조건·행 수). 화면 조회는 남기지 않는다(「제안값」).
  - 보관 기간(5년, POL-035)이 지난 기록은 없다. 보관 기간이 법적 의무 기간과 맞는지는 OI-36에서 확인한다.
  - 엑셀 파일 이름 `처리기록_{YYMMDD}-{YYMMDD}.xlsx`
- **검증 의사코드**:

  ```js
  const AUDIT_MAX_DAYS = 92, AUDIT_PAGE = 50, AUDIT_EXPORT_MAX = 10000;
  function searchAudit(admin, q) {
    if (admin.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    if (q.from > q.to) return block("STATS_RANGE_ORDER", { status: 400 });
    if (daysBetween(q.from, q.to) + 1 > AUDIT_MAX_DAYS) return block("AUDIT_RANGE_TOO_LONG", { status: 400 });
    const rows = audit_log.find({ atIn: [startOfDay(q.from), endOfDay(q.to)], category: q.category, type: q.type,
                                  actor: q.actor, targetLike: q.target }).orderBy("at", "desc");
    return ok(rows.page(q.page, AUDIT_PAGE).map(stripPhones));   // 휴대폰번호 제거, ID·이름만
  }
  function exportAudit(admin, q) {
    const n = audit_log.count(q);
    if (n > AUDIT_EXPORT_MAX) return block("AUDIT_EXPORT_TOO_MANY", { status: 400 });
    audit("AUDIT_EXPORTED", { by: admin.id, query: q, rows: n });
    return xlsx(`처리기록_${yymmdd(q.from)}-${yymmdd(q.to)}.xlsx`, audit_log.find(q));
  }
  // audit_log 에는 UPDATE·DELETE API가 없다(POL-035)
  ```

- **관련 요구사항**: REQ-046
- **관련 화면**: SCR-038, SCR-036
- **관련 테스트**: TC-237, TC-239, TC-240, TC-241, TC-242, TC-243, TC-248

### POL-058 주문 엑셀 내보내기

- **규칙** (한 문장): 관리자는 주문 현황의 **지금 필터(기간 포함)에 맞는 주문 전체**를 **주문 단위 또는 배송지 행 단위** .xlsx로 받을 수 있고, 한 파일은 **10,000행**까지이며, 수령인 연락처는 POL-037 형식으로 가린다 (D-56).
- **적용 시점**: 관리자 주문 현황(SCR-017)의 [엑셀 다운로드] → 단위 선택 창 → `GET /api/admin/orders.xlsx?unit=order|destination&…(필터)`
- **위반/실패 시 처리**
  - 10,000행을 넘으면 차단한다. HTTP 400 `ORDER_EXPORT_TOO_MANY`, 창 안 오류 문구: 「{n}행이라 한 번에 받을 수 없습니다. 10,000행 이하가 되도록 기간이나 조건을 좁혀 주세요.」
  - 지금 조건에 맞는 주문이 0건이면 [엑셀 다운로드]는 비활성이다.
  - 생성 중 실패하면 「엑셀을 만들지 못했습니다. 잠시 후 다시 시도해 주세요.」를 보여 준다.
  - 주문 현황 필터 바의 **기간**(접수일 시작~종료, 기본 비움 = 전체)은 시작일 > 종료일이면 POL-054 문구 「시작일이 종료일보다 늦습니다.」로 막는다. 366일 제한은 두지 않는다.
- **열**
  - 주문 단위: 주문번호 · 접수 일시 · 그룹 · 지역 · 주문자 · 상태 · 결제수단 · 결제 완료 일시 · 결제 순번 · 상품 금액 · 선교비 · 배송비 · 주문 금액(지금, 합계 금액) · 예치금 사용 · 결제 금액 · 환불 금액 · 배송지 수 · 상품(「유정란 12줄, 당근 3박스」 전부). `선교비`·`예치금 사용` 열은 뺀 금액을 양수로 적는다
  - 배송지 단위: 주문번호 · 박스 번호 · 그룹 · 주문 상태 · 유형(개별/모임집) · 수령인 · 연락처(가림) · 우편번호 · 주소 · 상세주소 · 상품·수량 · 박스 수 · 배송비 · 배송 메시지 · 송장번호 · 행 상태(정상/취소됨)
- **예외**
  - 파기된 배송지 칸(POL-038)은 「(파기됨)」이다.
  - 송장 엑셀(POL-023)과 다른 파일이며 송장 엑셀 포함 횟수에 넣지 않는다.
  - 연락처 원문은 넣지 않는다(원문은 송장 엑셀·[연락처 보기]만, POL-037).
  - **배송지 단위 엑셀 다운로드는 처리 기록에 남긴다**(누가·필터·행 수). 주문 단위는 수령인 정보가 없어 남기지 않는다(「제안값」).
  - 파일 이름 `주문목록_{주문|배송지}_{YYMMDD-HHmm}.xlsx`
  - 응답 시간은 NFR-010을 따른다.
- **검증 의사코드**:

  ```js
  const ORDER_EXPORT_MAX = 10000;
  function exportOrders(admin, unit, filter) {             // unit: "order" | "destination"
    if (admin.role !== "관리자") return block("FORBIDDEN", { status: 403 });
    if (filter.from && filter.to && filter.from > filter.to) return block("STATS_RANGE_ORDER", { status: 400 });
    const os = orders.find(filter);
    const rows = unit === "order" ? os.map(orderRow) : os.flatMap(o => o.destinations.map(d => destRow(o, d)));
    if (rows.length > ORDER_EXPORT_MAX) return block("ORDER_EXPORT_TOO_MANY", { status: 400, n: rows.length });
    if (unit === "destination") audit("ORDER_EXPORTED", { by: admin.id, filter, rows: rows.length });
    return xlsx(`주문목록_${unit === "order" ? "주문" : "배송지"}_${yymmddHHmm(now())}.xlsx`, rows);
  }
  function destRow(o, d) {
    return { 주문번호: o.orderNo, 박스번호: d.boxNo, 그룹: o.groupName, 주문상태: o.status, 유형: d.type,
             수령인: d.purged ? "(파기됨)" : d.name, 연락처: d.purged ? "(파기됨)" : maskContact(d.phone),   // POL-037
             우편번호: d.purged ? "(파기됨)" : d.zip, 주소: d.purged ? "(파기됨)" : d.addr1, 상세주소: d.purged ? "(파기됨)" : d.addr2,
             상품수량: d.itemsText, 박스수: d.boxCount, 배송비: d.shippingFee, 배송메시지: d.deliveryMessage ?? "",
             송장번호: d.invoiceNo ?? "", 행상태: d.canceled ? "취소됨" : "정상" };
  }
  function orderRow(o) {
    const a = amounts(o);                                   // POL-062 (지금 값)
    return { 주문번호: o.orderNo, 접수일시: o.createdAt, 그룹: o.groupName, 지역: o.regionName, 주문자: o.ownerName, 상태: o.status,
             결제수단: o.method ?? "", 결제완료일시: o.paidAt ?? "", 결제순번: o.payNo ?? "", 상품금액: a.goods, 선교비: a.mission, 배송비: a.ship,
             주문금액: a.total, 예치금사용: a.deposit, 결제금액: o.paidAmount ?? a.pay, 환불금액: o.refundedPgAmount, 배송지수: o.destinations.length, 상품: o.itemsText };
  }
  ```

- **관련 요구사항**: REQ-049
- **관련 화면**: SCR-017
- **관련 테스트**: TC-257, TC-258, TC-259, TC-260, TC-261, TC-263, TC-266, TC-329

## 7. 법적/개인정보 정책

> 수령인(제3자)의 이름·주소·연락처를 수백 건 저장하므로 개인정보보호법이 적용된다. 아래 동의 문구와 보관 기간은 사용자 결정(D-26, D-27)을 따른 것이고, **문구 원문과 전자상거래법 적용 여부는 법무 확인이 필요하다**(OI-07). PG 심사를 위한 사업자 정보·약관 공개(D-42)의 본문은 와일드오차드가 준비한다(OI-29). 그래서 POL-036·POL-038·POL-043은 `미확정`이다.

### POL-036 개인정보 제공·수집 동의 확인

- **규칙** (한 문장): 담당자가 수령인을 저장하는 모든 경로(단건 등록, 엑셀 일괄 등록, 주문서 새 배송지)에서 **수령인 동의를 받았다는 체크가 필수**이고, **본인의 개인정보 수집·이용 동의 체크는 담당자는 첫 텔레그램 로그인 뒤 동의 화면(SCR-049)에서, 직원은 첫 로그인 새 비밀번호 설정(SCR-005)에서 필수**이며, 체크마다 **담당자 ID·수령인 ID(본인 동의는 계정 ID)·일시·문구 버전**을 남긴다 (D-26, D-35, D-119).
- **적용 시점**: 수령인 등록(POL-009), 엑셀 업로드(POL-010), 주문 제출 시 새 배송지(POL-011), 담당자 첫 로그인 동의 `POST /api/auth/consent`(POL-073), 직원 첫 로그인 새 비밀번호 설정 `POST /api/auth/password`(POL-005)
- **위반/실패 시 처리**
  - 체크가 없으면 저장 버튼이 비활성이고, API는 차단한다. HTTP 400, `{"code":"CONSENT_REQUIRED","message":"동의 항목을 확인해 주세요."}`. 담당자 동의 화면(SCR-049)은 체크 전 [시작하기]가 비활성이다.
  - 동의 기록이 없는 담당자 세션이 동의 전 허용 목록(POL-073 — `/consent`, `GET /api/me`, `POST /api/auth/consent`, `POST /api/auth/logout`, 공개 경로) 밖의 화면·API에 들어가면 POL-073대로 막는다(HTTP 403 `CONSENT_PENDING`, 「개인정보 수집·이용 동의를 먼저 해 주세요.」).
  - 문구(「제안값」, 법무 확인 필요):
    - 단건·주문서: 「(필수) 이 수령인에게 배송을 위해 이름·주소·연락처를 와일드오차드에 제공하는 데 동의를 받았습니다.」
    - 엑셀: 「(필수) 파일에 있는 모든 수령인에게 배송을 위해 이름·주소·연락처를 와일드오차드에 제공하는 데 동의를 받았습니다.」
    - 첫 로그인 본인 동의: 「(필수) 주문·배송·결제 알림 처리를 위해 이름·휴대폰번호·소속 그룹을 수집·이용하는 데 동의합니다.」 [자세히 보기](→ 약관·정책 화면의 개인정보처리방침 탭)
- **예외**: 이미 저장된 수령인을 고칠 때는 다시 체크하지 않는다. 직원이 임시 비밀번호(분실)로 다시 비밀번호를 정할 때 이미 본인 동의가 있으면 다시 받지 않는다. 관리자가 담당자의 텔레그램 연결을 해제해 다시 연결해도 이미 본인 동의가 있으면 다시 받지 않는다(POL-073). 문구가 바뀌면 문구 버전을 올리고, 기존 동의 기록은 그대로 둔다. [자세히 보기]의 수집 항목·목적·보관 기간 전문은 법무 확인 후 개인정보처리방침 본문(POL-034)에 넣는다.
- **검증 의사코드**:

  ```js
  const CONSENT_VERSION = "2026-11-24";
  function requireConsent(kind, checked, user = null) {
    if (kind === "self" && user && consents.hasSelf(user.id)) return ok();   // 이미 본인 동의함
    return checked === true ? ok() : block("CONSENT_REQUIRED", { status: 400 });
  }
  function recordConsent(actor, recipientsSaved, kind) {
    for (const r of [].concat(recipientsSaved)) consents.insert({ actorId: actor.id, recipientId: r?.id ?? null, kind, version: CONSENT_VERSION, at: now() });
  }
  ```

- **관련 요구사항**: REQ-005, REQ-008, REQ-010, REQ-018, NFR-008
- **관련 화면**: SCR-005, SCR-008, SCR-009, SCR-014, SCR-015, SCR-030, SCR-049
- **관련 테스트**: TC-018, TC-100, TC-113, TC-118, TC-121, TC-265, TC-476, TC-487

### POL-037 수령인 연락처 마스킹

- **규칙** (한 문장): 수령인 연락처는 **목록·검색 결과·주문 상세·출고 목록 화면에서 가운데 자리를 `*`로 가려** 보여 주고(11자리 `010-****-5678`, 10자리 `02-****-5678`·`031-***-4567`, 9자리 `02-***-4567`), **원문은 수령인 수정 화면(같은 그룹 담당자), 관리자 주문 상세의 [연락처 보기], 송장 엑셀에서만** 쓴다 (D-14, NFR-007). 원문 노출 범위는 「제안값」이다. 주문 엑셀(POL-058)은 가린 형식으로만 넣는다.
- **적용 시점**: 수령인 목록·검색 `GET /api/recipients`, 주문 상세, 출고 목록, 관리자 주문 목록. API 응답 단계에서 가린다(화면에서만 가리지 않는다)
- **위반/실패 시 처리**: 원문이 필요 없는 API 응답에 원문이 들어가면 결함이다(차단 대상 입력 없음). 관리자의 [연락처 보기]는 처리 기록(POL-035)에 남긴다.
- **예외**: 담당자·직원 계정의 휴대폰번호(관리자 사용자 관리·그룹 상세, 담당자의 우리 그룹 담당자 목록)는 가리지 않는다. 마스킹은 수령인 연락처에만 적용한다.
- **검증 의사코드**:

  ```js
  function maskContact(p) {                             // p: 숫자만
    if (p.length === 11) return `${p.slice(0, 3)}-****-${p.slice(7)}`;
    if (p.startsWith("02")) return `02-${"*".repeat(p.length - 6)}-${p.slice(-4)}`;
    return `${p.slice(0, 3)}-${"*".repeat(p.length - 7)}-${p.slice(-4)}`;
  }
  // maskContact("01012345678") === "010-****-5678"; maskContact("0212345678") === "02-****-5678"
  // maskContact("0311234567") === "031-***-4567";  maskContact("021234567")  === "02-***-4567"
  ```

- **관련 요구사항**: NFR-007, REQ-009, REQ-049
- **관련 화면**: SCR-008, SCR-009, SCR-012, SCR-013, SCR-014, SCR-017, SCR-018, SCR-026, SCR-041, SCR-042
- **관련 테스트**: TC-111, TC-216, TC-236, TC-258, TC-262, TC-315

### POL-038 배송지 기록 보관·파기

- **규칙** (한 문장): 주문 배송지 행의 수령인 **이름·연락처·우편번호·주소·상세주소는 발송일로부터 5년**(D-27), 발송되지 않고 취소된 행은 **취소일로부터 5년**(「제안값」) 보관한 뒤 파기하고, **주소록의 수령인은 담당자가 지우면 즉시** 지운다.
- **적용 시점**: 매일 03:00 KST에 도는 파기 작업(「제안값」), 수령인 삭제 `DELETE /api/recipients/{id}`
- **위반/실패 시 처리**
  - 파기는 해당 칸을 지우고 「(파기됨)」으로 바꾼다. 주문번호·상품·수량·금액·상태·결제 정보는 남긴다(통계·정산용).
  - 파기 작업이 실패하면 다음 날 다시 시도하고 처리 기록에 남긴다.
  - 수령인을 지울 때 확인 창 문구: 「{이름} 수령인을 지울까요? 지난 주문의 배송 기록은 남습니다.」 [지우기] [닫기]
- **예외**: 전자상거래법 기록 보존 의무 적용 여부, 사용 중지된 담당자가 있던 그룹 주소록의 파기 시점은 법무 확인 후 정한다(OI-07). 주소록은 그룹 소유라 담당자 한 명이 사용 중지돼도 그룹에 남는다(POL-039). 백업 데이터의 파기 주기도 함께 정한다.
- **검증 의사코드**:

  ```js
  const KEEP_YEARS = 5;
  function purgeJob(today) {                            // 매일 03:00 KST
    for (const r of orderRows.find({ piiPurged: false })) {
      const base = r.shippedAt ?? (r.cancelled ? r.cancelledAt : null);
      if (base && addYears(base, KEEP_YEARS) <= today) {
        orderRows.update(r.id, { name: "(파기됨)", contact: null, zip: null, address: "(파기됨)", addressDetail: null, piiPurged: true });
      }
    }
  }
  ```

- **관련 요구사항**: NFR-008
- **관련 화면**: SCR-013
- **관련 테스트**: TC-263, TC-264

### POL-043 사업자 정보·약관 공개

- **규칙** (한 문장): 로그인 화면을 포함한 **모든 화면 하단에 운영 설정의 사업자 정보와 [이용약관]·[개인정보처리방침]·[배송·환불 정책] 링크**를 보여 주고, 세 본문은 **로그인 없이 `/policies`에서** 볼 수 있어야 하며, 화면에 보이는 주문 금액과 토스에 요청하는 결제 금액은 항상 같아야 한다 (D-42).
- **적용 시점**: 모든 화면 레이아웃(모바일·PC), `GET /api/public/business-info`, `GET /api/public/policies`, 약관·정책 화면 `/policies?tab=terms|privacy|refund`, 결제 요청(POL-041·POL-042)
- **위반/실패 시 처리**
  - 하단 문구 틀: 「{상호} · 대표 {대표자} · 사업자등록번호 {번호} · 통신판매업 신고 {번호} · {주소} · 고객센터 {전화}」. 비어 있는 항목은 앞의 「 · 」와 함께 뺀다. 사업자등록번호는 `123-45-67890`으로 표기한다.
  - 본문이 비어 있으면 그 탭에 「준비 중입니다.」를 보여 준다.
  - 결제 금액이 주문 금액과 다르면 결제 요청을 보내지 않는다(POL-017, POL-041 문구).
- **예외**: 본문 원문은 와일드오차드가 준비하고 법무 확인을 거친다(OI-29). 본문은 줄바꿈만 살리고 HTML 태그는 글자 그대로 보여 준다(스크립트 주입 방지). 사이트 주소가 통신판매업 신고 주소와 같아야 하는지는 OI-29에서 확인한다. PG 심사용 테스트 계정은 관리자가 「심사용」 그룹과 담당자로 등록해 전달하고 심사가 끝나면 사용 중지한다(운영 절차, POL-006·POL-008). 판매 오픈의 상품 사진 조건(POL-013)도 심사 요건(상품 이미지)을 위한 것이다.
- **검증 의사코드**:

  ```js
  function footerText(b) {
    const fmtBiz = n => n ? `${n.slice(0, 3)}-${n.slice(3, 5)}-${n.slice(5)}` : "";
    const parts = [b.name, b.ceo && `대표 ${b.ceo}`, b.bizNo && `사업자등록번호 ${fmtBiz(b.bizNo)}`,
                   b.mailOrderNo && `통신판매업 신고 ${b.mailOrderNo}`, b.address, b.phone && `고객센터 ${formatPhone(b.phone)}`];
    return parts.filter(Boolean).join(" · ");
  }
  function publicPolicy(tab) {
    const body = settings.policies?.[tab] ?? "";
    return body.trim() ? { text: escapeHtml(body) } : { text: "준비 중입니다." };
  }
  ```

- **관련 요구사항**: REQ-034
- **관련 화면**: SCR-001, SCR-025, SCR-030, SCR-035 (하단 사업자 정보는 모든 화면 공통 요소)
- **관련 테스트**: TC-232, TC-233, TC-234, TC-235

## 변경 이력

| 버전 | 일자 | 변경 내용 | 관련 CR |
|---|---|---|---|
| v0.1 | 2026-11-10 | 최초 작성 (POL-001 ~ POL-038, 결정 D-20 ~ D-27 반영) | - |
| v0.2 | 2026-11-10 | 와이어프레임 검토에서 나온 오류 수정: 조사 표기·사유 칸·글자 수 초과 공통 규칙(0장), POL-001 공개 API, POL-005·006·008·009·011·013·017 빠진 문구와 HTTP 상태, POL-012·034 {범위} 문구, POL-010 행 사유 2개·POL-013 `PRODUCT_NOT_ON_SALE`, POL-016 조사 없는 문구로 교체, POL-034 계좌 선택 입력·구역 삭제 문구 | - |
| v0.3 | 2026-11-24 | 11/18·11/23 회의 반영(D-32 ~ D-44): 토스페이먼츠 선결제(카드·가상계좌)로 결제 정책 전면 교체 — POL-027 결제 안내, POL-028 결제 기한 24시간·조회 후 자동 취소, POL-029 결제 완료 처리·웹훅 멱등·결제 순번, POL-030 기한 후 결제는 환불, POL-031 결제·환불 현황, POL-021 PG 취소·환불 계좌·환불 실패, POL-016 결제 완료 시각 순·PG 부분 취소. 그룹 계정 — POL-006 그룹·담당자 등록, POL-007 결번(가입 삭제), POL-008 사용·사용 중지·그룹 이동, POL-005 초기 비밀번호, POL-009·010 구역 = 그룹. 상품·판매 분리 — POL-012 마스터·사진, POL-013 판매 회차·출고 안내·자동 마감, POL-014·015 판매 기준. 상태 이름 `입금대기`→`결제대기`, `확정`→`결제완료`(POL-019). POL-022 출고 마감(결제 완료 시각), POL-032 결제 문구, POL-033 권한표, POL-034 운영 설정(계좌·구역 삭제, 사업자 정보·약관 본문 추가), POL-035·036 갱신. 신규 POL-039 그룹 데이터 공유, POL-040 텔레그램 알림, POL-041 카드 결제, POL-042 가상계좌 발급, POL-043 사업자 정보·약관 공개 | - |
| v0.4 | 2026-11-24 | 사용자 요청 D-45 ~ D-49(상품 상세·쇼핑 편의 기능) 반영: POL-012 카테고리·한 줄 소개·상세 설명 3,000자·사진 10장·유튜브 영상 3개, POL-013 오픈 조건에 카테고리·고시 필수 항목 추가, POL-001 주문서 `sessionStorage` 복원 → 서버 저장(POL-051), POL-017 제출 시 주문서 비움, POL-033 권한표(공지·주문서·재주문·영수증·정산표), POL-034 카테고리 섹션, POL-035 공지·카테고리·영상·고시 기록. POL-016·POL-040에 결제 전 주문 전체 재고 부족 취소 문구 추가. 신규 POL-044 상품 상세 표시, POL-045 상품정보 제공고시(미확정, OI-31), POL-046 공지·팝업, POL-047 재주문, POL-048 카테고리·검색, POL-049 결제 영수증·거래명세서, POL-050 수령인별 정산표, POL-051 주문서 서버 저장(그룹 공유) | - |
| v0.5 | 2026-11-24 | 사용자 요청 D-50 ~ D-56(관리 기능 개선) 반영: 신규 POL-052 직원 로그인 분리(`/admin/login`), POL-053 관리자 대시보드 집계, POL-054 운영 통계 집계, POL-055 처리 기록 조회, POL-056 관리자 텔레그램 알림, POL-057 담당자 사용 현황, POL-058 주문 엑셀 내보내기. POL-001 공개 경로·로그인 화면 분기·마지막 접속 갱신, POL-004 두 로그인 API 실패 합산, POL-005 직원 첫 로그인 후 이동·첫 로그인 완료 시각, POL-015 부족 처리 요청 저장, POL-033 권한표·관리자 첫 화면 대시보드, POL-035 직원 로그인·엑셀 내려받기 기록·기록 조회 화면, POL-037 주문 엑셀 마스킹, POL-040 관리자 텔레그램 연결 허용, POL-043 관련 화면 | - |
| v0.6 | 2026-11-26 | 3회차 기획회의(11/25)·사용자 판정 D-59 ~ D-71 반영: 신규 POL-059 카테고리 주문·정산 속성(선교비율·포장 방식·묶음 수량·예치금 차감), POL-060 받는 곳별 묶음 수량(계란 6줄), POL-061 기간 한정 할인가, POL-062 주문 금액 구성(상품 금액 − 선교비 + 배송비 = 입금할 금액, 예치금 사용 뒤 결제할 금액), POL-063 고기 배송비·박스 자동 구성, POL-064 그룹 예치금 기록, POL-065 예치금 주문 사용·반환, POL-066 포장 묶음·포장 리스트, POL-067 박스별 품목표. POL-011 주문서에서 받는 곳 수정, POL-012 포장 중량, POL-013 오픈 조건·출고 안내 예, POL-016·020·021 금액 재계산·예치금 반환, POL-017 금액·배송 메시지·묶음 수량, POL-019 예치금 전액 결제 전이, POL-022 박스 수 자동·직접 구성·출고 단계, POL-023 배송 메시지 열·상자당 1행 대비, POL-027·029·041·042 토스 금액 = 결제 금액, POL-028 자동 취소 예치금 반환, POL-033 권한표, POL-034·035 설정·기록 항목, POL-040 예치금 알림 문구, POL-048 카테고리 세분·검색 후보, POL-049·050 금액 구성 표기, POL-051 받는 곳 먼저 고르는 주문서, POL-054·058 예치금·금액 열. 화면·TC 작성 중 나온 빈 곳 보완: 0장 숫자 조사, POL-006 예치금 있는 그룹 삭제 차단, POL-016 결제대기 예치금 반환·미리보기 방법, POL-017 제출 검사 순서·미리보기 API, POL-020 수량 줄이기 확인 창, POL-021 취소 금액 줄, POL-022·025 출고 대기·송장 지우기와 출고 단계, POL-027 금액 줄 중복 제거·예치금 표기, POL-031·037·040·048·049·051(주문서 바·트레이)·056·058, POL-059 새 카테고리 기본값·판매 중 상품 `무게` 변경 차단, POL-060 문구, POL-061 할인 지우기·경계, POL-062·063·064·065·066·067 표기·API·경고 조건 | - |
| v0.7 | 2026-12-01 | 디자인 규칙 v1.0(04-screens-v2/design-rules.md, 2026-11-29 확정) 반영: 0장 화면 용어(배송지·[배송지 추가]·합계 금액·엑셀 다운로드·종료 일시·게시 종료·예치금 차감 대상, 페이지당 50건)·관리자 날짜 입력칸 연도 표기·필수 입력 공통 문구(R1)를 추가하고 본문 용어를 모두 바꿈(문구 원문 포함, 정산표 열 `배송지`, 공지 상태 `게시 종료`). POL-014 품절 카드(「일시품절」, 담은 수량은 [−]만)·「소량 남음」(남은 수량 1~10), POL-044 상세 순서·모바일 고정 [주문서에 담기]·담기 수량 창·담은 뒤 요약 창·담기 수량 1~9,999(R2), POL-048 상품 목록 카드 배치·[+] 담기, POL-051 목록 카드 [+]/[− n +]·주문서 바 상품 금액·「배송지부터 추가하세요」, POL-061 할인 표시·필수 칸, POL-063 배송비 정책 카드, POL-041 결제창 닫음·승인 실패 알림 창, POL-046 게시 시작 필수·[되돌리기]. 디자인 리뷰 미결 R3·R4·R9·R10·R11(PRD OI-41)은 반영하지 않음 | - |
| v0.8 | 2026-12-01 | 11/30 정례회의 와이어프레임 리뷰 결정 D-73 ~ D-79 반영(2026-12-01 사용자 판정): 신규 POL-068 입고·재고와 판매 수량 배정(입고·조정, 배정 가능 재고 = 입고 누계 − 판매 배정, `STOCK_NOT_ENOUGH`), POL-069 배송비 규칙 설정(구간·박스 최대 중량·카테고리 연결). POL-013 재고·배송비 규칙 오픈 조건·판매 마감 기본값 비움·판매 관리 목록, POL-015 판매 수량 늘릴 때 재고 검사, POL-016 부족 처리 자동 재고 조정, POL-001·052 담당자 첫 화면 주문하기 `/orders/new`, POL-044 상품 상세 보기 전용(담기 없음), POL-048 상품 보기 보기 전용·품절 맨 뒤 정렬(R4 해소), POL-051 담기는 상품 고르기에서만·미배정 수량·「배송지를 정하지 않은 상품」·`CART_UNASSIGNED` 폐지, POL-031 주문 현황 일원화·결제·환불 현황은 환불 탭 둘(R11 해소), POL-053 결제대기 카드 → 주문 현황, POL-046 팝업·공지 띠를 주문하기로, POL-059 배송비 규칙 속성·상품 카테고리 설정 화면, POL-062 배송지별 금액(배송지 합계), POL-063 배송비 규칙 기반 계산·정책 카드, POL-033 권한표·POL-035 기록 종류, 0장 페이지당 25/50/100건 | - |
| v0.9 | 2026-12-01 | 사용자 요청 D-80 반영: 결제·환불 현황(SCR-019) 폐지 — POL-031을 「주문 현황 결제대기·환불 탭」(전체 주문·환불 대기·환불 실패)으로 재작성, POL-016·021 결과 문구, POL-029·030 경고 위치, POL-056 관리 알림 문구, POL-053 대시보드 카드 링크, POL-033 권한표, 관련 화면에서 SCR-019 제거 | - |
| v0.10 | 2026-12-01 | 사용자 요청 D-82 반영: 0장 「행 동작 표기」 — 동작이 2개 이상인 목록은 라디오로 줄을 고르고 「작업」 메뉴에서 실행(규칙·문구 변경 없음) | - |
| v0.11 | 2026-12-03 | 4회차 기획회의(12/02) 결정 D-83 ~ D-89·사용자 판정 D-90 반영: 0장 요구 수준 키워드(D-90 — 이번에 새로 쓰거나 고친 문장부터)·역할 2개. POL-019 상태 전이(결제완료 → 담당자 취소, 구독 `미수`), POL-020 「담당자 주문 수정·취소」로 재작성(결제 전 칸 더하기·늘리기·줄이기·배송지 더하기·빼기, 송장 전 결제 완료 주문 전체 취소, 결제 후 부분 취소 금지 — D-83), POL-065 「예치금 결제 사용·반환」으로 재작성(결제 때 [예치금으로 결제]·확인 팝업·모든 상품 — D-85), POL-040 결제 완료 거래명세서 PDF·구독 묶음 결제 알림·문자 없음(D-86), POL-049 묶음 결제 거래명세서·PDF, POL-012·044 사진 1~10장·영상 없으면 숨김(D-87), POL-061 간편 할인 비율 5~50%(D-88), POL-059 예치금 차감 대상 없앰·선교비율 0%, POL-033 권한표에서 물류 열 없앰·역할 변경 없음, POL-001·052·056·053·054·022 ~ 025·066 물류 → 관리자(D-89), POL-014·016·021·022·024·027·028·029·031·042 구독 예외. 신규 POL-070 구독 판매·구독 신청, POL-071 구독 묶음 결제, POL-072 구독 주문 관리(D-84). 관련 TC 번호 TC-400 ~ TC-444 배정 · 사용자 판정 D-91(POL-013 구독 판매 2개)·D-92(POL-020·062 결제 전 수정 배송비)·D-93(POL-020 결제 전 화면의 취소) · 화면 작성 중 찾은 불일치 정리: 0장 구독 판매 표기, POL-005 직원 첫 화면, POL-015·016 구독 판매 수량 감소 `SUBSCRIPTION_SALE_SHORTAGE`, POL-060 수정 API·「고친 뒤」, POL-062 `AMOUNT_CHANGED` 문구·「취소됨」 범위, POL-020 예치금 반환 문구, POL-065 SCR-012, POL-070 `BUNDLE_MULTIPLE`, POL-022·024·066·067 의사코드에 미수 구독 행, POL-071 거래명세서 경로, POL-072 [관리자 취소] 없음·묶음 결제 상태 확인 · TC 명세 확인 필요 반영(사용자 확인 2026-12-03, 「제안값」): #74 수정 화면 [저장], #75 `{n}`, #76 송장 등록 = `CANCEL_HAS_INVOICE`, #79 직원 등록 `role` 무시, #81 묶음 예치금 문구, #82 `SUBSCRIPTION_LOCKED` 문구, #84 결제 전 수정은 취소·환불 내역에 남기지 않음, #86 거래명세서 예치금 사용액, #87 텔레그램 예치금 문구 | - |
| v0.12 | 2026-12-03 | spec-review 2026-12-03 반영(reviews/2026-12-03-4회차-반영.md): POL-013 `준비` 판매 종류·구독 월 변경도 D-91 검사(#6), POL-014 `ACTIVE`에 `미수`(#2), POL-020 늘린 양 판매별 합계(#3)·결제할 금액 0원이면 `결제완료`(#26)·D-93 계좌 생략은 `seenPaymentStatus` `결제 전`일 때만(#21)·카드 환불 실패 알림(#13), POL-021 환불 결과 뒤 알림(#13), POL-040 7번째 이벤트 「구독 수량 변경」(#27)·변경 알림 중복 키(#28)·PDF 큐 저장(#12)·PDF 실패면 둘째 줄 뺌(#14)·옛 결제 완료 `{금액}` 문단 삭제(#15), POL-049 거래명세서 금액 = 결제 때 값·예치금 = 결제까지 쓴 합계(#7·#8)·예치금 구독 결제는 주문별 명세서(#10), POL-066 출고 단계 SCR-048 예외(#18)·재출력 경고에 늘린 행(#29), POL-070 서버 입력 검사(#4·#30)·중복 신청 잠금 안 재검사(#22)·금액 바뀜 차단(#31)·수준 키워드(#35·#36), POL-071 공통 주문 검사(#1)·주문 잠금·카드 승인 직전 재확인·한 트랜잭션 반영(#23)·만료 전 토스 조회(#24)·발급 실패(#25)·묶음 결제 `groupId`(#11)·예치금 결제는 묶음 결제 기록 없음(#10), POL-072 `취소`·`발송` 변경 차단(#5)·판매별 합계(#3)·0원 결제완료(#26)·미수 변경 알림(#27). 사용자 판정 D-94(POL-070 금요일·토요일 수령은 상품을 나눔). TC 명세 확인 #90(카드 동시 시작은 승인 직전 재확인으로 막음)·#91(구독 수량 `{전}`·`{후}` = 주문 전체 수량 합). 반영 중 찾은 어긋남: POL-049 거래명세서는 결제 완료 뒤 환불만 뺌, POL-065 결제 전 수정의 예치금 반환은 환불 기록을 만들지 않음(POL-020과 맞춤). 새 값은 「제안값」 | - |
| v0.13 | 2026-12-03 | 사용자 판정 D-95(디자인 규칙 R10 채택, spec-review #34): POL-021 관리자 취소 확인 창의 카드 결제·예치금 반환을 금액 줄로(「카드 결제 취소 {금액}원」·「취소 금액 {합계}원」·「− 예치금으로 돌려줌 {n}원」, 마지막 줄 「취소하면 되돌릴 수 없습니다.」), POL-065 덧붙임 줄을 금액 줄로 | - |
| v0.14 | 2026-12-03 | 사용자 판정 D-96: POL-053 판매 중 현황 「결제대기 수량」 → 「결제 전 수량」(`결제대기` + `미수` 구독 주문), 판매율 계산 포함. 의사코드 상태 목록 6곳에 「제외: …」 주석(plan_lint 새 검사, 내용 변경 없음) | - |
| v0.15 | 2026-12-03 | 승인 전 오픈 이슈 정리(사용자 판정 D-97 ~ D-113): POL-003 내 정보 변경의 현재 비밀번호 확인·다른 세션 종료(`PW_CURRENT_WRONG`), POL-005 10자 형식 확정, POL-011 새 배송지 저장 실패 시 주문 막음, POL-021·POL-040 관리자 취소 사유 원문 공개, POL-028 관리자 자동 취소 문구(R9)·카드 중단 주문 수량 유지·담당자 「기한 임박」 배지(R7), POL-029 결제 순번 범위·「—」, POL-051 배송지 빼기 확인 창(R3), POL-072·016·070 구독 변경·부족 처리 「제안값」 확정, 그룹 독립(D-103)·「선교비」(D-112)·소량 1~10(D-107)·주문 구조(D-110). 화면 검토 반영: POL-021 사유 안내 위치를 「관리자 취소 창(SCR-018 [11])」으로, POL-001 세션 즉시 만료 목록에 내 정보 비밀번호 변경 추가. 새 TC-465 ~ TC-474 연결 | - |
| v0.16 | 2026-12-03 | 사용자 판정 D-114 ~ D-118: POL-003·POL-004 현재 비밀번호 실패 합산·5번째 잠금과 세션 종료, 완료 문구에 다른 기기 로그아웃 안내. POL-021·POL-049·POL-072 사유 원문을 보이는 곳(구독 감액·취소 알림은 원문, 요약 줄·카드·거래명세서는 분류). POL-029 목록 밖 결제 순번 = 전체 주문 기준, 엑셀 「—」. POL-028 「기한 임박」 1분 갱신·기한 지나면 뗌. TC-475 연결 | - |
| v0.17 | 2026-12-03 | 담당자 텔레그램 로그인 D-119 ~ D-125 반영: 신규 POL-073 담당자 텔레그램 로그인(OpenID Connect·등록 번호 대조·번호 자동 갱신·로그인 유지·첫 로그인 동의·관리자 [텔레그램 연결 해제]·번호 수정 때 연결 해제). POL-001 공개 경로 `/login-help`·텔레그램 API, 담당자 세션 30일/12시간, 즉시 만료 목록, 동의 검사. POL-003·POL-004·POL-005 관리자(직원) 계정만(D-124, `NO_PASSWORD_MEMBER`, 엑셀 결과 파일 삭제). POL-006 등록 완료 문구·결과 파일 없음. POL-036 담당자 동의 화면(SCR-049). POL-040 담당자 채팅 ID는 로그인 때 저장(D-125), 연결 코드 흐름은 관리자만. POL-052 `MEMBER_LOGIN_ONLY` 없앰·직원 로그인 고정 안내. POL-057 구분 3가지·[텔레그램 연결 해제]. POL-033 권한표, POL-035 기록 종류, 5장 역할 표, 1장 머리 문단. 표현 맞춤: POL-002·POL-008·POL-056. TC-476 ~ TC-489 연결 · D-126: 휴대폰번호 중복 검사를 같은 역할 계정끼리만(POL-006·POL-033), 직원 로그인은 직원 계정만·텔레그램 로그인은 담당자 계정만 찾음(POL-052·POL-073), 한 브라우저 세션 1개 「제안값」. D-127: 관리자 번호 수정 때 연결 해제 확정(「제안값」 해제) | - |
| v0.18 | 2026-12-03 | spec-review 2026-12-03 반영(reviews/2026-12-03-텔레그램로그인.md) · D-128 ~ D-131: POL-001 `safeReturnTo` `\`·제어 문자·같은 출처 검사(#1)·세션 ID 재발급과 쿠키 속성(#7)·도메인별 세션(D-128)·로그인 유지 끔 = 만료 시각 없는 세션 쿠키 + 서버 12시간(#15). POL-073 `tg_state` 쿠키로 `state`를 시작한 브라우저에 묶음(#2)·`id` 양의 정수 검사(#20)·조회 ~ 세션 생성 한 트랜잭션·행 잠금(#6)·`reject` 대상 계정 ID(#17)·판단 순서와 사용 중지 302(#18·#19)·시작·토큰 교환·JWKS 실패 `TG_AUTH_FAILED`와 누를 때마다 새 `state`(#31)·봇 권한 `scope` 확인(D-131)·텔레그램 이름 64자(#35)·동의 전 허용 목록 `GET /api/me`·공개 경로(#24·#25)·이미 동의한 담당자·직원 세션의 `/consent`(#27)·`checkConsentSession` 주석 위치(#32)·작업 메뉴 흐림(#29)·사용 중지 담당자 해제 허용(#30)·「확인 메모」 `MEMO_REQUIRED`(D-129)·수준 키워드(#38)·직원 계정만 쓰는 번호로 자동 갱신 허용(#12). POL-004 `findByPhone(phone, "관리자")`(#9). POL-005 담당자 줄 [임시 비밀번호 발급] 흐림(#29). POL-006 D-127 「제안값」 표시 없앰(#28). POL-008 텔레그램 경로 사용 중지 302(#19). POL-052 직원 계정만 있는 번호(#10)·`STAFF_LOGIN_ONLY` 302·「세션 1개」 없앰(D-128). POL-057 작업 메뉴 흐림(#29)·0명이면 「—」(#37)·미연결 계정 정리(D-130). POL-035 번호 자동 변경 기록에 번호 없음(#16)·거부 대상 ID(#17)·확인 메모(D-129)·`NOTIFY_SKIPPED_NO_CHAT`(#3). POL-040 큐에는 계정 ID만·발송 직전 채팅 ID 조회(#3)·봇 차단은 그 채팅 ID의 모든 계정(#34)·알림 꺼짐 문구(D-131·#33). POL-056 큐 저장을 POL-040에 맞춤. POL-036 허용 목록 표현 | - |
| v0.19 | 2026-12-03 | 사용자 판정 2026-12-03 D-132 ~ D-134(spec-review 남은 확인 필요 3건): POL-073 동의 화면·API는 담당자 도메인에만 두고 관리자 도메인은 HTTP 404(D-132 — 「직원 세션 403 `FORBIDDEN`」 규칙과 `consentStaffGuard` 삭제), [텔레그램으로 로그인]을 오프라인에서 누르면 이동하지 않고 「인터넷에 연결되어 있지 않습니다. 연결을 확인한 뒤 다시 눌러 주세요.」(D-134). `TG_PHONE_TAKEN` 문구는 그대로(D-133) | - |

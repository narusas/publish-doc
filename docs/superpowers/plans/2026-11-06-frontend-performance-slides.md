# 프론트엔드 성능 강의 덱 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `frontend_performance.html`을 바탕으로 개발자, 디자이너, 퍼블리셔가 함께 듣는 2시간 강의 덱 `frontend_performance_slides.html`을 만듭니다.

**Architecture:** `defensive_programming_slides.html`의 표시 구간(`DECK:CORE:CSS`, `DECK:STAGE:CSS`, `DECK:CHROME`, `DECK:CORE:JS`)을 복사하고 콘텐츠만 새로 씁니다. 데모는 가이드의 엔진을 수식 변경 없이 옮기고 무대용 `wireX(mountId)` 컨트롤러로 감쌉니다. 파일 하나로 외부 요청 없이 동작합니다.

**Tech Stack:** 단일 HTML, 바닐라 JS, pytest + playwright (`$HOME/.venvs/publish-doc/bin/python`).

**Spec:** `docs/superpowers/specs/2026-11-06-frontend-performance-slides-design.md`

## Global Constraints

- 대본 합계 92:00 ±4:00 (5520초, 허용 240초), 5.5자/초. 장 하나 25~110초.
- 막 대본: 0막 5:00, 1막 12:00, 2막 15:00, 3막 14:00, 4막 10:00, 5막 14:00, 6막 12:00, 7막 10:00. 막 합계 ±1:00.
- 1280×720 고정 좌표계, 본문 24px·코드 20px 하한. 720px 넘침 금지.
- 기술 사실은 가이드 본문이나 사실 노트(V1~V87)에 있는 것만 씁니다. 유보 표현을 지우지 않습니다.
- 인물과 결정 주체는 각색합니다(디자이너, 퍼블리셔, 개발자 팀). 0막에서 가상 사례임을 밝힙니다.
- 모델값은 슬라이드에 `모델값` 표시를 붙이고, 대본에서 처음 나올 때 "실측이 아니라 가정으로 계산한 값"이라고 말합니다.
- 코드는 막마다 짧은 조각 하나까지입니다. HTML 태그와 속성 수준을 우선합니다.
- 사내 식별자 금지. 대본은 합니다체이고 `/Users/narusas/.claude/output-styles/fluent-korean.md`를 지키며, 멋 부린 문장을 쓰지 않습니다.
- `git add -A` 금지. 파일을 지명해서 추가합니다. 저장소에 88MB 음성 파일이 미커밋 상태로 있습니다.
- 커밋 메시지는 `프론트엔드 성능 강의 덱: ...` 형식이고 끝에 `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`을 붙입니다.

## Review Focus

1. 리허설 뒤 다시 열기: 저장된 시뮬레이터 상태가 있어도 덱은 항상 기본 로드로 시작해야 합니다. 덱의 `Sim`은 저장소를 읽거나 쓰지 않습니다. (Task 4)
2. 대본 없는 슬라이드를 건너뛰거나 되돌아오기: `.pause` 장을 `→`로 지나치거나 `←`로 돌아와도 타이머가 멈춘 채 남지 않아야 합니다. (Task 2)
3. 메인 스레드 점유 데모 실행 중의 키 입력: 점유가 끝난 뒤 슬라이드가 한꺼번에 넘어가지 않아야 합니다. (Task 5)
4. `←`로 데모 슬라이드에 돌아오기: `enter()`를 다시 불러도 화면 상태가 비트와 일치해야 합니다. (Task 4, 5)
5. 잘못된 주소 조각 `#nope`이나 부록 id: 첫 장으로 열리거나 해당 장으로 열리되 오류가 나지 않아야 합니다. (Task 2)

---

### Task 1: 검사기의 덱별 시간 목표와 대본 없는 슬라이드

**Files:**
- Modify: `tools/check_slides.py`
- Test: `tools/test_check_slides.py`

**Interfaces:**
- Produces: 덱 파일의 `<meta name="deck-target" content="5520,240">`. 없으면 기존 3120, 180입니다. 슬라이드 클래스 `pause`는 대본이 없는 장입니다. `Deck` namedtuple에 `target`, `tol`, `pause_slides`를 더합니다.

- [ ] **Step 1: 실패하는 테스트 작성**

`test_deck_target_meta_overrides_the_default`: meta가 있는 덱의 대본 합계 5520초는 `check_total == []`이고 3120초는 문제 1건입니다. `test_decks_without_meta_keep_52_minutes`. `test_pause_slide_needs_no_script_and_counts_zero`: `class="slide pause"`는 `check_script_present`, `check_slide_seconds`, `check_total`에서 제외되고, 대본이 있으면 문제로 보고합니다.

- [ ] **Step 2: 실패 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_check_slides.py -q`
Expected: 새 테스트 3개 FAIL

- [ ] **Step 3: `read_deck`, `check_script_present`, `check_slide_seconds`, `check_total` 수정**

`pause` 판별은 `appendix`와 같이 클래스를 공백으로 나눠서 합니다. `CONTROLLERS` 정규식에 `wireLoad|wireRtt|wireScan|wireBlock|wireSrcset|wirePipe|wireBusy|wireShift|wireThird|wireRecap`을 더합니다.

- [ ] **Step 4: 통과 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_check_slides.py -q && python3 tools/check_slides.py oauth2_slides.html && python3 tools/check_slides.py defensive_programming_slides.html`
Expected: 전부 통과. 기존 두 덱의 판정은 그대로입니다.

- [ ] **Step 5: 커밋**

`tools/check_slides.py`, `tools/test_check_slides.py`, 설계 문서, 이 계획 문서를 지명해서 커밋합니다.

### Task 2: 덱 뼈대와 공용부 변경

**Files:**
- Create: `frontend_performance_slides.html`
- Modify: `tools/test_deck_behavior.py`

**Interfaces:**
- Consumes: Task 1의 meta와 `pause` 클래스.
- Produces: `Deck.isPause(el)`, 휴식 카운트다운 슬라이드(`<section class="slide pause" id="break" data-countdown="600">`), 주소 조각 처리 `openFromHash()`. 슬라이드 id 규칙: 본편 `s00`부터, 자기 점검 `check1`·`check2`, 대본 없는 장 `q1`·`break`·`q2`·`qa`, 부록 `a01`부터.

- [ ] **Step 1: 실패하는 테스트 작성**

`DECK_FILES`에 덱을 추가해 기존 엔진 계약 테스트를 세 번째 덱에도 돌립니다. 새 테스트(`fe_deck` 픽스처): `test_clock_stops_on_a_pause_slide_and_resumes_after`, `test_skipping_past_a_pause_slide_resumes_the_clock`, `test_pause_slides_add_nothing_to_planned_time`, `test_break_countdown_starts_on_enter_and_shows_overrun_without_changing_plan`, `test_hash_opens_that_slide`(`#check1`), `test_unknown_hash_opens_the_first_slide`. `EXEMPT_ROWS`와 `EXEMPT`에 이 덱 항목을 빈 목록으로 추가합니다.

- [ ] **Step 2: 실패 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_deck_behavior.py -q -k "fe or pause or hash"`
Expected: 파일이 없어 FAIL

- [ ] **Step 3: 뼈대 작성**

표시 구간을 복사하고, 뼈대 슬라이드는 `s00`, `q1`, `break`, `q2`, `check1`, `check2`, `qa`, `a01`만 둡니다. 강조 색은 가이드의 sky 계열로 바꿉니다. `Deck.go`에서 진입한 장이 `.pause`이면 시계를 일시정지하고, 떠날 때 진입 전에 돌던 시계였으면 재개합니다. `init()`의 `Deck.go(0)`을 `openFromHash()`로 바꿉니다. 공용부와 기존 덱의 차이는 `docs/superpowers/notes/2026-11-06-frontend-performance-slides-known-issues.md`에 적습니다. `check_slides`의 대본 합계는 Task 7까지 실패하는 것이 정상입니다.

- [ ] **Step 4: 통과 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_deck_behavior.py -q`
Expected: 통과. 슬라이드 수에 기대는 기존 테스트가 뼈대에서 실패하면 그 테스트의 조건을 고치지 말고 뼈대에 슬라이드를 더합니다.

- [ ] **Step 5: 커밋**

### Task 3: 슬라이드 대장과 근거표

**Files:**
- Create: `docs/superpowers/notes/2026-11-06-frontend-performance-slides-ledger.md`

**Interfaces:**
- Produces: Task 6, 7이 따르는 슬라이드 대장. 열은 `id | 막 | 제목 | 자산 | 비트 | 초 | 근거`입니다. 근거는 가이드 장 id나 V번호이고, 각색한 장면은 `각색`으로 표시합니다. 막별 직군 칸 18개와 "더 찾아볼 곳" 목록, 자기 점검 개념 약 20개와 장 id, 막마다 고른 퀴즈 id를 포함합니다.

- [ ] **Step 1: 대장 작성**

막의 고정 구조 5단계(장면, 개념, 퀴즈, 내 작업에서 생각할 것, 더 찾아볼 곳)를 1~6막에 적용합니다. 약 105장입니다. 무대 데모 배치: 0막 로드 시뮬레이터(`heroSim`), 1막 첫 왕복 계산기(`slowDemo`), 2막 파서와 스캐너(`scanDemo`), 렌더 블로킹 토글(`blockDemo`), 3막 srcset 선택기(`srcsetDemo`), 4막 파이프라인 점등(`pipeDemo`), 5막 메인 스레드 점유(`busyDemo`), 6막 자리 예약(`shiftDemo`), 서드파티 격납고(`thirdDemo`), 7막 같은 페이지 고친 뒤(`recapSim`). 증상 분기기, 스래싱 측정, 스크립트 타임라인은 옮기지 않고 부록에서 가이드 링크로 대신합니다(설계 4절이 허용합니다). 막 첫 장은 가이드의 장 제목을 재료로 질문이나 의외의 결과로 엽니다.

- [ ] **Step 2: 대조**

스크립트로 막별 초 합계가 Global Constraints와 일치하고, 근거 열의 장 id가 가이드에 있고 V번호가 사실 노트에 있는지 확인합니다. 직군 칸이 지시문이 아닌 판단 질문인지, 특정 직군을 탓하지 않는지 읽어서 확인합니다.

- [ ] **Step 3: 사용자 확인 후 커밋**

대장은 강의 내용을 결정하므로 사용자에게 링크를 주고 승인을 받은 뒤 진행합니다.

### Task 4: 1부 데모 이식

**Files:**
- Modify: `frontend_performance_slides.html`
- Create: `tools/test_frontend_slides_behavior.py`

**Interfaces:**
- Consumes: `registerBeats(slideId, controller)`, `ON_ENTER[slideId]`.
- Produces: `wireLoad(mountId, {fixes, beats})`, `wireRtt(mountId)`, `wireScan(mountId)`, `wireBlock(mountId)`, `wireSrcset(mountId)`. 각 컨트롤러는 코어가 요구하는 `{n, go(i)}`를 돌려줍니다. 비트마다 조작 하나를 적용하고, `go(i)`는 처음부터 i까지 다시 적용해 같은 상태를 만듭니다.

- [ ] **Step 1: 실패하는 테스트 작성**

`test_load_model_matches_the_guide`: 두 파일을 열어 `LoadModel.simulate`를 `FIXES`의 모든 부분집합과 기본 네트워크 값에 대해 호출하고 결과가 같은지 비교합니다. 같은 방식으로 `Scanner.STEPS`, `Srcset`의 공개 함수, 첫 왕복 계산기의 출력을 비교합니다. `test_deck_ignores_saved_sim_state`: 가이드의 저장 키에 값을 넣고 열어도 기본 로드입니다. `test_demo_state_is_stable_on_return`: 비트를 끝까지 간 뒤 다음 장으로 갔다가 `←`로 돌아오면 화면 값이 같습니다. `test_model_values_are_marked`: `LoadView`가 놓인 장에 `모델값`이 보입니다.

- [ ] **Step 2: 실패 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_frontend_slides_behavior.py -q`
Expected: FAIL

- [ ] **Step 3: 엔진 이식**

가이드 스크립트의 주석 머리 `D1 · 로드 모델`, `D1 · 공유 상태`, `D1 · 화면`, `3장 · 첫 왕복 계산기`, `5장 · 파서와 스캐너`, `16장 · srcset 선택기`의 구간을 `ASSET:JS`로 옮깁니다. 엔진 본문은 바꾸지 않습니다. `Sim`만 저장 접근을 메모리로 바꿉니다. 화면 문자열은 가이드의 최신 문구를 씁니다. 활자 하한을 맞추는 CSS는 `.slide` 접두사로 `DECK:STAGE:CSS`에 둡니다.

- [ ] **Step 4: 통과 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_frontend_slides_behavior.py tools/test_deck_behavior.py -q`
Expected: 통과

- [ ] **Step 5: 커밋**

### Task 5: 2부 데모 이식

**Files:**
- Modify: `frontend_performance_slides.html`, `tools/test_frontend_slides_behavior.py`

**Interfaces:**
- Consumes: Task 4의 `Sim`, `LoadView`, 컨트롤러 계약.
- Produces: `wirePipe(mountId)`, `wireBusy(mountId)`, `wireShift(mountId)`, `wireThird(mountId)`, `wireRecap(mountId)`.

- [ ] **Step 1: 실패하는 테스트 작성**

`test_pipeline_and_cls_match_the_guide`: `Pipeline.stagesFor`, `Cls`의 공개 함수를 가이드와 비교합니다. `test_busy_run_blocks_for_real_and_is_not_marked_model`: 메인 스레드 점유는 실제 실행이며 `모델값` 표시가 없습니다. `test_keys_during_busy_do_not_jump_slides`: 점유 중 `→`를 세 번 눌러도 끝난 뒤 넘어가는 것은 최대 한 장입니다. `test_third_and_recap_share_sim_state_within_the_deck`, `test_recap_starts_from_the_base_load_on_a_fresh_open`.

- [ ] **Step 2: 실패 확인**

Expected: FAIL

- [ ] **Step 3: 구현**

가이드의 `Pipeline`, `Busy`, `Cls`와 해당 화면 코드를 옮깁니다. `keydown` 이벤트의 시각이 점유 구간 안이면 코어 키 처리에서 버립니다. 필름스트립의 전후 비교는 가이드의 Hero 고정 규칙을 유지합니다.

- [ ] **Step 4: 통과 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_frontend_slides_behavior.py tools/test_deck_behavior.py -q`
Expected: 통과

- [ ] **Step 5: 커밋**

### Task 6: 1부 슬라이드와 대본 (0~3막)

**Files:**
- Modify: `frontend_performance_slides.html`, `tools/test_frontend_slides_behavior.py`

**Interfaces:**
- Consumes: Task 3 대장, Task 4의 컨트롤러. 슬라이드 공용 틀 클래스: 세 칸은 `.roles`(`.role-designer`, `.role-publisher`, `.role-dev`), 더 찾아볼 곳은 `.more`, 지도는 `#mapN`을 `renderMap(el, filledActs)`로 그립니다.

- [ ] **Step 1: 실패하는 테스트 작성**

`test_every_act_has_roles_and_more`(대장의 막 끝 id 기준, 1~3막), `test_map_fills_one_act_at_a_time`, `test_guide_links_resolve`: 덱의 모든 `frontend_performance.html#x`에서 x가 가이드 id입니다. `test_act_seconds_match_the_plan`: 막별 대본 초가 목표 ±60초입니다(`data-act` 속성으로 묶습니다).

- [ ] **Step 2: 실패 확인 뒤 슬라이드와 대본 작성**

대장의 순서를 따릅니다. 슬라이드 제목은 주장 문장이고 화면에 대본을 다시 적지 않습니다. 0막에서 사례가 가상이라고 말합니다. 용어는 처음 나올 때 대본에서 한 문장으로 풀어 말합니다. 막별 새 용어는 다섯 안팎입니다.

- [ ] **Step 3: 통과 확인**

Run: `$HOME/.venvs/publish-doc/bin/python -m pytest tools/test_frontend_slides_behavior.py tools/test_deck_behavior.py -q`
Expected: 통과. 넘침 테스트가 실패하면 글자를 줄이지 말고 내용을 나눕니다.

- [ ] **Step 4: 커밋**

### Task 7: 2부 슬라이드, 자기 점검, 부록 (4~7막)

**Files:**
- Modify: `frontend_performance_slides.html`, `tools/test_frontend_slides_behavior.py`

**Interfaces:**
- Consumes: Task 3 대장, Task 5의 컨트롤러, Task 6의 공용 틀.

- [ ] **Step 1: 실패하는 테스트 작성**

Task 6의 막 테스트를 4~6막으로 넓힙니다. `test_self_check_lists_concepts_with_guide_links`: `check1`, `check2`의 개념 합계가 18~22개이고 모두 가이드 링크를 갖습니다. `test_slides_order_ends_with_check_then_qa_then_appendix`.

- [ ] **Step 2: 실패 확인 뒤 작성**

7막의 Vue·React는 2분 요약이고 표는 부록입니다. 부록: Vue·React 표, 브라우저의 한계, DevTools 점검 카드 요약, 남겨 둔 퀴즈, 가이드 데모 링크 3개.

- [ ] **Step 3: 전체 검사**

Run: `python3 tools/check_slides.py frontend_performance_slides.html && python3 tools/check_dead_css.py frontend_performance_slides.html && $HOME/.venvs/publish-doc/bin/python -m pytest tools/test_check_slides.py tools/test_deck_behavior.py tools/test_frontend_slides_behavior.py -q`
Expected: 대본 합계 92:00 ±4:00 안이고 전부 통과

- [ ] **Step 4: 커밋**

### Task 8: 문장 리뷰, 목록 연결, 배포

**Files:**
- Modify: `frontend_performance_slides.html`, `index.html`

- [ ] **Step 1: 별도 에이전트 문장 리뷰**

`polishing-in-rounds` 스킬의 라운드 구조로 대본과 슬라이드 문구를 리뷰합니다. 기준은 `fluent-korean.md`입니다. 수정안 적용 뒤 의미 변경 검증 에이전트가 변경분 전부를 판정합니다. 가이드 대비 유보 표현이 빠지지 않았는지도 함께 봅니다.

- [ ] **Step 2: 사실 대조**

별도 에이전트가 대본의 기술 주장을 대장의 근거 열과 대조합니다. 사내 식별자 전수 검색을 합니다.

- [ ] **Step 3: `index.html` 연결**

기존 덱이 목록에 연결된 방식이 없으면 프론트엔드 성능 카드 안에 강의 덱 링크를 추가합니다. `python3 tools/check_tutorial.py frontend_performance.html`이 index 대조를 통과해야 합니다.

- [ ] **Step 4: 전체 테스트와 커밋**

Task 7 Step 3의 명령과 가이드 테스트를 다시 돌립니다.

- [ ] **Step 5: 배포**

```bash
/Users/narusas/.claude/scripts/upload-artifact.sh frontend_performance_slides.html frontend-performance-slides-2026-11.html
/Users/narusas/.claude/scripts/upload-artifact.sh frontend_performance.html frontend_performance.html
```

공개본을 내려받아 `cmp`로 비교하고, 공개 덱의 가이드 링크 하나와 `#check1` 주소를 확인합니다.

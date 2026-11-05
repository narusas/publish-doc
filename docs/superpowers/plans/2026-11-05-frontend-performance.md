# 프론트엔드 성능 튜토리얼 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** "서버는 빠른데 화면이 느리다"는 피드백을 받은 주니어가 진단명과 DevTools 점검 순서를 얻고, 브라우저를 중심으로 한 성능의 기본 사실을 익히는 단일 HTML 튜토리얼 `frontend_performance.html` 을 만든다.

**Architecture:** 기존 시리즈와 같은 단일 자체완결 HTML 이다. 21장과 부록 3을 하나의 파일에 담는다. 데모의 계산부는 순수 함수로 만들어 `window` 에 노출하고, 브라우저 테스트가 그 함수를 직접 부른다. 중심 데모 D1 은 공유 상태 `Sim` 위에 있고, Hero·7·15·21장이 같은 상태를 다른 조작으로 본다.

**Tech Stack:** 순수 HTML · CSS · ES2019 자바스크립트(빌드 없음). 검증은 `tools/check_tutorial.py` · `tools/check_dead_css.py` · pytest · playwright.

**Spec:** `docs/superpowers/specs/2026-11-05-frontend-performance-design.md`

## Global Constraints

이 절의 항목은 모든 태스크의 요구사항에 암묵적으로 포함된다.

- **외부 의존성 0.** 원격 리소스를 싣지 않는다. `tools/check_tutorial.py` 를 고치지 않는다.
- **검사기는 문서 전체를 문자열로 본다.** 코드 예제에 `fetch(` · `new Image(` · `XMLHttpRequest` 를 그대로 쓰면 실패한다. 본문 코드 예제에서는 괄호를 `fetch&#40;` 로 쓴다. HTML 예제는 `&lt;link href="https://…"` 처럼 이스케이프한다.
- **수치 규칙(설계 3절).** 사실은 사실 노트에 있는 것만 쓴다. 가상 페이지의 수치는 `LoadModel` 출력만 쓰고, 표시되는 자리에 `모델값` 과 가정을 함께 보인다. 출처 없는 "몇 % 개선"을 쓰지 않는다. 로드 한 번에 CWV 합격 판정을 내리지 않는다.
- **제품 설정 금지.** Akamai 등 제품명은 예시로만 쓴다. `Image Manager` 문자열을 쓰지 않는다.
- **사내 식별자 금지.** `cheil` · `ssfshop` · `dspCnr` · `ConttImg` 를 쓰지 않는다.
- **글쓰기(설계 7절).** `cognitive-rhythm-writing` 을 따른다. 본문을 쓰는 태스크는 스킬 파일 `/Users/narusas/.claude/skills/cognitive-rhythm-writing/SKILL.md` 를 먼저 읽는다. `.nextq` 를 쓰지 않는다. 장 끝에 진행 예고를 쓰지 않고, 다음 장 첫머리에서 잇는다. 확장 팔레트와 꾸민 문체를 쓰지 않는다.
- **장 제목은 문제로 쓴다.** 제목 끝에 `<span class="lvl">🟢</span>` 또는 `🔵` 를 단다. 장당 `.oneline` 은 하나다.
- **장의 구성.** 1~20장은 각각 `.term` 표시, 퀴즈 1개 이상, `<div class="devtools">` 점검 블록을 가진다.
- **허브 진입.** 3~5부 각 장의 첫머리에 전제가 되는 브라우저 장 링크를 `<p class="prereq">` 로 둔다. 브라우저 장 자신은 앞 장 링크가 필요할 때만 둔다.
- **저장소 키 접두사는 `feperf:` 다.**
- **CSS는 그 컴포넌트가 처음 등장하는 태스크가 넣는다.** `tools/check_dead_css.py` 가 미사용 정의를 실패로 잡는다.
- **커밋.** 태스크 끝에 파일을 지정해 한 번 커밋한다. `git add -A` · `git add .` 를 쓰지 않는다. `auth_basics_full.m4a`, `.claude/`, `docs/superpowers/notes/2026-08-14-known-issues.md` 를 스테이징하지 않는다. 메시지는 한국어이며 끝에 `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` 를 붙인다.
- **테스트 실행.** `PY=$HOME/.venvs/publish-doc/bin/python` 을 쓴다(Task 1에서 준비).

## Review Focus

1. 360px 폭에서 타임라인과 표가 넓어도 페이지 가로 스크롤이 생기지 않아야 한다. → Task 2·3 테스트
2. `prefers-reduced-motion` 에서 자동 애니메이션이 돌지 않고 단계 버튼으로 진행되어야 한다. → Task 3 테스트
3. D7 버튼을 연타해도 점유가 겹치지 않고 1회 상한을 넘지 않아야 한다. → Task 5 테스트
4. `localStorage` 가 막혔거나 저장값이 손상되었거나 없는 개선 id가 들어 있어도 문서가 정상 동작해야 한다. → Task 3 테스트
5. 성능 문서가 화면 밖에서 애니메이션을 돌리면 안 된다. 화면 밖 데모는 멈춰야 한다. → Task 3 테스트

---

## 파일 구조

| 파일 | 상태 | 책임 |
|---|---|---|
| `frontend_performance.html` | 신규 | 문서 전체 |
| `docs/superpowers/notes/2026-11-05-frontend-performance-facts.md` | 신규 | 사실 검증 기록 V1~V11 |
| `tools/test_frontend_performance_document.py` | 신규 | 문서 규약 검사 |
| `tools/test_frontend_performance_behavior.py` | 신규 | 순수 함수와 데모 동작 검사 |
| `index.html` | 수정 | 카드 추가 |

### 장 목록

| # | id | data-title | 난이도 |
|---|---|---|---|
| — | `intro` | 개요 | — |
| 1 | `triage` | 네 가지 증상 | 🟢 |
| 2 | `ttfb` | 서버 시간과 TTFB | 🟢 |
| 3 | `connection` | 연결과 슬로 스타트 | 🟢 |
| 4 | `cache` | 압축과 캐시 | 🟢 |
| 5 | `parser` | 파서와 프리로드 스캐너 | 🟢 |
| 6 | `cssom` | CSS와 렌더 블로킹 | 🟢 |
| 7 | `firstpaint` | 첫 픽셀까지의 경로 | 🟢 |
| 8 | `pipeline` | 렌더링 파이프라인 | 🟢 |
| 9 | `mainthread` | 메인 스레드와 이벤트 루프 | 🟢 |
| 10 | `forcedlayout` | 강제 동기 레이아웃 | 🔵 |
| 11 | `limits` | 브라우저의 한계 | 🔵 |
| 12 | `jspdoc` | HTML 구성과 스크립트 | 🟢 |
| 13 | `jscost` | JS의 비용 | 🟢 |
| 14 | `events` | 이벤트 처리 | 🟢 |
| 15 | `thirdparty` | 광고와 서드파티 | 🟢 |
| 16 | `imgsize` | 이미지 크기 | 🟢 |
| 17 | `imgformat` | 포맷과 이미지 CDN | 🟢 |
| 18 | `lcpimage` | LCP 이미지 우선순위 | 🟢 |
| 19 | `layoutshift` | 자리 예약과 CLS | 🟢 |
| 20 | `spa` | Vue·React | 🔵 |
| 21 | `recap` | 같은 페이지를 다시 연다 | 🟢 |
| A | `ap-devtools` | 부록 A · DevTools 점검 카드 | — |
| B | `ap-metrics` | 부록 B · 성능 지표 사전 | — |
| C | `ap-checklist` | 부록 C · 페이지 작성 체크리스트 | — |

---

### Task 1: 테스트 환경과 사실 노트

**Files:**
- Create: `docs/superpowers/notes/2026-11-05-frontend-performance-facts.md`

**Interfaces:**
- Produces: V1~V11의 판정. 이후 모든 본문 태스크가 이 노트에 있는 사실만 쓴다. Task 3이 V7의 초기 윈도우 값을 쓴다.

- [ ] **Step 1: 테스트 환경을 만든다**

```bash
python3 -m venv $HOME/.venvs/publish-doc
$HOME/.venvs/publish-doc/bin/pip install pytest playwright
$HOME/.venvs/publish-doc/bin/python -m playwright install chromium
```

Dropbox 안에 venv를 두지 않는다. `$PY -m pytest tools/test_defensive_document.py -q` 가 PASS 하면 준비된 것이다.

- [ ] **Step 2: V1~V11을 1차 출처로 확인해 노트에 쓴다**

형식은 `docs/superpowers/notes/2026-08-14-auth-facts.md` 를 따른다. 각 항목은 `## V<n> · 제목 — **확인됨|수정됨|제외**`, 인용, 출처 URL, 본문에 쓸 수 있는 문장 범위를 적는다. 출처는 설계 9절의 범위로 제한한다. V3·V5는 브라우저별 버전을 표로 적고, 엇갈리면 `제외` 하거나 "지원 여부를 caniuse에서 확인"이라는 범위로 줄인다. V4는 백분율을 적지 않는다.

- [ ] **Step 3: 빠진 항목이 없는지 확인한다**

Run: `for i in 1 2 3 4 5 6 7 8 9 10 11; do grep -c "^## V$i ·" docs/superpowers/notes/2026-11-05-frontend-performance-facts.md; done`
Expected: 모두 `1`

- [ ] **Step 4: 사실이 설계와 다르면 설계를 고친다**

`제외` 또는 `수정됨` 항목이 설계의 장 내용을 바꾸면 스펙의 해당 줄을 고친다.

- [ ] **Step 5: 커밋**

```bash
git add docs/superpowers/specs/2026-11-05-frontend-performance-design.md docs/superpowers/plans/2026-11-05-frontend-performance.md docs/superpowers/notes/2026-11-05-frontend-performance-facts.md
git commit -m "프론트엔드 성능 튜토리얼: 설계·계획·사실 노트"
```

---

### Task 2: 껍데기, Hero, 허브, 빈 장 ← 확인 지점

**Files:**
- Create: `frontend_performance.html`
- Create: `tools/test_frontend_performance_document.py`
- Create: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `defensive_programming.html` 의 껍데기(CSS 변수, `#sidebar`, `#toc`, `#progBar`, 용어 툴팁·서랍, 퀴즈 채점, Prism과 JSP 문법, `$`, `$$`, `Store`, `wirePicker`, `wireTogs`)
- Produces: 장 id 25개. `Triage.SYMPTOMS: [{id, label, diagnosis, steps: string[], chapters: string[]}]`, `Triage.route(symptomId) -> symptom | null`

- [ ] **Step 1: 문서 규약 테스트를 쓴다**

`tools/test_defensive_document.py` 의 구조를 따른다. `CHAPTERS` 는 위 표 그대로다.

```python
FORBIDDEN = ['cheil', 'ssfshop', 'dspCnr', 'ConttImg', 'Image Manager']
LEAKS = ['열린 긴장', '군더더기 문장', '인지 리듬', '나열의 착지', '화제 테스트', '긴장 점검표',
         '그래프는 평평했다. 응답 시간은 안정적인 것처럼 보였다.',
         '느린 쿼리 진단의 전형을 보여주는 사례로 이보다 나은 것은 없다',
         '남는다, 구멍 두 개가.', '그 답은 운영 서버의 EXPLAIN 한 줄이 쥐고 있다']

def test_checker_passes(): ...               # ct.check(DOC, allow_missing_anchors=False) 의 problems == []
def test_chapters_in_order(src): ...          # section id·data-title 이 CHAPTERS 와 순서까지 일치
def test_forbidden_absent(src): ...
def test_writing_leaks_absent(src): ...
def test_no_nextq(src): assert 'class="nextq"' not in src
def test_no_trailing_preview(sections): ...   # 각 장 마지막 <p> 텍스트가 '다음 장' '다음은' 을 포함하지 않음
def test_model_values_are_labelled(src): ...  # data-model="1" 인 .demo 마다 .model-note 존재
```

- [ ] **Step 2: 동작 테스트를 쓴다**

`tools/test_defensive_behavior.py` 의 픽스처를 따른다. 브라우저가 없으면 skip 하지 않고 실패한다. 이후 태스크가 쓰도록 문서 원문을 돌려주는 `src`, 뷰포트·저장소 조건을 바꿔 새 페이지를 여는 `browser` 픽스처도 이 파일에 둔다.

```python
def test_triage_has_four_symptoms(page):
    assert page.evaluate('Triage.SYMPTOMS.map(s => s.id)') == ['blank', 'lateimg', 'nointeract', 'shift']

@pytest.mark.parametrize('sid,chapters', [
    ('blank', ['ttfb', 'connection', 'cssom', 'firstpaint', 'jspdoc']),
    ('lateimg', ['parser', 'imgsize', 'imgformat', 'lcpimage']),
    ('nointeract', ['mainthread', 'jscost', 'events', 'thirdparty']),
    ('shift', ['thirdparty', 'layoutshift']),
])
def test_each_symptom_routes_to_existing_chapters(page, sid, chapters): ...  # chapters 일치, 각 id 존재, steps 길이 3 이상

def test_unknown_symptom_is_null(page): assert page.evaluate("Triage.route('x')") is None
def test_no_horizontal_scroll_at_360(browser): ...  # scrollWidth <= clientWidth
```

- [ ] **Step 3: 테스트가 실패하는지 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, 파일 없음

- [ ] **Step 4: 껍데기와 빈 장을 만든다**

`<title>` 은 `프론트엔드 성능 — 서버는 빨랐는데 화면은 왜 느렸나`. 빈 장은 `<h2>` 가제와 1줄 자리표시로 둔다. 장 제목은 설계 5절을 쓴다.

- [ ] **Step 5: Hero와 1장 본문, D2를 쓴다**

Hero는 서버 로그 장면과 김주임을 놓고, "이 3초는 어디로 갔나"를 연다. D1 자리는 `<div id="heroSim" class="demo" data-model="1">` 와 `.model-note` 로 둔다. 1장은 설계의 네 증상, 공통 점검 순서, 필드·랩 구분, 임계값을 쓴다. D2는 증상 선택 시 `Triage.route` 결과를 그린다.

- [ ] **Step 6: 테스트와 검사기를 통과시킨다**

Run: `$PY -m pytest tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py -q && python3 tools/check_tutorial.py frontend_performance.html && python3 tools/check_dead_css.py frontend_performance.html`
Expected: 전부 통과

- [ ] **Step 7: 커밋하고 멈춘다**

```bash
git add frontend_performance.html tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 껍데기와 Hero, 증상 허브"
```

사용자에게 화면을 보여 주고 방향을 확인받는다.

---

### Task 3: D1 로드 시뮬레이터 ← 확인 지점

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `Store`, `#heroSim`, 사실 노트 V7
- Produces:
  - `LoadModel.DEFAULTS: {rttMs: 100, mbps: 10, cpuX: 4, serverMs: 200}`
  - `LoadModel.FIXES: [{id, label, chapter}]`, id는 `earlyFlush, preconnect, criticalCss, fontSwap, deferJs, splitJs, deferThirdParty, reserveSlots, responsiveImg, modernFormat, lcpPriority, noLazyLcp`
  - `LoadModel.transfer({bytes, rttMs, mbps, warm}) -> {rounds, ms}`
  - `LoadModel.simulate({net, fixes: string[]}) -> {spans: [{id, lane, start, end, label}], marks: {ttfb, fcp, lcp, firstInput}, cls, assumptions: string[]}`
  - `Sim.get()`, `Sim.setFix(id, on)`, `Sim.setNet(patch)`, `Sim.reset()`, `Sim.subscribe(fn) -> unsubscribe`
  - `LoadView.mount(el, {fixes?: string[], net?: boolean, frozen?: 'base'})`

- [ ] **Step 1: 모델 테스트를 쓴다**

```python
def test_transfer_counts_slow_start_rounds(page):
    # 초기 윈도우 10세그먼트 × 1460B. 매 왕복 두 배.
    assert rounds(page, 14600) == 1
    assert rounds(page, 14601) == 2
    assert rounds(page, 100000) == 3

def test_warm_connection_costs_fewer_rounds(page): ...       # warm=True 의 rounds <= cold rounds
def test_cold_ttfb_is_four_round_trips_plus_server(page):    # DNS·TCP·TLS·요청
    assert base(page)['marks']['ttfb'] == 600
def test_baseline_matches_the_story(page):
    assert 2800 <= base(page)['marks']['lcp'] <= 3400
def test_marks_are_ordered(page): ...                        # ttfb < fcp <= lcp
def test_server_time_is_not_the_bottleneck(page):
    # 서버를 0ms 로 만들어도 LCP 는 정확히 200ms 만 준다. 이 테스트가 Hero의 논지다.
    assert simulate(serverMs=200).lcp - simulate(serverMs=0).lcp == 200
def test_same_input_same_output(page): ...
def test_cpu_multiplier_delays_first_input(page): ...
def test_rtt_delays_ttfb(page): ...
@pytest.mark.parametrize('fix,metric', [
    ('criticalCss', 'fcp'), ('deferJs', 'fcp'), ('lcpPriority', 'lcp'), ('noLazyLcp', 'lcp'),
    ('responsiveImg', 'lcp'), ('modernFormat', 'lcp'), ('splitJs', 'firstInput'),
    ('deferThirdParty', 'firstInput'), ('preconnect', 'lcp'),
])
def test_each_fix_moves_its_metric(page, fix, metric): ...   # 그 지표가 기준보다 작아짐
def test_reserving_slots_removes_cls(page): ...              # cls 기준 > 0.1, reserveSlots 시 0
def test_font_swap_moves_fcp_not_cls_to_zero(page): ...      # fontSwap 은 fcp 를 낮추고 reserveSlots 없이 cls 를 0 으로 만들지 않음
def test_all_fixes_beat_each_single_fix(page): ...           # lcp 가 어떤 단일 개선보다 작거나 같음
def test_unknown_fix_is_ignored(page): ...
```

- [ ] **Step 2: 공유 상태와 화면 테스트를 쓴다**

```python
def test_sim_notifies_subscribers(page): ...
def test_sim_persists_under_feperf_key(page): ...
def test_corrupt_saved_sim_resets(page): ...         # feperf:sim 에 깨진 JSON, 없는 fix id
def test_blocked_storage_still_works(browser): ...   # localStorage 접근이 throw 해도 Sim 동작
def test_hero_stays_base_when_fixes_on(page): ...    # frozen:'base'
def test_reduced_motion_has_no_autoplay(browser): ...# 재생 중 아님, 단계 버튼 존재
def test_offscreen_demo_stops(page): ...             # 스크롤로 벗어나면 running=false
def test_timeline_fits_360(browser): ...
```

- [ ] **Step 3: 테스트가 실패하는지 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, `LoadModel` 없음

- [ ] **Step 4: `LoadModel`·`Sim`·`LoadView` 를 구현한다**

리소스 표를 하나의 상수로 둔다(HTML, CSS, 동기 JS, 서드파티, 폰트, LCP 이미지). 기준 크기는 `test_baseline_matches_the_story` 를 만족하도록 정하고 `assumptions` 에 그대로 출력한다. 애니메이션은 필름스트립 스크럽과 재생이며, `IntersectionObserver` 로 화면 밖에서 멈춘다.

- [ ] **Step 5: Hero에 마운트하고 테스트를 통과시킨다**

`LoadView.mount($('#heroSim'), {frozen: 'base'})`. Hero 본문에 쓴 숫자가 모델 출력과 같은지 확인한다.

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q && python3 tools/check_tutorial.py frontend_performance.html && python3 tools/check_dead_css.py frontend_performance.html`
Expected: 전부 통과

- [ ] **Step 6: 커밋하고 멈춘다**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: D1 로드 시뮬레이터"
```

사용자에게 시뮬레이터를 보여 주고 확인받는다.

---

### Task 4: 3부 전반 — 파서에서 첫 픽셀까지 (5~7장)

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `Sim`, `LoadView`, V2·V11
- Produces: `Scanner.STEPS: [{line, parser, discovered: string[]}]`, `Scanner.discoveredBy(stepIndex) -> string[]`

- [ ] **Step 1: 테스트를 쓴다**

```python
def test_scanner_finds_html_image_before_parser_reaches_it(page): ...
def test_scanner_never_finds_js_created_image(page): ...      # discoveredBy(마지막) 에 'js-image' 없음
def test_scanner_never_finds_css_background(page): ...        # CSS 적용 전 단계까지 'css-bg' 없음
def test_d5_toggle_updates_shared_sim(page): ...              # 7장 criticalCss 토글이 Sim 에 반영
```

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, `Scanner` 없음

- [ ] **Step 3: 5·6·7장 본문, D4, D5를 쓴다**

설계 5절의 항목을 모두 쓴다. D5는 `LoadView.mount(el, {fixes: ['criticalCss', 'fontSwap', 'deferJs']})`. 장마다 `.term`, 퀴즈 1개 이상, "DevTools에서 확인" 블록을 둔다.

- [ ] **Step 4: 전체 검사**

Run: `$PY -m pytest tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py -q && python3 tools/check_tutorial.py frontend_performance.html && python3 tools/check_dead_css.py frontend_performance.html`
Expected: 전부 통과

- [ ] **Step 5: 커밋**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 5~7장 파서에서 첫 픽셀까지"
```

---

### Task 5: 3부 후반 — 파이프라인과 메인 스레드 (8~11장) ← 확인 지점

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: V9·V11
- Produces:
  - `Pipeline.stagesFor(prop) -> ('style'|'layout'|'paint'|'composite')[]`
  - `Busy.MAX_MS: 1000`, `Busy.run(ms) -> {started: boolean, ms: number}`
  - `Thrash.run(mode: 'interleaved'|'batched', count) -> {ms, forcedLayouts}`

- [ ] **Step 1: 테스트를 쓴다**

```python
@pytest.mark.parametrize('prop,stages', [
    ('top', ['style', 'layout', 'paint', 'composite']),
    ('background-color', ['style', 'paint', 'composite']),
    ('transform', ['style', 'composite']),
    ('opacity', ['style', 'composite']),
])
def test_pipeline_stages(page, prop, stages): ...
def test_busy_is_capped(page): ...                  # Busy.run(5000).ms <= 1000
def test_busy_does_not_reenter(page): ...           # 연타해도 동시에 하나
def test_click_waits_for_busy(page): ...            # 처리 지연이 점유 시간에 가깝다
def test_thrash_counts_forced_layouts(page): ...    # interleaved 의 forcedLayouts == count, batched 는 1 이하
```

`stagesFor` 는 컴포지터 처리 조건을 만족할 때의 경로임을 데모 문구에 적는다. 사실 노트 V9와 다르면 테스트와 문구를 노트에 맞춘다.

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, `Pipeline` 없음

- [ ] **Step 3: 8~11장 본문과 D6·D7·D8을 쓴다**

D6~D8은 설계 6절의 실제 실행 규칙을 따른다. 측정값은 화면에 수치로만 표시하고 결론 문구를 고정하지 않는다. 고정 문구로 "빠른 기기에서는 차이가 작을 수 있다"를 둔다. 장마다 퀴즈 1개 이상과 DevTools 블록을 둔다.

- [ ] **Step 4: 전체 검사**

Task 4 Step 4와 같은 명령. Expected: 전부 통과

- [ ] **Step 5: 커밋하고 멈춘다**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 8~11장 파이프라인과 메인 스레드"
```

사용자에게 3부를 보여 주고 깊이가 맞는지 확인받는다.

---

### Task 6: 2부 — 바이트가 도착하기까지 (2~4장)

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `LoadModel.transfer`, V7·V8·V11

- [ ] **Step 1: 테스트를 쓴다**

```python
def test_d3_uses_loadmodel_transfer(page): ...   # 입력 변경 시 표시 왕복 수 == LoadModel.transfer 결과
def test_series_links_exist(src): ...            # network_basics.html, https_tutorial.html 링크 존재
```

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL

- [ ] **Step 3: 2·3·4장 본문과 D3를 쓴다**

시리즈에 있는 핸드셰이크 설명을 다시 쓰지 않고 표와 링크로 줄인다. 이 부의 분량은 3부보다 적어야 한다.

- [ ] **Step 4: 전체 검사**

Task 4 Step 4와 같은 명령. Expected: 전부 통과

- [ ] **Step 5: 커밋**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 2~4장 연결과 캐시"
```

---

### Task 7: 4부 — HTML 구성 (12~15장)

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `Sim`, `LoadView`, V5
- Produces: `ScriptTimeline.simulate(mode: 'sync'|'async'|'defer') -> {parseGaps: [{start, end}], execStart, afterParse: boolean}`

- [ ] **Step 1: 테스트를 쓴다**

```python
def test_sync_blocks_parsing(page): ...         # parseGaps 비어 있지 않음
def test_defer_runs_after_parse(page): ...      # afterParse True, parseGaps 비어 있음
def test_async_may_interrupt_parsing(page): ... # 다운로드 완료 시점에 실행, afterParse False
def test_d10_toggle_updates_shared_sim(page): ...
def test_scheduler_yield_has_fallback_text(src): ... # 사실 노트가 확인한 경우에만 본문에 있고, 폴백 코드가 함께 있음
```

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, `ScriptTimeline` 없음

- [ ] **Step 3: 12~15장 본문과 D9·D10을 쓴다**

12장의 예제는 공통 `header.jsp`·`footer.jsp` 를 include 하는 일반 구조다. 14장은 스래싱 원인을 10장으로 링크한다. D10은 `LoadView.mount(el, {fixes: ['deferThirdParty', 'reserveSlots']})`.

- [ ] **Step 4: 전체 검사**

Task 4 Step 4와 같은 명령. Expected: 전부 통과

- [ ] **Step 5: 커밋**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 12~15장 HTML 구성과 서드파티"
```

---

### Task 8: 5부 — 이미지 (16~19장)

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: V2·V3·V4·V10
- Produces:
  - `Srcset.pick({candidates: [{name, w}], slotPx, dpr}) -> {name, w, neededPx}`
  - `Cls.shiftScore({impact, distance}) -> number`
  - `Cls.session(shifts: [{t, score}]) -> number`

- [ ] **Step 1: 테스트를 쓴다**

```python
def test_srcset_picks_smallest_that_covers(page): ...  # slotPx 400, dpr 2 → 800 이상 중 최소
def test_srcset_falls_back_to_largest(page): ...
def test_shift_score_is_impact_times_distance(page): ...
def test_cls_window_splits_after_one_second_gap(page): ...
def test_cls_window_caps_at_five_seconds(page): ...
def test_cls_takes_largest_window(page): ...
def test_no_jxl_or_avif_percentages(src): ...          # 지원율 백분율 표기가 없음
```

브라우저의 후보 선택은 구현 재량이므로 D11에 "실제 브라우저의 결과는 다를 수 있다"를 적는다. CLS 윈도우 값은 사실 노트 V10을 따른다.

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_behavior.py -q`
Expected: FAIL, `Srcset` 없음

- [ ] **Step 3: 16~19장 본문과 D11·D12를 쓴다**

17장의 이미지 CDN은 개념으로만 쓴다. JPEG XL은 사실 노트의 판정 범위만 쓴다. D12는 `data-model="1"`.

- [ ] **Step 4: 전체 검사**

Task 4 Step 4와 같은 명령. Expected: 전부 통과

- [ ] **Step 5: 커밋**

```bash
git add frontend_performance.html tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 16~19장 이미지"
```

---

### Task 9: 20·21장, 부록, 용어집, 퀴즈 완성

**Files:**
- Modify: `frontend_performance.html`
- Modify: `tools/test_frontend_performance_document.py`
- Modify: `tools/test_frontend_performance_behavior.py`

**Interfaces:**
- Consumes: `Sim`, `LoadView`, `LoadModel.FIXES`, `Triage.SYMPTOMS`

- [ ] **Step 1: 테스트를 쓴다**

```python
def test_every_chapter_has_a_quiz(src): ...     # 1~21장 각각 1개 이상
def test_quiz_count_at_least_22(src): ...
def test_at_least_twelve_demos(src): ...
def test_glossary_covers_spec_terms(src): ...   # 설계 8절 용어 전부
def test_recap_can_turn_all_fixes_on(page): ... # 전부 켜기 후 Sim.fixes == FIXES, 21장 표시 갱신
def test_recap_keeps_hero_base(page): ...
def test_appendix_a_covers_four_symptoms(src): ...
def test_spa_chapter_has_no_api_detail(src): ... # useEffect, ref(, createApp 같은 API 문자열 없음
```

- [ ] **Step 2: 실패를 확인한다**

Run: `$PY -m pytest tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py -q`
Expected: FAIL

- [ ] **Step 3: 20·21장, 부록 3, 용어집을 쓰고 부족한 퀴즈를 채운다**

21장은 Hero의 질문에 답하고, 네 증상이 어떤 개선으로 사라지는지 회수한다. 결론 수치는 `모델값` 으로 표시하고, 실제 효과는 배포 후 실사용 데이터로 확인해야 한다고 쓴다.

- [ ] **Step 4: 전체 검사**

Task 4 Step 4와 같은 명령. Expected: 전부 통과

- [ ] **Step 5: 커밋**

```bash
git add frontend_performance.html tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py
git commit -m "프론트엔드 성능 튜토리얼: 마지막 두 장과 부록"
```

---

### Task 10: 글쓰기 점검, 완주 검사, 게시

**Files:**
- Modify: `frontend_performance.html`
- Modify: `index.html`
- Create: `docs/superpowers/notes/2026-11-05-frontend-performance-known-issues.md` (남은 문제가 있을 때만)

**Interfaces:**
- Consumes: 완성된 문서

- [ ] **Step 1: 스킬의 집필 후 점검 1~5를 장별로 수행한다**

단락 첫 문장의 화제 테스트, 긴장 점검표, 어미 3연속, 이인칭 위치를 본다. 새로 쓴 문장의 수치와 인과를 사실 노트와 대조한다.

- [ ] **Step 2: 본문의 사실을 노트와 대조한다**

`제외` 판정 항목이 본문에 없고, 모델값이 사실처럼 쓰이지 않았는지 확인한다.

- [ ] **Step 3: 완주 검사를 한다**

Chrome DevTools로 처음부터 끝까지 읽으며 D1~D12를 조작한다. 데스크톱 폭과 360px 폭, CPU 4배 스로틀에서 D6~D8을 확인한다. 콘솔 오류가 0개여야 한다. 네 증상 각각에서 시작해 진단명과 DevTools 순서까지 도달하는지 확인한다.

- [ ] **Step 4: `index.html` 카드를 추가한다**

기존 `.card` 구조를 따른다. 기존 `NEW` 표시 규칙을 확인해 맞춘다. 문서의 `--c` 색 변수를 추가한다.

- [ ] **Step 5: 최종 검사**

Run: `$PY -m pytest tools/test_frontend_performance_document.py tools/test_frontend_performance_behavior.py -q && python3 tools/check_tutorial.py frontend_performance.html index.html && python3 tools/check_dead_css.py frontend_performance.html`
Expected: 전부 통과

- [ ] **Step 6: 커밋**

```bash
git add frontend_performance.html index.html
git commit -m "프론트엔드 성능 튜토리얼: 완주 검사 반영과 목록 카드"
```

- [ ] **Step 7: 업로드한다**

Run: `/Users/narusas/.claude/scripts/upload-artifact.sh frontend_performance.html frontend-performance-guide-2026-11.html`
Expected: 공개 URL 출력. URL을 열어 문서가 표시되는지 확인하고 사용자에게 알린다.

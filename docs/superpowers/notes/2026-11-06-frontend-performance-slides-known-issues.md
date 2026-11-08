# 남겨 둔 것들: `frontend_performance_slides.html` (2026-11-06)

덱 뼈대를 세운 시점의 기록이다. 공용부가 기존 두 덱과 어떻게 다른지, 뼈대에 임시로 넣은 것이 무엇인지 적는다.
관련 문서: [설계](../specs/2026-11-06-frontend-performance-slides-design.md) 7절.

## 1. 공용부와 기존 덱의 차이

`DECK:CORE:CSS`와 `DECK:CHROME`은 `defensive_programming_slides.html`과 바이트까지 같다. 다른 곳은 아래뿐이다.
`oauth2_slides.html`과 `defensive_programming_slides.html`은 고치지 않았다.
`test_the_two_decks_share_the_engine_byte_for_byte`는 그 두 덱만 비교하고, 이 덱은 대상이 아니다.

`DECK:CORE:JS`:

| 대상 | 변경 |
|---|---|
| `Deck.isPause(el)`, `Deck.isSpoken(el)` | 새로 추가. `isSpoken`은 본편이면서 `.pause`가 아닌 장이다 |
| `plannedUpTo`, `plannedThrough` | `isMain` 대신 `isSpoken`으로 센다. `.pause` 장은 대본이 달려 있어도 0초다 |
| `Deck.go` | `settleClock(slide)` 호출 추가 |
| `startClock`, `stopClock`, `settleClock`, `resumeAfterPause` | 새로 추가. `.pause` 장에 들어가면 돌던 시계를 세우고, 대본 있는 장에 닿으면 재개한다 |
| `toggleTimer` | 위 두 함수를 쓰고, 예약된 재개를 지운다 |
| `createCountdown(slide)` | 새로 추가. `data-countdown`이 있는 장의 `ON_ENTER`로 `init()`이 등록한다 |
| `toggleOverview` | `.pause` 장의 0:00을 노란색으로 칠하지 않는다 |
| `openFromHash()` | 새로 추가. `init()`의 `Deck.go(0)`을 대신한다 |
| `Deck.held`, `Deck.holdKeys(from, to)` | 새로 추가 (Task 5). 메인 스레드 점유 데모가 막은 구간을 받아 둔다 |
| `onKey` | 맨 앞에 한 줄 추가 (Task 5). `e.timeStamp`가 `Deck.held` 구간 안이면 그 키를 버린다. 막힌 동안 연타한 `→`가 점유 뒤 여러 장을 넘기지 않게 한다 |

`DECK:STAGE:CSS`:

- 활자 하한 예외 목록을 비웠다. 템플릿의 `[svg, svg *]` 줄과 그 근거 문단을 뺐다. 도해가 들어오면 `EXEMPT`와 함께 다시 쓴다.
- `.slide .countdown`, `.slide .countdown.over`를 추가했다.
- 나머지는 템플릿 그대로다. 그래서 `.slide .dia` 블록 주석의 "위 예외 목록의 13px"는 지금 가리키는 줄이 없다.

그 밖에 `ASSET:CSS`의 `:root`는 가이드 값으로 바꿨다(`--accent:#38bdf8`, `--accent-2:#818cf8`).
`toggleOverview`의 `#fb7185`와 `DECK:CORE:CSS`의 `--no`, `--api`는 강조 색이 아니라 경고와 공유 부품의 색이라 그대로 뒀다.

## 2. 동작 판단

- 대본 없는 장에서 `T`로 시계를 켜면 그 장에서 시계가 돈다. `T`를 누르면 예약된 재개는 지워진다.
- 카운트다운은 들어올 때마다 `data-countdown` 값에서 다시 시작한다. 쉬는 시간 중에 `←`로 나갔다 돌아오면 10:00으로 돌아간다.
- `openFromHash()`는 처음 열 때만 읽는다. `hashchange`는 듣지 않으므로 열린 덱에서 주소만 바꾸면 움직이지 않는다.

## 3. 임시로 넣은 것: Task 6, 7이 바꿀 자리

엔진 계약 테스트(`deck` 픽스처)가 요구해서 넣었다. 강의 내용이 아니다. 실제 장이 같은 성질을 갖게 되면 지운다.

| 임시 항목 | 요구하는 테스트 | 실제 장이 갖춰야 할 것 |
|---|---|---|
| 자리표 장 `s56`, `s66`, `s83`, `s89`, `s99`와 대본 (Task 6이 `s31`~`s35`에서 옮김) | `test_frontend_slides_behavior`의 2부 데모 테스트 | 대장의 제목과 대본. 데모 마운트는 이미 제자리에 있다 |
| `s52`의 `#placeholderSelect` (Task 4가 `s02`에서, Task 6이 `s03`에서 옮김) | `test_form_controls_keep_the_keys_they_use` | id가 있는 `<select>`가 든 장. 실제 데모에 없으면 지울 수 없다 |
| `a01`의 퀴즈 둘과 `registerAssets`의 등록 | `test_appendix_quiz_bank_shows_exactly_one_question_per_beat` | 퀴즈가 둘 이상인 부록 장(설계 4절의 남겨 둔 퀴즈) |
| `check1`, `check2`, `a01`의 자리표 대본 | `check_slides`의 대본과 장 길이 규칙 | 실제 대본 |

Task 6이 1부 실제 장(`s00`~`s51`)을 세우면서 자리표 `s01`~`s36`과 `s00`의 자리표 비트·문단을 지웠다.
그 자리표가 세우던 성질(개요가 넘칠 장 수, 비트가 둘 이상인 장, 서랍을 넘치는 대본)은 1부 실제 장이 갖는다.
2부 자리표는 쉬는 시간(`break`) 뒤, `q2` 앞에 대장 순서대로 둔다. `data-act`는 붙이지 않았다. 7번 작업이 내용과 함께 붙인다.

`q1`, `break`, `q2`, `qa`의 대본은 `deck-script`에 빈 목록으로 둔다. 키를 지우면
`test_the_deck_and_the_checker_agree_on_every_slide_time`이 `KeyError`로 실패한다. 이 빈 목록은 임시가 아니다.

## 4. 뒤 작업이 알아야 할 것

- `check_slides`의 대본 합계는 Task 7까지 실패한다. 지금은 나머지 검사만 통과한다.
- `check_dead_css`는 지금 실패한다. `DECK:STAGE:CSS`를 그대로 복사해서 템플릿 데모의 규칙(`.asm-*`, `.jcard`, `.slide#s04` 등)이 남아 있다. Task 7의 전체 검사 전에 정리해야 한다.
- Prism은 넣지 않았다(`prism-theme`, `prism-src`). 코드 판을 하이라이트할 장이 생기면 템플릿에서 가져오고 `wireDemos`에서 부른다. `wireDemos`는 지금 비어 있다.
- `wireQuizzes`도 옮기지 않았다. 자리표 퀴즈에는 보기 단추가 없다. 실제 퀴즈를 넣을 때 함께 옮긴다.
- `tools/test_check_slides.py`의 `DECK_FILES`, `SHIPPED`에는 이 덱을 넣지 않았다.

## 5. 1부 데모 (Task 4)

엔진 블록 `LoadModel`, `LoadView`, `Scanner`, `Srcset`은 가이드와 글자까지 같다. `Sim`은 저장소 두 줄을 뺐고 상태가 메모리에만 있다.
가이드의 화면 배선(즉시 실행 함수 셋과 `LoadView.mount` 네 줄)은 마운트 id를 받는 `wireRtt`, `wireScan`, `wireSrcset`, `wireLoad`, `wireBlock`으로 바꿨다. id 대신 마운트 안의 클래스와 `data-*`로 찾는다.
`tools/test_frontend_slides_behavior.py`가 두 문서를 함께 열어 비교한다.

데모는 자리표 장에 얹었다. Task 6이 실제 장을 세우면서 아래 자리로 옮겼다.

| 마운트 | 지금 장 | 대장의 장 | 컨트롤러 | 비트 |
|---|---|---|---|---|
| `#heroSim` | `s02` | `s02` | `wireLoad(..., {frozen:'base', beats})` | 4: 첫 바이트, 첫 픽셀, 첫 클릭, LCP (시간순) |
| `#slowDemo` | `s10` | `s10` | `wireRtt` (`RTT_BEATS`) | 5: 60KB, 380KB, 500KB, 10KB, 데운 연결 500KB |
| `#scanDemo` | `s22` | `s22` | `wireScan` (`SCAN_BEATS`) | 6: 단계 1, 3, 4, 5, 10, 12 |
| `#blockDemo` | `s30` | `s30` | `wireBlock` (`BLOCK_BEATS`) | 5: 없음, Critical CSS, defer, 둘 다, swap까지 |
| `#srcsetDemo` | `s40` | `s40` | `wireSrcset` (`SRCSET_BEATS`) | 4: DPR 1, 2, 3, `100vw`에 DPR 2 |

- `#srcsetDemo`는 뼈대에 `s40`이 없어서 `s36`에 있었다. Task 6이 `s40`으로 옮겼다.
- `wireLoad`의 비트는 `{fixes?, at?}`이다. `fixes`는 그 비트 뒤 `Sim`에 켜져 있을 개선 전부이고, 다른 장에서 켠 개선도 지운다. 그래서 `s30`의 값은 어느 길로 와도 대장의 값이다. Task 5의 장이 앞 장의 개선을 이어받아야 하면 그 장의 `fixes`에 같이 적는다.
- 무대에서는 LoadView의 켠 개선의 대가 목록과 가정 목록(`details`)을 감춘다. 24px로 올리면 시뮬레이터와 한 장에 서지 못한다. 대가는 대본이 말해야 한다(`s31`의 defer 대가가 그 예다). 모델값 한 문장은 늘 보인다.
- 가이드의 `button`, `.pick`은 `transition:all`이라 장에 들어온 직후 0.15초 동안 버튼이 안 보인다. 무대에서는 `transition-property`를 색과 위치로 좁혔다.

## 6. 2부 데모 (Task 5)

엔진 블록 `Pipeline`, `Busy`, `Cls`는 가이드와 글자까지 같다. 가이드의 화면 배선 즉시 실행 함수 셋과 `LoadView.mount` 두 줄(`#thirdDemo`, `#recapSim`)은
마운트 id를 받는 `wirePipe`, `wireBusy`, `wireShift`, `wireThird`, `wireRecap`으로 바꿨다. 가이드의 12장 스크립트 타임라인(D9)과 10장 스래싱 측정(D8)은 옮기지 않았다. 대장 `a08`이 가이드 링크로 보낸다.

대장의 장(`s56`, `s66`, `s83`, `s89`, `s99`)이 뼈대에 없어서 비어 있던 자리표 장 `s31`~`s35`에 대장 순서대로 얹었다.
Task 6이 1부 실제 장에 그 id를 쓰면서, 다섯 데모를 대장의 최종 id를 단 자리표 장으로 옮겼다. `registerAssets`와 테스트의 `DEMOS`도 함께 고쳤다.
Task 7은 그 자리표 장의 제목과 대본만 쓰면 된다.

| 마운트 | 지금 장 | 대장의 장 | 컨트롤러 | 비트 |
|---|---|---|---|---|
| `#pipeDemo` | `s56` | `s56` | `wirePipe` (`PIPE_BEATS`) | 5: 고르지 않음, `top`, `background-color`, `transform`, `opacity` |
| `#busyDemo` | `s66` | `s66` | `wireBusy` (`BUSY_BEATS`) | 3: 100ms, 300ms, 1000ms |
| `#shiftDemo` | `s83` | `s83` | `wireShift` (`SHIFT_BEATS`) | 5: 첫 픽셀, 폰트, 배너, 목록 이미지, 자리 예약 |
| `#thirdDemo` | `s89` | `s89` | `wireThird` (`THIRD_BEATS`) | 4: 없음, 지연, 예약, 둘 다 |
| `#recapSim` | `s99` | `s99` | `wireRecap` (`RECAP_BEATS`) | 5: 고치기 전, 흰 화면, 이미지, 밀림, 클릭 (누적) |

- 파이프라인 점등의 첫 비트는 속성을 고르지 않고 네 단계만 보인다. 그동안은 실행과 한 프레임 진행이 막힌다. 가이드의 화면 코드에서 바꾼 것은 이 상태 하나다.
- 파이프라인 실행과 메인 스레드 막기는 비트가 아니다. 발표자가 단추를 누른다. 잰 값은 장을 오가도 남는다. 파이프라인 실행 중에 비트를 넘기면 가이드가 화면을 벗어날 때처럼 그때까지의 값을 낸다.
- 두 실제 실행 데모에는 `모델값` 표시가 없고 `이 기기의 측정값`이 붙는다. `data-model`도 없다.
- 메인 스레드 점유가 끝나면 `wireBusy`의 완료 콜백이 `Deck.holdKeys(시작, 끝)`을 부르고, 코어의 `onKey`가 그 구간 안에서 눌린 키를 버린다. 키의 `timeStamp`는 처리 시각이 아니라 눌린 시각이라 구간 안에 남는다. 점유 전 60ms 대기 중에 누른 키는 막히지 않았으므로 그대로 처리된다.
- `thirdDemo`, `recapSim`, `blockDemo`는 덱에 하나뿐인 `Sim`을 함께 구독한다. 발표자가 한 시뮬레이터에서 손으로 켠 개선은 다른 장의 시뮬레이터에도 그려진다. 그러나 `wireLoad`의 계약대로 비트의 `fixes`는 Sim 상태 전부라서, 장에 들어오거나 비트를 넘기면 그 장의 값으로 다시 선다. 가이드처럼 앞 장의 개선을 이어받지는 않는다. 그래서 다시 열기 장의 첫 비트는 늘 고치기 전이고, 덱을 `#s99`로 바로 열어도 그렇다.
- Hero(`heroSim`)는 `frozen:'base'`라 Sim을 보지 않는다. 다시 열기에서 전부 켠 뒤에도 고치기 전 값이다.
- 다시 열기 시뮬레이터는 개선 단추 열두 개가 24px로 세 줄을 쓴다. 무대에서는 `전부 켜기`와 `되돌리기`를 감추고 단추, 장면 칸, 레인 간격을 조금 줄였다. 마지막 비트가 전부 켠 상태이고 첫 비트가 고치기 전이다.
- `.demo`는 `overflow:hidden`이고 장은 높이가 고정이라, 내용이 넘치면 상자가 줄어들며 아래를 잘라 낸다. 잘린 내용은 무대 밖으로 나가지 않으므로 `test_deck_behavior`의 720px 검사가 보지 못한다. 다시 열기에서 모델값 표시가 이렇게 잘렸었다. `test_no_demo_clips_its_own_content`가 데모마다 이것을 잰다.
- 자리 예약 데모는 배치 상자를 왼쪽 열에, 조작과 값을 오른쪽 열에 둔다. 가이드와 마크업 순서가 다르다.


## 7. 1부 슬라이드 (Task 6)

- 공용 틀: 세 직군 칸 `.roles`(`.role-designer`, `.role-publisher`, `.role-dev`), 더 찾아볼 곳 `.more`, 지도 `.map#mapN`.
  지도는 `registerAssets`가 `renderMap(el, N)`으로 그린다. N은 id의 숫자이고 1막부터 N막까지의 칸을 채운다.
  `data-build`가 있는 지도(`#map0`)는 길과 증상 줄이 비트 1, 2다. 비트를 세기 전에 그려야 해서 `registerAssets` 맨 앞에 있다.
  Task 7은 `#map4`~`#map7`을 같은 방식으로 놓으면 된다.
- 막의 퀴즈(`s16`, `s33`, `s49`)는 `wireQuiz`가 비트 둘로 묶는다. 비트 1이 정답과 해설이다. 보기를 누르면 가이드처럼 바로 정답을 보인다.
  퀴즈의 기본 모양(`.quiz` 일가)은 가이드에서 `ASSET:CSS`로 옮겼다.
- 막 번호는 `data-act`다. `test_act_seconds_match_the_plan`이 막별 대본 초를 대장의 목표 ±60초와 대조한다. 지금은 0~3막만 본다.
- 무대에서 숨긴 비용(5절)은 대본이 말한다. `s30`은 Critical CSS와 swap의 대가를, `s31`은 defer의 대가를, `s10`은
  "데운 연결의 4배는 출처가 없는 모델값"과 "RFC 6928은 실험 문서"를 말한다.
- 한글 제목과 표가 음절 하나를 다음 줄로 넘기지 않게 `word-break:keep-all`을 준다. 데모 안은 가이드 배치를 지키려고 건드리지 않는다.
- `test_deck_behavior.py`의 `non_overflowing_notes_slide`는 비트가 하나인 장만 고른다. 1부의 둘째 장(`s01`)은 대본이 서랍에 들어가는데
  비트가 둘이라, PageDown이 장 대신 비트를 넘기는 정상 동작이 "키를 먹었다"로 잡혔다. 잴 수 있는 장을 고르는 전제를 적은 것이고 계약은 그대로다.

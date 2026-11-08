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
| 자리표 장 `s01`~`s36`과 대본 | `test_arrow_keys_scroll_the_open_overview_instead_of_the_deck` | 11장 이상, 개요가 넘칠 만큼의 장 수(44장이면 8줄로 넘친다) |
| `s00`의 자리표 비트 둘 | `first_multi_beat_slide`를 쓰는 테스트, `test_builds_are_visible_exactly_up_to_the_current_beat` | `.build`가 둘 이상인 장 |
| `s00`의 짧은 문단 아홉 개 | `overflowing_notes_slide`를 쓰는 테스트 | 노트 서랍(273px)을 넘치는 대본 |
| `s03`의 `#placeholderSelect` (Task 4가 `s02`에서 옮김) | `test_form_controls_keep_the_keys_they_use` | id가 있는 `<select>`가 든 장. 실제 데모에 없으면 지울 수 없다 |
| `a01`의 퀴즈 둘과 `registerAssets`의 등록 | `test_appendix_quiz_bank_shows_exactly_one_question_per_beat` | 퀴즈가 둘 이상인 부록 장(설계 4절의 남겨 둔 퀴즈) |
| `check1`, `check2`, `a01`의 자리표 대본 | `check_slides`의 대본과 장 길이 규칙 | 실제 대본 |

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

데모는 자리표 장에 얹었다. Task 6이 실제 장을 세울 때 아래 자리를 바꾼다.

| 마운트 | 지금 장 | 대장의 장 | 컨트롤러 | 비트 |
|---|---|---|---|---|
| `#heroSim` | `s02` | `s02` | `wireLoad(..., {frozen:'base', beats})` | 4: 첫 바이트, 첫 픽셀, 첫 클릭, LCP (시간순) |
| `#slowDemo` | `s10` | `s10` | `wireRtt` (`RTT_BEATS`) | 5: 60KB, 380KB, 500KB, 10KB, 데운 연결 500KB |
| `#scanDemo` | `s22` | `s22` | `wireScan` (`SCAN_BEATS`) | 6: 단계 1, 3, 4, 5, 10, 12 |
| `#blockDemo` | `s30` | `s30` | `wireBlock` (`BLOCK_BEATS`) | 5: 없음, Critical CSS, defer, 둘 다, swap까지 |
| `#srcsetDemo` | `s36` | `s40` | `wireSrcset` (`SRCSET_BEATS`) | 4: DPR 1, 2, 3, `100vw`에 DPR 2 |

- `#srcsetDemo`는 뼈대에 `s40`이 없어서 `s36`에 있다. 옮기면 `registerAssets`와 테스트의 `DEMOS`를 함께 고친다.
- `wireLoad`의 비트는 `{fixes?, at?}`이다. `fixes`는 그 비트 뒤 `Sim`에 켜져 있을 개선 전부이고, 다른 장에서 켠 개선도 지운다. 그래서 `s30`의 값은 어느 길로 와도 대장의 값이다. Task 5의 장이 앞 장의 개선을 이어받아야 하면 그 장의 `fixes`에 같이 적는다.
- 무대에서는 LoadView의 켠 개선의 대가 목록과 가정 목록(`details`)을 감춘다. 24px로 올리면 시뮬레이터와 한 장에 서지 못한다. 대가는 대본이 말해야 한다(`s31`의 defer 대가가 그 예다). 모델값 한 문장은 늘 보인다.
- 가이드의 `button`, `.pick`은 `transition:all`이라 장에 들어온 직후 0.15초 동안 버튼이 안 보인다. 무대에서는 `transition-property`를 색과 위치로 좁혔다.


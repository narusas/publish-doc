# 프론트엔드 성능 튜토리얼 — 남은 문제

기준: Task 10 완주 검사, 2026-11-05, Chromium 156.0.8078.4 헤드리스.

## 확인하지 못한 것

| 항목 | 상태 | 영향 |
|---|---|---|
| D7 스크롤 대비 | 실제 입력 장치로 확인하지 못했다. 사용자 확인 지점에서도 휠 결과가 보고되지 않았다. 헤드리스의 합성 입력으로는 점유 중 스크롤이 컴포지터에서 진행됐는지 가릴 수 없다 | 본문은 "처리되었을 가능성이 큽니다"로 조건을 달았고, 움직이지 않는 경우도 적어 두었다 |
| D7 CSS | `.bz-scroll`의 radius 제거, `isolation: isolate`, `#busyDemo{overflow:visible}` 셋이 다 있어야 Chromium 156 트레이스에서 스크롤 시작이 메인 스레드를 기다리지 않았다. 왜 그런지는 설명하지 못한다. 버전이 바뀌면 깨질 수 있다 | 관찰이고 보장이 아니다. 근거는 사실 노트 V31의 실측 기록과 CSS 주석이다 |
| Firefox, Safari | 완주 검사는 Chromium에서만 했다. 데모와 레이아웃을 두 브라우저에서 열어 보지 않았다 | 1장 점검 블록과 부록 A가 패널 이름을 2026년 11월의 Chrome 기준이라고 적는다. 데모 동작은 미확인이다 |
| 실기기 | D6~D8의 CPU 4배는 `Emulation.setCPUThrottlingRate`로 건 헤드리스 값이다. 헤드리스의 rAF 간격은 CPU 스로틀에서도 16.7ms로 고르게 나왔다 | 실제 화면에서 D6의 간격이 어떻게 나오는지는 보지 못했다. 데모의 측정값 문구가 이 경우를 말한다 |

## DevTools 문자열

소스는 devtools-frontend main `4c43ef6`(2026-11-04)이고, Chrome 정식판은 main보다 뒤처질 수 있다. 라이브로 보지 못한 문자열은 다음과 같다. 소스에서만 확인했다.

- `Compositing reasons`, `Memory estimate` (레이어를 고르지 못했다)
- `Partially-presented frame`, `Dropped frame`
- `Input delay`, `Processing duration`, `Presentation delay` (Interactions 트랙 툴팁)
- `Early hints headers`, `Early-hints` (103을 보내는 서버로 시험하지 않았다)
- `Optimize DOM size`, `Passed insights`

`touch event listener`는 DevTools가 아니라 Chromium이 그리는 글자다. V67의 라이브 관찰이 근거다.

## 호환성

`overflow-x: clip`은 BCD 8.1.8 기준 Chrome·Edge 90, Firefox 81, Safari 16부터 지원한다. Safari 16 미만을 위해 `html`에 `overflow-x: hidden`을 앞에 두었다. 지원하는 브라우저에서는 뒤의 `clip`이 이긴다. Safari 16 미만에서는 시험하지 않았다.

## 모델과 본문의 차이

- 설계의 "Hero의 필름스트립이 바뀐다"는 ledger의 판정대로 21장의 필름스트립으로 구현했다. Hero는 고치기 전 그대로다.
- 15장의 모델 CLS는 단순 합이고 19장은 세션 계산이다. 두 값이 다른 조합이 있고, 본문이 그 차이를 적는다.

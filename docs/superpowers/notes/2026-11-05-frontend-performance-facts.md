# 프론트엔드 성능 튜토리얼 — 사실 검증 기록

`docs/superpowers/specs/2026-11-05-frontend-performance-design.md` 9절의 검증 항목 11건.
본문을 쓸 때는 이 파일을 먼저 보고, 여기에 없는 사실은 확인한 뒤에 쓴다.

검증일: 2026-11-05 · 판정: 확인됨 8, 수정됨 3 (V3, V6, V8), 제외 0
추가 항목: V12·V13 (Hero·1장 집필 때 추가, 2026-11-05, 둘 다 확인됨)
추가 항목: V14~V25 (5~7장 집필 때 추가, 2026-11-05, 확인됨 9, 수정됨 3 (V14, V16, V21)). 모델 가정 대조는 V67 뒤의 절에 있다.
추가 항목: V26~V38 (8~11장 집필 때 추가, 2026-11-05, 확인됨 12, 수정됨 1 (V29)). 인용은 페이지 원문을 내려받아 스크립트로 대조했다.
추가 항목: V39~V50 (2~4장 집필 때 추가, 2026-11-05, 전부 확인됨). 인용은 페이지 원문을 내려받아 스크립트로 대조했다.
추가 항목: V51~V67 (12~15장 집필 때 추가, 2026-11-05, 확인됨 15, 수정됨 2 (V53, V58)). 인용은 페이지 원문을 내려받아 스크립트로 대조했다. 동작과 화면 표시 일부는 Chromium 156에서 직접 확인했다.
추가 항목: V68~V81 (16~19장 집필 때 추가, 2026-11-05, 확인됨 12, 수정됨 2 (V71, V75)). 인용은 페이지 원문을 내려받아 스크립트로 대조했다. 동작과 화면 표시 일부는 Chromium 156에서 직접 확인했다.
추가 항목: V82~V87 (20·21장과 부록 집필 때 추가, 2026-11-05, 전부 확인됨). 인용은 페이지 원문을 내려받아 스크립트로 대조했다. CSR의 요청 순서는 Chromium 156에서 직접 확인했다.

## 읽는 법

- 인용은 페이지 원문을 내려받아 대조한 문장이다. 요약 도구의 출력은 쓰지 않았다.
- 각 항목의 "본문 범위"가 본문에 쓸 수 있는 한계다. "쓰지 않는다"에 적은 것은 출처가 있어도 쓰지 않는다.
- 브라우저 버전표의 값은 `@mdn/browser-compat-data` 8.1.8(2026-11-02 생성, 이하 BCD)에서 읽었다.
  [data.json](https://unpkg.com/@mdn/browser-compat-data/data.json)
- BCD의 Edge 값은 Chrome 값을 따라 적은 것일 수 있다. V3에서 실제로 어긋났다. V5·V11의 Edge 열은 이 위험을 안고 있다.
- Baseline 날짜는 [web-features](https://unpkg.com/web-features/data.json)에서 읽었다.
- caniuse는 1차 출처가 아니다. 교차 확인과 독자 안내에만 쓴다.

---

## V1 · LCP·INP·CLS 임계값, 75퍼센타일, INP 측정 방식 — **확인됨**

> "Largest Contentful Paint (LCP): measures loading performance. To provide a good user
> experience, LCP should occur within 2.5 seconds of when the page first starts loading."
>
> "Interaction to Next Paint (INP): measures interactivity. To provide a good user experience,
> pages should have a INP of 200 milliseconds or less."
>
> "Cumulative Layout Shift (CLS): measures visual stability. To provide a good user experience,
> pages should maintain a CLS of 0.1. or less."
>
> "a good threshold to measure is the 75th percentile of page loads, segmented across mobile and
> desktop devices."
> — [Web Vitals](https://web.dev/articles/vitals) (최종 수정 2024-10-31)

> "An INP above 200 milliseconds and below or at 500 milliseconds means a page's responsiveness
> needs improvement." (같은 문서: 500ms 초과는 poor)
>
> "The final INP value is the longest interaction observed, ignoring outliers."
>
> "we ignore one highest interaction for every 50 interactions."
>
> "Users may also interact with the page in other ways, like hovering, zooming, or scrolling.
> These interactions are not observed for the purposes of INP."
> — [Interaction to Next Paint](https://web.dev/articles/inp) (최종 수정 2025-09-02)

INP의 세 구간은 같은 문서의 input delay, processing duration, presentation delay다.

> "Good CLS values are 0.1 or less. Poor values are greater than 0.25."
> — [Cumulative Layout Shift](https://web.dev/articles/cls)

> "Tools like Lighthouse that load pages in a simulated environment without a user cannot measure
> INP, as there is no user input. However, the Total Blocking Time (TBT) metric is lab-measurable
> and is a proxy for INP."
> — [Web Vitals](https://web.dev/articles/vitals)

"나쁨" 경계는 Google의 web-vitals 라이브러리 현행 소스에서 함께 확인했다.
`LCPThresholds = [2500, 4000]`, `INPThresholds = [200, 500]`, `CLSThresholds = [0.1, 0.25]`
— [src/onLCP.ts](https://raw.githubusercontent.com/GoogleChrome/web-vitals/main/src/onLCP.ts) 외

**본문 범위**

| 지표 | 좋음 | 개선 필요 | 나쁨 |
|---|---|---|---|
| LCP | 2.5초 이하 | 4초 이하 | 4초 초과 |
| INP | 200ms 이하 | 500ms 이하 | 500ms 초과 |
| CLS | 0.1 이하 | 0.25 이하 | 0.25 초과 |

- 판정은 페이지 로드의 75퍼센타일로, 모바일과 데스크톱을 나눠서 한다.
- INP는 클릭·탭·키 입력만 본다. 스크롤과 호버는 보지 않는다.
- INP는 방문 동안 가장 긴 상호작용이고, 상호작용 50회마다 가장 긴 것 하나를 뺀다.
- 랩에서는 INP를 재지 못한다. TBT는 랩의 대리 지표다. 단 TBT는 Core Web Vitals의 세 지표 목록에 없다(위 목록에서 읽은 것이고, 인용한 문장이 이렇게 말하지는 않는다).

---

## V2 · `loading=lazy`·`fetchpriority`·프리로드 스캐너 지침 — **확인됨**

> "Never lazy-load your LCP image, as that will always lead to unnecessary resource load delay,
> and will have a negative impact on LCP."
>
> "It's a good idea to set fetchpriority="high" on an <img> element if you think it's likely to be
> your page's LCP element. However, setting a high priority on more than one or two images makes
> priority setting unhelpful in reducing LCP."
> — [Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp) (최종 수정 2025-03-31)

LCP의 네 구간은 같은 문서의 Time to First Byte, Resource load delay, Resource load duration,
Element render delay다. 설계 18장의 네 구간과 일치한다.

> "Preload lets the browser discover a resource early, but it still fetches the resource with the
> default priority. Conversely, Fetch Priority doesn't help with discoverability, but it does let
> you increase or decrease the fetch priority."
>
> "in an image carousel, only the first visible image needs a higher priority, and the others,
> typically offscreen initially can be set to have lower priority."
>
> "Preload is still required for early discovery of LCP images included as CSS backgrounds."
> — [Fetch Priority](https://web.dev/articles/fetch-priority)

> "Remember that the browser preload scanner scans markup. It doesn't scan other resource types,
> such as CSS which may involve fetches for images referenced by the background-image property."
>
> "browsers do their best to mitigate these problems by way of a secondary HTML parser called a
> preload scanner."
> — [Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner)

같은 문서는 스캐너가 놓치는 예로 클라이언트에서 주입한 스크립트와 `data-src` 방식의 JS 지연 로딩을 든다.

**본문 범위**

- LCP 이미지에 `loading=lazy`를 쓰지 않는다.
- `fetchpriority="high"`는 한두 장에만 쓴다. 우선순위를 바꿀 뿐 발견을 앞당기지 않는다.
- `preload`는 발견을 앞당기지만 우선순위는 기본값이다. 둘은 다른 문제를 푼다.
- 캐러셀은 첫 슬라이드만 높이고 나머지는 낮출 수 있다.
- 스캐너는 마크업만 읽는다. CSS 배경 이미지와 JS가 만드는 이미지는 보지 못한다.

**쓰지 않는다**: `fetchpriority`의 Chrome 지원 버전. web.dev 표시는 102, BCD는 101로 엇갈린다.
Firefox 132, Safari 17.2는 두 출처가 일치한다.

---

## V3 · JPEG XL 지원 — **수정됨**

단서 중 Chrome 155, Firefox 158, Safari 17의 부분 지원은 맞다. Edge는 출처끼리 엇갈려 버전을 쓰지 않는다.

| 브라우저 | 값 | 근거 | 상태 |
|---|---|---|---|
| Chrome | 155 (데스크톱·Android) | Chrome Status, BCD | 기본 켜짐 |
| Firefox | 158 (2026-10-13) | Firefox 릴리스 노트, MDN | 기본 켜짐 |
| Safari | 17 | WebKit 블로그 | 정지 이미지만. 애니메이션과 점진 표시는 안 된다 |
| Edge | 쓰지 않는다 | 아래 참고 | 출처 충돌 |

**Chrome**

> "Adds support for decoding JPEG XL (image/jxl) images in Blink using jxl-rs, a memory-safe pure
> Rust decoder."
> — [Chrome 155 beta](https://developer.chrome.com/blog/chrome-155-beta) (2026-09-16)

- [Chrome Status의 155 목록](https://chromestatus.com/api/v0/features?milestone=155)이 이 기능을 "Enabled by default"로 분류한다.
- [기능 항목](https://chromestatus.com/feature/5114042131808256)의 출시 단계는 desktop·android·webview·ios 모두 155다. 같은 항목의 상태 문구는 "Proposed"로 남아 있어 목록과 어긋난다. 목록과 BCD를 따른다.
- 안정 채널 예정일은 [Chromium Dash](https://chromiumdash.appspot.com/fetch_milestone_schedule?mstone=155) 기준 2026-10-06이다. 첫 승격 공지는 찾지 못했다. [2026-10-15 업데이트](https://chromereleases.googleblog.com/2026/10/stable-channel-update-for-desktop_01886704284.html)가 155.0.8059.84를 안정 채널로 적고 있어 출시 사실은 확인된다.
- `developer.chrome.com/release-notes/155`는 404다. 릴리스 노트 색인이 155부터 Chrome Status를 가리킨다.

**Firefox**

> "Firefox now supports the JPEG XL image format, which generally has better compression than
> WebP, JPEG, PNG, and GIF."
> — [Firefox 158.0 release notes](https://www.firefox.com/en-US/firefox/158.0/releasenotes/)
> ("first offered to Release channel users on October 13, 2026")

> "Support for the JPEG XL image format (image/jxl) is now enabled by default."
>
> "The default HTTP Accept header for image requests now includes image/jxl"
> — [Firefox 158 for developers](https://developer.mozilla.org/en-US/docs/Mozilla/Firefox/Releases/158)

Firefox 157로 적은 2차 출처가 있으나 틀렸다.

**Safari**

> "Safari 17.0 adds support for JPEG XL."
> — [WebKit Features in Safari 17.0](https://webkit.org/blog/14445/webkit-features-in-safari-17-0/)

> "Safari does not support progressive download of JPEG XL files (it can render them after complete
> download)."
> — [Image file type and format guide](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Image_types)

BCD 주석은 "Animated images are not supported."다. caniuse도 같은 두 제약으로 부분 지원을 표시한다.

**Edge: 출처 충돌**

| 출처 | 내용 |
|---|---|
| MDN 이미지 형식 가이드 | "Chrome 155, Edge 155, Firefox 158, and Safari 17." |
| BCD `mediatypes.image.jxl` | `edge: version_added false` |
| [BCD PR #30861](https://github.com/mdn/browser-compat-data/pull/30861) | "JPEG XL support is in Chromium, but currently disabled in Edge. Edge should not mirror Chrome here." |
| [edge-developer PR #3973](https://github.com/MicrosoftDocs/edge-developer/pull/3973) | 제목 "remove jxl from 155 release notes", 병합됨. 이유는 적혀 있지 않다 |
| [Edge 155](https://learn.microsoft.com/en-us/microsoft-edge/web-platform/release-notes/155)·[156](https://learn.microsoft.com/en-us/microsoft-edge/web-platform/release-notes/156)·[157](https://learn.microsoft.com/en-us/microsoft-edge/web-platform/release-notes/157) 웹 플랫폼 노트 | JPEG XL 언급 없음 |
| caniuse | Edge 155까지 미지원 |

미지원 쪽 근거가 더 많다. 그러나 Microsoft가 미지원을 직접 밝힌 문장은 찾지 못했고, MDN 안에서도 문서와 데이터가 다르다.

**`Accept` 협상**: Firefox 158은 이미지 요청의 `Accept`에 `image/jxl`을 넣는다. MDN의
[기본 Accept 값 목록](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Content_negotiation/List_of_default_Accept_values)은
Chrome·Edge 121 이후 값을 `image/avif,image/webp,image/apng,image/*,*/*;q=0.8`로 적는다. 이 값이 Chrome 155 이후에도
현행인지는 확인하지 못했다.

**본문 범위**

- "Chrome은 155, Firefox는 158에서 JPEG XL을 기본으로 켰다. Safari는 17부터 지원하지만 정지 이미지만 되고 점진 표시가 안 된다."
- "Edge를 포함한 현재 지원 여부는 caniuse에서 확인한다."
- 폴백으로 `<picture>`를 함께 쓴다. MDN 가이드도 같은 권고를 한다.

**쓰지 않는다**: Edge의 지원 버전. "주요 브라우저 모두 지원". Chrome이 `Accept`로 JPEG XL을 알린다는 문장.
압축률 수치(WebKit의 "average of 20%", Chrome Status의 60%, 22%는 쓰지 않는다).

---

## V4 · WebP·AVIF 지원 범위 — **확인됨**

| 형식 | Chrome | Edge | Firefox | Safari (macOS) | Safari (iOS) | Baseline 널리 사용 가능 |
|---|---|---|---|---|---|---|
| WebP | 17 | 18 | 65 | 14 | 14 | 2023-03-16 |
| AVIF | 85 | 121 | 93 | 16.4 | 16.1 | 2026-07-25 |

- Chrome for Android는 WebP 18, AVIF 85다.
- macOS Safari의 AVIF는 16.1~16.3에서 부분 지원이었다. BCD 주석: "Only on macOS Ventura. Big Sur and Monterey are not supported."

> "AVIF does not support progressive rendering, so files must be fully downloaded before they can be
> displayed."
> — [Image file type and format guide](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Image_types)

같은 가이드의 "As support is not yet comprehensive" 문장은 위 표보다 낡았다. 표를 따른다.

**본문 범위**

- "WebP와 AVIF는 현행 주요 브라우저가 모두 지원한다." 버전은 위 표까지.
- AVIF는 점진 표시를 지원하지 않는다.

**쓰지 않는다**: 지원 백분율. 형식 간 용량 절감 수치.

---

## V5 · `scheduler.yield`, Speculation Rules, 소프트 내비게이션, LoAF — **확인됨**

| 기능 | Chrome | Edge | Firefox | Safari | MDN 표시 |
|---|---|---|---|---|---|
| `scheduler.yield()` | 129 | 129 | 142 | 미지원 | Limited availability |
| Speculation Rules | 109 | 109 | preview, 부분 | 26.2, 설정 뒤 | Experimental |
| 소프트 내비게이션 (`PerformanceSoftNavigation`) | 151 | 151 | 미지원 | 미지원 | Experimental |
| LoAF (`PerformanceLongAnimationFrameTiming`) | 123 | 123 | 미지원 | 미지원 | Experimental |

Speculation Rules의 Chrome은 105(Android 103)부터 108까지 동일 출처 프리렌더만 지원했다. Firefox는 URL 목록 prefetch만,
Safari는 "SpeculationRules prefetch" 환경설정 뒤에 있다.

> "scheduler.yield() is not yet supported in all browsers, so a fallback is needed."
> — [Optimize long tasks](https://web.dev/articles/optimize-long-tasks) (최종 수정 2024-12-19)

> "The soft navigations feature is enabled by default from Chrome 151."
>
> "So yes the aim is to include these in Core Web Vitals measurements as exposed by all tools after
> the API is launched."
>
> "We plan to graduate these experimental metrics to stable metrics in May 2027."
> — [Soft navigations measurement](https://developer.chrome.com/docs/web-platform/soft-navigations) (최종 수정 2026-09-20)

> "Following an origin trial from Chrome 116 to Chrome 122, the LoAF API has shipped from Chrome 123."
>
> "A long animation frame is when a rendering update is delayed beyond 50 milliseconds (the same as
> the threshold for the Long Tasks API)."
> — [Long Animation Frames API](https://developer.chrome.com/docs/web-platform/long-animation-frames)

**본문 범위**

- `scheduler.yield`는 Safari가 지원하지 않으므로 폴백이 필요하다.
- LoAF는 Chromium 계열에서만 쓸 수 있다.
- 소프트 내비게이션 측정은 Chrome 151부터 켜졌다. 2026-11 현재 Core Web Vitals에는 들어가지 않고, CrUX에는 실험 지표로 있다.
- Speculation Rules는 Chromium 계열이 중심이고 다른 엔진은 부분·설정 뒤 상태다. 지원은 caniuse에서 확인하라고 적는다.

**쓰지 않는다**: 2027-05 일정을 확정처럼 적는 것("계획"으로만 쓴다).

---

## V6 · 2026년 Web Vitals 변경 유무 — **수정됨**

"측정 방식이 바뀌었다"는 단서는 절반만 맞다. 임계값과 INP의 정의는 바뀌지 않았다. Chrome의 수집 구현은 바뀌었다.

임계값 변경 공지는 없다. web.dev 문서, [Search Central](https://developers.google.com/search/docs/appearance/core-web-vitals)(최종 수정 2025-12-10),
web-vitals 현행 소스의 값이 모두 V1과 같다. "INP 좋음이 150ms로 내려갔다"는 주장은 제3자 블로그에만 있고 1차 출처가 없다.
문서 수정일이 오래된 것은 약한 근거지만, 현행 소스의 `[200, 500]`이 이를 보강한다.

[Chromium 지표 변경 기록](https://chromium.googlesource.com/chromium/src/+/main/docs/speed/metrics_changelog/README.md)의 2026년 항목:

| Chrome | 지표 | 내용 | 값에 미치는 영향 |
|---|---|---|---|
| 145 | CLS | 귀속 사각형을 CSS 픽셀로 보고, `sources` 정렬 | "No change to CLS scores" |
| 147 | INP | 상호작용 ID를 `processingStart`에 동기 할당 | "Does not fundamentally alter individual interaction durations" |
| 147 | INP | 컨텍스트 메뉴를 여는 상호작용의 명시적 폴백 | "Fewer spurious INP outliers" |
| 147 | LCP | 후보 판단을 대기 중 이미지가 아닌 그려진 이미지 기준으로 변경 | "No change to CrUX / UKM metrics" |
| 148 | INP | 웹에 노출된 대상만 `entry.target`으로 보고 | "No change to INP scores" |
| 150 | INP | 중첩 클릭 버그 수정 | 기록 없음 |

> "Sites may see higher reporting rates and improved INP coverage in CrUX and PageLoad UKM."
> — [INP Changes in Chrome 147](https://chromium.googlesource.com/chromium/src/+/main/docs/speed/metrics_changelog/2026_02_inp.md)

소프트 내비게이션 쪽 변화는 V5에 있다. [CrUX 릴리스 노트](https://developer.chrome.com/docs/crux/release-notes)는 2026-10-13에 실험 지표 추가를 적었다.
[web-vitals v6.0.0](https://github.com/GoogleChrome/web-vitals/blob/main/CHANGELOG.md)(2026-07-21)도 소프트 내비게이션 지원을 넣었다.

**날짜 주의**: 변경 기록 문서는 "Chrome 147 reached stable users in February 2026", "Chrome 148 ... March 2026"이라고 적는다.
Chromium Dash의 안정 채널 날짜는 147이 2026-04-07, 148이 2026-05-05다. 월을 쓰지 말고 Chrome 버전만 쓴다.

**본문 범위**

- "2026-11 현재 Core Web Vitals의 세 지표와 임계값은 그대로다."
- "Chrome은 2026년에 INP 수집 구현을 고쳤다. 상호작용 시간 자체를 크게 바꾸는 변경은 아니지만 필드 데이터 수집률과 드문 이상치가 달라질 수 있다."

**쓰지 않는다**: "2026년에 INP 측정 방식이 바뀌었다"는 단정. 150ms 주장. 검색 순위 효과.

---

## V7 · TCP 초기 혼잡 윈도우, HTTP/1.1 호스트당 연결 제한 — **확인됨**

**초기 혼잡 윈도우: 10세그먼트, RFC 6928**

> "This document proposes to raise the upper bound on TCP's initial window (IW) to 10 segments
> (maximum 14600 B)."
>
> "min (10*MSS, max (2*MSS, 14600))"
> — [RFC 6928](https://www.rfc-editor.org/rfc/rfc6928.txt), Increasing TCP's Initial Window

- 상태는 **Experimental**이다(2013-04). 인터넷 표준이 아니다. [Datatracker](https://datatracker.ietf.org/doc/rfc6928/)에 대체·갱신 표시가 없다.
- 식의 값은 상한이다. MSS 1460이면 min(14600, max(2920, 14600)) = 14600바이트다.
- 시뮬레이터 값 10 × 1460 = 14600은 이 식과 일치한다. RFC의 시험 조건은 "regular Ethernet MTU of 1500 bytes"다.

슬로 스타트:

> "During slow start, a TCP increments cwnd by at most SMSS bytes for each ACK received that
> cumulatively acknowledges new data."
> — [RFC 5681](https://www.rfc-editor.org/rfc/rfc5681.txt)

"매 왕복 두 배"는 RFC의 문장이 아니다. "at most"이므로 상한이고, 모든 세그먼트에 ACK가 올 때의 값이다. D3에서는 `모델값`의 가정으로 표시한다.

QUIC도 같은 값을 따른다.

> "Endpoints SHOULD use an initial congestion window of ten times the maximum datagram size
> (max_datagram_size), while limiting the window to the larger of 14,720 bytes or twice the maximum
> datagram size."
> — [RFC 9002](https://www.rfc-editor.org/rfc/rfc9002.txt)

**HTTP/1.1 연결 수: 표준에는 숫자가 없고, 6은 브라우저의 값이다**

> "Previous revisions of HTTP gave a specific number of connections as a ceiling, but this was found
> to be impractical for many applications. As a result, this specification does not mandate a
> particular maximum number of connections"
> — [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112.txt) 9.4절

> "There are already six TCP connections open for this origin, which is the limit. (Applies to
> HTTP/1.0 and HTTP/1.1 only.)"
> — [Network features reference](https://developer.chrome.com/docs/devtools/network/reference) (Chrome DevTools)

> "Default was once 2 to 3 connections, but this has now increased to a more common use of 6 parallel
> connections."
>
> "In HTTP/2, domain sharding is no longer useful"
>
> "Domain sharding is even detrimental to performance."
> — [Connection management in HTTP/1.x](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)

**본문 범위**

- "RFC 6928은 초기 혼잡 윈도우의 상한을 10세그먼트로 제안했다. 세그먼트가 1460바이트면 14600바이트다." RFC 6928은 실험 문서이고, 실제 값은 서버 구현에 따라 다르다고 함께 적는다. 배포 현황은 확인하지 않았다.
- "HTTP/1.1 표준은 연결 수를 정하지 않는다. Chrome은 출처당 6개이고, 6개가 흔한 값이다."
- HTTP/2에서 도메인 샤딩은 쓸모가 없고 오히려 해롭다.

**쓰지 않는다**: "모든 서버의 초기 윈도우가 10이다". "HTTP 표준이 6개로 제한한다". "14KB 안에 넣으면 왕복 한 번"을 조건 없이 쓰는 것
(TLS와 헤더 바이트를 뺀 모델 설명으로만 쓴다).

---

## V8 · JSP 기본 버퍼 크기와 flush 동작 — **수정됨**

설계의 "버퍼가 차기 전에는 첫 바이트가 나가지 않는다"는 명시적 flush를 빠뜨렸다. 기본 크기도 8KB 고정이 아니다.

기준: Jakarta Server Pages 4.0. [명세](https://jakarta.ee/specifications/pages/4.0/jakarta-server-pages-spec-4.0.html)

> "The default is buffered with an implementation buffer size of not less than 8kb."
>
> "Specifies whether the buffered output should be flushed automatically (true value) when the buffer
> is filled, or whether an exception should be raised (false value) to indicate buffer overflow. It is
> illegal, resulting in a translation error, to set autoFlush to false when buffer=none. The default
> value is true."
>
> "If the initial out JspWriter is unbuffered, then content written to it will be passed directly
> through to the ServletResponse output stream."
>
> "Note: if autoFlush=true then if the contents of the initial JspWriter has been flushed to the
> ServletResponse output stream then any subsequent attempt to dispatch an uncaught exception from the
> offending page to an errorPage may fail."

`<jsp:include>`:

> "if the page output is buffered and the flush attribute is given a true value, then the buffer is
> flushed prior to the inclusion, otherwise the buffer is not flushed. The default value for the flush
> attribute is false."

JspWriter 아래에 서블릿 응답 버퍼가 한 층 더 있다. [Jakarta Servlet 6.1](https://jakarta.ee/specifications/servlet/6.1/jakarta-servlet-spec-6.1.html) 5.1절:

> "A servlet container is allowed, but not required, to buffer output going to the client for
> efficiency purposes."
>
> "The flushBuffer method forces content in the buffer to be written to the client."
>
> "When using a buffer, the container must immediately flush the contents of a filled buffer to the
> client. If this is the first data that is sent to the client, the response is considered to be
> committed."

**본문 범위**

- 기본 버퍼는 켜져 있고 크기는 구현이 정하되 8kb 이상이다. `autoFlush` 기본값은 true다.
- 버퍼가 차거나 명시적으로 flush하기 전에는 출력이 응답 스트림으로 나가지 않는다.
- JspWriter의 flush가 곧 클라이언트 전송은 아닐 수 있다. 컨테이너 버퍼가 한 층 더 있을 수 있다.
- `<jsp:include>`의 `flush` 기본값은 false다.
- 일찍 flush하면 응답이 커밋되어 이후 오류 페이지 이동이 실패할 수 있다. D1의 `earlyFlush`를 설명할 때 이 대가를 함께 적는다.

**쓰지 않는다**: "JSP 버퍼는 8KB다". 특정 컨테이너의 기본값. 프록시·압축 계층의 동작(출처를 찾지 않았다).

---

## V9 · Long Task 50ms, 프레임 예산, 컴포지터 처리 조건 — **확인됨**

**Long Task**

> "Any task that takes longer than 50 milliseconds is a long task."
> — [Optimize long tasks](https://web.dev/articles/optimize-long-tasks)

> "the browser cannot interrupt a task that's in progress."
> — [Total Blocking Time](https://web.dev/articles/tbt)

- 50ms 경계 표현이 다르다. web.dev는 "longer than", MDN은 "50 milliseconds or more"다. 본문은 "50ms를 넘는 작업"으로 쓴다.
- [W3C Long Tasks API](https://www.w3.org/TR/longtasks-1/)는 2026-10-20에 Discontinued Draft가 되었다. 문서 자체가 "It is inappropriate to cite this document as other than abandoned work."라고 한다. 50ms의 근거로 인용하지 않는다.
- `PerformanceLongTaskTiming`은 Chromium 계열만 지원한다(BCD: Chrome 58, Edge 79, Firefox·Safari 미지원).

**프레임 예산**

> "Given that a typical display refreshes 60 times per second, some quick math would reveal that the
> browser has 16.66 milliseconds to produce each frame. In reality, though, the browser has its own
> overhead for each frame, so all of your work needs to be completed inside 10 milliseconds."
> — [Rendering performance](https://web.dev/articles/rendering-performance) (최종 수정 2023-12-13)

> "The most common refresh rate is 60hz, (60 cycles/frames per second), though 75hz, 120hz, and 144hz
> are also widely used."
> — [Window: requestAnimationFrame()](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)

**컴포지터**

> "Modern browsers can animate two CSS properties cheaply: transform and opacity."
>
> "CSS-based animations, and Web Animations (in the browsers that support the API), are typically
> handled on a thread known as the compositor thread."
>
> "other changes to transforms and opacity can, in many cases, also be handled by the compositor
> thread."
>
> "If any animation triggers paint, layout, or both, the main thread will be required to do work."
> — [Why are some animations slow?](https://web.dev/articles/animations-overview)

> "The caveat for the use of transforms and opacity is that the element on which you change these
> properties should be on its own compositor layer."
> — [Stick to Compositor-Only Properties](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count) (최종 수정 2015-03-20)

> "Properties that are rendered in their own layer don't even trigger a repaint, because the update is
> handled in composition. These do trigger: style recalculation"
> — [Animation performance and frame rate](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Animation_performance_and_frame_rate)

> "Excessive use of will-change will result in excessive memory use"
> — [will-change](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/will-change)

스크롤:

> "If no input event listeners are attached to the page, Compositor thread can create a new composite
> frame completely independent of the main thread."
> — [Inside look at modern web browser (part 4)](https://developer.chrome.com/blog/inside-browser-part4) (2018)

같은 글은 이벤트 핸들러가 붙은 영역을 "Non-Fast Scrollable Region"이라 하고, `passive: true`를 해결책으로 든다.

**본문 범위**

- 60Hz의 프레임 간격은 약 16.7ms이고, 브라우저 부담을 빼면 작업 예산은 약 10ms다. 120Hz는 계산상 약 8.3ms다.
- `transform`·`opacity` 변경은 요소가 자기 레이어에 있으면 레이아웃과 페인트 없이 컴포지터에서 처리될 수 있다. "항상"이 아니라 "될 수 있다"로 쓴다.
- CSS 애니메이션과 Web Animations는 메인 스레드가 바빠도 계속될 수 있다.
- D6에서 JS로 매 프레임 `transform`을 쓰면 JS와 스타일 계산은 메인 스레드에서 돈다. 데모 문구에 적는다.
- 메인 스레드가 막혀도 핸들러 없는 영역의 스크롤은 컴포지터에서 진행될 수 있다.
- `will-change`는 메모리를 쓴다. MDN은 최후 수단으로 쓰라고 한다.

**쓰지 않는다**: "컴포지터 전용 속성은 정확히 둘뿐이다". 2015년 문서의 "only two properties"는 현행 사실로 확인하지 못했다.

---

## V10 · CLS 세션 윈도우 계산 — **확인됨**

> "A burst of layout shifts, known as a session window, is when one or more individual layout shifts
> occur in rapid succession with less than 1-second in between each shift and a maximum of 5 seconds
> for the total window duration."
>
> "The largest burst is the session window with the maximum cumulative score of all layout shifts
> within that window."
>
> "layout shift score = impact fraction * distance fraction"
>
> "Layout shifts that occur within 500 milliseconds of user input will have the hadRecentInput flag
> set, so they can be excluded from calculations."
> — [Cumulative Layout Shift](https://web.dev/articles/cls)

> "maximum session window with 1 second gap, capped at 5 seconds."
> — [Evolving the CLS metric](https://web.dev/articles/evolving-cls) (2021-04-07)

이 정의는 [Chrome 91](https://chromium.googlesource.com/chromium/src/+/main/docs/speed/metrics_changelog/cls.md)에 들어갔고, 이후 변경 기록에 윈도우 값을 바꾼 항목은 없다.

**본문 범위**

- 간격 1초 미만, 윈도우 최대 5초. CLS는 점수 합이 가장 큰 윈도우의 값이다.
- 이동 점수 = 영향 비율 × 거리 비율. 같은 문서의 예는 0.75 × 0.25 = 0.1875다.
- 사용자 입력 후 500ms 안의 이동은 `hadRecentInput`으로 제외할 수 있다.

D12의 모델 CLS는 이 식으로 계산하고 `모델값`으로 표시한다.

---

## V11 · 103 Early Hints, `content-visibility`, bfcache 조건 — **확인됨**

**103 Early Hints**

> "The 103 (Early Hints) informational status code indicates to the client that the server is likely to
> send a final response with the header fields included in the informational response."
> — [RFC 8297](https://www.rfc-editor.org/rfc/rfc8297.txt)

> "Early Hints are not useful if your server can send a 200 (or other final responses) right away."
>
> "Only available for navigation requests (that is, the main resource for the top level document)."
>
> "Only supports preconnect and preload (that is, prefetch isn't supported)."
>
> "Early Hints are recommended to only be sent over HTTP/2 or HTTP/3 connections and most browsers will
> only accept them over those protocols."
> — [Early Hints](https://developer.chrome.com/docs/web-platform/early-hints) (최종 수정 2026-07-10)

| 지시 | Chrome | Edge | Firefox | Safari |
|---|---|---|---|---|
| preconnect | 103 | 103 | 120 | 17 |
| preload | 103 | 103 | 123 | 미지원 |

표는 같은 문서의 브라우저 지원 표시다. BCD의 103 항목도 Chrome 103, Firefox 120, Safari 17이고, Chrome과 Safari에 HTTP/2 이상이라고 적는다.

**`content-visibility`**

> "The element turns on layout containment, style containment, and paint containment. If the element is
> not relevant to the user, it also skips its contents. Unlike hidden, the skipped contents must still be
> available as normal to user-agent features such as find-in-page, tab order navigation, etc."
> — [content-visibility](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/content-visibility) (`auto` 값)

BCD: Chrome 85, Edge 85, Firefox 125, Safari 18. MDN은 "Baseline 2024", [web.dev](https://web.dev/articles/content-visibility)는 2025-09-15라고 적어 엇갈린다.

**bfcache** — [Back/forward cache](https://web.dev/articles/bfcache) (최종 수정 2026-10-16)

> "The most important way to optimize for bfcache in all browsers is to never use the unload event."
>
> "Instead of using the unload event, use the pagehide event."
>
> "when Cache-Control: no-store is set on the page resource itself (as opposed to any subresource),
> browsers have chosen not to store the page in bfcache so any pages using Cache-Control: no-store may not
> be eligible for bfcache. There is work underway to change this behavior for Chrome in a
> privacy-preserving manner."
>
> "a page with a non-null window.opener reference can't safely be put into bfcache"
>
> "The pageshow event has a persisted property, which is true if the page was restored from bfcache and
> false otherwise."

[Chrome 문서](https://developer.chrome.com/docs/web-platform/bfcache-ccns)(최종 수정 2025-09-09)는 안전할 때 `no-store` 페이지도 bfcache를 허용하는 변경을 설명한다. 100% 적용은 "expected"로만 적혀 있어 완료를 확인하지 못했다.

**본문 범위**

- 103은 서버가 최종 응답을 만드는 동안 쓸모가 있다. 최종 응답을 바로 보낼 수 있으면 쓸모가 없다.
- 내비게이션 요청에서만 동작하고, preconnect와 preload만 지원한다. Safari는 preconnect만 된다.
- `content-visibility: auto`는 화면 밖 내용의 렌더링을 건너뛰고, 내용은 찾기와 탭 이동에서 그대로 쓸 수 있다.
- bfcache를 막는 대표 원인은 `unload`, `Cache-Control: no-store`, `window.opener` 참조다. 복원 여부는 `pageshow`의 `persisted`로 안다.

**쓰지 않는다**: `content-visibility`의 Baseline 연도. web.dev의 "7x" 수치(그 글의 데모 값이다). `no-store`의 비율 수치. Chrome의 `no-store` 허용을 완료된 사실로 쓰는 것.

---

## V12 · DevTools의 표시와 위치 (1장 D2의 점검 순서) — **확인됨**

**Network 패널**

> "Waiting (TTFB). The browser is waiting for the first byte of a response. TTFB stands for Time To First
> Byte. This timing includes 1 round trip of latency and the time the server took to prepare the response."
> — [Network features reference](https://developer.chrome.com/docs/devtools/network/reference) (최종 수정 2024-07-16)

같은 문서에서 이 값은 요청의 Timing 탭에 나온다.

**Performance 패널** — [Performance features reference](https://developer.chrome.com/docs/devtools/performance/reference) (최종 수정 2025-04-03)

> "Render-blocking requests are marked with a red triangle in the upper right corner."
> (Network 트랙)
>
> "Long tasks are also highlighted with a red triangle, and with the part over 50 milliseconds shaded in red"
> (Main 트랙)
>
> "By default, the Main track of a recording displays detailed call stacks of JavaScript functions that were
> called during the recording."
>
> "The Interactions track marks the interactions over 200 milliseconds with a red triangle in the top right
> corner."
>
> "View layout shifts on the Layout shifts track. Shifts are shown as purple diamonds and are grouped in
> clusters (purple lines) based on their proximity on the timeline."
>
> "To highlight an element that caused a layout shift in the viewport, hover over the corresponding diamond."
>
> "To see more information about a layout shift or shifts in the Summary tab with timings, scores, elements,
> and potential culprits, click the corresponding diamond or cluster."
>
> "In an overlay with vertical lines across the performance trace, you can see important performance
> markers, such as: First Contentful Paint (FCP) Largest Contentful Paint (LCP) DOMContentLoaded Event (DCL)
> Onload Event (L)"
>
> "The LCP element, which can be hovered to highlight this on the page." (Live metrics 화면의 기능)
>
> "These insights can suggest ways to improve performance and provide guided analysis on the following
> performance issues such as LCP and INP subparts, LCP request discovery issues, third parties"

스로틀은 같은 문서의 Capture settings 메뉴에서 Network와 CPU를 각각 고른다.

> "When you open the Performance panel, it immediately captures and shows you your local Largest Contentful
> Paint (LCP) and Cumulative Layout Shift (CLS) metrics"
>
> "You can also fetch field data from the Chrome UX Report and compare the experience of your site's users to
> your local metrics."
> — [Performance panel: Analyze your website's performance](https://developer.chrome.com/docs/devtools/performance/overview) (최종 수정 2024-09-17)

**Rendering 탭**

> "Open the Rendering tab and check Layout Shift Regions. Areas of layout shift are briefly highlighted in
> purple."
> — [Discover issues with rendering performance](https://developer.chrome.com/docs/devtools/rendering/performance) (최종 수정 2022-04-13)

**본문 범위**

- 위 인용의 패널·트랙·표시 이름. UI 문자열은 영어 원문 그대로 쓴다.
- Timing 탭의 `Waiting (TTFB)`에는 왕복 1회의 지연과 서버의 응답 준비 시간이 들어 있다. 이 이름은 문서의 것이고 현행 화면의 문자열은 V50에 있다.

**쓰지 않는다**: 메뉴를 여는 단축키. DevTools는 자주 바뀌고 문서 수정일이 2022~2025년에 걸쳐 있다. 화면 배치까지 단정하지 않는다. 위 인용의 `Layout Shift Regions`와 보라색은 낡은 표기다. 현행 문자열은 `Layout shift regions`이고 소스의 설명은 파란색이라고 적으므로 색을 쓰지 않는다. 맨 뒤의 'DevTools 문자열 전수 대조'가 우선한다.

---

## V13 · 필드와 랩, LCP의 시계 — **확인됨**

[Why lab and field data can be different](https://web.dev/articles/lab-and-field-data-differences) (최종 수정 2022-07-18)

> "Lab data is determined by loading a web page in a controlled environment with a predefined set of network
> and device conditions."
>
> "Field data is determined by monitoring all users who visit a page and measuring a given set of performance
> metrics for each one of those users' individual experiences."
>
> "Because field data is based on real-user visits, it reflects the actual devices, network conditions, and
> geographic locations of your users."
>
> "Field data is also commonly known as Real User Monitoring (RUM) data; the two terms are interchangeable."
>
> "The most important thing to understand about field data is that it is not just one number, it's a
> distribution of numbers."
>
> "It's also common (and recommended) for site owners to collect field data themselves because it can provide
> more actionable insights than just using CrUX alone."
>
> "While this value is greater than the 1.8 seconds shown in the field data, it's still a valid LCP value for
> this page—it's one of many values that make up the full distribution of load experiences."

[About PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/about) (최종 수정 2024-10-21)

> "PSI provides both lab and field data about a page."
>
> "Lab data is useful for debugging issues, as it is collected in a controlled environment."
>
> "Field data is useful for capturing true, real-world user experience - but has a more limited set of metrics."
>
> "PSI reports real users' First Contentful Paint (FCP), Interaction to Next Paint (INP), Largest Contentful
> Paint (LCP), and Cumulative Layout Shift (CLS) experiences over the previous 28-day collection period."

> "The Chrome User Experience Report (also known as the Chrome UX Report, or CrUX for short) is a dataset that
> reflects how real-world Chrome users experience popular destinations on the web."
> — [CrUX](https://developer.chrome.com/docs/crux) (최종 수정 2024-02-08)

> "The Performance panel of Chrome DevTools shows your local LCP experience next to the page or origin's CrUX
> LCP in the live metrics view"
> — [Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp)

[Largest Contentful Paint](https://web.dev/articles/lcp) (최종 수정 2025-09-04)

> "LCP reports the render time of the largest image, text block, or video visible in the viewport, relative to
> when the user first navigated to the page."
>
> "It is important to note that LCP includes any unload time from the previous page, connection set up time,
> redirect time, and other Time To First Byte (TTFB) delays which can be significant when measured in the field
> and can lead to differences between field and lab measurements."

**본문 범위**

- 랩은 미리 정한 조건의 통제된 환경이고, 필드는 실제 방문자의 경험이다. 필드 데이터는 RUM과 같은 말이다.
- 필드 데이터는 숫자 하나가 아니라 분포다. 랩 값이 필드의 75퍼센타일과 달라도 분포 안의 유효한 값일 수 있다.
- PSI는 랩과 필드를 함께 보여 주고, 필드는 지난 28일 기간이다.
- CrUX는 Chrome 사용자의 데이터이고 대상은 인기 있는 사이트다. 사이트가 직접 필드 데이터를 모으는 것도 권장된다.
- LCP의 시계는 사용자가 페이지로 이동한 시점에 시작하고, 연결 설정과 TTFB 지연을 포함한다.

**쓰지 않는다**: web.dev 예시 화면의 수치(88%, 1.8초, 3.0초). 그 글의 한 페이지 값이다.

---

## V14 · 브라우저의 프로세스와 스레드 분담 — **수정됨**

연재 출처는 Chrome 팀의 2018년 글이고 Chrome 구조만 설명한다. 네트워크 부분은 낡아서 현행 Chromium 문서로 고친다.

> "There is no standard specification on how one might build a web browser. One browser's approach may
> be completely different from another."
>
> "Controls "chrome" part of the application including address bar, bookmarks, back and forward buttons.
> Also handles the invisible, privileged parts of a web browser such as network requests and file access."
> (Browser 프로세스)
>
> "Controls anything inside of the tab where a website is displayed." (Renderer 프로세스)
>
> "Handles GPU tasks in isolation from other processes." (GPU 프로세스)
>
> "With Site Isolation enabled on desktop by default since Chrome 67, each cross-site iframe in a tab
> gets a separate renderer process."
> — [Inside look at modern web browser (part 1)](https://developer.chrome.com/blog/inside-browser-part1)

> "The browser process has threads like the UI thread which draws buttons and input fields of the
> browser, the network thread which deals with network stack to receive data from the internet,"
> — [part 2](https://developer.chrome.com/blog/inside-browser-part2)

> "In a renderer process, the main thread handles most of the code you send to the user."
>
> "Compositor and raster threads are also run inside of a renderer processes to render"
>
> "The renderer process's core job is to turn HTML, CSS, and JavaScript into a web page that the user"
>
> "The main thread parses CSS and determines the computed style for each DOM node."
>
> "At this paint step, the main thread walks the layout tree to create paint records."
> — [part 3](https://developer.chrome.com/blog/inside-browser-part3)

현행 네트워크 구조 — [Network Service](https://chromium.googlesource.com/chromium/src/+/main/services/network/README.md)

> "The browser process launches the network service and decides whether to run it
> inside the browser process (*in-process*) or in a dedicated utility process
> (*out-of-process*)."
>
> "The out-of-process configuration is preferred for isolation and stability, and
> is the default on most platforms. The in-process configuration is the default on
> Android because of some unresolved issues"

**본문 범위**

- Chrome 기준이라고 밝히고 쓴다. 다른 브라우저는 구조가 다를 수 있다.
- 브라우저 프로세스는 주소창과 탭 바깥의 화면을, 렌더러 프로세스는 탭 안의 페이지를, GPU 프로세스는 GPU 작업을 맡는다.
- 네트워크 요청은 Chrome 문서가 브라우저 프로세스의 일로 적는다. 현행 구조에서는 브라우저 프로세스가 네트워크 서비스를 띄우고, 대부분의 플랫폼에서는 별도 프로세스, Android에서는 브라우저 프로세스 안이다. 렌더러가 요청을 넘기는 경로를 말하는 인용은 찾지 못했으므로 "맡긴다"로 쓰지 않는다(2026-11-05 Task 10에서 본문을 고쳤다).
- 렌더러 프로세스 안에 메인 스레드, 컴포지터 스레드, 워커 스레드가 있다. 2018년 글의 래스터 스레드는 V29에 따라 현행 구조로 쓰지 않는다. 우리가 보낸 코드 대부분은 메인 스레드가 처리한다. HTML 파싱(V15), 스타일 계산, 페인트 기록도 메인 스레드의 일이다.

**쓰지 않는다**: "탭 하나에 프로세스 하나"라는 단정(사이트 격리로 달라졌다). Plugin 프로세스와 Flash. 2018년 글의 "브라우저 프로세스의 네트워크 스레드"를 현행 구조로 쓰는 것. V16의 인용도 같은 시점의 문장이다.

---

## V15 · 바이트에서 DOM까지, 점진적 파싱 — **확인됨**

> "Bytes → characters → tokens → nodes → object model."
> — [Constructing the Object Model](https://web.dev/articles/critical-rendering-path/constructing-the-object-model) (최종 수정 2014-03-31)

> "DOM construction is incremental. The HTML response turns into tokens which turns into nodes which turn
> into the DOM Tree."
> — [Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)

> "Once the browser receives the first chunk of data, it can begin parsing the information received."
> — [How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)

> "When the renderer process receives a commit message for a navigation and starts to receive HTML
> data, the main thread begins to parse the text string (HTML) and turn it into a Document
> Object Model (DOM)."
>
> "When the HTML parser finds a <script> tag, it pauses the parsing of the HTML document and has to
> load, parse, and execute the JavaScript code."
>
> "Why? because JavaScript can change the shape of the
> document using things like document.write() which changes the entire DOM structure"
> — [Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3)

CSS도 같은 단계를 밟는다.

> "The CSS bytes are converted into characters, then tokens, then nodes, and
> finally they are linked into a tree structure known as the "CSS Object Model"
> (CSSOM):"
> — [Constructing the Object Model](https://web.dev/articles/critical-rendering-path/constructing-the-object-model)

**본문 범위**

- 바이트 → 문자 → 토큰 → 노드 → DOM. CSS도 바이트에서 문자, 토큰, 노드를 거쳐 CSSOM이 된다.
- 파서는 첫 조각을 받으면 시작하고 DOM은 점진적으로 만들어진다. HTML을 다 받을 때까지 기다리지 않는다.
- 파싱은 메인 스레드에서 돈다.
- 파서가 `async`·`defer` 없는 `<script>`를 만나면 멈추고, 받아서 실행한 뒤에 이어 간다. 스크립트가 `document.write()`로 문서 구조를 바꿀 수 있기 때문이다.

**쓰지 않는다**: web.dev 예시의 "~5ms".

---

## V16 · 프리로드 스캐너의 동작과 한계 — **수정됨**

V2가 스캐너의 기본 지침을 다룬다. 여기서는 정의와 한계를 더한다. "CSS가 파서를 막는가"에서 출처끼리 어긋나 본문은 표준을 따른다.

> "User agents may implement an optimization, as described in this section, to speculatively fetch
> resources that are declared in the HTML markup while the HTML parser is waiting for a
> pending parsing-blocking script to be fetched and executed, or during normal parsing,
> at the time an element is created for a token."
>
> "The state of the normal HTML parser and the document itself must not be affected."
>
> "Which kinds of resources to speculatively fetch is implementation-defined, but user agents must not
> speculatively fetch resources that would not be fetched with the normal HTML parser, under the assumption
> that the script that is blocking the HTML parser does nothing."
> — [HTML Standard 13.2.8 Speculative HTML parsing](https://html.spec.whatwg.org/multipage/parsing.html#speculative-html-parsing)

> "A preload scanner's role is speculative, meaning that it examines raw markup in order to find resources
> to opportunistically fetch before the primary HTML parser would otherwise discover them."
>
> "the preload scanner discovers the <img> element even while rendering and document parsing is blocked."
>
> "Because the preload scanner doesn't read the data-src attribute in the same way that it would an src
> (or srcset) attribute, the image reference isn't discovered earlier."
>
> "Like HTML, browsers process CSS into its own object model, known as the CSSOM. If external resources are
> discovered as the CSSOM is constructed, those resources are requested at the time of discovery, and not by
> the preload scanner."
>
> "The preload scanner can't discover the script during the render blocking phase, because it's injected on
> the client."
> — [Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner) (최종 수정 2022-05-13)

> "If there are things like <img> or <link> in the HTML document, preload scanner peeks at tokens
> generated by HTML parser and sends requests to the network thread in the browser process."
> — [Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3)

**출처 충돌 1: CSS가 파서를 막는가**

| 출처 | 내용 |
|---|---|
| web.dev 위 글 | "CSS files block both rendering and parsing" |
| MDN How browsers work | "Parsing can continue when a CSS file is encountered" |
| HTML Standard | 스타일시트가 막는 것은 스크립트다. 파서는 스크립트를 실행할 차례에 "has a style sheet that is blocking scripts"면 기다린다 (V18) |

표준에는 스타일시트 자체가 토크나이저를 멈추는 단계가 없다. 본문은 "CSS는 스크립트 실행을 막고, 그 스크립트를 기다리느라 파서가 멈춘다"로 쓴다.

**출처 충돌 2: 스캐너가 웹폰트를 찾는가**: MDN How browsers work는 스캐너가 "CSS, JavaScript, and web fonts"를 요청한다고 적는다. 그러나 스캐너는 마크업만 읽고(V2), 폰트는 렌더 트리 뒤에 요청된다(V21). `<link rel="preload">`로 적은 경우만 마크업에서 찾을 수 있다. 본문은 MDN의 이 문장을 쓰지 않는다.

**본문 범위**

- 스캐너는 파서가 스크립트를 기다리는 동안, 또는 평소 파싱 중에 마크업을 앞서 읽어 리소스를 미리 요청한다. 표준은 이 최적화를 허용하고 세부를 구현에 맡긴다.
- 스캐너는 문서와 파서의 상태를 바꾸지 않는다. DOM을 만들지 않는다.
- 스캐너가 보지 못하는 것: CSS 안의 배경 이미지, JS가 나중에 넣는 요소, `data-src`처럼 `src`·`srcset`이 아닌 속성.
- 일반 파서가 요청하지 않을 리소스는 미리 요청하면 안 된다. `loading=lazy` 이미지는 일반 파서도 곧바로 요청하지 않으므로(V23) 스캐너가 주소를 읽어도 먼저 받지 않는다.

**쓰지 않는다**: "CSS가 파서를 멈춘다"는 단정. 스캐너가 어떤 리소스를 어떤 순서로 찾는지의 세부(구현이 정한다).

---

## V17 · CSSOM과 CSS의 렌더 차단 — **확인됨**

> "By default, CSS is treated as a render blocking resource."
>
> "The browser blocks rendering until it has both the DOM and the CSSOM."
>
> "Finally, note that "render blocking" only refers to whether the browser has to hold the initial
> rendering of the page on that resource. In either case, the browser still downloads the CSS asset, albeit
> with a lower priority for non-blocking resources."
> — [Render-blocking CSS](https://web.dev/articles/critical-rendering-path/render-blocking-css) (최종 수정 2014-03-31)

> "While the DOM construction is incremental, CSSOM is not. CSS is render blocking: the browser blocks page
> rendering until it receives and processes all the CSS. CSS is render blocking because rules can be
> overwritten, so the content can't be rendered until the CSSOM is complete."
> — [Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)

> "They are independent data structures."
> — [How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)

표준의 틀 ([3.1.6 Render-blocking mechanism](https://html.spec.whatwg.org/multipage/dom.html#render-blocking-mechanism)):

> "A Document document allows adding render-blocking elements
> if document's content type is
> "text/html" and the body element of document is null."
>
> "The current high resolution time given document's relevant
> global object has not exceeded an implementation-defined timeout value."

> "A link element of this type is implicitly potentially render-blocking"
> — [HTML Standard: link type stylesheet](https://html.spec.whatwg.org/multipage/links.html#link-type-stylesheet)

동기 스크립트:

> "A script element el is implicitly potentially
> render-blocking if el's type is
> "classic", el is parser-inserted, and
> el does not have an async or defer attribute."
> — [HTML Standard: the script element](https://html.spec.whatwg.org/multipage/scripting.html#the-script-element)

> "The browser also blocks parsing and rendering of the page when it encounters <script> elements without a
> defer or async attribute."
> — [Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner)

> "A <script> tag that:"
>
> "Is in the <head> of the document."
> — [Eliminate render-blocking resources](https://developer.chrome.com/docs/lighthouse/performance/render-blocking-resources) (최종 수정 2019-05-02)

표준의 "block rendering"은 위의 "allows adding render-blocking elements"일 때만 요소를 집합에 더한다. 그래서 `body`가 시작된 뒤의 동기 스크립트는 파서를 세워도 렌더 차단 요소가 되지 않는다. 표준이 이 결론을 문장으로 적은 것은 아니고 두 규칙에서 읽은 것이다.

**본문 범위**

- CSS는 기본이 렌더 차단이다. 뒤의 규칙이 앞의 규칙을 덮을 수 있어서 CSSOM은 점진적으로 쓸 수 없다.
- DOM과 CSSOM은 서로 독립인 자료 구조다.
- `media`가 현재 환경과 맞지 않는 스타일시트는 첫 렌더링을 막지 않는다. 내려받기는 낮은 우선순위로 그대로 한다.
- 표준은 파서가 만든 `<link rel="stylesheet">`를 렌더 차단 요소로 정한다. 렌더 차단 요소는 `body`가 아직 없을 때만 더할 수 있고, 차단에는 구현이 정하는 시간 제한이 있다.
- head의 `async`·`defer` 없는 스크립트도 렌더 차단이다. `body` 뒤쪽의 동기 스크립트는 파서를 세우지만 렌더 차단 요소는 아니어서, 앞부분이 그려질 수 있다.
- 첫 렌더링이 기다리는 것은 CSSOM과 그때까지 파싱된 DOM이고, 문서 전체가 아니다.

**쓰지 않는다**: 차단 시간 제한의 값. `body` 안 스타일시트의 브라우저별 동작(확인하지 않았다). "렌더 트리는 DOM 전체를 기다린다". `body` 끝 스크립트 앞부분이 "반드시 그려진다"(수 있다로만 쓴다).

---

## V18 · CSS가 스크립트 실행을 막는 이유 — **확인됨**

> "A Document document has a style sheet that is blocking
> scripts if the following steps return true:"
>
> "If the parser's Document has a style sheet that is blocking
> scripts or the script's ready to be
> parser-executed is false:"
> — [HTML Standard](https://html.spec.whatwg.org/multipage/parsing.html) (스크립트 종료 태그 처리), [4.2.6 style](https://html.spec.whatwg.org/multipage/semantics.html#the-style-element)

표준이 든 이유:

> "if a style sheet sets the color of an element to green, but a script
> that inspects the resulting style is executed before the sheet is loaded, the script will find
> that the element is black"
> — [HTML Standard](https://html.spec.whatwg.org/multipage/semantics.html#the-style-element)

스크립트를 막는 스타일시트의 조건:

> "script-blocking style sheet if all of the following are true:"
>
> "el's media attribute's value
> matches the environment."
> — [HTML Standard](https://html.spec.whatwg.org/multipage/semantics.html#contributes-a-script-blocking-style-sheet)

> "What if the browser hasn't finished downloading and building the CSSOM when we want to run our script?
> The answer is not very good for performance: the browser delays script execution and DOM construction
> until it has finished downloading and constructing the CSSOM."
>
> "JavaScript execution pauses until the CSSOM is ready."
> — [Adding interactivity with JavaScript](https://web.dev/articles/critical-rendering-path/adding-interactivity-with-javascript) (최종 수정 2013-12-31)

**본문 범위**

- 스크립트는 스타일을 읽을 수 있다. CSS가 오기 전에 돌면 틀린 값을 읽는다. 그래서 파서가 만든 스타일시트가 로드 중이면 스크립트 실행이 기다린다.
- 스크립트가 기다리는 동안 파서도 기다린다. CSS 하나가 `DOM 구성`까지 늦출 수 있는 경로다.
- 이 대기는 문서 순서상 스크립트 앞의 스타일시트에 해당한다. 표준의 집합은 파서가 그 시점까지 만든 요소로 채워진다.
- `media`가 환경과 맞지 않는 스타일시트는 이 집합에 들지 않는다. 그래서 스크립트를 막지 않고, 파서가 그 스크립트를 기다릴 일도 없다.

---

## V19 · 크리티컬 렌더링 패스, 렌더 트리, 레이아웃, 페인트, FOUC — **확인됨**

> "The Critical Rendering Path is the sequence of steps the browser goes through to convert the HTML, CSS, and
> JavaScript into pixels on the screen."
>
> "The critical rendering path includes the Document Object Model (DOM), CSS Object Model (CSSOM), render tree
> and layout."
> — [Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)

> "The CSSOM and DOM trees are combined into a render tree, which is then used
> to compute the layout of each visible element and serves as an input to the
> paint process that renders the pixels to screen."
>
> "Some nodes are not visible (for example, script tags, meta tags, and so on), and are omitted since they
> are not reflected in the rendered output."
>
> "Up to this point we've calculated which nodes should be visible and their computed styles, but we have
> not calculated their exact position and size within the viewport of the device—that's the "layout" stage,
> also known as "reflow.""
> — [Render-tree construction, layout, and paint](https://web.dev/articles/critical-rendering-path/render-tree-construction) (최종 수정 2014-03-31)

> "If there's a display: none; set on an element, neither it, nor any of its descendants, are in the render tree."
> — [Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)

같은 web.dev 글은 `visibility: hidden`은 레이아웃의 공간을 차지하고 `display: none`은 렌더 트리에서 빠진다고 구분한다.

> "In the case of CSS files, rendering is blocked in order to prevent a flash of unstyled content (FOUC),
> which is when an unstyled version of a page can be seen briefly before styles are applied to it."
> — [Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner)

**본문 범위**

- 크리티컬 렌더링 패스는 HTML, CSS, JS를 화면의 픽셀로 바꾸는 단계의 순서이고 DOM, CSSOM, 렌더 트리, 레이아웃을 포함한다.
- 렌더 트리는 DOM과 CSSOM을 합친 것이고 보이는 노드만 담는다. `script`, `meta`, `display: none`의 요소와 그 자손은 빠진다. `visibility: hidden`은 자리를 차지한다.
- 레이아웃(리플로우)은 위치와 크기를 계산한다. 그 뒤 페인트가 픽셀로 바꾼다.
- FOUC는 스타일이 적용되기 전의 페이지가 잠깐 보이는 현상이고, CSS의 렌더 차단은 이것을 막으려는 것이다.

---

## V20 · Critical CSS — **확인됨**

> "Key term: Critical CSS is a technique that extracts the CSS for above-the-fold content in order to render
> content to the user as fast as possible."
>
> "Inlining extracted styles in the <head> of the HTML document eliminates the need to make an additional
> request to fetch these styles. The remainder of the CSS can be loaded asynchronously."
>
> "Keep in mind that if you inline a large amount of CSS, it delays the transmission of the rest of the HTML
> document. If everything is prioritized then nothing is. Inlining also has some downsides in that it prevents
> the browser from caching the CSS for reuse on subsequent page loads, so it's best to use it sparingly."
>
> "There is no universally defined pixel height of what is considered above the fold content since there is a
> myriad of devices and screen sizes."
> — [Extract critical CSS](https://web.dev/articles/extract-critical-css) (최종 수정 2019-05-29)

> "link rel="preload" as="style" requests the style sheet asynchronously."
>
> "The reference to the style sheet inside the noscript element provides a
> fallback for browsers that don't execute JavaScript."
> — [Defer non-critical CSS](https://web.dev/articles/defer-non-critical-css) (최종 수정 2019-02-17)

두 번째 글의 패턴은 `<link rel="preload" href="styles.css" as="style" onload="this.onload=null;this.rel='stylesheet'">`와 `<noscript>`의 조합이다.

**본문 범위**

- Critical CSS는 첫 화면에 필요한 CSS를 뽑아 `head`에 인라인하고 나머지를 비동기로 받는 기법이다.
- 대가: 인라인이 크면 나머지 HTML 전송이 늦어지고, 인라인한 CSS는 다음 방문에 재사용되는 캐시가 되지 못한다.
- "첫 화면"의 픽셀 높이는 정해져 있지 않다. 기기마다 다르다.

**쓰지 않는다**: 그 글의 "14 KB 안에 넣어라"를 조건 없이 쓰는 것(V7 제약). 도구 이름과 사용법. 글의 "0.2s", "20%" 수치.

---

## V21 · 웹폰트의 요청 시점, `font-display`, FOIT·FOUT, 폰트 교체의 CLS — **수정됨**

단서의 "`swap`을 쓰면 폰트 교체로 CLS가 생긴다"는 절반이다. 안 보이는 글자를 쓰는 기본 동작도 같은 이동을 낸다.

**요청 시점** — [Optimize WebFont loading and rendering](https://web.dev/articles/optimize-webfont-loading) (최종 수정 2019-08-16)

> "The browser must construct the render tree,
> which is dependent on the DOM and CSSOM trees,
> before it knows which font resources it needs to render the text."
>
> "Font requests are dispatched after the render tree indicates which font variants are needed to
> render the specified text on the page."
>
> "The browser performs layout and paints content to the screen."
>
> "If the font is not yet available, the browser may not render any text pixels."
>
> "The "race" between the first paint of page content,
> which can be done shortly after the render tree is built,
> and the request for the font resource is what creates the "blank text problem"
> where the browser might render page layout but omits any text."

[Best practices for fonts](https://web.dev/articles/font-best-practices) (최종 수정 2022-10-04)

> "Even if only some of the CSS is inlined, the browser still must wait for
> all the CSS to be loaded, before it can discover if fonts are needed."
>
> "Most sites would strongly benefit from inlining font declarations and other
> critical styling in the <head> of the main document rather than including them
> in an external stylesheet."
>
> "By default, Chromium-based
> and Firefox browsers block text rendering for up to 3 seconds if the associated
> web font has not loaded. Safari blocks text rendering indefinitely."

앞의 "wait for all the CSS"는 나머지 CSS가 렌더 차단으로 남아 있는 경우로 읽는다. 같은 글이 바로 뒤에서 나머지 CSS를 "in a non-render blocking fashion"으로 보내야 한다고 적는다.

**`font-display`** — [CSS Fonts Module Level 4](https://www.w3.org/TR/css-fonts-4/)

> "any element attempting to use it must instead
> render with an invisible fallback font face."
>
> "The font display policy is user-agent-defined."
>
> "Note: Many browsers have a default policy similar to that specified by block."
>
> "Gives the font face a short block period
> (3s is recommended in most cases)
> and an infinite swap period."
>
> "Gives the font face an extremely small block period
> (100ms or less is recommended in most cases)
> and an infinite swap period."

| 값 | block 기간 | swap 기간 |
|---|---|---|
| `block` | 짧게, 권장 3초 | 무한 |
| `swap` | 아주 짧게, 권장 100ms 이하 | 무한 |
| `fallback` | 아주 짧게, 권장 100ms 이하 | 짧게, 권장 3초 |
| `optional` | 아주 짧게 | 없음 |

표의 앞 세 줄은 위 명세의 값이고, `optional`은 [MDN font-display](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@font-face/font-display)의 "Gives the font face an extremely small block period and no swap period."다.

**FOIT·FOUT와 CLS**

> "The fallback font is swapped with the web font, incurring a Flash of Unstyled Text (FOUT)."
>
> ""Invisible" text is displayed using the fallback font until a web font is available and the text is made
> visible (FOIT—flash of invisible text)."
>
> "Both approaches can cause layout shifts. Even if the text is invisible, it's still laid out using the
> fallback font, so when the web font loads, the text block and the surrounding content shift in the same way
> as for the visible font."
>
> "font-display: optional can avoid a re-layout as the web font is only used if it is available by the time
> of initial layout."
>
> "Load critical web fonts as early as possible using <link rel=preload>. A preloaded font will have a higher
> chance to meet the first paint, in which case there's no layout shifting."
> — [Optimize Cumulative Layout Shift](https://web.dev/articles/optimize-cls) (최종 수정 2025-02-07)

> "Temporarily showing a system font will replace a FOIT with a flash of unstyled text (FOUT). This improves
> FCP&LCP by rendering content sooner,
> but FOIT and FOUT will both have the same impact on CLS when the custom font replaces the temporary system font."
> — [Ensure text remains visible during webfont load](https://developer.chrome.com/docs/lighthouse/performance/font-display) (최종 수정 2024-04-02)

**본문 범위**

- 폰트는 렌더 트리가 그 글꼴이 필요하다고 알려 준 뒤에 요청된다. 그래서 다른 핵심 리소스보다 늦는다. `<link rel="preload">`는 이 대기를 건너뛴다.
- 폰트가 없으면 브라우저는 레이아웃을 그리고 글자만 뺄 수 있다.
- 기본 정책은 브라우저가 정한다. 많은 브라우저가 `block`과 비슷하고, web.dev는 Chromium 계열과 Firefox가 최대 3초 막는다고 적는다(2022).
- `swap`은 글자를 곧바로 대체 글꼴로 그리고 폰트가 오면 바꾼다. FCP와 LCP가 앞당겨질 수 있다.
- FOIT와 FOUT는 CLS에 같은 영향을 준다. 안 보이는 글자도 대체 글꼴로 배치되어 있기 때문이다. `swap`이 CLS를 새로 만드는 것이 아니다.
- 폰트가 첫 페인트에 맞춰 도착하면 이동이 없다. 이동은 상자가 폰트보다 먼저 그려졌을 때의 일이다.
- 이동을 줄이는 방법은 `font-display: optional`, 폰트 preload, 대체 글꼴과 크기 맞추기다.

**쓰지 않는다**: "`swap`을 켜면 CLS가 늘어난다". Safari의 현행 동작(2022년 문장이고 교차 확인하지 않았다). `size-adjust` 등 재정의 속성의 지원 버전.

---

## V22 · FCP의 정의와 안 보이는 글자 — **확인됨**

> "First Contentful Paint (FCP) measures the time from when the user first navigated to the page to when any
> part of the page's content is rendered on the screen. For this metric, "content" refers to text, images
> (including background images), <svg> elements, or non-white <canvas> elements."
>
> "Good FCP values are 1.8 seconds or less. Poor values are greater than 3.0 seconds"
> — [First Contentful Paint](https://web.dev/articles/fcp) (최종 수정 2023-12-06)

> "If text will not be painted due to the font face being in its font block period, then return."
>
> "First paint entry contains a DOMHighResTimeStamp reporting the time when the user agent first rendered
> after navigation. This excludes the default background paint, but includes non-default background paint and
> the enclosing box of a paintable iframe."
> — [Paint Timing](https://w3c.github.io/paint-timing/) (Editor's Draft)

**본문 범위**

- FCP는 글자, 이미지, `svg`, 흰색이 아닌 `canvas`가 처음 그려진 시점이다. 좋음은 1.8초 이하, 나쁨은 3초 초과다.
- 폰트 block 기간의 글자는 FCP에 들어가지 않는다. 배경색만 그려진 첫 페인트와 FCP는 다른 시점일 수 있다.

**쓰지 않는다**: FCP를 Core Web Vitals라고 쓰는 것. V1의 세 지표에 없다.

---

## V23 · `loading=lazy` 이미지의 요청 시점 — **확인됨**

> "If the will lazy load element steps given the img return true:"
>
> "Start intersection-observing a lazy loading element for"
> — [HTML Standard: updating the image data](https://html.spec.whatwg.org/multipage/images.html)

> "For img, audio, video, and iframe elements that
> will lazy load, these steps are run from the
> lazy load intersection observer's callback"
> — [HTML Standard 2.5.7 Lazy loading attributes](https://html.spec.whatwg.org/multipage/urls-and-fetching.html#lazy-loading-attributes)

> "lazy: Defer loading of the resource until it reaches a
> calculated distance from the viewport."
>
> "All images that are immediately viewable without scrolling load normally."
> — [Browser-level image lazy loading](https://web.dev/articles/browser-level-image-lazy-loading) (최종 수정 2024-08-13)

**본문 범위**

- `loading=lazy` 이미지는 교차 관찰자의 콜백이 올 때까지 요청을 미룬다. 뷰포트와의 거리를 알아야 하므로 레이아웃 뒤다.

**쓰지 않는다**: web.dev의 거리 임계값(1250px, 2500px). 2020년의 Chrome 값이고 현행을 확인하지 않았다.

---

## V24 · 연결 왕복 수 — **확인됨**

D1의 "DNS, TCP, TLS 각 1왕복"을 대조한다. 왕복 수는 고정값이 아니다.

> "After this initial request, the IP address will likely be cached."
>
> "DNS lookups usually only need to be done once per hostname for a page load."
>
> "TCP's three-way handshake is often referred to as "SYN-SYN-ACK""
>
> "This requires five more round trips to the server before sending the content request."
> — [How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)

> "A zero round-trip time (0-RTT) mode was added, saving a round trip
> at connection setup for some application data, at the cost of
> certain security properties."
>
> "Protection against replay for ordinary TLS 1.3 1-RTT data is"
> — [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.txt)

> "The handshake is structured to permit the exchange of
> application data as soon as possible."
> — [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000.txt)

MDN의 "five more"는 TLS 버전을 밝히지 않았고 TLS 1.3의 1-RTT 핸드셰이크와 맞지 않는다. 숫자로 인용하지 않는다.

**본문 범위**

- DNS는 캐시되면 왕복이 없고, 호스트마다 따로 한다.
- TLS 1.3의 일반 핸드셰이크는 1-RTT다. 왕복 수는 버전과 재개 여부에 따라 다르다.
- D1의 "각 1왕복"은 단순화다.

**쓰지 않는다**: MDN의 "eight round trips". TLS 1.2의 왕복 수(RFC 5246에 그 표현이 없다).

---

## V25 · 5~7장의 DevTools 표시 — **확인됨**

[Network features reference](https://developer.chrome.com/docs/devtools/network/reference) (최종 수정 2024-07-16)

> "Initiator. The following objects or processes can initiate requests:"
>
> "Parser. Chrome's HTML parser."
>
> "Script. A JavaScript function. In this case, the Network panel provides a link to the corresponding line in
> the source file."
>
> "Priority. The priority of the request."
>
> "To emulate how a first-time user experiences your site, check the Disable cache checkbox."

[Performance features reference](https://developer.chrome.com/docs/devtools/performance/reference) (최종 수정 2025-04-03)

> "Render-blocking requests are marked with a red triangle in the upper right corner."
>
> "Whether the request is Render-blocking or not."
>
> "When you click a request, the Network track draws an arrow from its initiator to the request."

Performance Insights (최종 수정 2025-10-08)

> "This insight highlights requests that prevented the first paint of the page."
> — [Render-blocking requests](https://developer.chrome.com/docs/performance/insights/render-blocking)

> "Consider setting font-display to swap or optional to ensure text is consistently visible."
> — [Font display](https://developer.chrome.com/docs/performance/insights/font-display)

> "Ensure the image is discoverable from the main document (either because it is directly in the HTML, or the
> image is preloaded)."
> — [LCP request discovery](https://developer.chrome.com/docs/performance/insights/lcp-discovery)

> "The Coverage panel lets you record your page and view a report of the total used and unused bytes of CSS and
> Javascript resources, and track the code in the Sources panel."
>
> "The Unused Bytes column is the number of bytes that weren't used."
> — [Coverage](https://developer.chrome.com/docs/devtools/coverage) (최종 수정 2026-04-13)

**본문 범위**

- 위 인용의 패널·열·표시 이름. UI 문자열은 영어 원문 그대로 쓴다.
- Network의 Initiator 열로 요청을 시작한 주체를 본다. Parser, Script 등이 있다. 프리로드 스캐너를 따로 구분해 표시한다는 근거는 찾지 못했다.

**쓰지 않는다**: "Initiator가 Parser면 스캐너가 찾은 것이다" 같은 구분. 단축키.

---

## V26 · 이벤트 루프, 태스크, 마이크로태스크 — **확인됨**

[HTML Standard 8.1.7 Event loops](https://html.spec.whatwg.org/multipage/webappapis.html#event-loops) (2026-11-04판)

> "An event loop has one or more task queues."
>
> "The microtask queue is not a task queue."
>
> "Let taskQueue be one such task queue, chosen in an implementation-defined manner."
>
> "Set oldestTask to the first runnable task in taskQueue, and remove it from taskQueue."
>
> "Perform oldestTask's steps."
>
> "Perform a microtask checkpoint."
>
> "If the JavaScript execution context stack is now empty, perform a microtask checkpoint."
>
> "Events sent in response to user input (e.g., click events) must be fired using tasks queued with the user interaction task source."
>
> "Event loops do not necessarily correspond to implementation threads."

[Using microtasks in JavaScript with queueMicrotask()](https://developer.mozilla.org/en-US/docs/Web/API/HTML_DOM_API/Microtask_guide)

> "A timeout or interval created with setTimeout() or setInterval() is reached, causing the corresponding callback to be added to the task queue."
>
> "After that, microtasks will be executed until the microtask queue is empty, and then the browser may choose to update rendering."
>
> "If a microtask adds more microtasks to the queue by calling queueMicrotask(), those newly-added microtasks execute before the next task is run."
>
> "JavaScript promises and the Mutation Observer API both use the microtask queue to run their callbacks"
>
> "A task is anything which is scheduled to be run by the standard mechanisms such as initially starting to run a program, an event being dispatched asynchronously, or an interval or timeout being fired."
>
> "there's a real risk of getting the event loop endlessly processing microtasks."

> "When the awaited expression's value is resolved, another microtask that continues the paused code gets scheduled."
>
> "This happens even if the awaited value is an already-resolved promise or not a promise"
> — [await](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/await)

> "Each job is processed completely before any other job is processed."
> — [JavaScript execution model](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Execution_model)

> "A task is any discrete piece of work that the browser does."
>
> "The main thread can only process one task at a time."
>
> "The browser blocks interactions from occurring while a task of any length is running"
> — [Optimize long tasks](https://web.dev/articles/optimize-long-tasks) (최종 수정 2024-12-19)

> "There is only one main thread per render process, even though multiple tabs or frames from the same site may end up in the same process."
>
> "The main thread runs scripts, the rendering event loop, the document lifecycle, hit testing, script event dispatching, and parsing of HTML, CSS and other data formats."
> — [RenderingNG architecture](https://developer.chrome.com/docs/chromium/renderingng-architecture) (최종 수정 2021-07-26)

MDN은 태스크 큐를 하나처럼 적는다. 표준은 큐가 여럿이고 고르는 방식을 구현에 맡긴다. 본문은 표준을 따른다.

**본문 범위**

- 이벤트 루프는 태스크 큐 가운데 하나를 골라 태스크 하나를 끝까지 돌리고, 마이크로태스크를 비우는 일을 되풀이한다.
- 큐는 여럿이고, 어느 큐를 먼저 고를지는 구현이 정한다. 넣은 순서대로 전부 처리된다고 쓰지 않는다.
- 클릭 같은 사용자 입력 이벤트도 태스크다. 타이머 콜백도 태스크다.
- 프라미스 콜백과 `MutationObserver`는 마이크로태스크다. 마이크로태스크가 추가한 마이크로태스크도 다음 태스크 전에 돈다. 끝없이 추가하면 루프가 넘어가지 못한다.
- 그래서 이미 풀린 프라미스를 `await`로 기다려도 태스크가 나뉘지 않는다. 이어지는 코드가 마이크로태스크로 돌고, 그 사이에 입력이나 렌더링이 끼지 못한다.
- 메인 스레드는 한 번에 태스크 하나만 처리하고, 태스크가 도는 동안 상호작용은 막힌다.
- Chromium에서 메인 스레드는 렌더러 프로세스마다 하나다.

**쓰지 않는다**: "태스크는 먼저 들어온 순서로 처리된다"는 단정. 이벤트 루프와 스레드를 같은 것으로 쓰는 것.

---

## V27 · 렌더링 기회, 렌더링 갱신, `requestAnimationFrame` — **확인됨**

[HTML Standard 8.1.7.3 Processing model](https://html.spec.whatwg.org/multipage/webappapis.html#event-loop-processing-model)

> "For each navigable that has a rendering opportunity, queue a global task on the rendering task source given navigable's active window to update the rendering:"
>
> "A navigable's rendering opportunities are determined based on hardware constraints such as display refresh rates and other factors such as page performance or whether its active document's visibility state is "visible"."
>
> "This specification does not mandate any particular model for selecting rendering opportunities."
>
> "But for example, if the browser is attempting to achieve a 60Hz refresh rate, then rendering opportunities occur at a maximum of every 60th of a second (about 16.7ms)."
>
> "If the browser finds that a navigable is not able to sustain this rate, it might drop to a more sustainable 30 rendering opportunities per second for that navigable, rather than occasionally dropping frames."
>
> "Similarly, if a navigable is not visible, the user agent might decide to drop that page to a much slower 4 rendering opportunities per second, or even less."
>
> "the user agent believes that updating the rendering of doc's node navigable would have no visible effect; and doc's map of animation frame callbacks is empty."

같은 절의 갱신 단계 순서: 크기 변경(resize), 스크롤, 미디어 쿼리, 애니메이션 갱신과 이벤트, 애니메이션 프레임 콜백, "Recalculate styles and update layout", 교차 관찰자 갱신, 페인트 시점 표시, "update the rendering or user interface of doc".

[Window: requestAnimationFrame()](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)

> "It requests the browser to call a user-supplied callback function before the next repaint."
>
> "The frequency of calls to the callback function will generally match the display refresh rate."
>
> "requestAnimationFrame() calls are paused in most browsers when running in background tabs or hidden <iframe>s, in order to improve performance and battery life."

**본문 범위**

- 렌더링 갱신도 렌더링 태스크 소스의 태스크다. 그래서 메인 스레드의 다른 태스크가 끝나야 돈다.
- 렌더링 기회는 주사율과 페이지 성능, 보임 여부로 정해진다. 표준은 주기를 정하지 않는다. 60Hz는 표준이 든 예다.
- 표준의 예: 60Hz를 유지하지 못하면 30회로 낮출 수 있고, 안 보이는 페이지는 초당 4회 이하로 낮출 수 있다. "할 수 있다"로만 쓴다.
- 바뀐 것이 없고 rAF 콜백도 없으면 갱신을 건너뛸 수 있다.
- 한 번의 갱신 안에서 rAF 콜백은 스타일·레이아웃 계산 바로 앞에 돈다. 교차 관찰자는 그 뒤다.
- rAF 호출 빈도는 보통 주사율을 따른다. 배경 탭과 숨은 iframe에서는 대부분의 브라우저가 멈춘다.

**쓰지 않는다**: "렌더링은 16.7ms마다 일어난다"는 단정. 30회와 4회를 브라우저의 실제 동작으로 쓰는 것.

---

## V28 · 픽셀 파이프라인과 속성별 경로 — **확인됨**

[Rendering performance](https://web.dev/articles/rendering-performance) (최종 수정 2023-12-13)

> "Style calculations:"
>
> "This is the process of figuring out which CSS rules apply to which HTML elements based on matching selectors."
>
> "Once the browser knows which rules apply to an element it can begin to calculate the geometry of the page, such as how much space elements take up, and where they appear on the screen."
>
> "The web's layout model means that one element can affect others."
>
> "Painting is the process of filling in pixels."
>
> "The drawing is typically done onto multiple surfaces, often called layers."
>
> "Since the parts of the page were potentially drawn onto multiple layers, they need to be applied to the screen in the correct order so that the page renders as expected."
>
> "You won't always necessarily touch every part of the pipeline on every frame."
>
> "If you change a "layout" property, such as one that changes an element's geometry like width, height, or its position (such as the left or top CSS properties), the browser needs to check all other elements and "reflow" the page."
>
> "If you changed a "paint-only" property for an element in CSS—for example, properties such as background-image, color, or box-shadow—the layout step is not necessary to commit a visual update to the page."
>
> "If you change a property that requires neither layout or paint, the browser can jump straight to the compositing step."

> "Properties that do not affect geometry or position and are not rendered in their own layer, do not trigger a layout."
>
> "Properties that are rendered in their own layer don't even trigger a repaint, because the update is handled in composition."
> — [Animation performance and frame rate](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Animation_performance_and_frame_rate)

> "Layout is almost always scoped to the entire document."
> — [Avoid large, complex layouts and layout thrashing](https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing) (최종 수정 2025-05-07)

> "at each step the result of the previous operation is used to create new data."
>
> "The main thread walks through the DOM and computed styles and creates the layout tree which has information like x y coordinates and bounding box sizes."
> — [Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3) (2018)

| 경로 | 예 | 근거 |
|---|---|---|
| Style → Layout → Paint → Composite | `top`, `left`, `width`, `height`, `margin-left`, `font-size` | web.dev, MDN |
| Style → Paint → Composite | `color`, `background-image`, `box-shadow` | web.dev |
| Style → Composite | `transform`, `opacity` (자기 레이어에 있을 때) | MDN, V9 |

`background-color`는 두 출처의 예시 목록에 없다. MDN의 분류 문장(기하와 위치에 영향이 없고 자기 레이어에 있지 않은 속성)에 들어가고, web.dev의 `color`·`background-image`와 같은 종류다. `Pipeline.stagesFor`는 이 분류로 둔다.

**본문 범위**

- 네 단계의 뜻은 위 인용까지. 스타일은 어떤 규칙이 적용되는지 계산하고, 레이아웃은 크기와 위치를 계산하고, 페인트는 픽셀을 채우고, 합성은 레이어를 순서대로 화면에 놓는다.
- 앞 단계의 결과가 뒤 단계의 입력이다. 앞 단계가 다시 돌면 뒤 단계도 영향받은 부분을 다시 한다.
- 위 표의 세 경로. 세 번째 경로는 "자기 레이어에 있을 때"라는 조건을 붙인다.
- 한 요소가 다른 요소에 영향을 줄 수 있어서 레이아웃의 범위는 거의 언제나 문서 전체다.
- `background-color`는 분류에서 읽은 것이므로 "같은 종류의 속성"으로 쓴다.

**쓰지 않는다**: 단계별 소요 시간. 어떤 속성이 몇 배 비싸다는 비교. csstriggers류 표(1차 출처가 아니다).

---

## V29 · 래스터, 타일, 레이어, 스레드 — **수정됨**

2018년 글의 "래스터 스레드"는 2021년 Chromium 문서와 다르다. V14의 "렌더러 안의 래스터 스레드"도 같은 시점의 문장이다. 두 문서가 일치하는 범위만 쓴다.

> "This is because painting is actually two tasks:"
>
> "Creating a list of draw calls."
>
> "The latter is called "rasterization", so whenever you see paint records in DevTools, you should think of it as including rasterization."
> — [Rendering performance](https://web.dev/articles/rendering-performance) (최종 수정 2023-12-13)

[Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3) (2018)

> "Turning this information into pixels on the screen is called rasterizing."
>
> "Compositing is a technique to separate parts of a page into layers, rasterize them separately, and composite as a page in a separate thread called compositor thread."
>
> "If scroll happens, since layers are already rasterized, all it has to do is to composite a new frame."
>
> "A layer could be large like the entire length of a page, so the compositor thread divides them into tiles and sends each tile off to raster threads."
>
> "The compositor thread can prioritize different raster threads so that things within the viewport (or nearby) can be rastered first."

[RenderingNG architecture](https://developer.chrome.com/docs/chromium/renderingng-architecture) (최종 수정 2021-07-26)

> "Paint: compute a display list that describes how to raster GPU texture tiles from the DOM."
>
> "Commit: copy property trees and the display list to the compositor thread."
>
> "Layerize: break up the display list into a composited layer list for independent rasterization and animation."
>
> "Raster, decode and paint worklets: turn display lists, encoded images, and paint worklet code, respectively, into GPU texture tiles."
>
> "The Viz process aggregates compositing from multiple render processes plus the browser process."
>
> "It rasters and draws using the GPU."
>
> "Compositor thread helpers coordinate Viz raster tasks, and execute image decode tasks, paint worklets and fallback raster."

**본문 범위**

- 페인트는 그리기 목록을 만드는 일과 픽셀을 채우는 일로 나뉜다. 픽셀을 채우는 쪽이 래스터다.
- Chrome에서 메인 스레드는 그리기 목록까지 만들어 컴포지터 스레드로 넘기고, 래스터는 메인 스레드 밖에서 한다.
- 레이어는 타일로 나뉘어 래스터되고, 뷰포트와 그 근처가 먼저 처리될 수 있다.
- 레이어가 이미 래스터되어 있으면 스크롤 때 새 프레임을 합성하기만 하면 된다는 설명은 2018년 글의 것이다. 연도를 밝히고 쓴다.
- 2021년 Chromium 문서는 GPU로 래스터하고 그리는 일을 Viz 프로세스에 둔다. 이 구조는 Chrome 기준이고 날짜를 함께 쓴다.

**쓰지 않는다**: "래스터 스레드"를 현행 구조로 쓰는 것. web.dev 2020년 글의 "software rasterizers" 문장. 타일 크기.

---

## V30 · 컴포지터 처리 조건, 레이어와 `will-change`의 비용 — **확인됨**

V9에 더한다.

> "If layout, pre-paint, and paint can be skipped for visual effects, they can be run entirely on the compositor thread and skip the main thread."
> — [RenderingNG architecture](https://developer.chrome.com/docs/chromium/renderingng-architecture) (최종 수정 2021-07-26)

> "The benefit of compositing is that it is done without involving the main thread."
>
> "If layout or paint needs to be calculated again then the main thread has to be involved."
>
> "Animation can be achieved in the same way by moving layers and composite a new frame."
>
> "compositing across an excess number of layers could result in slower operation than rasterizing small parts of a page every frame, so it is crucial that you measure rendering performance of your application."
> — [Inside look at modern web browser (part 3)](https://developer.chrome.com/blog/inside-browser-part3) (2018)

[How to create high-performance CSS animations](https://web.dev/articles/animations-guide) (최종 수정 2020-10-06)

> "Browsers can usually make good decisions about which items should be placed on a new layer, but you can manually force layer creation with the will-change property."
>
> "Because layer creation can cause other performance issues, we don't recommend using it early in your optimization process."

[CSS Will Change Module Level 1](https://www.w3.org/TR/css-will-change-1/)

> "setting up the element in a fresh layer is a relatively expensive operation, which can delay the start of a transform animation by a noticeable fraction of a second."
>
> "might avoid doing that when there are too many elements declaring that, to avoid exhausting GPU memory."
>
> "If any non-initial value of a property would create a stacking context on the element, specifying that property in will-change must create a stacking context on the element."
>
> "will-change should usually be flipped on and off via scripting before and after the change occurs"

[will-change](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/will-change)

> "will-change is intended to be used as a last resort to try to deal with existing performance problems."
>
> "Excessive use of will-change will result in excessive memory use and will cause more complex rendering to occur as the browser attempts to prepare for the possible change."
>
> "It may cause the browser to keep the optimization in memory for much longer than it is needed."

> "every layer you create requires memory and management, and that's not free."
>
> "on devices with limited memory the impact on performance can far outweigh any benefit of creating a layer."
> — [Stick to Compositor-Only Properties](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count) (최종 수정 2015-03-20)

**본문 범위**

- 메인 스레드를 건너뛸 수 있는 조건은 레이아웃·페인트가 필요 없는 변경이고, 요소가 자기 레이어에 있어야 한다. 그리고 값을 JS가 프레임마다 쓰면 그 JS와 스타일 계산은 메인 스레드에서 돈다(V9).
- 모든 조건을 다 적은 목록이 아니다. 조건은 "대표적으로"로 쓴다.
- 레이어를 어떻게 나눌지는 보통 브라우저가 잘 고른다. `will-change`로 강제할 수 있지만 최적화 초기에 권하지 않는다.
- 레이어는 메모리와 관리 비용이 든다. 메모리가 적은 기기에서는 손해가 이득보다 클 수 있다(2015년 문서이므로 이렇게 "클 수 있다"로 쓴다).
- 레이어가 지나치게 많으면 작은 영역을 다시 래스터하는 쪽보다 느릴 수 있다(2018).
- `will-change`는 최후 수단이다. 많이 쓰면 메모리를 많이 쓴다. 브라우저는 요소가 많으면 승격을 안 할 수도 있다.
- CSS에 늘 켜 두면 최적화가 필요 이상 오래 메모리에 남을 수 있다. 표준은 바뀌기 전후에 스크립트로 켜고 끄라고 적는다.
- `will-change: opacity`처럼 쌓임 맥락을 만드는 속성을 적으면 값이 초기값이어도 쌓임 맥락이 생긴다.
- 표준이 레이어를 정의하는 것은 아니다. 표준의 "layer"는 예시 문장이다.

**쓰지 않는다**: "컴포지터에서만", "항상", "GPU에서 돌아서 공짜". 레이어 개수의 임계값. 2015년 문서의 "4-5ms".

---

## V31 · 입력이 메인 스레드에 닿는 길, 스크롤, INP의 세 구간 — **확인됨**

[Optimize Interaction to Next Paint](https://web.dev/articles/optimize-inp) (최종 수정 2025-09-02)

> "The input delay, which starts when the user initiates an interaction with the page, and ends when the event callbacks for the interaction begin to run."
>
> "The processing duration, which consists of the time it takes for event callbacks to run to completion."
>
> "The presentation delay, which is the time it takes for the browser to present the next frame which contains the visual result of the interaction."
>
> "However, when DOMs get very large, rendering work tends to scale with increasing DOM size."

[Interaction to Next Paint](https://web.dev/articles/inp) (최종 수정 2025-09-02)

> "An input delay occurs until event handlers start running, possibly caused by factors such as long tasks on the main thread."
>
> "the processing duration of INP includes all event handler callbacks within that frame."

> "When an input is received by the operating system, it must be passed to the browser before the interaction starts."
>
> "Some portion of the input delay is unavoidable: it always takes some amount of time for the operating system to recognize an input event and pass it to the browser."
>
> "However, that portion of the input delay is often not even noticeable, and there are other things that happen on the page itself that can make input delays long enough to cause problems."
> — [Optimize input delay](https://web.dev/articles/optimize-input-delay) (최종 수정 2023-05-09)

> "High input delay: the interaction was delayed by other main thread work and may not have been the direct cause of slow INP."
>
> "High processing duration: the interaction event handlers was the direct cause of the slow INP."
>
> "High presentation delay: there was a rendering delay to display the result of the interaction after the event handler code ran."
> — [INP breakdown](https://developer.chrome.com/docs/performance/insights/inp-breakdown) (최종 수정 2025-10-08)

[Inside look at modern web browser (part 4)](https://developer.chrome.com/blog/inside-browser-part4) (2018)

> "If no input event listeners are attached to the page, Compositor thread can create a new composite frame completely independent of the main thread."
>
> "If input event comes from outside of this region, then the compositor thread carries on compositing new frame without waiting for the main thread."
>
> "This hints to the browser that you still want to listen to the event in the main thread, but compositor can go ahead and composite new frame as well."

> "The Compositor thread processes input events, performs scrolling and animations of web content, computes optimal layerization of web content, and coordinates image decodes, paint worklets and raster tasks."
>
> "This is how scrolling and animation can be fast; even if a main thread rendering update is happening, scroll and animation can run in parallel."
> — [RenderingNG architecture](https://developer.chrome.com/docs/chromium/renderingng-architecture) (최종 수정 2021-07-26)

**본문 범위**

- 입력은 운영체제를 거쳐 브라우저로 온다. 입력 지연의 일부는 피할 수 없다.
- INP의 상호작용은 입력 지연, 처리 시간, 표시 지연으로 나뉘고 위 정의를 쓴다.
- 입력 지연이 크면 다른 메인 스레드 작업에 밀린 것이고, 처리 시간이 크면 그 상호작용의 핸들러가 직접 원인이고, 표시 지연이 크면 핸들러 뒤의 렌더링이 늦은 것이다.
- Chrome에서 스크롤은 컴포지터 스레드가 처리할 수 있어서 메인 스레드가 바빠도 진행될 수 있다. 입력 이벤트 핸들러가 걸린 영역은 메인 스레드를 기다릴 수 있고, `passive: true`는 그 대기를 없앤다.
- D7의 측정값은 입력 지연 쪽이다. INP 전체가 아니다.

**실측 기록** (1차 출처가 아니다. 본문에 쓰지 않고 D7의 구현 근거로만 둔다)

Chromium 156 headless, 메인 스레드 1500ms 점유, `Input.synthesizeScrollGesture`를 점유 중에 보내고 트레이스의 시각을 점유 시작 기준으로 읽었다. 첫 합성 제스처는 렌더러 초기화 때문에 점유가 끝나야 시작되어서, 점유 전에 제스처를 먼저 한 번 보낸 뒤 쟀다.

| 상자 | `ScrollBegin` | `FindScrollTargetOnMainThread` | 첫 `ScrollUpdate` |
|---|---|---|---|
| 모서리 없음, 클립 없음 | +272ms | 없음 | +272ms, 컴포지터 스레드 |
| 상자에 `border-radius` | +273ms | +1501ms | +1501ms |
| 부모가 둥근 `overflow: hidden` | +269ms | +1501ms | +1501ms |

| D7 상자, radius와 데모 클립만 제거 | +274ms | +1500ms | +1501ms |

튜토리얼 안에서는 radius와 클립을 없애도 대상 찾기가 남았다. 상자에 `isolation: isolate`를 더하면 DPR 1, 2 모두에서 사라졌다. `contain: paint`, `will-change: transform`, `translateZ(0)`도 사라졌고 `will-change: scroll-position`은 남았다. `isolation`만으로는 부족하고 radius 제거, 데모의 `overflow` 해제와 셋이 함께 있어야 점유 중 스크롤 테스트가 통과했다. 왜 이 조합인지는 밝히지 못했다. 개별 형제 요소를 지워도 원인이 드러나지 않았다.

D7은 이 셋을 쓴다. 레이어를 강제하지 않는 `isolation`을 골랐다. 이 동작은 Chromium 구현의 세부이고 버전에 따라 다를 수 있다. 합성 제스처로 쟀고 운영체제 수준의 입력으로는 재지 않았다.

**쓰지 않는다**: "Non-Fast Scrollable Region"을 현행 용어로 쓰는 것(2018). "스크롤은 메인 스레드와 무관하다"는 단정.

---

## V32 · 강제 동기 레이아웃과 레이아웃 스래싱 — **확인됨**

[Avoid large, complex layouts and layout thrashing](https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing) (최종 수정 2025-05-07)

> "The first thing to keep in mind is that as the JavaScript runs all the old layout values from the previous frame are known and available for you to query."
>
> "This is called forced synchronous layout (or sometimes forced reflow)."
>
> "While the previous example uses the offsetHeight property, there are many properties to be aware of that can trigger forced synchronous layout."
>
> "Because of this, you should always batch your style reads and do them first (where the browser can use the previous frame's layout values) and then do any writes:"
>
> "Schedule our function to run at the start of the frame:"
>
> "Things get problematic if you've changed the styles of the box before you ask for its height:"
>
> "For the most part you shouldn't need to apply styles and then query values; using the last frame's values should be sufficient."
>
> "Running the style calculations and layout synchronously and earlier than the browser would like are potential bottlenecks, and not something you will typically want to do."
>
> "There's a way to make forced synchronous layouts even worse: do lots of them in quick succession."
>
> "the browser has to account for the fact that styles have changed since offsetWidth was last requested (in the previous iteration), and so it must apply the style changes, and run layout."
>
> "Forced synchronous layouts can also be identified in the field using the Long Animation Frame API script attribution using the forcedStyleAndLayoutDuration property."

[Forced reflow](https://developer.chrome.com/docs/performance/insights/forced-reflow) (최종 수정 2025-10-08)

> "A forced reflow occurs when JavaScript queries geometric properties (such as offsetWidth) after styles have been invalidated by a change to the DOM state."
>
> "This forces the browser to immediately do a layout, which interrupts script execution and results in poor performance."
>
> "Multiple forced reflows in quick succession is called "layout thrashing"."
>
> "Have no forced reflows that take longer than 30 milliseconds."

[What forces layout / reflow](https://gist.github.com/paulirish/5d52fb081b3570c81e3a) — web.dev 위 글이 링크하는 목록이다. Chrome 팀원의 gist이고 표준이나 공식 문서가 아니다. 항목에 Chromium 소스 링크가 달려 있다.

> "Generally, all APIs that synchronously provide layout metrics will trigger forced reflow / layout."

같은 목록의 항목: `offsetWidth`·`offsetHeight`·`offsetTop`, `clientWidth`, `getClientRects()`, `getBoundingClientRect()`, `scrollTop`, `scrollHeight`, `innerText`, `focus()`, `getComputedStyle()`(조건부).

**본문 범위**

- 스크립트가 도는 동안 앞 프레임의 레이아웃 값은 그대로 읽을 수 있다. 값을 바꾼 뒤 기하 속성을 읽으면 브라우저가 그 자리에서 스타일과 레이아웃을 돌린다.
- 이것이 강제 동기 레이아웃이고, 짧은 간격으로 되풀이되면 레이아웃 스래싱이다.
- 고치는 법은 읽기를 먼저 모으고 쓰기를 그 뒤에 하는 것이다.
- web.dev의 `logBoxHeight` 예는 rAF로 프레임 첫머리에 도는 함수다. 그 안에서도 스타일을 바꾼 뒤 읽으면 문제가 된다. 프레임 첫머리에 읽기만 하면 앞 프레임의 값을 쓴다. 대개는 그 값으로 충분하다.
- 읽기 자체가 비싼 것이 아니다. 바꾼 뒤의 읽기다.
- 속성 목록은 "Chrome 기준 비공식 목록"이라고 밝히고 일부만 든다. `getComputedStyle`은 조건부다.
- Chrome의 Forced reflow 인사이트는 30ms를 넘는 강제 리플로우가 없어야 통과한다. 이 값은 그 인사이트의 기준이다.
- 필드에서는 LoAF의 `forcedStyleAndLayoutDuration`으로 볼 수 있다(LoAF는 Chromium 계열, V5).

**쓰지 않는다**: 그 목록을 표준처럼 쓰는 것. 30ms를 일반 임계값처럼 쓰는 것. 스래싱이 몇 배 느리다는 일반 수치.

---

## V33 · 이미지 디코딩과 메모리 — **확인됨**

> "As an aside, regardless of the image format used to transfer the data from the server to the client, when the image is decoded by the browser, each pixel always occupies 4 bytes of memory."
>
> "This can be an important constraint for large images and devices which do not have a lot of available memory"
> — [Choose the correct level of compression](https://web.dev/articles/compress-images) (최종 수정 2018-08-30)

> "Compositor thread helpers coordinate Viz raster tasks, and execute image decode tasks, paint worklets and fallback raster."
> — [RenderingNG architecture](https://developer.chrome.com/docs/chromium/renderingng-architecture) (최종 수정 2021-07-26)

> "The effects of decoding and decode may only be noticeable on very large, high-resolution images."
> — [Image performance](https://web.dev/learn/performance/image-performance) (최종 수정 2023-11-01)

**본문 범위**

- 전송 형식과 상관없이 디코딩된 이미지는 픽셀당 4바이트로 계산한다고 web.dev가 적는다(2018년 글이므로 날짜를 쓰고 "로 계산하면"으로 쓴다).
- 계산: 1000×1000은 4,000,000바이트, 약 4MB. 3000×2000은 24,000,000바이트, 약 24MB. 파일 크기가 아니라 픽셀 수가 정한다.
- 큰 이미지와 메모리가 적은 기기에서 제약이 될 수 있다.
- Chrome에서 이미지 디코딩은 컴포지터 도우미 스레드의 일이다(2021).

**쓰지 않는다**: 브라우저가 디코딩 결과를 언제까지 유지하는지. 메모리가 몇 MB면 탭이 죽는다는 수치. 표시 크기로 줄여 디코딩하는지 여부(확인하지 않았다).

---

## V34 · 큰 DOM의 비용 — **확인됨**

[How large DOM sizes affect interactivity](https://web.dev/articles/dom-size-and-interactivity) (최종 수정 2023-05-09)

> "According to Lighthouse, a page's DOM size is excessive when it exceeds 1,400 nodes."
>
> "Lighthouse will begin to throw warnings when a page's DOM exceeds 800 nodes."
>
> "When interactions modify the DOM, either through element insertion or deletion, or by modifying DOM contents and styles, the work necessary to render that update can result in very costly layout, styling, compositing, and paint work."

[Optimize Interaction to Next Paint](https://web.dev/articles/optimize-inp) (최종 수정 2025-09-02)

> "The relationship between rendering work and DOM size isn't a linear one, but large DOMs do require more work to render than small DOMs."
>
> "During the initial page render, where a large DOM requires a lot of work to render the page's initial state."
>
> "In response to a user interaction, where a large DOM can cause rendering updates to be very expensive, and therefore increase the time it takes for the browser to present the next frame."

[Optimize DOM size](https://developer.chrome.com/docs/performance/insights/dom-size) (최종 수정 2025-10-08)

> "This insight only fails if there is a large layout or style recalculation exceeding a duration of 40ms."
>
> "A large layout update involves over 100 layout objects (which are roughly elements)."
>
> "A large style recalculation affects more than 300 elements."

**본문 범위**

- 큰 DOM은 첫 렌더링과 상호작용 뒤의 렌더링 양쪽에서 일을 늘린다. 관계는 선형이 아니다.
- 상호작용 뒤의 비용은 INP의 표시 지연으로 나타난다.
- Lighthouse의 800·1,400은 2023년 web.dev 문서의 값이다. Chrome의 DOM size 인사이트는 노드 수만이 아니라 40ms를 넘는 큰 레이아웃·스타일 재계산이 있을 때 실패한다. 두 기준을 함께 쓴다.
- `document.querySelectorAll('*').length`로 요소 수를 볼 수 있다.
  ([How large DOM sizes affect interactivity](https://web.dev/articles/dom-size-and-interactivity)가 드는 코드다. 노드 전체가 아니라 HTML 요소만 센다.)

**쓰지 않는다**: "1,400개를 넘으면 느리다"는 단정. 현행 Lighthouse 값이라는 단정(버전을 확인하지 않았다).

---

## V35 · `content-visibility`의 동작과 대가 — **확인됨**

V11에 더한다.

[CSS Containment Module Level 2](https://www.w3.org/TR/css-contain-2/)

> "When an element skips its contents, the user agent must change the used value of the contain property so as to turn on layout containment, style containment, paint containment, and size containment."
>
> "The user agent should additionally avoid as much layout/rendering work as possible for skipped contents"

[content-visibility: the new CSS property that boosts your rendering performance](https://web.dev/articles/content-visibility) (최종 수정 2025-09-23)

> "If the element is off-screen (and not otherwise relevant to the user—relevant elements would be the ones that have focus or selection in their subtree), it also gains size containment (and it stops painting and hit-testing its contents)."
>
> "The browser styles and lays out all of the contents of the page, without considering if the content is visible to the user."
>
> "As the element approaches the viewport, the browser no longer adds the size containment and starts painting and hit-testing the element's content."
>
> "The browser is only able to skip rendering work if you are also careful not to call any DOM API that forces some of rendering to occur on one of the skipped subtrees."
>
> "This might not be ideal, since the size of the scrollbar will shift, being reliant on each story having a non-zero height."
>
> "contain-intrinsic-size acts as a placeholder size in lieu of rendered content."
>
> "The auto keyword for contain-intrinsic-size causes the browser will remember the last-rendered size, if any, and use that instead of the developer-provided placeholder size."

> "Since styles for off-screen content are not rendered, elements intentionally hidden with display: none or visibility: hidden will still appear in the accessibility tree."
> — [content-visibility](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/content-visibility)

**본문 범위**

- 화면 밖 요소는 크기 격리가 더해지고 내용의 렌더링을 건너뛴다. 뷰포트에 가까워지면 다시 그린다.
- 크기 격리 때문에 건너뛴 요소는 내용만큼의 높이를 갖지 않아 스크롤바가 흔들릴 수 있다. `contain-intrinsic-size`가 자리 크기를 주고, `auto`는 마지막으로 그려진 크기를 기억한다.
- 건너뛴 서브트리에 렌더링을 강제하는 DOM API를 부르면 절약이 사라진다. 10장의 읽기가 여기에 해당한다.
- `display: none`으로 숨긴 요소가 화면 밖 구간에서는 접근성 트리에 나타날 수 있다. `aria-hidden="true"`로 막는다.

**쓰지 않는다**: V11의 제외 항목(Baseline 연도, 7x). 효과 수치.

---

## V36 · 백그라운드 탭의 타이머와 rAF — **확인됨**

> "If nestingLevel is greater than 5, and timeout is less than 4, then set timeout to 4."
> — [HTML Standard 8.6 Timers](https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html)

[Window: setTimeout()](https://developer.mozilla.org/en-US/docs/Web/API/Window/setTimeout)

> "Firefox Desktop has a minimum timeout of 1 second for inactive tabs."
>
> "Firefox for Android has a minimum timeout of 15 minutes for inactive tabs and may unload them entirely."
>
> "Timers in this state are checked once per second, which may be batched together with other timers that have similar timeouts."
>
> "Timers in this state are checked once per minute, which may be batched together with other timers that have similar timeouts."

[Heavy throttling of chained JS timers beginning in Chrome 88](https://developer.chrome.com/blog/timer-throttling-in-chrome-88) (최종 수정 2021-01-18)

> "The page has been hidden for more than 5 minutes."
>
> "The chain count is 5 or greater."
>
> "The page has been silent for at least 30 seconds."
>
> "WebRTC is not in use."
>
> "In this case, the browser will check timers in this group once per minute."
>
> "requestAnimationFrame is much better at scheduling animation work than JavaScript timers."

> "Most browsers stop sending requestAnimationFrame() callbacks to background tabs or hidden <iframe>s in order to improve performance and battery life."
>
> "Timers such as setTimeout() are throttled in background/inactive tabs to help improve performance."
>
> "The Page Visibility API provides events you can watch for to know when a document becomes visible or hidden, as well as features to look at the current visibility state of the page."
> — [Page Visibility API](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API)

**본문 범위**

- 표준은 타이머 중첩이 깊어지면 4ms 미만의 지연을 4ms로 올린다. 보이는 페이지의 일이다.
- 숨은 탭의 타이머는 늦춰지고 rAF는 대부분의 브라우저가 보내지 않는다.
- Chrome(88부터): 최근 30초 안에 소리를 낸 페이지는 이 제약 밖이다([같은 글](https://developer.chrome.com/blog/timer-throttling-in-chrome-88): "The page has made noises in the past 30 seconds."). 그 밖의 숨은 페이지의 타이머는 초당 1회 검사되고, 5분 넘게 숨어 있고 연쇄가 5회 이상이고 30초 넘게 소리가 없고 WebRTC를 쓰지 않으면 분당 1회 검사된다. MDN도 같은 내용을 적는다.
- Firefox: 데스크톱은 비활성 탭 최소 1초, Android는 15분이고 탭을 내릴 수 있다.
- 그래서 틱 횟수를 세는 코드는 시간이 어긋날 수 있다(이 줄은 위 사실에서 읽은 것이다).

**쓰지 않는다**: Safari의 값(확인하지 않았다). MDN Page Visibility의 예산 수치.

---

## V37 · 기기 CPU의 격차 — **확인됨**

> "Due to differences in CPU, GPU, and thermal throttling, there are huge disparities between the performance of high-end and low-end phones."
>
> "On mobile, it takes 3–4× longer for a median phone (Moto G4) to execute Reddit's JavaScript compared to a high-end device (Pixel 3), and over 6× as long on a low-end device (the <$100 Alcatel 1X):"
> — [The cost of JavaScript in 2019](https://v8.dev/blog/cost-of-javascript-2019) (2019-06-25)

[Lighthouse throttling](https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/docs/throttling.md)의 표: 고사양 데스크톱 기준 `cpuSlowdownMultiplier`는 중급 모바일 4x(2-10), 저사양 모바일 10x(5-20)이다. 예시 기기가 Moto G4, Galaxy J2로 낡았다.

[Throttling](https://developer.chrome.com/docs/devtools/settings/throttling)

> "Calibrate CPU throttling presets to approximate the typical performance of low- and mid-tier mobile devices."

**본문 범위**

- 고사양과 저사양 휴대폰의 성능 차이가 크다. V8 팀의 2019년 예: 한 사이트의 JS 실행에 중간급 폰은 고사양의 3~4배, 저사양은 6배 넘게 걸렸다. 연도와 "한 사이트의 예"를 함께 쓴다.
- 개발 기기의 측정값을 사용자 기기의 값으로 읽으면 안 된다.
- DevTools는 CPU 스로틀 프리셋을 자기 기기에 맞춰 보정할 수 있다.

**쓰지 않는다**: 이 배수를 현행 일반값으로 쓰는 것. Lighthouse 표의 배수를 기기 격차의 측정값으로 쓰는 것.

---

## V38 · 8~11장의 DevTools 표시 — **확인됨**

화면 문자열은 이 문서의 표기와 다를 수 있다. 맨 뒤의 'DevTools 문자열 전수 대조'가 우선한다.

[Discover issues with rendering performance](https://developer.chrome.com/docs/devtools/rendering/performance) (최종 수정 2022-04-13)

> "With this option switched on, Chrome flashes the screen green whenever repainting happens."
>
> "Use Layer Borders to view an overlay of layer borders and tiles on top of the page."
>
> "Observe layer borders in orange and olive and tiles in cyan."

[Layers panel](https://developer.chrome.com/docs/devtools/layers)

> "Click a layer to view more information in the Details pane."

같은 문서의 Details 항목: Size, Compositing Reasons, Memory estimate, Paint count.

[Performance features reference](https://developer.chrome.com/docs/devtools/performance/reference) (최종 수정 2025-04-03)

> "Dropped frame (red with a dense solid-line pattern)."
>
> "Partially presented frame (yellow with a sparse wide dash-line pattern)."
>
> "For example, in case the work of the main thread of the renderer process (canvas animation) is late but the compositor thread (scrolling) is in time."
>
> "Hover over the interaction to see a tooltip with input delay, processing time, and presentation delay."

Forced reflow, INP breakdown, DOM size 인사이트는 V31·V32·V34의 문서다.

**본문 범위**

- 위 인용의 탭·체크박스·표시 이름. UI 문자열은 영어 원문 그대로 쓴다.
- Rendering 탭의 Paint flashing(초록), Layer Borders. Layers 패널의 Compositing Reasons, Memory estimate. Performance의 Frames, Interactions 트랙.

**쓰지 않는다**: 단축키. V12와 같이 화면 배치까지 단정하지 않는다.

---

## V39 · TTFB의 정의와 임계값, 일찍 보낸 바이트의 측정 — **확인됨**

[Time to First Byte](https://web.dev/articles/ttfb) (최종 수정 2025-11-18)

> "TTFB is a metric that measures the time between starting navigating to a page and when the first byte of a response begins to arrive."
>
> "TTFB is the sum of the following request phases:"
>
> "Good TTFB values are 0.8 seconds or less, and poor values are greater than 1.8 seconds."
>
> "Because TTFB isn't a Core Web Vitals metric, it's not absolutely necessary that sites meet the "good" TTFB threshold, provided that it doesn't impede their ability to score well on the metrics that matter."
>
> "Some servers allow early flushing of the document response to happen before the main body is available—either with just the HTTP headers, or with the <head> element, both of which could be considered similar in effect to Early Hints."
>
> "This is another reason why all these are measured as responseStart and so TTFB."
>
> "There is real value in sending back data early if the full response is going to take some more time. However, this does make it difficult to compare TTFB across different platforms or technologies"

같은 글의 합계 항목은 Redirect time, Service worker startup time (if applicable), DNS lookup, Connection and TLS negotiation, Request이고, 마지막 항목은 첫 바이트가 도착할 때까지다.

[Optimize Time to First Byte](https://web.dev/articles/optimize-ttfb) (최종 수정 2025-11-28)

> "The server response time audit in Lighthouse excludes DNS lookup and redirect times, so it only represents a subset of TTFB."
>
> "One common contributor to a high TTFB is redirects."
>
> "Focus on eliminating same-origin redirects, as this is something you have direct control over."
>
> "The Server-Timing response header can be used in your application backend to measure distinct backend processes that could contribute to high latency."
>
> "Browsers are optimized to process markup efficiently when it's streamed, meaning that markup is handled in chunks as it arrives from the server."

[Document request latency](https://developer.chrome.com/docs/performance/insights/document-latency) (최종 수정 2025-03-27)

> "The navigation request was redirected one or more times."
>
> "It took more than 600ms for the server to respond to the request."
>
> "The response was uncompressed."

**본문 범위**

- TTFB 지표의 시계는 페이지 이동을 시작한 때 돌기 시작해 응답의 첫 바이트가 오기 시작할 때 멈춘다. 리다이렉트, 서비스 워커 시작, DNS, 연결과 TLS, 요청이 그 안에 있다.
- 좋음은 0.8초 이하, 나쁨은 1.8초 초과다. Core Web Vitals가 아니고, web.dev는 이 값을 대강의 기준으로 적는다.
- DevTools Timing 탭의 `Waiting (TTFB)`(V12)는 왕복 1회와 서버 준비 시간이다. 이름은 같지만 위 지표보다 좁다. 두 인용을 나란히 놓고 읽은 결론이다.
- 헤더나 `<head>`를 일찍 보내도 `responseStart`로 잡혀 TTFB가 앞당겨진다. 그래서 TTFB 값은 서버 처리 시간이 아니고, 도구와 플랫폼 사이의 비교가 어렵다.
- 서버 안의 시간은 `Server-Timing` 응답 헤더로 드러낼 수 있다. 예시 값 `auth;dur=55.5, db;dur=220`은 [General HTML performance](https://web.dev/learn/performance/general-html-performance)의 것이고 형식을 보이는 용도다.
- 리다이렉트는 TTFB를 키우는 흔한 원인이고, 같은 출처 리다이렉트는 직접 고칠 수 있다.
- 브라우저는 마크업을 도착한 조각 단위로 처리한다.
- Chrome의 Document request latency 인사이트는 리다이렉트, 서버 응답 600ms 초과, 미압축 세 조건을 본다.

**쓰지 않는다**: 600ms를 일반 임계값처럼 쓰는 것(그 인사이트의 기준이다). Chrome 115~132의 `responseStart` 변경 내력.

---

## V40 · 커밋 뒤에 못 하게 되는 일 (V8 보충) — **확인됨**

[Jakarta Server Pages 4.0](https://jakarta.ee/specifications/pages/4.0/jakarta-server-pages-spec-4.0.html)

> "Headers are not sent to the client until the first flush method is invoked. Therefore, it is possible to call methods that modify the response header, such as setContentType, sendRedirect, or error methods, up until the flush method is executed and the headers are sent. After that point, these methods become invalid, as per the Servlet specification."
>
> "If the page output is buffered and the buffer was flushed, an attempt to forward the request will result in an IllegalStateException."

[Jakarta Servlet 6.1](https://jakarta.ee/specifications/servlet/6.1/jakarta-servlet-spec-6.1.html)

> "Headers (other than those in a trailer) set after the response is committed will be ignored by the servlet container."
>
> "If the response is committed, these methods must throw an IllegalStateException."

마지막 문장의 "these methods"는 `sendRedirect`와 `sendError`다.

**본문 범위**

- 첫 flush에서 헤더가 나간다. 그 뒤에는 `setContentType`, `sendRedirect`, 오류 메서드를 쓸 수 없고, 나중에 설정한 헤더는 무시된다.
- 버퍼를 flush한 뒤 `<jsp:forward>`를 시도하면 `IllegalStateException`이 난다. `sendRedirect`와 `sendError`도 같다.
- 그래서 flush는 상태 코드와 헤더가 정해진 뒤에 한다. 이 문장은 위 규칙에서 읽은 권고다.

**쓰지 않는다**: 커밋 뒤 예외가 사용자 화면에서 어떻게 보이는지(컨테이너마다 다를 수 있고 확인하지 않았다).

---

## V41 · 혼잡 윈도우는 연결마다 따로 있고, 쉬면 줄어든다 — **확인됨**

> "CONGESTION WINDOW (cwnd): A TCP state variable that limits the amount of data a TCP can send."
> — [RFC 5681](https://www.rfc-editor.org/rfc/rfc5681.txt) 2절

> "TCP does not share congestion control across multiple connections."
> — [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.txt)

> "a TCP connection adapts to its load, becoming more efficient with more sustained (or warm) connections."
>
> "performance of the underlying TCP connection gets better only when this connection has been in use for some time (warm connection)."
>
> "A persistent connection is one which remains open for a period of time, and can be reused for several requests, saving the need for a new TCP handshake"
> — [Connection management in HTTP/1.x](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)

> "Therefore, a TCP SHOULD set cwnd to no more than RW before beginning transmission if the TCP has not sent data in an interval exceeding the retransmission timeout."
>
> "For the purposes of this standard, we define RW = min(IW,cwnd)."
> — [RFC 5681](https://www.rfc-editor.org/rfc/rfc5681.txt) 4.1절

**본문 범위**

- 혼잡 윈도우는 연결의 상태이고 보낼 수 있는 양을 제한한다. 윈도우를 다 쓰면 ACK를 기다린다. 새 연결은 초기 윈도우에서 시작하고, 연결 사이에 혼잡 제어를 나누지 않는다.
- 연결은 쓰일수록 효율이 좋아진다. 재사용한 연결은 핸드셰이크가 없고 윈도우가 이미 커져 있을 수 있다.
- 재전송 타임아웃보다 오래 보내지 않은 연결은 윈도우를 초기값 이하로 되돌려야 한다(SHOULD). 그래서 재사용한 연결이 늘 넓지는 않다.
- D3의 "초기 윈도우의 4배"는 모델값이다. 출처가 없다.

**쓰지 않는다**: 데워진 윈도우의 실제 배수. 재전송 타임아웃의 값.

---

## V42 · HTTP/1.1의 병렬 연결, HTTP/2·3의 다중화, 도메인 샤딩 — **확인됨**

[RFC 9113](https://www.rfc-editor.org/rfc/rfc9113.txt) HTTP/2

> "Therefore, HTTP/1.0 and HTTP/1.1 clients use multiple connections to a server to make concurrent requests."
>
> "Specifically, it allows interleaving of messages on the same connection and uses an efficient coding for HTTP fields."
>
> "The resulting protocol is more friendly to the network because fewer TCP connections can be used in comparison to HTTP/1.x."
>
> "Note, however, that TCP head-of-line blocking is not addressed by this protocol."
>
> "Clients SHOULD NOT open more than one HTTP/2 connection to a given host and port pair"

[RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.txt) HTTP/3

> "Because HTTP/1.1 does not include a multiplexing layer, multiple TCP connections are often used to service requests in parallel."
>
> "a lost or reordered packet causes all active transactions to experience a stall regardless of whether that transaction was directly impacted by the lost packet."
>
> "By providing reliability at the stream level and congestion control across the entire connection, QUIC has the capability to improve the performance of HTTP compared to a TCP mapping."

[Connection management in HTTP/1.x](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)

> "This technique is called domain sharding."
>
> "Unless you have a very specific immediate need, don't use this deprecated technique; switch to HTTP/2 instead."

V7의 "In HTTP/2, domain sharding is no longer useful", "Domain sharding is even detrimental to performance."가 같은 문서다.

**본문 범위**

- HTTP/1.1에는 다중화 층이 없어서 병렬 요청에 연결을 여럿 쓴다. 호스트를 나눠 그 수를 늘리는 기법이 도메인 샤딩이다.
- HTTP/2는 한 연결에 메시지를 섞어 보낸다. 클라이언트는 호스트와 포트의 쌍마다 연결을 하나만 여는 것이 기본이다(SHOULD NOT).
- HTTP/2에서도 TCP의 패킷 손실은 그 연결의 모든 요청을 세운다.
- HTTP/3은 QUIC 위에서 스트림 단위로 신뢰성을 처리하고 혼잡 제어는 연결 전체로 한다. "개선할 수 있다"로만 쓴다.
- 샤딩이 HTTP/2에서 해로운 이유: 호스트마다 DNS와 연결을 따로 치르고(V24), 연결마다 윈도우를 따로 키운다(V41). 이 이유는 위 규칙에서 읽은 것이고 MDN의 문장은 "해롭다"까지다.

**쓰지 않는다**: "HTTP/3이 언제나 더 빠르다". 프로토콜별 지원률. 연결 병합(coalescing)의 세부.

---

## V43 · `preconnect`와 `dns-prefetch` — **확인됨**

[HTML Standard 4.6.8 Link types](https://html.spec.whatwg.org/multipage/links.html)

> "The user agent should attempt to initiate a preconnect and perform the full connection handshake (DNS+TCP for HTTP, and DNS+TCP+TLS for HTTPS origins) whenever possible, but is allowed to elect to perform a partial handshake (DNS only for HTTP, and DNS or DNS+TCP for HTTPS origins), or skip it entirely, due to resource constraints or other reasons."
>
> "This connection is obtained but not used directly. It will remain in the connection pool for subsequent use."

[rel=preconnect](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/preconnect)

> "It has no benefit on same-origin requests because the connection is already open."

[Using dns-prefetch](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/dns-prefetch)

> "while dns-prefetch only performs a DNS lookup, preconnect establishes a connection to a server."
>
> "If a page needs to make connections to many third-party domains, preconnecting them all is counterproductive."
>
> "Some resources such as fonts are loaded in anonymous mode. In such cases you should set the crossorigin attribute with the preconnect hint. If you omit it, the browser will only perform the DNS lookup."

[Establish network connections early](https://web.dev/articles/preconnect-and-dns-prefetch) (최종 수정 2019-07-30)

> "Only preconnect to critical domains you will use soon because the browser closes any connection that isn't used within 10 seconds."
>
> "Unnecessary preconnecting can delay other important resources, so limit the number of preconnected domains and test the impact preconnecting makes."
>
> "Implementing dns-prefetch fallback in the same <link> tag causes a bug in Safari where preconnect gets cancelled."

**본문 범위**

- `preconnect`는 그 출처로 DNS, TCP, TLS를 미리 해 두라는 힌트다. 표준은 일부만 하거나 건너뛸 수 있게 둔다. "연결이 열린다"고 단정하지 않는다.
- 다른 출처에만 쓸모가 있다. 같은 출처는 이미 연결되어 있다.
- `dns-prefetch`는 DNS만 한다. 중요한 연결 몇 개만 `preconnect`, 나머지는 `dns-prefetch`로 둔다.
- 폰트처럼 익명 모드로 받는 리소스에는 `crossorigin`을 붙인다. 없으면 DNS 조회까지만 된다.
- 안 쓰는 `preconnect`는 다른 리소스를 늦출 수 있다. web.dev는 쓰이지 않은 연결을 10초 안에 닫는다고 적는다(2019년 글이므로 연도를 쓴다).
- 둘을 함께 쓸 때는 `link`를 나눈다(2019).

**쓰지 않는다**: DNS 조회의 "20–120 ms". 브라우저별 지원 버전.

---

## V44 · 103 Early Hints 보충 (V11) — **확인됨**

> "Early Hints are not useful if your server can send a 200 (or other final responses) right away."
> — [Early Hints](https://developer.chrome.com/docs/web-platform/early-hints) (최종 수정 2026-07-10)

> "One downside to 103 Early Hints is that, like caching, they can mask the "real" TTFB of a site."
>
> "If your website doesn't do a lot of processing on the backend to prepare markup—for example, static sites—then 103 Early Hints probably won't help much."
> — [Optimize Time to First Byte](https://web.dev/articles/optimize-ttfb)

> "The 103 Early Hints counts as the "first bytes"."
> — [Time to First Byte](https://web.dev/articles/ttfb)

**본문 범위**

- 103은 서버가 본문을 만드는 동안 쓰는 수단이다. 서버 처리가 짧은 페이지에는 효과가 작다.
- 103은 TTFB의 첫 바이트로 잡히므로 느린 서버를 가릴 수 있다. V39의 flush와 같은 이유다.

---

## V45 · 텍스트 압축 — **확인됨**

[General HTML performance](https://web.dev/learn/performance/general-html-performance) (최종 수정 2023-11-01)

> "Text-based responses such as HTML, JavaScript, CSS, and SVG images should be compressed to reduce their transfer size over the network in order for them to download more quickly."
>
> "The most widely used compression algorithms are gzip and Brotli. Brotli results in about a 15% to 20% improvement over gzip."
>
> "Very small resources—less than 1 KiB—don't compress very well, or sometimes don't even compress at all."
>
> "Large resources—such as JavaScript and CSS for example—take significantly more time to parse and evaluate after the browser has decompressed them"
>
> "Static compression removes the latency involved in compression itself, which can add to server response times in the case of dynamic compression."
>
> "Static resources—such as JavaScript, CSS, and SVG images—should be statically compressed, whereas HTML resources—especially if they are dynamically generated for authenticated users—should be dynamically compressed."

> "it is recommended to activate it for all files except already compressed ones like images, audio files and videos."
> — [Compression in HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Compression)

> "Content-Encoding is primarily used to allow a representation's data to be compressed without losing the identity of its underlying media type."
> — [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.txt) 8.4절

> "This specification defines a lossless compressed data format"
> — [RFC 7932](https://www.rfc-editor.org/rfc/rfc7932.txt) (Brotli)

**본문 범위**

- HTML, JS, CSS, SVG 같은 텍스트 응답을 압축한다. 이미지, 음성, 영상처럼 이미 압축된 파일은 뺀다.
- 브라우저가 `Accept-Encoding`으로 지원 목록을 보내고 서버가 고른 방식을 `Content-Encoding`으로 알린다. 흔한 방식은 gzip과 Brotli이고 둘 다 손실이 없다.
- web.dev는 Brotli가 gzip보다 약 15~20% 낫다고 적는다(2023). 연도와 출처를 함께 쓴다.
- 1KiB 미만은 잘 줄지 않는다.
- 줄어드는 것은 전송 크기다. 큰 JS·CSS는 푼 뒤에 파싱과 평가가 그대로 든다.
- 정적 파일은 미리 압축하고 동적 HTML은 요청 때 압축한다. 요청 때의 압축은 서버 응답 시간에 더해질 수 있다.

**쓰지 않는다**: 압축 수준별 수치. zstd와 사전 압축의 지원 현황(확인하지 않았다). Lighthouse 문서의 Brotli 지원 문장(2019년 수정본이고 낡았다). 프록시 앞에서 flush가 어떻게 되는지(V8).

---

## V46 · `Cache-Control`과 신선도 — **확인됨**

[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.txt) HTTP Caching

> "The max-age response directive indicates that the response is to be considered stale after its age is greater than the specified number of seconds."
>
> "The no-cache response directive, in its unqualified form (without an argument), indicates that the response MUST NOT be used to satisfy any other request without forwarding it for validation and receiving a successful response"
>
> "The no-store response directive indicates that a cache MUST NOT store any part of either the immediate request or the response and MUST NOT use the response to satisfy any other request."
>
> "Since origin servers do not always provide explicit expiration times, a cache MAY assign a heuristic expiration time when an explicit time is not specified"

[HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)

> "The no-cache directive does not prevent the storing of responses but instead prevents the reuse of responses without revalidation."
>
> "Heuristic caching is a workaround that came before Cache-Control support became widely adopted, and basically all responses should explicitly specify a Cache-Control header."
>
> "The max-age=0 directive in the request specifies "reuse of responses with an age of 0 or less" — so, in effect, intermediately stored responses are not reused."
>
> "If a response contains personalized content and you want to store the response only in the private cache, you must specify a private directive."

> "Latency matters far more than bandwidth to web performance, so avoiding network latency for key requests can dramatically improve user-perceived performance."
>
> "All cacheable subresource requests should have a cache lifetime of at least 30 days (2592000 seconds)."
> — [Use efficient cache lifetimes](https://developer.chrome.com/docs/performance/insights/cache) (2025-10-08)

**본문 범위**

- `max-age`는 신선한 기간을 초로 정한다. 신선한 응답은 서버에 묻지 않고 쓴다.
- `no-cache`는 저장은 하되 쓰기 전마다 서버에 확인한다. `no-store`는 저장하지 않는다. 이름과 달리 `no-cache`가 "캐시 안 함"이 아니다.
- 헤더가 없으면 브라우저가 `Last-Modified` 등으로 어림해서 기간을 정할 수 있다. 쓸 응답에는 `Cache-Control`을 명시한다.
- 개인화된 응답을 공유 캐시에 두지 않으려면 `private`를 쓴다.
- 일반 새로고침의 요청에는 `Cache-Control: max-age=0`이 실려 저장된 응답을 그대로 쓰지 않는다. MDN은 이것을 단순화한 모습이라고 적고, Safari는 조금 다르다고 적는다. 그래서 새로고침은 재방문과 같은 측정이 아니다.
- Chrome의 Use efficient cache lifetimes 인사이트는 캐시할 수 있는 하위 리소스에 30일 이상을 요구한다. 이 값은 그 인사이트의 기준이다.

**쓰지 않는다**: 어림 기간의 10%를 브라우저의 실제 값으로 쓰는 것. 30일을 일반 규칙처럼 쓰는 것.

---

## V47 · ETag와 재검증 — **확인됨**

> "this allows recipient servers to send a 304 (Not Modified) response to indicate when one of those stored responses matches the selected representation."
> — [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.txt) 13.1.2절

> "there is no need for the server to transfer a representation of the target resource because the request indicates that the client, which made the request conditional, already has a valid representation"
> — RFC 9110 15.4.5절

> "An entity tag is an opaque validator for differentiating between multiple representations of the same resource"
> — RFC 9110 8.8.3절

[General HTML performance](https://web.dev/learn/performance/general-html-performance) (최종 수정 2023-11-01)

> "On subsequent requests, the browser sends the ETag value through the If-None-Match request header."
>
> "While this still incurs network latency, a 304 Not Modified response is much smaller than an entire HTML resource."
>
> "However, the network latency involved in revalidating a resource's freshness is still its own sort of downside."

> "ETag and Last-Modified both serve the same purpose: determining whether the browser needs to re-download a cached file that has expired."
> — [Prevent unnecessary network requests with the HTTP Cache](https://web.dev/articles/http-cache) (최종 수정 2018-11-05)

**본문 범위**

- 서버가 준 `ETag`를 브라우저가 `If-None-Match`로 돌려보내고, 같으면 서버는 본문 없이 304로 답한다. 바뀌었으면 200과 새 본문이다.
- 304는 바이트를 아끼지만 왕복은 남는다.
- `Last-Modified`도 같은 목적이다.
- 값의 만드는 법은 서버가 정한다. 내용의 해시가 흔하다(본문 4장 재검증 문단의 근거). 브라우저는 값을 해석하지 않는다.

**쓰지 않는다**: 강한·약한 검증자의 세부.

---

## V48 · 파일명 해시와 긴 캐시, HTML의 캐시 — **확인됨**

[Prevent unnecessary network requests with the HTTP Cache](https://web.dev/articles/http-cache) (최종 수정 2018-11-05)

> "Typically, you do this by embedding a fingerprint of the file, or a version number, in its filename—for example, style.x234dff.css."
>
> "When responding to requests for URLs that contain "fingerprint" or versioning information, and whose contents are never meant to change, add Cache-Control: max-age=31536000 to your responses."
>
> "How do you notify browsers to update the "stale" cached copy of the file? You can't, at least not without changing the URL of the resource."

[HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)

> "Cache busting is a technique to make a response cacheable over a long period by changing the URL when the content changes."
>
> "Unlike subresources, main resources cannot be cache busted because their URLs can't be decorated in the same way that subresource URLs can be."
>
> "However, when the user reloads, a revalidation request is sent even though the server knows that the content is immutable."

> "You can also add the immutable property to your Cache-Control header as a further optimization, though it will be ignored in some browsers."
> — [Prevent unnecessary network requests with the HTTP Cache](https://web.dev/articles/http-cache) (최종 수정 2018-11-05)

> "Clients SHOULD NOT issue a conditional request during the response's freshness lifetime (e.g., upon a reload) unless explicitly overridden by the user (e.g., a force reload)."
> — [RFC 8246](https://www.rfc-editor.org/rfc/rfc8246.txt)

[General HTML performance](https://web.dev/learn/performance/general-html-performance)

> "This means that your cached HTML document may become stale following a deployment, as it would contain references to outdated subresources."
>
> "If a page's HTML contents are personalized in some way—such as for an authenticated user—you very likely don't want to cache content at all for a variety of concerns, including security and freshness."

**본문 범위**

- 내용이 바뀌면 파일명이 바뀌게 만들고 그 URL에 1년(`max-age=31536000`)을 준다. 긴 캐시의 문제인 "이미 받아 간 파일을 바꿀 수 없음"을 URL로 푼다.
- `immutable`은 신선한 동안 새로고침에서도 재검증을 생략하라는 표시다. 2018년 web.dev는 일부 브라우저가 무시한다고 적었다. "무시될 수 있다"로 쓴다.
- HTML은 URL을 바꿀 수 없어서 짧게 두거나 재검증한다. HTML을 오래 캐시하면 배포 뒤 옛 파일을 가리킬 수 있다.
- 개인화된 HTML은 캐시하지 않는 쪽이 기본이다.

**쓰지 않는다**: 빌드 도구 이름과 설정. web.dev의 "HTML 5분" 값(정적 HTML 전제다). 쿼리 문자열 버전(`?v=`)의 동작(확인하지 않았다).

---

## V49 · bfcache 보충 (V11) — **확인됨**

[Back/forward cache](https://web.dev/articles/bfcache) (최종 수정 2026-10-16)

> "bfcache is a snapshot of the entire page in memory, including the JavaScript heap, whereas the HTTP cache contains only the responses for previously made requests."
>
> "browsers pause any pending timers or unresolved promises for pages in bfcache"
>
> "Chrome has now deprecated the unload event, so it will no longer fire in Chrome, except on iOS where all browsers use the WebKit rendering engine, and so behave like Safari."
>
> "On desktop, Firefox (and in the past, Chrome) have chosen to make pages ineligible for bfcache if they add an unload listener"
>
> "Pages with an open IndexedDB connection."
>
> "Pages with in-progress fetch() or XMLHttpRequest."
>
> "Chrome (as of 149) and Safari do no block on open WebSockets but other browsers do."
>
> "As a result, directives like Cache-Control: no-cache or Cache-Control: max-age=0 are not taken into account, and no revalidation occurs before the content is displayed to the user."
>
> "Since Cache-Control: no-store restricts a page's eligibility for bfcache, it should only be set on pages that contain sensitive information where caching of any sort is never appropriate."

> "The no-cache directive (or equivalent, such as max-age=0, must-revalidate) does not guarantee revalidation for history navigations — such as those made using the Back button."
> — [HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)

**본문 범위**

- bfcache는 페이지 전체의 메모리 스냅샷이고, HTTP 캐시는 응답만 담는다. 뒤로·앞으로 이동에서 페이지를 그대로 되살린다. 타이머와 프라미스는 멈췄다가 이어 간다.
- V11의 세 원인에 더해 일부 브라우저는 열린 IndexedDB 연결, 진행 중인 요청이 있는 페이지를 넣지 않는다. 표현은 "일부 브라우저"다.
- 대응(2026-11-05 추가, [bfcache](https://web.dev/articles/bfcache)): "You can do this by using rel=\"noopener\" whenever possible", 절 제목 "Close open connections before the user navigates away".
- `unload`는 브라우저마다 다르다. Chrome은 폐기했고, 데스크톱 Firefox는 `unload`가 있으면 넣지 않는다. 어느 쪽이든 쓰지 말고 `pagehide`를 쓴다.
- 복원된 페이지는 재검증 없이 그대로 보인다. 재고나 장바구니처럼 바뀌는 값은 `pageshow`의 `persisted`를 보고 갱신한다.
- `no-store`는 민감한 페이지에만 쓴다.

**쓰지 않는다**: `WebSocket` 조건의 브라우저별 세부. 복원 비율.

---

## V50 · 2~4장의 DevTools 표시 — **확인됨**

[Network features reference](https://developer.chrome.com/docs/devtools/network/reference) (최종 수정 2024-07-16)

> "Protocol. The protocol of the request (for example, h2 for HTTP/2, h3 for HTTP/3, etc)."
>
> "Connection ID. The connection ID of the request in a client session, if any."
>
> "Initial connection. The browser is establishing a connection, including TCP handshakes or retries and negotiating an SSL."
>
> "DNS Lookup. The browser is resolving the request's IP address."
>
> "Content Download. The browser is receiving the response, either directly from the network or from a service worker."
>
> "Early Hints. An HTTP 103 Early Hints response."
>
> "Open the Headers tab and scroll down to General, Response Headers, Request Headers, and, optionally, Early Hints Headers sections."
>
> "Select Settings > Big request rows and then look at the bottom value of the Size column."
>
> "Size. The combined size of the response headers plus the response body, as delivered by the server."

[Use efficient cache lifetimes](https://developer.chrome.com/docs/performance/insights/cache) (2025-10-08)

> "Use the Network panel in Chrome DevTools to verify Cache-Control headers are set as expected. Additionally, the Size column in the Network panel indicates if a request was actually served from cache."

[Test back/forward cache](https://developer.chrome.com/docs/devtools/application/back-forward-cache) (최종 수정 2022-05-04)

> "On your page, open DevTools, then navigate to Application > Background services > Back/forward cache."

[Back/forward cache](https://web.dev/articles/bfcache) (최종 수정 2026-10-16)

> "In DevTools, go to Application -> Back-forward Cache."

**현행 UI 문자열** — DevTools 소스 (devtools-frontend main, 2026-11-05 확인)

[RequestTimingView.ts](https://raw.githubusercontent.com/ChromeDevTools/devtools-frontend/main/front_end/panels/network/RequestTimingView.ts)

> "waitingTtfb: 'Waiting for server response',"
>
> "dnsLookup: 'DNS lookup',"
>
> "contentDownload: 'Content download',"
>
> "initialConnection: 'Initial connection',"
>
> "queueing: 'Queueing',"

[NetworkDataGridNode.ts](https://raw.githubusercontent.com/ChromeDevTools/devtools-frontend/main/front_end/panels/network/NetworkDataGridNode.ts)

> "memoryCache: '(memory cache)',"
>
> "diskCache: '(disk cache)',"

Network reference 문서(2024-07-16)의 `Waiting (TTFB)`, `DNS Lookup`, `Content Download`는 현행 화면의 문자열과 다르다. V12·V39의 `Waiting (TTFB)`도 문서의 이름이다. 화면을 가리킬 때는 소스의 문자열을 쓰고, `Waiting (TTFB)`는 문서의 이름으로 함께 적는다.

캐시에서 온 요청도 표의 줄로 남고, `(memory cache)`·`(disk cache)`는 그 줄의 Size 칸에 적힌다. 그래서 줄 수로 캐시 적중을 판단하지 않는다.

두 문서의 메뉴 이름이 다르다. 2022년 문서와 2026년 문서다. 본문은 Application 패널의 back/forward cache 항목으로 쓴다.

**본문 범위**

- 위 인용의 탭·열·단계 이름. UI 문자열은 영어 원문 그대로 쓴다.
- Protocol, Connection ID 열은 표 머리를 오른쪽 클릭해 켠다(같은 문서의 "Right-click the header of the Requests table").
- Timing 탭의 단계: `Queueing`, `DNS lookup`, `Initial connection`, `Waiting for server response`(문서의 이름 `Waiting (TTFB)`), `Content download`. V7의 인용대로 HTTP/1.x에서 연결 6개가 차면 `Queueing`에 머문다.
- Size 열의 `(disk cache)`·`(memory cache)`로 캐시에서 왔는지 보고, Status의 304로 재검증을 본다. Big request rows의 아래쪽 값이 압축을 푼 크기다.

**쓰지 않는다**: 단축키. 화면 배치. 줄 수로 캐시 적중을 판단하는 것. 캐시 적중 줄의 Status 값(확인하지 않았다).

---

## V51 · include와 응답의 순서 — **확인됨**

[Jakarta Server Pages 4.0](https://jakarta.ee/specifications/pages/4.0/jakarta-server-pages-spec-4.0.html)

> "The include directive is used to substitute text and/or code at JSP page translation-time."
>
> "A <jsp:include …​/> action provides for the inclusion of static and dynamic resources in the same context as the current page."
>
> "Inclusion is into the current value of out."

**본문 범위**

- `<%@ include %>`는 변환 시점에 텍스트를 넣고, `<jsp:include>`는 요청 시점에 현재 `out`으로 넣는다. 둘 다 그 자리에서 응답에 이어진다.
- 브라우저는 JSP의 파일 구조를 모른다. 받는 것은 이어 붙은 HTML이다(읽은 결론).

**쓰지 않는다**: flush 동작(V8에 있다).

---

## V52 · 스크립트의 네 방식 — **확인됨**

[HTML Standard 4.12.1 The script element](https://html.spec.whatwg.org/multipage/scripting.html)

> "For external classic scripts, if the async attribute is present, then the classic script will be fetched in parallel to parsing and evaluated as soon as it is available (potentially before parsing completes)."
>
> "If the async attribute is not present but the defer attribute is present, then the classic script will be fetched in parallel and evaluated when the page has finished parsing."
>
> "If neither attribute is present, then the script is fetched and evaluated immediately, blocking parsing until these are both complete."
>
> "For module scripts, if the async attribute is present, then the module script and all its dependencies will be fetched in parallel to parsing, and the module script will be evaluated as soon as it is available (potentially before parsing completes)."
>
> "Otherwise, the module script and its dependencies will be fetched in parallel to parsing and evaluated when the page has finished parsing."
>
> "(The defer attribute has no effect on module scripts.)"

[HTML Standard 13.2.7 The end](https://html.spec.whatwg.org/multipage/parsing.html): 파싱이 끝나면 "list of scripts that will execute when the document has finished parsing"를 앞에서부터 하나씩 실행하고, 그 뒤에 `DOMContentLoaded`를 보낸다.

[`<script>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script)

> "Scripts with the `defer` attribute will execute in the order in which they appear in the document."
>
> "This attribute must not be used if the `src` attribute is absent (i.e., for inline scripts), in this case it would have no effect."
>
> "Scripts with the `defer` attribute will prevent the `DOMContentLoaded` event from firing until the script has loaded and finished evaluating."
>
> "Unlike classic scripts, module scripts require the use of the CORS protocol for cross-origin fetching."

[Optimize resource loading](https://web.dev/learn/performance/optimize-resource-loading) (최종 수정 2023-11-01)

> "async and defer allow external scripts to load without blocking the HTML parser while scripts (including inline scripts) with type="module" are deferred automatically."
>
> "Additionally, async scripts may execute out-of-order, while defer scripts are executed in the order in which they appear in the markup."
>
> "When using inline JavaScript, the parser is similarly blocked until the inline script is parsed and executed."
>
> "A parser-blocking <script> must also wait for any in-flight render-blocking CSS resources to arrive and be parsed before the browser can execute it."
>
> "scripts loaded by injecting <script> markup into the DOM with JavaScript behave like async scripts."

[Efficiently load third-party JavaScript](https://web.dev/articles/efficiently-load-third-party-javascript) (최종 수정 2019-08-14)

> "It also means they can interrupt DOM building if they finish downloading while the parser is still at work."

**출처 충돌**: [Fetch Priority](https://web.dev/articles/fetch-priority)(2023)는 `defer`가 "runs, in order, after DOMContentLoaded"라고 적는다. 표준의 순서와 MDN, 아래 실측이 모두 반대다. 본문은 표준을 따른다.

**실측** (Chromium 156, 로컬 서버, 2026-11-05). `a.js`는 300ms, `b.js`는 50ms 늦게 답하게 하고 `readyState`와 `.m` 요소 수를 기록했다.

| 방식 | 실행 순서 | 실행 때의 `readyState` | `DOMContentLoaded` |
|---|---|---|---|
| 동기 | a가 head에서 실행, 이때 본문 요소 0개 | `loading` | 맨 뒤 |
| `defer` 둘 | 늦게 오는 a가 먼저, 그다음 b | `interactive` | 둘 뒤 |
| `async` 둘 | 먼저 온 b가 먼저, 그다음 a | `interactive` (파싱이 이미 끝난 경우) | 둘을 기다리지 않음 |
| `type=module` 외부 + 인라인 | 문서 순서 | `interactive` | 둘 뒤 |

**본문 범위**

- 표준의 세 문장과 `type=module`이 기본으로 미뤄진다는 것. `async`를 붙인 모듈은 `async`처럼 돈다.
- `defer`는 문서 순서를 지키고 `DOMContentLoaded` 앞에 돈다. `async`는 순서를 지키지 않고, 파싱 도중에 도착하면 파서를 끊을 수 있다.
- `defer`는 인라인 스크립트에 효과가 없다. 인라인 스크립트는 그 자리에서 파서를 막는다. 앞선 CSS가 받는 중이면 인라인도 기다린다(V18과 같은 규칙).
- 인라인 `type=module`은 미뤄진다.
- 다른 출처의 모듈은 CORS를 쓴다.
- 스크립트로 DOM에 넣은 `<script>`는 `async`처럼 돈다.
- 위 실측은 Chromium 한 버전의 관찰로만 쓴다.

**쓰지 않는다**: 방식별 다운로드 우선순위(실측에서 값은 봤으나 표준이 아니다). `nomodule`. `blocking=render`.

---

## V53 · head의 동기 스크립트는 렌더링도 막는다 — **수정됨**

MDN의 한 문장이 표준·Chrome과 어긋나서 표준을 따른다.

[HTML Standard](https://html.spec.whatwg.org/multipage/scripting.html)

> "A script element el is implicitly potentially render-blocking if el's type is "classic", el is parser-inserted, and el does not have an async or defer attribute."

[HTML Standard 3.1 The Document object](https://html.spec.whatwg.org/multipage/dom.html)

> "A Document document allows adding render-blocking elements if document's content type is "text/html" and the body element of document is null."

[`<script>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script)

> "Scripts are not render-blocking by default; if a `script` element does not include `type="module"`, `async`, or `defer`, then it blocks _parsing_, not _rendering_."

[Optimize resource loading](https://web.dev/learn/performance/optimize-resource-loading) (2023)

> "When loading <script> elements without the defer or async attributes, the browser blocks parsing and rendering until the script is downloaded, parsed, and executed."

**실측** (Chromium 156, 위와 같은 페이지). 라이브 DevTools의 Network 패널 `Render-blocking` 열과 CDP `Network.requestWillBeSent.renderBlockingBehavior`가 일치했다.

| 요청 | 열의 값 |
|---|---|
| head의 CSS | `Blocking` |
| head의 동기 스크립트 | `Blocking` |
| body 안의 동기 스크립트 | `In-body parser blocking` |
| `defer`, `type=module` | `Non-blocking` |
| `async` | `Potentially blocking` |

**본문 범위**

- 표준에서 head의 동기 스크립트는 렌더링을 막을 수 있는 요소이고, body가 생긴 뒤에는 렌더링을 막는 요소가 새로 더해지지 않는다.
- 그래서 body 안의 동기 스크립트는 파서를 막지만, 그 위쪽 내용이 그려지는 것을 표준이 막지는 않는다(읽은 결론).
- 위 표의 값은 Chromium의 표시다.
- `defer`는 head에 두어도 파서를 막지 않고 스캐너가 일찍 찾을 수 있다. 푸터의 스크립트는 파서가 거기 닿기 전에도 스캐너가 찾을 수는 있으나, 문서가 그만큼 도착한 뒤다(V16과 V52에서 읽은 결론).

**쓰지 않는다**: "동기 스크립트는 렌더링을 막지 않는다"는 MDN 문장. 표준의 시간 제한 값(구현이 정한다).

---

## V54 · `preload`, `modulepreload`와 `preconnect`의 구분 — **확인됨**

[rel=preload](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/preload)

> "Even though the name contains the term _load_, it doesn't load and execute the script but only schedules it to be downloaded and cached with a higher priority."
>
> "This example is trivial, as the browser probably discovers the `<link rel="stylesheet">` and `<script>` elements in the same chunk of HTML as the preloads, but the benefits can be seen much more clearly the later resources are discovered and the larger they are."

[Preload critical assets](https://web.dev/articles/preload-critical-assets) (최종 수정 2018-11-05)

> "Preloading is best suited for resources typically discovered late by the browser."
>
> "The browser caches preloaded resources so they are available immediately when needed. (It doesn't execute the scripts or apply the stylesheets.)"
>
> "Resource hints, for example, preconnectand prefetch, are executed as the browser sees fit. The preload, on the other hand, is mandatory for the browser."
>
> "Unused preloads trigger a Console warning in Chrome, approximately 3 seconds after the load event."
>
> "Supplying the as attribute helps the browser set the priority of the prefetched resource according to its type, set the right headers, and determine whether the resource already exists in the cache."

[rel=preload](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/preload)

> "`font` and `fetch` preloading requires the `crossorigin` attribute to be set"

[rel=modulepreload](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/modulepreload)

> "The main difference is that `preload` just downloads the file and stores it in the cache, while `modulepreload` gets the module, parses and compiles it, and puts the results into the module map so that it is ready to execute."

`preconnect`는 V43이다.

**본문 범위**

- `preload`는 주소를 아는 파일을 받아 두라는 지시이고 실행하지 않는다. `preconnect`는 파일이 아니라 출처로의 연결을 미리 시작하라는 힌트다.
- `preload`가 쓸모 있는 곳은 늦게 발견되는 리소스다. 스캐너가 곧 찾을 파일에 붙이면 얻는 것이 적다.
- `as`를 적어야 우선순위와 헤더가 맞는다.
- 쓰이지 않은 `preload`는 Chrome 콘솔에 경고가 뜬다(2018년 문서. 3초 값은 쓰지 않고 "경고"로만 쓴다).
- 모듈은 `modulepreload`가 있다.

**쓰지 않는다**: "1초 개선" 같은 사례 수치.

---

## V55 · JS의 비용: 전송, 파싱·컴파일, 실행 — **확인됨**

[The cost of JavaScript in 2019](https://v8.dev/blog/cost-of-javascript-2019) (2019-06-25)

> "In 2019, the dominant costs of processing scripts are now download and CPU execution time."
>
> "Post-download, script execution time is now a dominant cost."
>
> "Parse & compile costs are no longer as slow as we once thought."
>
> "User interaction can be delayed if the browser's main thread is busy executing JavaScript"
>
> "V8 has reduced the amount of parsing and compilation work on the main thread by an average of 40%"
>
> "Avoid having just a single large bundle; if a bundle exceeds ~50–100 kB, split it up into separate smaller bundles."

[Script evaluation and long tasks](https://web.dev/articles/script-evaluation-and-long-tasks) (최종 수정 2023-05-09)

> "When a script is evaluated, it is first parsed for errors. If the parser doesn't find errors, the script is then compiled into bytecode, and then can continue onto execution."
>
> "just because a page has rendered doesn't mean that the page has finished loading."
>
> "Each <script> element kicks off a task to evaluate the requested script so it can be parsed, compiled, and executed. This is the case for Chromium-based browsers, Safari, and Firefox."
>
> "a limit of 100 kilobytes per individual script is a good target."
>
> "As devices vary in their capability, it's very difficult to define a set limit for how large individual scripts should be."
>
> "Chromium-based browsers will execute all loaded scripts with the defer attribute in the same task as the DOMContentLoaded event."
>
> "While this minimizes overall layout work, the cost is the increased likelihood of a longer task, which may cause other performance problems."
>
> "Larger scripts will compress better, but are more likely to involve more expensive script evaluation work in fewer tasks"

같은 글이 `Evaluate Script`라고 적는 막대는 현행 화면의 문자열로 `Evaluate script`다(V67).

**본문 범위**

- 스크립트 비용은 받기, 파싱·컴파일, 실행으로 나뉜다. 2019년 V8 팀은 받기와 실행이 지배적이라고 적었고, 파싱·컴파일은 상당 부분 메인 스레드 밖으로 옮겨졌다. 연도를 쓴다.
- `<script>` 하나가 평가 태스크 하나를 만드는 경향이 있어서, 큰 번들 하나는 긴 태스크가 되기 쉽다. 나누면 태스크 사이에 다른 일이 낄 수 있다.
- 스크립트 하나의 목표치는 2023년 글의 100KB, 2019년 글의 50~100KB다. 상한이 아니라 출처가 든 목표로 쓴다. 압축 효율과 맞바꾼다.
- 2023년 글 기준으로 Chromium은 `defer` 스크립트를 `DOMContentLoaded`와 같은 태스크에서 돌린다. 그래서 `defer`는 파서는 풀어도 긴 태스크를 없애지는 않는다.

**쓰지 않는다**: "10~30%", "40%" 같은 2019년 비율. 사이트별 사례. 2023년 이후 Chromium의 `defer` 태스크 변경 여부(확인하지 못했다. 연도를 붙여서만 쓴다).

---

## V56 · 코드 분할과 사용하지 않는 코드 — **확인됨**

[Code-split JavaScript](https://web.dev/learn/performance/code-split-javascript) (최종 수정 2023-12-04)

> "Code splitting can be done by using the dynamic import() syntax."
>
> "using the coverage tool in Chrome DevTools to identify exactly which parts of a page's JavaScript go unused during page load."

[Reduce JavaScript payloads with code splitting](https://web.dev/articles/reduce-javascript-payloads-with-code-splitting) (최종 수정 2018-11-05)

> "Code splitting is a technique that seeks to minimize startup time. When we ship less JavaScript at startup, we can get applications to be interactive faster by minimizing main thread work during this critical period."

[Optimize resource loading](https://web.dev/learn/performance/optimize-resource-loading) (2023)

> "Dynamically-loaded scripts in the form of <script> element markup injected into the DOM using JavaScript or modules loaded using dynamic import()."

위 문장은 스캐너가 찾지 못하는 것의 목록이다.

[Coverage panel](https://developer.chrome.com/docs/devtools/coverage) (최종 수정 2026-04-13)

> "The Coverage panel lets you record your page and view a report of the total used and unused bytes of CSS and Javascript resources, and track the code in the Sources panel."

**본문 범위**

- 동적 `import()`로 첫 화면에 필요 없는 코드를 나중에 받는다. 그 코드는 처음 쓸 때 받는 시간이 생긴다(읽은 결론). 스캐너는 동적 `import()`를 찾지 못한다.
- Coverage는 그 기록 구간에 실행되지 않은 바이트를 보여 준다. 화면 문자열이 "haven't (yet) been executed"이므로 "지금까지 안 쓴 코드"로 쓰고 "죽은 코드"로 쓰지 않는다(V67).

**쓰지 않는다**: 번들러 설정. 프레임워크별 분할 방법.

---

## V57 · 긴 태스크 쪼개기와 `scheduler.yield` — **확인됨**

지원 판정은 V5다. Chrome·Edge 129, Firefox 142, Safari 미지원.

[Optimize long tasks](https://web.dev/articles/optimize-long-tasks) (최종 수정 2024-12-19)

> "This postpones execution of the callback into a separate task, even if you specify a timeout of 0."
>
> "when you yield to the main thread by deferring code to run in a subsequent task using setTimeout, that task gets added to the end of the queue. If there are other tasks waiting, they will run before your deferred code."
>
> "The execution of the rest of the function—called the continuation of the function—will be scheduled to run in a new event-loop task."
>
> "scheduler.yield() is not yet supported in all browsers, so a fallback is needed."
>
> "Make sure to to check for both the global scheduler and that it has a yield method on it."
>
> "While browsers without scheduler.yield() support won't get the prioritized continuation, they will still yield for the browser to stay responsive."
>
> "A common deadline is 50 milliseconds to try to keep tasks from becoming long tasks, but it can be adjusted as a tradeoff between responsiveness and"

[Use scheduler.yield() to break up long tasks](https://developer.chrome.com/blog/use-scheduler-yield) (2025-03-06)

> "The specific benefit of scheduler.yield is that the continuation after the yield is scheduled to run before running any other similar tasks that have been queued up by the page."
>
> "Functions like setTimeout or scheduler.postTask can also be used to break up tasks, but those continuations typically run after any already-queued new tasks"

같은 글의 "only available in Chromium-based browsers"는 V5의 Firefox 142로 낡았다. 쓰지 않는다.

web.dev는 `setTimeout` 중첩의 최소 지연을 5ms로 적고, 11장(V36)은 표준의 4ms를 쓴다. 본문은 숫자를 쓰지 않고 11장으로 링크한다.

**본문 범위**

- 함수를 나눠도 한 호출 안이면 태스크는 하나다(V26과 위 글의 `saveSettings` 예에서 읽은 결론).
- `setTimeout(fn, 0)`은 새 태스크로 넘기고, 이어지는 코드는 큐 맨 뒤에 선다. `scheduler.yield()`는 이어지는 코드가 같은 급의 다른 태스크보다 먼저 돈다.
- 폴백은 `globalThis.scheduler?.yield`를 확인하고 없으면 `setTimeout`을 프라미스로 감싼다. 폴백에는 우선 처리가 없다.
- 양보는 매번이 아니라 마감 시간이 지났을 때 할 수 있다. 50ms는 흔한 값이고 조정할 수 있다. 본문 예제의 40ms는 마감을 넘긴 뒤에 양보하는 코드라서 Long Task 기준 아래로 잡은 예시값이다.
- `await`로 이미 풀린 프라미스를 기다리는 것은 양보가 아니다(V26).

**쓰지 않는다**: `isInputPending`. `postTask` 우선순위 세부.

---

## V58 · 디바운스, 스로틀과 이벤트의 빈도 — **수정됨**

"스크롤 이벤트는 픽셀마다 온다"는 말은 표준과 다르다. 설계의 장 제목은 프레임 수로 읽으면 성립한다.

[Debounce](https://developer.mozilla.org/en-US/docs/Glossary/Debounce)

> "The key difference is that throttling enforces limits on continuous operations, while debouncing waits for invocations to stop for a specific time to consolidate many noisy invocations into one single invocation."

[Throttle](https://developer.mozilla.org/en-US/docs/Glossary/Throttle)

> "throttling ensures that the operation is still performed at a certain maximum rate, while debouncing waits indefinitely until the invocations stop for a certain amount of time."
>
> "The `scroll` event may fire as often as every pixel scrolled"

[CSSOM View](https://drafts.csswg.org/cssom-view/)

> "If (doc, "scroll") is already in doc's pending scroll events, abort these steps."

같은 문서의 pending scroll events는 렌더링 갱신의 scroll steps에서 비워진다. 렌더링 갱신의 순서는 V27이다.

[Document: scroll event](https://developer.mozilla.org/en-US/docs/Web/API/Document/scroll_event)

> "Note that you may see code that throttles the `scroll` event handler using"
>
> "This is _useless_ because animation frame callbacks are fired at the same rate as `scroll` event handlers."

[Aligned input events](https://developer.chrome.com/blog/aligning-input-events) (최종 수정 2017-06-22)

> "Starting in Chrome 60, the input pipeline will delay dispatching continuous events"
>
> "any discrete event (such as keydown, keyup, mouseup, mousedown, touchstart, touchend) that occurs will be dispatched right away along with any pending events, preserving the relative ordering."

같은 글의 연속 이벤트는 `wheel`, `mousewheel`, `touchmove`, `pointermove`, `mousemove`이고 rAF 콜백 바로 앞에 보낸다.

[Debounce your input handlers](https://web.dev/articles/debounce-your-input-handlers) (최종 수정 2015-03-20)

> "Debounce your handlers; store event values and deal with style changes in the next requestAnimationFrame callback."

이 글이 "debounce"라 부르는 것은 MDN의 뜻과 다르다. 값을 저장하고 화면 변경을 다음 프레임에 몰아서 하는 일이다. 본문은 "rAF로 묶기"로 쓴다.

**실측** (Chromium 156, 2026-11-05). 휠 입력 60회 동안 `scroll` 이벤트 60회, rAF 79회, rAF 사이의 `scroll`은 최대 1회.

**본문 범위**

- 디바운스는 호출이 멈춘 뒤 한 번, 스로틀은 계속되는 동안 정해진 최대 빈도로 돈다. 보통 디바운스는 끝에서, 스로틀은 앞에서 돈다. 구현에 따라 다르다.
- 표준에서 `scroll`은 렌더링 갱신마다 대상당 한 번까지다. 60Hz로 1초 스크롤하면 계산상 최대 60번이다(읽은 결론).
- `scroll` 호출 횟수를 rAF로 줄일 수는 없다. 줄이려면 시간으로 재는 스로틀이다.
- rAF로 묶기의 쓸모는 횟수가 아니라, 핸들러를 가볍게 하고 화면 변경을 프레임의 한 자리로 모으는 데 있다. 2015년 글이다. 연속 이벤트는 Chrome 60부터 rAF 앞으로 정렬되었다(2017년 글).
- 클릭과 키 입력 같은 이산 이벤트는 바로 온다.

**쓰지 않는다**: "픽셀마다" 문장. 대기 시간 몇 ms가 적당한지(출처가 없다).

---

## V59 · passive 리스너 — **확인됨**

[EventTarget: addEventListener()](https://developer.mozilla.org/en-US/docs/Web/API/EventTarget/addEventListener)

> "By setting the `passive` option to `true`, an event listener declares that it will not cancel the default action, so the browser can start the default action immediately, without waiting for the listener to finish."
>
> "If the listener does then call"

앞 문장의 뒤는 `preventDefault()`이고 "this will have no effect"다. 기본값 항목은 이렇다.

> "If a passive listener calls `preventDefault()`, nothing will happen and a console warning may be generated."
>
> "You don't need to worry about the value of `passive` for the basic"

[DOM Standard](https://dom.spec.whatwg.org/): default passive value는 `touchstart`, `touchmove`, `wheel`, `mousewheel`이면서 대상이 Window, 문서, 문서 요소, body일 때 true다.

[Inside look at modern web browser (part 4)](https://developer.chrome.com/blog/inside-browser-part4) (2018)

> "A common event handling pattern in web development is event delegation."
>
> "now the entire page is marked as a non-fast scrollable region."
>
> "the compositor thread has to communicate with the main thread and wait for it every time an input event comes in."

[Use passive listeners to improve scrolling performance](https://developer.chrome.com/docs/lighthouse/best-practices/uses-passive-event-listeners) (최종 수정 2019-05-02)

> "Passive event listeners solve this problem by letting you indicate that an event listener will never prevent scrolling."

**본문 범위**

- `touchstart`·`touchmove`·`wheel` 리스너는 `preventDefault`를 부를 수 있어서 브라우저가 기다릴 수 있다. `passive: true`는 그 약속이다.
- 위 네 이벤트는 window, document, documentElement, body에서 기본값이 true다. 다른 요소에서는 기본값이 false다.
- passive 안의 `preventDefault()`는 효과가 없고 콘솔 경고가 날 수 있다. 막아야 하는 코드는 `passive: false`로 적는다.
- `scroll` 이벤트에는 해당하지 않는다.
- 이벤트 위임으로 body에 passive 아닌 터치 리스너를 달면 페이지 전체가 기다리는 영역이 될 수 있다(2018년 Chrome 글. 기본값 변경 전 문맥이므로 `passive: false`로 명시한 경우로 쓴다).

**쓰지 않는다**: 지원 버전.

---

## V60 · 이벤트 위임 — **확인됨**

[Event bubbling](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Event_bubbling)

> "when we want some code to run when the user interacts with any one of a large number of child elements, we set the event listener on their parent and have events that happen on them bubble up to their parent rather than having to set the event listener on every child individually."

**본문 범위**

- 부모에 리스너 하나를 달고 `event.target`으로 대상을 가린다.
- 리스너 수가 줄고, 나중에 추가된 행에 다시 달 일이 없다(읽은 결론. 코드의 성질이고 측정값은 없다).

**쓰지 않는다**: "위임이 몇 배 빠르다". 메모리 절감 수치.

---

## V61 · `IntersectionObserver` — **확인됨**

[Intersection Observer API](https://developer.mozilla.org/en-US/docs/Web/API/Intersection_Observer_API)

> "The Intersection Observer API provides a way to asynchronously observe changes in the intersection of a target element with an ancestor element or with a top-level document's"
>
> "Since all this code runs on the main thread, even one of these can cause performance problems."
>
> "Be aware that your callback is executed on the main thread. It should operate as quickly as possible"

같은 글의 쓰임새 목록에 스크롤에 따른 지연 로드, 무한 스크롤, 광고 노출 보고가 있고, 옛 방식의 예로 이벤트 핸들러와 `getBoundingClientRect()` 반복이 있다.

**본문 범위**

- 스크롤 핸들러에서 `getBoundingClientRect()`를 반복하던 교차 판정을 대신한다. 콜백은 임계값을 넘을 때 돈다.
- 콜백은 메인 스레드에서 도니 가볍게 쓴다.
- `rootMargin`으로 미리 시작할 수 있다.
- 임계값을 넘을 때만 오므로, 스크롤 진행률처럼 매 프레임의 값이 필요한 코드는 대신하지 못한다(읽은 결론).

**쓰지 않는다**: `trackVisibility`, `delay`(실험적이다).

---

## V62 · `document.write` — **확인됨**

[HTML Standard 8.4.3 document.write()](https://html.spec.whatwg.org/multipage/dynamic-markup-insertion.html)

> "User agents are explicitly allowed to avoid executing script elements inserted via this method."
>
> "the exact behavior of this method can in some cases be dependent on network latency, which can lead to failures that are very hard to debug."
>
> "For all these reasons, use of this method is strongly discouraged."

[Document: write()](https://developer.mozilla.org/en-US/docs/Web/API/Document/write)

> "calling `document.write()` on a closed (loaded) document (without first calling"

뒤따르는 말은 `document.open()`이 자동으로 불려 문서를 지운다는 것이다.

> "A call to `document.write()` from an asynchronously-loaded external script was ignored"

위 문자열의 앞 문장: `defer`나 `async` 스크립트 안의 `document.write()`는 무시된다.

[Intervening against document.write()](https://developer.chrome.com/blog/removing-document-write) (2016-08-29)

> "Whenever the parser encounters a script it has to stop and execute it before it can continue parsing the HTML. If the script dynamically injects another script, the parser is forced to wait even longer for the resource to download"
>
> "The user is on a slow connection, specifically when the user is on 2G."
>
> "Fortunately, most third parties provide asynchronous loading alternatives"

**본문 범위**

- `document.write`로 넣은 동기 스크립트는 파서를 또 세운다. 표준은 쓰지 말라고 하고, 브라우저가 실행을 건너뛰어도 된다고 한다.
- Chrome의 개입은 2016년 글의 조건(2G, 최상위 문서, 다른 사이트의 파서 차단 스크립트 등)을 연도와 함께 쓴다.
- `defer`·`async` 스크립트 안의 `document.write`는 무시된다. 그래서 그런 태그에 `async`만 붙이면 내용이 안 나올 수 있다(읽은 결론).
- 로드가 끝난 문서에서 부르면 문서가 지워진다.
- 대다수 서드파티에 비동기 방식이 있다는 것은 2016년 글의 말로 쓴다.

**쓰지 않는다**: 2016년 글의 비율과 초 수치.

---

## V63 · 서드파티의 비용과 태그 관리자 — **확인됨**

[Third-party JavaScript performance](https://web.dev/articles/third-party-javascript) (최종 수정 2019-08-13)

> "Any significant amount of JavaScript can slow down performance. But because third-party JavaScript is usually outside your control, it can bring additional issues."
>
> "If it's done synchronously in the critical rendering path it delays parsing of the rest of the document."
>
> "If a third party has server issues and fails to deliver a resource, rendering is blocked until the request times out, which can be anywhere from 10 to 80 seconds."

[Best practices for tags and tag managers](https://web.dev/articles/tag-best-practices) (최종 수정 2022-08-24)

> "Tags are snippets of third-party code that are inserted into a site, typically with a tag manager."
>
> "Tags are typically owned by marketing departments and added with tag"
>
> "Bandwidth can be spent downloading the tag manager JavaScript for your sites, or the subsequent calls this makes."
>
> "CPU time on the main thread can be spent evaluating and executing JavaScript contained within the tag manager and the tags."
>
> "Using a tag manager to load these resources typically delays their delivery."
>
> "In addition, some users block tag managers."
>
> "most tools attribute the performance impact of a Custom HTML tag to the tag manager that injected it"
>
> "If a visible page element is inserted into the DOM after the surrounding area has already been rendered, it can cause a layout shift."
>
> "single tag may be negligible"

[Best practices for cookie notices](https://web.dev/articles/cookie-notice-best-practices) (최종 수정 2024-06-13)

> "it obscures the script from the browser's lookahead parser"

**본문 범위**

- 서드파티의 비용은 일반 JS 비용에 더해, 새 연결과 추가 요청, 우리가 고칠 수 없다는 점이 있다.
- 동기로 넣으면 문서 파싱이 늦어진다. 서드파티 서버가 답하지 않으면 시간 초과까지 렌더링이 막힐 수 있다. 10~80초는 2019년 글의 값으로 쓴다.
- 스크립트가 스크립트를 넣으면 뒤쪽 요청은 앞쪽이 돈 뒤에야 나가고 스캐너가 보지 못한다(V16, 위 2024년 글).
- 태그는 대개 태그 관리자로 넣고 마케팅 조직이 소유하는 경우가 많다. 태그 관리자는 대역폭과 메인 스레드를 쓴다.
- 쿠키 알림, 대표 이미지, 사이트 기능을 태그 관리자로 넣으면 늦어진다. 태그 관리자를 막는 사용자도 있다.
- 도구는 Custom HTML 태그의 비용을 그 태그가 아니라 태그 관리자 몫으로 표시한다.
- 늦게 끼워 넣은 보이는 요소는 레이아웃 이동을 만들 수 있다.

**쓰지 않는다**: 제품 설정. 사례의 몇 % 수치. 트리거별 권고의 세부.

---

## V64 · 지연 로드, 슬롯 자리 예약, 측정 누락 — **확인됨**

[Efficiently load third-party JavaScript](https://web.dev/articles/efficiently-load-third-party-javascript) (2019)

> "you should always load third-party scripts asynchronously unless the script has to run before the page can be rendered."
>
> "One effective approach is to lazy-load third-party content after the main page content loads. Ads are a good candidate for this approach."
>
> "Analytics scripts are usually loaded early so you don't miss any valuable analytics data."
>
> "If JavaScript fails to load, perhaps because of flaky network conditions, your resources don't load at all."

[Optimize Cumulative Layout Shift](https://web.dev/articles/optimize-cls) (최종 수정 2025-02-07)

> "Ads are one of the largest contributors to layout shifts on the web."
>
> "One approach is to add a min-height CSS rule to reserve space or—for responsive content such as ads, for example—use the aspect-ratio CSS property"
>
> "For content that may not have a fixed height, like ads, you might not be able to reserve the exact amount of space needed to eliminate the layout shift entirely."
>
> "If a smaller ad is served, a publisher can style a larger container to avoid layout shifts, or choose the most likely size for the ad slot based on historical data."
>
> "The downside to this approach is that it increases the amount of blank space on the page."

[Best practices for cookie notices](https://web.dev/articles/cookie-notice-best-practices) (2024)

> "In the event that a user declines usage of cookies these tools cannot capture performance data."
>
> "Cookie notices can often be a cause for high INP as they typically add a lot of third-party scripts when accepted."
>
> "Cookie notice scripts should be loaded "directly" by placing the script tag in the HTML of the main document"

**본문 범위**

- 서드파티는 필요하지 않은 한 비동기로 넣는다. 광고 같은 내용은 본문 뒤로 미룰 수 있다. 미루면 그만큼 뒤에 온다.
- 측정 스크립트는 누락을 줄이려고 일찍 넣는 경우가 많다. 늦추면 일찍 떠난 사용자의 데이터가 빠질 수 있다(읽은 결론). 광고도 늦으면 그 전에 나간 사용자에게는 뜨지 않는다(읽은 결론).
- 동의를 받기 전에 돌 수 없는 태그가 있고, 동의를 거절하면 쿠키에 기대는 측정 도구는 데이터를 못 얻는다. 동의 수락이 태그를 한꺼번에 넣어 INP를 키울 수 있다.
- 동의 처리 스크립트는 태그 관리자가 아니라 문서에 직접 넣으라는 것이 web.dev의 권고다.
- 어떤 태그를 늦출지는 코드만으로 정할 수 없고 기획·마케팅과 정할 일이다(읽은 결론. 이 문서의 입장이다).
- 슬롯은 `min-height`나 `aspect-ratio`로 예약한다. 광고 크기가 달라지면 이동을 완전히 없애지 못할 수 있고, 큰 칸이나 흔한 크기로 잡으면 빈 공간이 대가다.

**쓰지 않는다**: 법률 판단. 어떤 태그가 동의를 받아야 하는지. 사례의 200% 수치.

---

## V65 · 파사드 — **확인됨**

[Lazy load third-party resources with facades](https://developer.chrome.com/docs/lighthouse/performance/third-party-facades) (최종 수정 2020-12-01)

> "A facade is a static element that looks similar to the embedded third-party, but is not functional and therefore much less taxing on the page load."
>
> "On load: Add facade to the page."
>
> "On mouseover: The facade preconnects to third-party resources."
>
> "On click: The facade replaces itself with the third-party product."
>
> "In general, video embeds, social button widgets, and chat widgets can all employ the facade pattern."
>
> "There are trade-offs when lazy loading third-parties with facades, as they don't have the full range of functionality of the actual embeds."
>
> "This audit has been removed as of Lighthouse 13."

**본문 범위**

- 파사드는 겉모양만 같은 정적 요소다. 로드 때 파사드만 놓고, 마우스를 올리면 연결을 미리 시작하고, 클릭하면 진짜로 바꾼다.
- 영상, 소셜 버튼, 채팅 위젯에 쓴다.
- 대가: 실제 기능이 다 없다. 예로 새 메시지 표시, 자동 재생.
- 이 Lighthouse 진단은 Lighthouse 13에서 없어졌다. 점검 순서에 넣지 않는다.

**쓰지 않는다**: 파사드 라이브러리 이름.

---

## V66 · iframe과 worker 격리의 범위 — **확인됨**

[Lazy load images and iframe elements](https://web.dev/learn/performance/lazy-load-images-and-iframe-elements) (최종 수정 2023-11-01)

> "While <iframe> elements can be run in a separate process, it's not uncommon for them to share a process with other threads, which can create conditions where pages become less responsive to user input."

[`<iframe>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/iframe)

> "Because each browsing context is a complete document environment, every `<iframe>` in a page requires increased memory and other computing resources."
>
> "it is **strongly discouraged** to use both `allow-scripts` and `allow-same-origin`, as that lets the embedded document remove the `sandbox` attribute"

[HTML Standard 4.8.5 The iframe element](https://html.spec.whatwg.org/multipage/iframe-embed-object.html)

> "When the attribute is set, the content is treated as being from a unique opaque origin, forms, scripts, and various potentially annoying APIs are disabled"

[Using Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers)

> "you can't directly manipulate the DOM from inside a worker"
>
> "The data is copied rather than shared."

[Optimize Cumulative Layout Shift](https://web.dev/articles/optimize-cls) (2025)

> "CLS that happens in iframes is not measurable from Web APIs but is visible to the user, and is therefore included in CrUX."

[Long Animation Frames API](https://developer.chrome.com/docs/web-platform/long-animation-frames) (최종 수정 2024-10-14)

> "Cross-origin iframes, web workers, service workers, and extension code running in an isolated world won't have script attribution in long animation frames, even if they impact the duration of one."

**본문 범위**

- `sandbox`를 건 iframe의 내용은 고유한 불투명 출처로 취급되고 스크립트, 폼 등이 꺼진다. 토큰으로 일부를 다시 켠다. 그러나 iframe은 별도 프로세스가 보장되지 않아 응답성 문제는 남을 수 있고, iframe마다 메모리가 든다.
- 같은 출처 문서에 `allow-scripts`와 `allow-same-origin`을 함께 주면 샌드박스가 무의미해진다.
- worker는 메인 스레드 밖에서 돌지만 DOM을 직접 만지지 못한다. 메시지는 복사된다. 페이지 DOM을 읽고 쓰는 태그를 그대로 옮길 수 없다(읽은 결론).
- iframe 안의 CLS는 웹 API로 잴 수 없지만 CrUX에는 들어간다. 다른 출처 iframe의 스크립트는 LoAF의 스크립트 귀속에 나오지 않는다. 격리가 측정을 어렵게 하는 쪽이다.

**쓰지 않는다**: Site Isolation의 플랫폼별 조건(확인하지 않았다). 태그를 worker로 옮기는 라이브러리.

---

## V67 · 12~15장의 DevTools 표시 — **확인됨**

화면 문자열은 devtools-frontend main에서 읽었고(2026-11-05), 아래 표의 "라이브" 표시는 Chromium 156의 `/devtools/inspector.html`을 Playwright로 몰아 패널에서 직접 본 것이다.

| 위치 | 문자열 | 소스 | 라이브 |
|---|---|---|---|
| Network 표 머리 메뉴 | `Render-blocking`, `Initiator`, `Priority`, `Domain` | NetworkLogViewColumns.ts | 예 |
| `Render-blocking` 열의 값 | `Blocking`, `In-body parser blocking`, `Non-blocking`, `Potentially blocking` | NetworkDataGridNode.ts | 예 |
| 명령 메뉴 | `Show Coverage`, `Start instrumenting coverage and reload page` | coverage-meta.ts | 예 |
| Coverage 표 | `URL`, `Type`, `Total bytes`, `Unused bytes`, 아래 줄 `… used so far, … unused` | CoverageListView.ts, CoverageView.ts | 예 |
| Coverage 도구 모음 | `Per function`, `Per block` | CoverageView.ts | 예(`Per function`) |
| Performance Main | `Evaluate script`, `Compile script`, `Parse HTML`, `Event: scroll` 꼴 | Styles.ts, TimelineUIUtils.ts | 추적의 이벤트 `EvaluateScript`, `v8.compile`, `ParseHTML`, `EventDispatch`로 확인 |
| Insights | `Render-blocking requests`, `3rd parties`, `Network dependency tree` | RenderBlocking.ts, ThirdParties.ts, NetworkDependencyTree.ts | 예(`3rd parties`, `Network dependency tree`) |
| Insights | `Legacy JavaScript`, `Duplicated JavaScript` | LegacyJavaScript.ts, DuplicatedJavaScript.ts | 조건부라 보지 못함 |
| Summary 탭 | `1st / 3rd party`, `Transfer size`, `Main thread time` | ThirdPartyTreeView.ts | 예(표 머리 앞부분) |
| Performance 설정 | `Dim 3rd parties` | timeline-meta.ts | 아니요 |
| Rendering | `Layout shift regions`, `Scrolling performance issues` | RenderingOptions.ts | 예. 아래 관찰 참고 |
| Rendering 또는 Application의 Ads | `Highlight ads` | RenderingOptions.ts | 조건부. Chromium 156 패널에 있었으나 호스트 플래그에 달려 있다. 아래 참고 |
| Elements 곁 패널 | `Event Listeners`, 리스너 줄을 펼치면 `passive: true` | elements-meta.ts, EventListenersView.ts | 예. 소스의 `Passive` 문구는 접힌 줄에 보이지 않았다. 모든 줄에 `Toggle passive` 버튼이 있어 값 표시로 쓸 수 없다 |
| 서랍 | `Request conditions`(명령 `Show request conditions`), `Add rule`, `Enable blocking and throttling`, 규칙의 `Block` | network-meta.ts, RequestConditionsDrawer.ts | 예. 규칙을 넣고 켠 뒤 다시 읽자 그 요청의 Status가 `(blocked:devtools)`로 나왔다 |

> "Highlights elements (teal) that can slow down scrolling, including touch & wheel event handlers and other main-thread scrolling situa"
>
> "{PH1} bytes ({PH2}) belong to functions that haven't (yet) been executed"

두 줄은 소스의 설명 문자열이다.

`Scrolling performance issues` 관찰(Chromium 156): 요소에 `passive: false` `touchmove`를 달면 그 요소에 표시가 덮이고 왼쪽 위에 `touch event listener: NONE`이 뜬다. `passive: true`로 바꾼 같은 페이지에서는 표시가 없다. passive `wheel`에도 표시가 없다. 설명 문자열은 teal이라 하나 화면의 색은 노란빛이었다. 본문은 색을 쓰지 않는다.

`Highlight ads`의 조건: RenderingOptions.ts는 `hostConfig.devToolsAdsPanel`이 꺼져 있을 때만 이 체크박스를 넣는다. 플래그가 켜진 환경에서는 Rendering 탭에 없고 Application 아래 Ads 패널에 있다. 이동 커밋은 2026-07-16, 문구 갱신 커밋은 2026-09-28이다(리뷰가 확인한 날짜). 라이브 확인은 플래그가 꺼진 한 환경의 관찰이라 이 조건을 가리지 못한다. Ads 패널의 화면은 보지 못했다.

> "The 'Highlight ads' setting now lives in the Ads panel under Application."

문서의 이름이 다른 것: [Rendering performance 문서](https://developer.chrome.com/docs/devtools/rendering/performance)(2022)는 `Layout Shift Regions`, `Scrolling Performance Issues`로 적고, [Performance reference](https://developer.chrome.com/docs/devtools/performance/reference)(2025)는 Dim 3rd parties를 도구 모음 체크박스로 적는다. web.dev는 `Evaluate Script`로 적는다. 화면을 가리킬 때는 소스의 문자열을 쓴다. 문서의 요청 차단은 "network request blocking"이고 현행 이름은 `Request conditions`다.

[Third parties 인사이트](https://developer.chrome.com/docs/performance/insights/third-parties) (2025-10-08)

> "This insight always passes, but will still show for informational purposes if any third-party requests are detected."

[Render-blocking requests 인사이트](https://developer.chrome.com/docs/performance/insights/render-blocking) (2025-10-08)

> "This insight highlights requests that prevented the first paint of the page."

**본문 범위**

- 위 표의 문자열. 영어 원문 그대로 쓴다.
- `3rd parties` 인사이트는 합격·실패가 아니라 정보로 나온다. 서드파티 요청이 없으면 나오지 않는다.
- `Render-blocking` 열은 표 머리를 오른쪽 클릭해 켠다.
- `Legacy JavaScript`, `Duplicated JavaScript`는 문제가 있을 때 목록에 오른다. 문제가 없는 인사이트는 `Passed insights ({PH1})` 아래에 접힌다(SidebarSingleInsightSet.ts).
- `Event Listeners`에서 passive 여부는 줄을 펼쳐 값으로 본다.
- `Request conditions`로 막은 요청은 Network의 Status에 `(blocked:devtools)`로 나온다.

**쓰지 않는다**: 단축키. 화면 배치. Lighthouse의 파사드 진단. 표시의 색. `Highlight ads`(위치가 호스트 플래그에 달려 있다). 라이브에서 못 본 항목을 "보인다"고 단정하는 것. 그런 항목은 "있으면 봅니다"로 쓴다.

---

## V68 · `srcset`·`sizes`·DPR의 선택 규칙 — **확인됨**

**표준**: [HTML Standard: Images](https://html.spec.whatwg.org/multipage/images.html) (2026-11-05 내려받음)

> "In an implementation-defined manner, choose one image source from sourceSet."

> "It can then choose any of the given resources depending on the user's screen's pixel density, zoom level, and possibly other factors such as the user's network conditions."

> "In new user agents, the src attribute is ignored when the srcset attribute uses w descriptors."

> "replace the width descriptor with a pixel density descriptor with a value of the width descriptor value divided by source size"

> "The zoom level and the screen pixel density (the previous point) can both affect the number of physical screen pixels per CSS pixel."

`sizes` 파싱은 조건이 맞는 첫 항목의 크기를 돌려주고, 없으면 "Return 100vw."로 끝난다.

**DPR**: [Window.devicePixelRatio](https://developer.mozilla.org/en-US/docs/Web/API/Window/devicePixelRatio) (2026-08-21)

> "returns the ratio of the resolution in physical pixels to the resolution in CSS pixels for the current display device."

> "Page zooming affects the value of devicePixelRatio."

**`sizes`**: [img](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/img) (2026-09-11), [Responsive images](https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Responsive_images) (2025-11-06)

> "If the sizes attribute is not provided, it has a default value of 100vw (the viewport width)."

> "The browser ignores everything after the first matching condition, so be careful how you order the media conditions."

> "However, you cannot use a percentage as the slot width."

> "When the browser starts to load a page, it starts to download (preload) any images before the main parser has started to load and interpret the page's CSS and JavaScript."

> "For Chrome, you may also want to disable cache to prevent it from picking already downloaded images."

**예**: [Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)

> "the image is displayed at 320 CSS pixels x 3 DPR = 960 device pixels."

MDN 튜토리얼의 "the first image that is bigger than the chosen slot size"는 DPR을 뺀 단순한 설명이고, 표준의 규칙이 아니다.

**직접 확인 (Chromium 156.0.8078.4, 헤드리스, 2026-11-05)**: `currentSrc`를 읽었다. 캐시는 `no-store`다.

| 후보 (`sizes`) | 조건 | 고른 후보 |
|---|---|---|
| 400w, 750w, 1200w (`400px`) | DPR 1 | 400w |
| 같음 | DPR 1.5 | 750w |
| 같음 | DPR 2 | 1200w (750w는 필요한 800px에 모자란다) |
| 400w, 800w, 1200w (`400px`) | DPR 2 | 800w |
| 같음 | DPR 3 | 1200w |
| 400w, 700w, 1600w (`100vw`) | 폭 360, DPR 2 | 1600w |
| 300w, 500w (`400px`) | DPR 2 | 500w (덮는 후보가 없어 가장 큰 후보) |

이 조합에서는 "필요한 폭을 덮는 후보 중 가장 작은 것, 없으면 가장 큰 것"과 일치했다. 이 일치는 관찰이지 보장이 아니다.

**본문 범위**

- 필요한 이미지 폭은 슬롯의 CSS 폭 × DPR로 계산한다. 예: 400 × 2 = 800.
- DPR은 물리 픽셀과 CSS 픽셀의 비율이고, 페이지 확대에 따라 바뀐다.
- `w` 서술자는 이미지의 폭이고, 브라우저는 그 값을 `sizes`로 나눠 밀도를 얻는다. `w`를 쓰면 `src`는 후보가 아니다. `src`는 옛 브라우저를 위한 값이다.
- `sizes`는 조건이 맞는 첫 항목을 쓴다. 없으면 100vw로 본다. 퍼센트는 쓸 수 없다.
- 브라우저는 CSS를 읽기 전에 이미지를 받기 시작하므로 슬롯 폭을 HTML로 알려 주는 것이다. (읽은 결론: `sizes`가 실제 슬롯과 다르면 그 값대로 고른다. "그럴 수 있다"로 쓴다.)
- 후보를 고르는 방법은 표준이 구현에 맡겼고 네트워크 상태 같은 다른 요인을 볼 수 있다. D11의 규칙은 단순화다.
- Chromium 156에서 위 조합을 돌린 결과는 D11과 같았다. 조건을 함께 쓴다.

**쓰지 않는다**: 브라우저가 언제나 덮는 후보를 고른다는 문장. 캐시된 큰 후보를 어떻게 쓰는지의 규칙. `sizes="auto"`의 지원 버전.

---

## V69 · `picture`의 선택과 폴백 — **확인됨**

[HTML Standard: Images](https://html.spec.whatwg.org/multipage/images.html)

> "In this example, the user agent will choose the first source that has a type attribute with a supported MIME type."

> "The user agent will choose the first source element for which the media query in the media attribute matches, and then choose an appropriate URL from its srcset attribute."

[picture](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/picture) (2026-10-01)

> "If the user agent does not support the given type, the <source> element is skipped."

> "It provides a fallback in case none of the offered <source> elements are able to provide a usable image."

[Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)

> "On the other hand, if there are many variations, each variant requires another cache entry."

> "Apart from this, the size of your HTML document grows with each variation."

**본문 범위**

- `source`는 적힌 순서대로 보고, 지원하는 `type`이나 맞는 `media`의 첫 항목을 쓴다. 맞는 것이 없으면 `img`가 쓰인다. 그래서 `img`는 빼면 안 된다(MDN은 폴백이라 적고, `picture` 안의 `img`는 표준의 내용 모델이다).
- 후보를 늘리면 HTML이 커지고 캐시 항목도 늘어난다.

---

## V70 · 픽셀 수와 파일 크기 — **확인됨**

[Responsive images](https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Responsive_images) (2025-11-06)

> "The 800px picture is 128KB on disk, whereas the 480px version is only 63KB"

> "The 640px image is 93KB, whereas the 320px image is only 39KB."

[Improve image delivery](https://developer.chrome.com/docs/performance/insights/image-delivery) (2025-10-08)

> "Ideally, your page should never serve images that are larger than the version that's rendered on the user's screen."

**본문 범위**

- 폭이 두 배면 픽셀은 네 배다. 산수다.
- MDN 예의 같은 사진은 320px에서 640px로 폭이 두 배일 때 39KB에서 93KB였다. 파일 크기는 픽셀 수에 비례한다고 쓰지 않는다. 한 사진의 예로 쓴다.
- 디코딩 메모리는 V33의 계산을 쓴다. 1600×1200은 7,680,000바이트, 약 7.7MB. 800×600은 1,920,000바이트, 약 1.9MB.

**쓰지 않는다**: 폭을 줄일 때의 일반적인 절감 비율.

---

## V71 · `Accept` 협상, `Vary`, 캐시 키 — **수정됨**

단서의 "`Accept`를 보고 포맷을 고른다"는 맞지만, web.dev의 한 문장은 현행 브라우저와 어긋난다. 아래 충돌을 본다.

[RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.txt) (2022)

> "The "cache key" is the information a cache uses to choose a response and is composed from, at a minimum, the request method and target URI used to retrieve the stored response"

> "Caches differentiate these responses by incorporating some of the original request's header fields into the cache key as well, using information in the Vary response header field"

> "the cache MUST NOT use that stored response without revalidation unless all the presented request header fields nominated by that Vary field value match those fields in the original request"

> "A stored response with a Vary header field value containing a member "*" always fails to match."

[RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.txt) (2022)

> "In other words, Vary expands the cache key required to match a new request to the stored cache entry."

> "An origin server SHOULD generate a Vary header field on a cacheable response when it wishes that response to be selectively reused for subsequent requests."

> "A user agent cannot rely on proactive negotiation preferences being consistently honored"

[Content delivery networks](https://web.dev/articles/content-delivery-networks) (2023-12-05)

> "The Vary response header informs caches that the server response corresponding to a particular URL can vary depending on the headers set on the request"

> "Although the Vary header can be a useful tool, inappropriate usage hurts CHR."

같은 글은 헤더를 정규화하지 않으면 `Accept-Language: en-US`와 `en-US,en;q=0.9`가 두 항목이 된다고 적는다.

[Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)

> "If you choose to serve resources based on the value of this header, specify it in an additional Vary response header so that shared caches (such as content delivery networks (CDNs)) can account for different responses for the same URL."

**출처 충돌**: 같은 글은 "The Accept request header usually only communicates what image types are supported in requests for HTML resources."라고 적는다. MDN의 [기본 Accept 값 목록](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Content_negotiation/List_of_default_Accept_values)(2026-10-08)은 이미지 요청의 값으로 `image/avif,image/jxl,image/webp,…`(Firefox), `image/avif,image/webp,image/apng,image/*,*/*;q=0.8`(Chrome·Edge)을 적는다. 그리고 Chromium 156의 `<img>` 요청을 서버에서 받아 보니 `image/jxl,image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8`이었다. 이미지 요청에도 온다. web.dev의 문장은 쓰지 않는다.

위 값의 `image/jxl`은 Chromium 156의 관찰이고 V3의 "쓰지 않는다"를 뒤집지 않는다. 안정판 Chrome의 값을 확인한 것이 아니므로 본문에는 Chrome이 JPEG XL을 `Accept`로 알린다고 쓰지 않는다.

**읽은 결론**

- 브라우저마다 `Accept` 문자열이 달라서, `Vary: Accept`를 그대로 두면 포맷 수가 아니라 문자열 수만큼 캐시 항목이 갈릴 수 있다. RFC 9111은 값 비교를 말하고, web.dev는 `Accept-Language`의 같은 문제를 적는다. 본문은 "갈릴 수 있습니다"로 쓴다.
- `Vary`를 빼면 앞선 브라우저가 받은 포맷을 다른 브라우저가 받을 수 있다. RFC의 "MUST NOT"의 뒤집음이다.

**본문 범위**

- 캐시 키의 최소는 메서드와 URI다. `Vary`는 거기에 요청 헤더를 더한다.
- `Accept`로 포맷을 고르면 같은 URL에 다른 응답이 생기므로 `Vary: Accept`를 보낸다.
- `Vary: *`는 어떤 요청과도 맞지 않는다.
- `Vary`를 잘못 쓰면 캐시 적중률이 내려가고, 헤더를 정규화하면 도움이 된다.
- 브라우저의 `Accept`는 이미지 요청에도 포맷을 담는다. 서버가 그대로 따를 의무는 없다.

**쓰지 않는다**: 특정 CDN의 `Vary` 지원 범위. 2023년 글의 "not widely supported by CDNs"는 제품별 현황을 확인하지 않았다. Chrome이 `image/jxl`을 보낸다는 문장.

---

## V72 · 이미지 포맷의 성질 — **확인됨**

[Image file type and format guide](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Formats/Image_types) (2026-10-08)

> "Good choice for lossy compression of still images (currently the most popular)."

> "For raster images, prefer WebP or AVIF, which generally provide better compression than PNG, JPEG, and GIF."

> "You should also consider JPEG XL for large, high-resolution raster images."

> "It supports lossy and lossless compression, progressive decoding, high bit depths, wide color gamuts, high dynamic range (HDR), transparency, and animation."

> "JPEG XL can also losslessly transcode existing JPEG images, allowing the original JPEG file to be reconstructed."

> "When using JPEG XL, provide an alternative format such as AVIF, WebP, or JPEG with the <picture> element."

[Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)

> "WebP also supports alpha channel transparency even when using lossy compression—a feature the JPEG codec doesn't offer."

> "Lossy compression can be applied to JPEG, WebP, and AVIF images."

> "images which contain high-contrast colored text atop a flat color are prone to artifacts"

> "Different images can give different results"

**본문 범위**

| 포맷 | 쓸 수 있는 문장 |
|---|---|
| JPEG | 손실 압축 사진에 널리 쓴다. 투명을 지원하지 않는다 |
| WebP | 손실·무손실, 손실에서도 알파 지원. 현행 주요 브라우저 지원(V4) |
| AVIF | 손실·무손실, 알파, 애니메이션. 점진 표시 안 됨(V4). 현행 주요 브라우저 지원(V4) |
| JPEG XL | 손실·무손실, 점진 디코딩, 투명, 애니메이션. 기존 JPEG를 무손실로 바꿀 수 있다. 지원은 V3의 문장만 |

- 손실 압축은 평평한 색 위의 고대비 글자에 잡티가 생기기 쉽다. 그래서 압축 결과를 눈으로 확인한다.
- WebP·AVIF는 대체로 PNG·JPEG·GIF보다 압축이 좋다고 MDN이 적는다. 숫자는 쓰지 않는다.

**쓰지 않는다**: 같은 가이드의 "around 50%", "median 50% vs. 30%", web.dev 이미지 CDN 글의 "40–80%". 포맷 간 우열의 수치. JPEG XL의 Edge 버전(V3).

---

## V73 · 이미지 CDN의 개념 — **확인됨**

[Use image CDNs to optimize images](https://web.dev/articles/image-cdns) (2019-08-14)

> "Image CDNs specialize in transforming, optimizing, and delivering images."

> "For images loaded from an image CDN, an image URL indicates not only which image to load, but also parameters like size, format, and quality."

> "Image CDNs are different from build-time image optimization scripts in that they create new versions of images as they're needed."

> "For web performance, the most important image transformations are size, pixel density, format, and compression."

> "Images served from CDNs can come from a cross-origin server, which can increase your site's connection setup time."

같은 글은 자동 판단의 재료로 Client Hints, `Save-Data`, `User-Agent`, Network Information API를 든다.

[Optimize LCP](https://web.dev/articles/optimize-lcp) (2025-03-31)

> "While preconnecting to the origin can mitigate some of this cost, the best option is to serve images from the same origin as your HTML document."

[Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)

> "Server costs can increase and may degrade performance if the variant's cache entry has expired, and the image needs to be fetched again from the origin server."

[Content delivery networks](https://web.dev/articles/content-delivery-networks) (2023-12-05)

> "Cache hit ratio is defined as the number of cache hits divided by the number of total requests during a given time interval."

**읽은 결론**: 변환본을 필요할 때 만든다면 캐시에 없는 첫 요청은 원본 가져오기와 변환을 기다릴 수 있다. 그 시간은 제품과 설정에 달렸고, 첫 요청에 어떤 응답을 주는지도 제품마다 다를 수 있다. 수치와 제품 동작은 확인하지 않았다. 본문은 "기다릴 수 있습니다"로 쓴다.

**본문 범위**

- 이미지 CDN은 원본에서 크기·밀도·포맷·압축이 다른 변환본을 만들어 내주는 서비스다. 변환본은 URL이나 요청 신호로 정해진다.
- 빌드 때 미리 만들지 않고 필요할 때 만든다.
- 변환본 하나가 캐시 항목 하나다. 변환 조합이 늘면 항목이 늘고 적중률이 내려갈 수 있다(V69, V71).
- 다른 출처에 두면 연결 비용이 있다. preconnect로 일부 줄일 수 있고, 같은 출처로 프록시하는 쪽이 낫다고 web.dev가 적는다.

**쓰지 않는다**: 제품의 설정과 URL 문법. web.dev의 "40–80%". 품질 숫자의 권장값.

Akamai는 설계가 허용한 예시 이름이다. 제품 페이지는 내려받기가 막혔고(403, 2026-11-05) 제품의 동작은 확인하지 않았다. 본문은 이름을 한 번만 쓰고 동작을 말하지 않는다.

---

## V74 · LCP의 네 구간 — **확인됨**

[Optimize LCP](https://web.dev/articles/optimize-lcp) (2025-03-31)

> "Every single page can have its LCP value broken down into these four subparts. There is no overlap or gap between them."

> "The time between TTFB and when the browser starts loading the LCP resource."

> "The time between when the LCP resource finishes loading and the LCP element rendering fully."

> "In some cases, an optimization applied to one part won't improve LCP, it will just shift the time saved to another part."

> "Of the four subparts, two have the word "delay" in their names. That is a clue that you want to get these times as close to zero as possible."

> "A good rule of thumb is that your LCP resource should start loading at the same time as the first resource loaded by that page."

> "Our research shows that the load duration portion of LCP tends not to be a significant bottleneck for most sites."

> "All browsers today render images on the main thread, which means anything that blocks the main thread can also lead to unnecessary element render delay."

같은 글은 렌더 지연의 원인으로 스타일시트나 동기 스크립트의 차단, 요소가 아직 DOM에 없는 경우, A/B 테스트 코드가 가리는 경우, 긴 태스크를 든다.

**본문 범위**

- 네 구간과 정의. 겹침도 틈도 없이 LCP로 합쳐진다.
- 한 구간을 줄여도 시간이 다른 구간으로 옮겨 가기만 할 수 있다.
- 지연이라는 이름의 두 구간은 0에 가깝게 하는 것이 목표다.
- 첫 리소스와 같은 때 LCP 리소스가 출발하는 것이 기준이다.
- web.dev의 표(~40%, <10%)는 쓰지 않아도 된다. 쓸 때는 "지침"이라고 적는다. 이 문서는 쓰지 않는다.

---

## V75 · 발견과 우선순위 보충 (V2), CSS 배경 이미지 — **수정됨**

[Fetch Priority](https://web.dev/articles/fetch-priority) (2023-11-14)

> "Images inside the viewport typically start at a Low priority. After the layout is complete, Chrome discovers that they're in the viewport and boosts their priority."

> "Preload lets the browser discover a resource early, but it still fetches the resource with the default priority."

[Optimize LCP](https://web.dev/articles/optimize-lcp) (2025-03-31)

> "The LCP element requires a CSS background image, but that image is preloaded using <link rel="preload"> in the HTML markup (or using a Link header)."

> "In cases where the resource is only referenced from an external CSS or JavaScript file, the LCP resource should be preloaded with a high fetch priority"

> "Using lazy loading means that the resource won't be loaded until after layout confirms the image is in the viewport and so may begin loading later than it otherwise would."

> "Even without lazy loading, images are not initially loaded with the highest priority by browsers as they are not render-blocking resources."

[Preload responsive images](https://web.dev/articles/preload-responsive-images) (2026-07-10)과 [link](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/link)

> "For rel="preload" and as="image" only, the imagesrcset attribute has similar syntax and semantics as the srcset attribute"

> "This initiates a request using the same resource selection logic that srcset and sizes use."

> "However, unlike <picture> it won't stop at the first supported type."

> "For images this is low by default so the browser can prioritise render-blocking content over images."

`image-set()`은 CSS 안의 해상도 후보다.

> "The image-set() CSS functional notation is a method of letting the browser pick the most appropriate CSS image from a given set, primarily for high pixel density screens."
> — [image-set()](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/image/image-set)

**직접 확인 (Chromium 156, CDP `initialPriority`와 `resourceChangedPriority`)**

| 리소스 | 처음 | 레이아웃 뒤 |
|---|---|---|
| 첫 화면 `<img>` | Medium | High |
| `fetchpriority="high"` | High | 그대로 |
| `fetchpriority="low"` | Low | 그대로 |
| `loading="lazy"` | Low | 레이아웃 뒤에 요청 |
| `preload as=image` | Low | 그대로 |
| 같은 preload에 `fetchpriority="high"` | High | 그대로 |
| 첫 화면의 CSS 배경 | Low | High |

web.dev의 "typically start at a Low"와 달리 이 빌드의 첫 `<img>`는 Medium으로 시작했다. 올라가는 방향은 같다. 수치가 아니라 "처음에는 높지 않고 레이아웃 뒤에 오른다"로 쓴다.

**본문 범위**

- 이미지는 대개 낮은 쪽에서 시작하고, 레이아웃으로 뷰포트 안임이 드러나면 올라간다. Chromium 156에서 관찰한 값은 위 표다.
- `preload`만 쓰면 기본 우선순위다. 위 표에서 Low다. 그래서 `fetchpriority="high"`를 함께 쓴다.
- CSS 배경 이미지는 스타일시트를 받고 나서 발견된다. LCP라면 preload한다.
- 반응형 이미지의 preload에는 `imagesrcset`·`imagesizes`가 있다.
- `imagesrcset`은 `srcset`과 같은 선택 규칙을 쓴다. (읽은 결론: 값이 `img`와 어긋나면 쓰지 않을 파일을 먼저 받을 수 있다. "있습니다"로 쓴다.)
- 포맷별 preload를 여러 줄 쓰면 지원하는 형식을 전부 받는다.

**쓰지 않는다**: 우선순위가 절대적이라는 문장. web.dev의 힌트 표현대로 "높여 달라는 힌트"로 쓴다.

---

## V76 · 캐러셀의 숨은 슬라이드와 LCP 후보 — **확인됨**

[Best practices for carousels](https://web.dev/articles/carousel-best-practices) (2021-01-26)

> "Using JavaScript to initiate the loading of carousel content is probably the single biggest performance mistake to avoid when using carousels."

> "Thus, any slide in an autoplaying carousel has the potential to be the final LCP element—whereas in a static carousel only the first slide would be a potential LCP candidate."

> "New candidates for the LCP element are no longer considered once the user interacts (taps, scrolls, or keypresses) with the page."

[Optimize LCP](https://web.dev/articles/optimize-lcp) (2025-03-31)

> "You can also lower the priority of images that might be early in the document response but aren't visible due to styling, such as images in carousel slides that aren't visible at startup"

[Largest Contentful Paint](https://web.dev/articles/lcp) (2025-09-04)

> "Elements with an opacity of 0, that are invisible to the user"

> "This means images that are initially rendered off-screen and then transition on-screen may not be reported."

> "For image elements that have been resized from their intrinsic size, the size that gets reported is either the visible size or the intrinsic size, whichever is smaller."

**직접 확인 (Chromium 156)**: `display: none` 부모 안의 일반 `<img>`는 요청이 나갔다. 같은 곳의 `loading="lazy"` 이미지와 `display: none` 요소의 CSS 배경은 요청이 없었다.

**본문 범위**

- 캐러셀의 첫 슬라이드는 HTML에 있는 평범한 `<img>`로 둔다. JS로 만들지 않는다.
- 숨은 슬라이드의 이미지는 `fetchpriority="low"`로 낮출 수 있다.
- `display: none`으로 숨겨도 일반 `<img>`는 요청될 수 있다. Chromium 156에서 그랬다. `loading="lazy"`는 그때 요청되지 않았다. (읽은 결론: 숨은 슬라이드에 lazy를 쓰면 슬라이드가 보일 때 요청되므로 그 슬라이드가 늦게 나올 수 있다. 완화해서 쓴다.)
- 자동 재생 캐러셀은 사용자가 입력하기 전까지 어느 슬라이드든 LCP가 될 수 있다(2021년 글).
- `opacity: 0`인 요소는 LCP 후보가 아니다.

---

## V77 · `decoding` — **확인됨**

[HTML Standard: Images](https://html.spec.whatwg.org/multipage/images.html)

> "Image decoding is said to be synchronous if it prevents presentation of other content until it is finished."

> "Indicates no preference in decoding mode (the default)."

[img](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/img) (2026-09-11)

> "In practice, async means that the next paint does not wait for the image to decode."

> "It is often difficult to perceive any noticeable effect when using decoding on static <img> elements."

> "Using different decoding types can result in more noticeable differences when dynamically inserting <img> elements into the DOM via JavaScript"

[Image performance](https://web.dev/learn/performance/image-performance) (2023-11-01)은 V33의 인용대로 효과가 아주 큰 고해상도 이미지에서나 보일 수 있다고 적는다.

**본문 범위**

- `decoding`은 힌트다. 값은 `sync`, `async`, `auto`이고 기본은 `auto`, 곧 선호 없음이다.
- `sync`는 다른 내용과 함께 표시하고 그만큼 표시가 늦어질 수 있다. `async`는 다음 페인트가 디코딩을 기다리지 않는다.
- 정적 이미지에서는 차이를 알아보기 어렵고, JS로 넣는 이미지에서 더 드러난다.
- 값 하나로 LCP가 좋아진다고 쓰지 않는다.

---

## V78 · `width`·`height`와 `aspect-ratio` — **확인됨**

[Optimize CLS](https://web.dev/articles/optimize-cls) (2025-02-07)

> "Always include width and height size attributes on your images and video elements."

> "Alternatively, reserve the required space with CSS aspect-ratio or similar."

> "Because modern browsers set the default aspect ratio of images based on an image's width and height attributes"

> "The auto part of the preceding code is important, because it causes the image dimensions to override the default aspect ratio after the image downloads."

> "Even if the actual aspect ratio is different from the default, it still causes less layout shift than the 0x0 default size of an image with no dimensions provided."

> "To ensure <img> width and height attributes can be set, each image should use the same aspect ratio."

> "Chrome, Firefox, and Safari now support setting width and height on the <source> elements within a given <picture> element"

**직접 확인 (Chromium 156)**: `<img width=300 height=200>`의 계산값은 `aspect-ratio: auto 300 / 200`이었다.

**본문 범위**

- `width`·`height`를 쓰고 CSS로 `width: 100%; height: auto`를 주면, 브라우저가 비율로 높이를 계산해 자리를 잡는다. 픽셀 고정이 아니다.
- `srcset` 후보는 같은 비율로 만든다. 비율이 다른 `picture`는 `source`에 `width`·`height`를 준다.
- 실제 비율이 다르면 이미지가 온 뒤 약간의 이동이 남는다.

---

## V79 · 자리 예약, 스켈레톤, 뒤늦은 내용 — **확인됨**

[Optimize CLS](https://web.dev/articles/optimize-cls) (2025-02-07)

> "When placing late-loading content in the content flow, layout shifts can be avoided by reserving the space for them in the initial layout."

> "If you need to display these types of UI affordances, reserve sufficient space in the viewport for it in advance (for example, using a placeholder or skeleton UI) so that when it loads, it does not cause content in the page to surprisingly shift around."

> "Try to avoid collapsing the reserved space by showing a placeholder if, for example, no ad is returned."

> "Removing the space set aside for elements can cause just as much CLS as inserting content."

> "You can instead set the initial size to the smallest size that will be used, and accept some level of shift for larger content."

> "Dynamically injected content closer to the top of the viewport usually causes greater layout shifts than content injected lower in the viewport."

> "Alternatively, ensure the element is not part of the document flow by overlaying the content where this makes sense."

> "If content is likely to take more than 500 milliseconds—for example it requires a network fetch—then reserving the expected space within that 500 millisecond timeframe and taking the impact of any future shift up front ensures any shifts won't be included in the CLS score."

**본문 범위**

- 스켈레톤이나 자리 표시자의 일은 자리를 잡는 것이다. 크기가 다르면 이동이 남을 수 있다(읽은 결론. V64의 작은 광고와 같은 이유).
- 광고가 안 오면 자리를 접지 않고 자리 표시자를 둔다. 자리를 없애는 것도 이동이다.
- 위쪽에 끼울수록 이동이 대개 크다. 자리를 잡을 수 없으면 아래쪽에 넣는다.
- 문서 흐름 밖에 겹쳐 띄우는 방법이 있다.
- "더 보기" 같은 입력 뒤의 이동은 500ms 안이면 세지 않는다. 네트워크가 끼면 그 안에 자리부터 잡는다.

**쓰지 않는다**: 스켈레톤이 빠르게 느껴지게 한다는 체감 수치.

---

## V80 · CLS 계산 보충 (V10) — **확인됨**

[Cumulative Layout Shift](https://web.dev/articles/cls) (2023-04-12)

> "Layout shifts are defined by the Layout Instability API, which reports layout-shift entries any time an element that is visible within the viewport changes its start position"

> "The impact fraction for a given frame is a combination of the visible areas of all unstable elements for that frame and the previous frame, as a fraction of the total area of the viewport."

> "The distance fraction is the greatest horizontal or vertical distance any unstable element has moved in the frame divided by the viewport's largest dimension (width or height, whichever is greater)."

> "the new items added to the list were not previously in the DOM, so their start positions don't change either."

[Optimize CLS](https://web.dev/articles/optimize-cls) (2025-02-07)

> "CLS is measured throughout the full life of the page and not just during the initial page load that lab tools typically measure."

> "Any content shift during either of these interactions counts as unexpected, even if it happens within 500 milliseconds."

> "Composited animations using translate can't impact other elements, and so don't count toward CLS."

경계값은 [web-vitals `LayoutShiftManager.ts`](https://github.com/GoogleChrome/web-vitals/blob/main/src/lib/LayoutShiftManager.ts)의 조건을 따른다. 앞 이동과 1000ms 미만, 첫 이동과 5000ms 미만이면 같은 윈도우다. 원문은 코드라 인용 대조에서 뺐다.

**읽은 결론**: 세션 윈도우는 이동을 줄이지 않고 묶는 방법만 정한다. 같은 이동을 1초 넘게 벌리면 점수가 윈도우로 갈라져 CLS가 낮아질 수 있다. 사용자가 본 이동의 수는 그대로다. 산수로 나오는 결론이고 본문에서 "지표가 내려간 것"으로 쓴다.

**본문 범위**

- 새로 끼어든 요소 자신은 불안정 요소가 아니고, 밀린 요소가 점수를 만든다.
- 영향 비율은 불안정 요소가 앞뒤 프레임에서 덮는 뷰포트 면적, 거리 비율은 가장 멀리 간 거리를 뷰포트의 긴 변으로 나눈 값이다.
- CLS는 페이지 수명 전체로 잰다. 랩 도구는 대개 로드만 본다.
- 스크롤과 마우스 올림 중의 이동은 500ms 안이어도 예기치 않은 이동으로 센다.
- `transform`으로 움직인 합성 애니메이션은 세지 않는다.
- 점수 예 0.75 × 0.25 = 0.1875 (V10).

---

## V81 · 16~19장의 DevTools 표시 — **확인됨**

화면 문자열은 devtools-frontend main에서 읽었고(2026-11-05), "라이브"는 Chromium 156의 `/devtools/inspector.html`을 Playwright로 몰아, 큰 JPEG·`loading=lazy`·크기 없는 이미지·뒤늦은 배너가 있는 시험 페이지에서 직접 본 것이다.

| 위치 | 문자열 | 소스 | 라이브 |
|---|---|---|---|
| Elements에서 `src` 링크에 마우스 | `Rendered size`, `Intrinsic size`, `File size`, `Current source`, `Rendered aspect ratio`, `Intrinsic aspect ratio` | ImagePreview.ts | 예. 값 `600 × 400 px`, `2400 × 1600 px`, `3.1 MB` |
| Network 표 머리 메뉴 | `Priority` | NetworkLogViewColumns.ts | 예. 값 `Highest`, `High` |
| Network `Type` 열 | `jpeg` 꼴 | | 예 |
| Insights | `LCP breakdown`, 표의 `Time to first byte`, `Resource load delay`, `Resource load duration`, `Element render delay` | LCPBreakdown.ts | 예 |
| Insights | `LCP request discovery`, 항목 `fetchpriority=high should be applied`, `Request is discoverable in initial document`, `LCP resources shouldn’t use loading=lazy` | LCPDiscovery.ts | 예 |
| Insights | `Improve image delivery`, `Optimize file size`, `Est savings` | ImageDelivery.ts | 예 |
| Insights | `Layout shift culprits`, `Worst cluster`, `Top layout shift culprits`, `Unsized image element` | CLSCulprits.ts | 예 |
| Insights 소스 문구 | `Web font`, `Injected iframe`, `Animation` | CLSCulprits.ts | 아니요. 시험 페이지에서 나오지 않았다 |
| Performance 트랙 | `Layout shifts` | | 예 |
| Network 요청 상세 | `Headers` 탭의 `Response headers`, 값 줄의 `content-type`, `vary` 등 | NetworkItemView.ts | 예. 시험 서버의 응답은 소문자로 보였다 |
| Insights `Worst cluster` 링크 | Summary 탭의 `Layout shift cluster`, `Start time`, 이동별 링크 | CLSCulprits.ts | 예. 링크를 누르면 묶음이 골라진다 |
| Network `Type` 열 | 확장자 없는 주소를 `image/webp`로 응답하니 `webp` | | 예. 응답의 형식을 따른다 |

> "This image file is larger than it needs to be ({PH1}) for its displayed dimensions ({PH2}). Use responsive images to reduce the image download size."

위 줄은 소스의 설명 문자열이다. 라이브에서 항목을 펼쳐 보지는 않았다.

시험 페이지의 뒤늦은 배너는 `Top layout shift culprits`에 이름이 나오지 않았고 `Unsized image element`만 나왔다. 문서의 말대로 범인 추정은 "best guess"다.

> "The insight may offer a best guess for the cause of the observed layout shifts."
> — [Layout shift culprits](https://developer.chrome.com/docs/performance/insights/cls-culprit) (2025-10-08)

**본문 범위**

- 위 표의 문자열. 영어 원문 그대로 쓴다.
- `Layout shift culprits`의 범인은 추정이다. 없다고 원인이 없는 것이 아니다.
- `Web font`, `Injected iframe`, `Animation`은 "있으면 봅니다"로만 쓴다.
- 콘솔에서 `devicePixelRatio`와 `$0.currentSrc`를 읽는다(웹 API. 패널 문자열이 아니다).
- 요청의 `Headers`에서 `accept`, 응답의 `vary`와 `content-type`을 본다(V50).

**쓰지 않는다**: 단축키. 기기 툴바의 DPR 입력 위치. 표시의 색. Summary의 점수 칸(이번 확인에서 패널 폭이 좁아 값 줄을 읽지 못했다).

---

## V82 · CSR의 요청 순서 — **확인됨**

[Rendering on the web](https://web.dev/articles/rendering-on-the-web) (최종 수정 2026-01-05)

> "Client-side rendering means rendering pages directly in the browser with JavaScript. All logic, data fetching, templating, and routing are handled on the client instead of on the server."
>
> "With a little work to keep a tight JavaScript budget and deliver value in as few round-trips as possible, you can get client-side rendering to almost replicate the performance of pure server-side rendering."
>
> "The primary downside to client-side rendering is that the amount of JavaScript required tends to grow as an application grows, which can impact a page's INP."

[Client-side rendering (CSR)](https://developer.mozilla.org/en-US/docs/Glossary/CSR), [SPA](https://developer.mozilla.org/en-US/docs/Glossary/SPA) (MDN 용어집)

> "Client-side rendering (CSR) refers to the practice of generating HTML content using JavaScript in the browser."
>
> "Note that single-page applications do not require the site to be CSR. Modern frameworks, such as React, Vue, and Svelte, can be used to build SPAs with SSR capabilities."
>
> "An SPA (Single-page application) is a web app implementation that loads only a single web document, and then updates the body content of that single document via JavaScript APIs such as Fetch when different content is to be shown."

[Server-Side Rendering (SSR)](https://vuejs.org/guide/scaling-up/ssr.html) (Vue 공식 문서)

> "By default, Vue components produce and manipulate DOM in the browser as output."
>
> "Server-rendered markup doesn't need to wait until all JavaScript has been downloaded and executed to be displayed"
>
> "data fetching is done on the server-side for the initial visit, which likely has a faster connection to your database than the client."

[Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp) (최종 수정 2025-03-31)

> "A large delta between TTFB and FCP could indicate that the browser needs to download a lot of render-blocking assets. It can also be a sign it must complete a lot of work to render any meaningful content—a classic sign of a site that relies heavily on client-side rendering."
>
> "The LCP element is an <img> that is dynamically added to the page using JavaScript."
>
> "The LCP resource has finished loading, but the LCP element has not yet been added to the DOM (it's waiting for some JavaScript code to load)."

[Client-side rendering of HTML and interactivity](https://web.dev/articles/client-side-rendering-of-html-and-interactivity) (최종 수정 2023-05-09)

> "JavaScript tasks on the client are not automatically chunked up, which may result in long tasks that block the main thread."

직접 확인(Chromium 156.0.8078.4, 로컬 시험 서버, `app.js`에 300ms, API에 20ms, 이미지에 100ms 지연). `performance.getEntriesByType('resource')`의 시작·끝(ms):

| 페이지 | 요청 | initiatorType | 시작 | 끝 |
|---|---|---|---|---|
| 빈 `div`와 `app.js`만 있는 문서 | `/app.js` | script | 8 | 318 |
| | `/api` | fetch | 319 | 344 |
| | `/p.png` | img | 345 | 450 |
| `img`가 든 문서 + `defer` 스크립트 | `/p.png` | img | 7 | 116 |
| | `/app2.js` | script | 7 | 314 |

한 번의 시험이고 시각은 시험 서버의 지연으로 만든 값이다. 요청이 출발하는 순서만 본다.

**본문 범위**

- CSR은 브라우저에서 JS로 화면을 만드는 방식이고, 데이터 가져오기까지 클라이언트가 맡는다.
- 빈 문서에서 시작하는 CSR의 첫 로드는 문서 → JS 받기 → JS 실행 → API → DOM → 이미지 순서다. 위 인용과 시험으로 읽은 결론이다. 앞 단계가 끝나야 다음 요청이 나간다.
- 그래서 API 응답 시간은 JS가 도착해 실행된 뒤에야 시작한다. 백엔드가 빨라도 그 앞의 시간은 줄지 않는다.
- JS가 만든 이미지는 프리로드 스캐너가 보지 못한다(V16).
- SPA가 곧 CSR은 아니다. 첫 화면을 서버가 만드는 SPA도 있다.
- Vue의 기본 출력은 브라우저의 DOM이다.
- 부지런히 다듬은 CSR은 SSR에 가까워질 수 있다고 web.dev가 적는다.
- CSR이 만드는 HTML 작업은 저절로 조각나지 않아 Long Task가 될 수 있다.

**쓰지 않는다**: 프레임워크 API 이름. "CSR은 늘 느리다", 몇 배 느리다 같은 비교. 위 표의 ms를 본문의 수치로 쓰는 것. React의 기본값(이번에 확인한 문장이 없다).

---

## V83 · SSR과 대가 — **확인됨**

[Rendering on the web](https://web.dev/articles/rendering-on-the-web) (최종 수정 2026-01-05)

> "Rendering an app on the server to send HTML, rather than JavaScript, to the client."
>
> "Many server-side rendering solutions don't flush early, delay TTFB, or double the data being sent"
>
> "Server-side rendering showing content sooner doesn't necessarily give you less work to do. If you have a lot of work on the client after a server-generated HTML response arrives on the client, this can still lead to higher TBT and INP for your website."

[Server-Side Rendering (SSR)](https://vuejs.org/guide/scaling-up/ssr.html) (Vue 공식 문서)

> "However, it is also possible to render the same components into HTML strings on the server, send them directly to the browser, and finally "hydrate" the static markup into a fully interactive app on the client."
>
> "More server-side load. Rendering a full app in Node.js is going to be more CPU-intensive than just serving static files"

[Rendering Modes](https://nuxt.com/docs/guide/concepts/rendering) (Nuxt 공식 문서)

> "By default, Nuxt uses universal rendering"

[Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components) (Next.js 공식 문서)

> "On the server, Next.js uses React's APIs to orchestrate rendering."

**본문 범위**

- SSR은 서버가 HTML을 만들어 보내는 방식이다. 첫 로드의 데이터도 서버에서 가져올 수 있다(V82).
- Next(React)와 Nuxt(Vue)는 서버 렌더링을 제공하는 프레임워크다. 이름만 쓴다.
- 서버의 CPU 부담이 늘고, 구현에 따라 TTFB가 늦어지거나 데이터가 두 번 실릴 수 있다.
- 내용이 일찍 보여도 클라이언트의 일이 줄어든다는 뜻은 아니다. TBT와 INP가 높을 수 있다.

**쓰지 않는다**: Next·Nuxt의 설정, 렌더링 모드 이름, 파일 규약. "서버 컴포넌트"의 동작.

---

## V84 · 하이드레이션 — **확인됨**

[Rendering on the web](https://web.dev/articles/rendering-on-the-web) (최종 수정 2026-01-05)

> "Running client-side scripts to add application state and interactivity to server-rendered HTML."
>
> "The primary downside of server-side rendering with rehydration is that it can have a significant negative impact on TBT and INP, even if it improves FCP."
>
> "Server-side rendered pages can appear to be loaded and interactive, but can't actually respond to input until the client-side scripts for components are executed and event handlers have been attached."
>
> "most server-side rendering solutions serialize the response from a UI's data dependencies as script tags in the document."
>
> "The UI doesn't become interactive until after bundle.js has finished loading and executing."
>
> "With this approach, individual pieces of a server-rendered application are "booted up" over time, instead of the current common approach of initializing the entire application at once."

[Server-Side Rendering (SSR)](https://vuejs.org/guide/scaling-up/ssr.html) (Vue 공식 문서)

> "During hydration, it creates the same Vue application that was run on the server, matches each component to the DOM nodes it should control, and attaches DOM event listeners."

[hydrateRoot](https://react.dev/reference/react-dom/client/hydrateRoot) (React 공식 문서)

> "React will attach to the HTML that exists inside the domNode, and take over managing the DOM inside it."

[Client-side rendering of HTML and interactivity](https://web.dev/articles/client-side-rendering-of-html-and-interactivity) (최종 수정 2023-05-09)

> "you'll still need to hydrate your components on the client so that they'll be interactive."

**본문 범위**

- 하이드레이션은 서버가 만든 HTML에 클라이언트 스크립트가 상태와 동작을 붙이는 일이다. 같은 앱을 브라우저에서 다시 세우고, 컴포넌트를 DOM에 맞추고, 이벤트 리스너를 단다.
- 그 일이 끝나기 전의 화면은 보이지만 입력에 반응하지 못할 수 있다. FCP가 좋아져도 TBT와 INP는 나빠질 수 있다.
- 많은 구현이 화면 데이터를 문서 안의 스크립트로도 보낸다.
- 앱 전체를 한 번에 깨우지 않고 부분별로 깨우는 방식이 있다.

**쓰지 않는다**: web.dev의 "On mobile, this can take minutes". 조건 없는 시간이다. 프레임워크별 함수 이름. 하이드레이션 불일치의 상세.

---

## V85 · 스트리밍 SSR — **확인됨**

> "Streaming server-side rendering lets you send HTML in chunks that the browser can progressively render as it's received."
> — [Rendering on the web](https://web.dev/articles/rendering-on-the-web) (최종 수정 2026-01-05)

> "If the server can begin sending HTML as soon as possible, and the browser doesn't wait for the entire response to arrive, the browser can process HTML in chunks as it arrives."
>
> "When you stream HTML from the server, you get incremental parsing and rendering of HTML and automatic yielding to the main thread for free. You don't get that with client-side rendering."
> — [Client-side rendering of HTML and interactivity](https://web.dev/articles/client-side-rendering-of-html-and-interactivity) (최종 수정 2023-05-09)

> "This means you don't have to wait for a React server API method to render the entire response before it's sent."
>
> "Not every language runtime can take advantage of streaming server-side rendering."
> — [Optimize Time to First Byte](https://web.dev/articles/optimize-ttfb) (최종 수정 2025-11-28)

> "Streaming introduces a tradeoff. You want to start streaming the page as early as possible so that the user can see the content sooner. However, once you start streaming, you can no longer set the response status code."
> — [renderToPipeableStream](https://react.dev/reference/react-dom/server/renderToPipeableStream) (React 공식 문서)

**본문 범위**

- 스트리밍 SSR은 HTML을 다 만들기 전에 조각으로 보내는 방식이다. 브라우저는 받은 조각부터 파싱하고 그린다.
- 2장의 JSP flush와 같은 방향의 일이다. 일찍 보내면 상태 코드를 바꿀 수 없다는 대가도 같다(V8, V40). 두 출처를 나란히 놓고 읽은 결론이다.
- 모든 런타임이 되는 것은 아니다.

**쓰지 않는다**: `Suspense`, shell 같은 프레임워크 용어와 함수 이름.

---

## V86 · SPA의 화면 전환과 측정 — **확인됨**

[How SPA architectures affect Core Web Vitals](https://web.dev/articles/vitals-spa-faq) (최종 수정 2026-10-13)

> "If a page dynamically loaded new content and updated the URL of the page in the address bar, it would have no effect on how the Core Web Vitals metrics are measured."
>
> "Chrome 151 introduced new APIs that allow measurement of Core Web Vitals across SPA route transitions"
>
> "Other browser engines, beyond Chromium, don't yet support these new APIs and so Core Web Vitals can only be measured across full page loads for those browsers."
>
> "Since users visiting SPAs tend to stay on the same "page" for the entire session, metrics that accumulate over time can be harsher on SPAs than MPAs."

**본문 범위**

- 처음의 Core Web Vitals는 페이지 안의 주소 변경을 새 페이지로 치지 않았다.
- Chrome 151부터 SPA 화면 전환을 재는 API가 있고, 2026년 10월부터 CrUX에 실험 지표로 나온다(V5). 다른 엔진은 전체 페이지 로드만 잰다.
- 누적되는 지표는 한 페이지에 오래 머무는 SPA에 더 불리할 수 있다.

**쓰지 않는다**: 2027년 5월 일정을 확정처럼 적는 것(V5).

---

## V87 · 지표 사전 보충: TBT, LoAF, LCP를 고치는 범위 — **확인됨**

[Total Blocking Time (TBT)](https://web.dev/articles/tbt)

> "The Total Blocking Time (TBT) metric measures the total amount of time after First Contentful Paint (FCP) where the main thread was blocked for long enough to prevent input responsiveness."
>
> "The blocking time of a given long task is its duration in excess of 50 milliseconds."
>
> "To provide a good user experience, sites should strive to have a Total Blocking Time of less than 200 milliseconds when tested on average mobile hardware."

[Long Animation Frames API](https://developer.chrome.com/docs/web-platform/long-animation-frames)

> "Rather than measuring the individual tasks, the Long Animation Frames API—as its name suggests—measures long animation frames."
>
> "An animation frame could be made up of several tasks smaller than this 50 millisecond limit, yet collectively still block the browser's ability to render."

[Long animation frame timing](https://developer.mozilla.org/en-US/docs/Web/API/Performance_API/Long_animation_frame_timing) (MDN)

> "it can tell you the container where a long task happened, but not the script or function that caused it"

[Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp) (최종 수정 2025-03-31)

> "It's rare that a quick fix to a single part of a page will result in a meaningful improvement to LCP."

**본문 범위**

- TBT는 FCP 뒤의 Long Task마다 50ms를 넘긴 부분을 더한 값이다. 기준은 평균적인 모바일 기기에서 200ms 미만이다. Lighthouse는 기본으로 TTI에서 재기를 멈춘다("By default, Lighthouse stops monitoring TBT after Time to Interactive (TTI)", 같은 글, 2026-11-05 확인).
- LoAF는 Long Animation Frames의 줄임이다. 렌더링 갱신이 50ms 넘게 늦은 프레임을 잰다. 50ms 아래의 작업 여럿이 묶여 렌더링을 막는 경우도 잡고, Long Task가 알려 주지 못하는 스크립트를 알려 준다. Chromium 계열에서만 쓸 수 있다(V5).
- LCP는 어느 한 곳의 빠른 수정으로 크게 나아지는 일이 드물다.

**쓰지 않는다**: TBT 임계값을 Core Web Vitals 기준처럼 쓰는 것.

---

## D1 모델 가정 대조 (V14~V24 기준, 2026-11-05)

Task 4 지시에 따라 D1의 가정을 위 출처와 맞춰 봤다.

| 가정 | 출처 | 판정 | 처리 |
|---|---|---|---|
| 첫 페인트는 폰트를 기다린다 | V21·V22 | FCP로는 맞다. block 기간의 글자는 FCP에 안 든다. 첫 페인트(FP)와 3초 제한은 단순화 | 값 유지. 화면 가정에 단순화로 표시 |
| 폰트는 레이아웃 뒤에 요청 | V21 | 출처는 "렌더 트리 뒤, 레이아웃 앞". 모델은 둘을 한 시점으로 둔다 | 값 유지. 단순화로 표시 |
| Critical CSS를 켜면 폰트가 나머지 CSS를 기다리지 않는다 | V21 | `@font-face`가 인라인에 들어 있어야 성립 | 값 유지. 조건을 화면 줄에 표시 |
| lazy 이미지는 레이아웃 뒤에 요청 | V23 | 맞다 | 값 유지 |
| DNS·TCP·TLS 각 1왕복 | V24 | 단순화 | 값 유지. 단순화로 표시 |
| HTML을 다 받은 뒤 파싱, 파싱이 끝난 뒤 레이아웃 | V15·V17 | 단순화. 실제는 점진적이고 그리기도 파싱 끝을 기다리지 않을 수 있다 | 값 유지. 접힌 가정과 7장 본문에 단순화로 표시 |
| lazy를 뺀 LCP 이미지는 문서가 다 온 시점에 요청 | V16 | 단순화. 스캐너는 그보다 빨리 찾을 수 있다 | 값 유지. 단순화로 표시 |
| 동기 스크립트는 앞선 CSS를 기다린다 | V18 | 맞다 | 값 유지 |
| 폰트 교체 이동은 `swap`을 켤 때만 생긴다 | V21 | **틀렸다.** 두 1차 출처가 FOIT와 FOUT의 CLS 영향이 같다고 적는다 | **모델 수정.** 폰트 이동 0.03을 늘 더한다. 기준 CLS 0.18 → 0.21, 자리 예약 0 → 0.03, 전체 개선 0.03 유지. LCP와 다른 시점 값은 그대로 |
| 폰트 교체 0.03은 늘 생긴다 | V21 | 단순화. 폰트가 첫 페인트에 맞춰 오면 이동이 없다. 기준 로드의 폰트는 2044ms, FCP는 2108ms이고, 개선 없는 격자 81조건 중 21건은 `fontSwap`이 FCP를 바꾸지 않는다. 모델은 상자가 폰트보다 먼저 그려졌다고 둔다 | 값 유지. CLS 가정 줄과 7장 본문에 단순화로 표시 |
| LCP 이미지의 lazy 제거 | V74·V75 | 모델의 `noLazyLcp`는 이미지를 앞 순서로 옮겨 우선순위까지 함께 준다. 실제의 lazy 제거와 `fetchpriority`는 다른 일이다. `lcpPriority`는 `noLazyLcp` 뒤에 더 줄이지 못한다 | 값 유지. 18장 본문에 표시 |
| 이미지 크기 절반, 포맷 0.6배 | V70·V72 | 가정이다. 폭을 반으로 줄일 때의 일반 비율이나 포맷 절감 수치의 근거가 아니다 | 값 유지. 16·17장에 가정으로 표시 |
| 모델 CLS는 세 이동의 단순 합 | V10·V80 | 단순화. 기준 로드(폰트 2108ms, 배너 2300ms, 이미지 2562ms)는 한 윈도우라 세션 계산과 같다. 서드파티 지연을 켜면 배너가 4013ms로 가서 윈도우가 갈라지고 세션 계산은 0.12다. D1은 0.21을 그대로 보인다 | 값 유지. D12가 두 값을 나란히 보이고 19장 본문에 적는다. 폰트 이동 시점은 도착(2044ms)이 FCP(2108ms)보다 빨라 D12는 FCP 시점에 둔다 |

---

## V41 보충 · 슬로 스타트의 이유 (2026-11-05)

> "Beginning transmission into a network with unknown conditions requires TCP to slowly probe the network to determine the available capacity, in order to avoid congesting the network with an inappropriately large burst of data."
> — [RFC 5681](https://www.rfc-editor.org/rfc/rfc5681.txt)

본문 3장의 "새 연결을 연 서버는 그 길의 용량을 알지 못합니다"의 근거다.

V34 보충: 본문 20장의 "큰 DOM의 비용도 같다"는 V34의 렌더링 일과 DOM 크기 관계가 브라우저의 일이라는 데서 읽은 것이다. 프레임워크를 말하는 인용은 없다.

V58 보충: 본문 14장의 "60Hz에서 1초를 스크롤하면 계산상 60번까지"는 V58의 렌더링 갱신당 한 번을 주사율로 곱한 계산이고, 본문도 "계산상"으로 적는다.

## DevTools 문자열 전수 대조 (Task 10, 2026-11-05)

기준: devtools-frontend main `4c43ef6`(커밋일 2026-11-04)의 소스. "라이브"는 Chromium 156.0.8078.4의 `/devtools/inspector.html`을 Playwright로 몰아 본 것이다. V12·V25·V38·V50·V67·V81의 문자열과 다르면 이 표가 우선한다.

| 본문이 쓰던 표기 | 현행 문자열 | 소스 | 라이브 |
|---|---|---|---|
| `Layout Shift Regions` (D2) | `Layout shift regions` | RenderingOptions.ts | 예 |
| 보라색 (D2) | 색을 쓰지 않는다. 소스 설명은 `(blue)` | RenderingOptions.ts | 아니요 |
| `Layer Borders` | `Layer borders` | RenderingOptions.ts | 예 |
| `Compositing Reasons` | `Compositing reasons` | LayerDetailsView.ts | 아니요. 레이어를 고르지 못했다 |
| `Partially presented frame` | `Partially-presented frame` | TimelineFlameChartDataProvider.ts | 아니요 |
| `input delay`, `processing time`, `presentation delay` | `Input delay`, `Processing duration`, `Presentation delay` | InteractionBreakdown.ts | 아니요 |
| `Unused Bytes` (6장) | `Unused bytes` | CoverageListView.ts | V67에서 예 |
| Coverage의 `Reload` | 버튼 설명은 `Reload page` | CoverageView.ts | 아니요 |
| `Early Hints Headers` | `Early hints headers` | RequestHeadersView.ts | 아니요 |
| Initiator의 `Early Hints` | `Early-hints` | NetworkDataGridNode.ts | 아니요 |
| `DOM size` 인사이트 | `Optimize DOM size` | DOMSize.ts | 아니요 |
| `back/forward cache` | `Back/forward cache`, 버튼 `Test back/forward cache` | BackForwardCacheView.ts | 예(항목) |

`Script`의 조건: Network 표의 Initiator 칸은 링크를 보이고, `Parser`·`Script`는 그 아래 줄(`network-cell-subtitle`)이다. 이 줄은 `Big request rows`를 켜야 보인다(networkLogView.css의 `.small .network-cell-subtitle`). 라이브에서 시험 페이지의 큰 행으로 `Parser`, `Script`를 읽었고, 작은 행의 Initiator 칸은 `index.html:2`, `index.html:3` 같은 링크였다. 그래서 작은 행으로는 파서가 시작한 요청과 스크립트가 시작한 요청이 구별되지 않는다.

`Initiator` 열은 기본으로 켜져 있다(NetworkLogViewColumns.ts의 `visible: true`). `Render-blocking` 열의 값에는 `Non-blocking dynamic`도 있다(NetworkDataGridNode.ts).

Disable cache와 Early Hints: "Early Hints preloads were ignored because cache is disabled. Enable cache and reload the page to use them." (RequestHeadersView.ts)

`Summary`의 점수 칸은 V81대로 쓰지 않는다. D2의 셋째 단계는 `Worst cluster`의 링크로 고쳤다.

## V 범위 밖 — 집필 전에 확인해야 하는 것

설계 5절의 장 내용 중 V1~V87이 다루지 않는 사실은 남아 있지 않다(2026-11-05, 20·21장과 부록 집필 시점). 이 표에 있던 항목은 V12~V87로 옮겼다.

# 프론트엔드 성능 튜토리얼 — 사실 검증 기록

`docs/superpowers/specs/2026-11-05-frontend-performance-design.md` 9절의 검증 항목 11건.
본문을 쓸 때는 이 파일을 먼저 보고, 여기에 없는 사실은 확인한 뒤에 쓴다.

검증일: 2026-11-05 · 판정: 확인됨 8, 수정됨 3 (V3, V6, V8), 제외 0
추가 항목: V12·V13 (Hero·1장 집필 때 추가, 2026-11-05, 둘 다 확인됨)
추가 항목: V14~V25 (5~7장 집필 때 추가, 2026-11-05, 확인됨 9, 수정됨 3 (V14, V16, V21)). 모델 가정 대조는 V25 뒤의 절에 있다.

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
- 랩에서는 INP를 재지 못한다. TBT는 랩의 대리 지표다. 단 TBT는 Core Web Vitals가 아니다.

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
- Timing 탭의 `Waiting (TTFB)`에는 왕복 1회의 지연과 서버의 응답 준비 시간이 들어 있다.

**쓰지 않는다**: 메뉴를 여는 단축키. DevTools는 자주 바뀌고 문서 수정일이 2022~2025년에 걸쳐 있다. 화면 배치까지 단정하지 않는다.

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
- 네트워크는 렌더러가 직접 하지 않고 네트워크 서비스에 맡긴다. 브라우저 프로세스가 이 서비스를 띄우고, 대부분의 플랫폼에서는 별도 프로세스, Android에서는 브라우저 프로세스 안이다.
- 렌더러 프로세스 안에 메인 스레드, 컴포지터 스레드, 래스터 스레드, 워커 스레드가 있다. 우리가 보낸 코드 대부분은 메인 스레드가 처리한다. HTML 파싱(V15), 스타일 계산, 페인트 기록도 메인 스레드의 일이다.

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

---

## V 범위 밖 — 집필 전에 확인해야 하는 것

설계 5절의 장 내용 중 V1~V25가 다루지 않는 사실이다. 이 노트에는 근거가 없다. 해당 장을 쓰기 전에 항목을 추가해 확인한다.

| 장 | 항목 |
|---|---|
| 2 | TTFB의 정의와 구성 |
| 3 | `preconnect`·`dns-prefetch`의 동작 (지원 버전은 BCD로 조회만 했다) |
| 4 | gzip·Brotli, `Cache-Control`, ETag 재검증 |
| 9 | 이벤트 루프, 태스크, 마이크로태스크, 렌더링 기회 |
| 10 | 강제 동기 레이아웃을 유발하는 속성 |
| 11 | 이미지 디코딩 메모리, 백그라운드 탭 타이머 제약 |
| 12 | `defer`, `async`, `type=module`의 실행 시점 |
| 14 | `IntersectionObserver` |
| 15 | `document.write`, 파사드, 격리의 범위 |
| 16 | `srcset`·`sizes` 선택 규칙 |
| 17 | `Vary`와 캐시 키 |
| 18 | `decoding` 속성 |
| 20 | 하이드레이션, 스트리밍 SSR |

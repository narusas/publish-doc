#!/usr/bin/env python3
"""발표 덱(*_slides.html)의 구조 불변식 검사기.

표준 라이브러리만 사용한다. 튜토리얼용 tools/check_tutorial.py와 짝을 이룬다.

사용법:
    python3 tools/check_slides.py oauth2_slides.html
"""
import json
import os
import re
import sys
from collections import namedtuple

# 외부 리소스 규칙은 튜토리얼 검사기와 같은 것을 쓴다. 복사해 두면 한쪽만 고쳐졌을 때
# 덱과 튜토리얼의 '외부 요청 없음' 기준이 조용히 갈라진다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_tutorial as ct        # noqa: E402  (같은 tools/ 안의 표준 라이브러리 전용 모듈)

# 한국어 발표 속도. 덱의 DECK:CORE:JS도 같은 값을 쓴다 — 한쪽만 고치면 계측이 어긋난다.
SPEED = 5.5          # 자/초 — 덱의 const SPEED
TOTAL_TARGET = 3120  # 52:00
TOTAL_TOL = 180      # ±3:00
# 장 하나의 길이 한계. 덱도 같은 두 값을 들고 있다(const SLIDE_MIN·SLIDE_MAX) —
# 개요 그리드가 이 선으로 칸의 시간 색을 정한다. 한쪽만 고치면 검사기는 통과라고
# 하는데 화면은 위반이 아닌 장을 빨갛게 칠한다. 세 값 다
# test_the_deck_and_the_checker_share_their_constants 가 대조한다.
SLIDE_MIN = 25       # 초
SLIDE_MAX = 110      # 초 — 넘으면 슬라이드가 아니라 문서다

SLIDES_BLOCK = re.compile(
    r'<!--\s*====\s*SLIDES\s*====\s*-->(.*?)<!--\s*====\s*/SLIDES\s*====\s*-->', re.S)
# 태그를 통째로 잡고 class 속성을 공백으로 쪼개 본다. 정규식 안에서 \bslide\b 로
# 훑으면 하이픈이 낱말 경계라 class="slide-notes" 나 "not-slide" 까지 슬라이드로
# 세어 버린다. check_tutorial.py 의 find_term_keys 가 쓰는 방식과 같게 맞췄다.
SECTION_TAG = re.compile(r'''<section\b([^>]*)>''', re.I)
CLASS_ATTR = re.compile(r'''\bclass\s*=\s*["']([^"']*)["']''')
ID_ATTR = re.compile(r'''\bid\s*=\s*["']([^"']+)["']''')
SCRIPT_BLOCK = re.compile(
    r'''<script\b[^>]*\bid\s*=\s*["']deck-script["'][^>]*>(.*?)</script>''', re.S)
DECK_SCRIPT_OPEN = re.compile(r'''<script\b[^>]*\bid\s*=\s*["']deck-script["'][^>]*>''', re.I)
CLOSE_SCRIPT = re.compile(r'</script', re.I)

# slides 는 전체, main_slides 는 발표하는 장만이다. 부록(class 에 appendix)은 52분
# 합계에서 빠진다 — 발표하지 않는 장이기 때문이다. 대본 존재와 25~110초 규칙은 부록도
# 그대로 받는다: 질문이 나와 꺼내는 순간 읽어 주는 장이므로.
#
# pause 클래스는 대본이 없는 장이다(전환 화면·쉬는 시간 안내처럼 말 없이 넘기는 장).
# 대본 존재·길이 규칙과 합계에서 빠지고, 오히려 대본이 있으면 문제로 보고한다.
# target·tol 은 덱이 <meta name="deck-target" content="초,허용폭"> 로 선언한다.
# 없으면 기존 52분 ±3분이라 meta 를 모르는 기존 덱의 판정은 그대로다.
Deck = namedtuple('Deck', 'html slides main_slides script target tol pause_slides')
DECK_TARGET_META = re.compile(
    r'''<meta\b[^>]*\bname\s*=\s*["']deck-target["'][^>]*\bcontent\s*=\s*["']\s*(\d+)\s*,\s*(\d+)\s*["']''',
    re.I)


def read_deck(path):
    with open(path, encoding='utf-8') as fh:
        html = fh.read()

    block = SLIDES_BLOCK.search(html)
    if not block:
        raise ValueError('%s: SLIDES 마커 블록을 찾지 못했다' % path)
    slides, main_slides, pause_slides = [], [], []
    for attrs in SECTION_TAG.findall(block.group(1)):
        cm = CLASS_ATTR.search(attrs)
        if not cm or 'slide' not in cm.group(1).split():
            continue
        m = ID_ATTR.search(attrs)
        if not m:
            raise ValueError('%s: id 없는 .slide 가 있다 — <section%s>' % (path, attrs[:60]))
        sid = m.group(1)
        slides.append(sid)
        # 'slide' 판별과 같은 방식으로 공백 분해해서 본다. 부분 문자열로 훑으면
        # class="appendix-note" 같은 이름이 부록으로 세어진다.
        if 'appendix' not in cm.group(1).split():
            main_slides.append(sid)
        if 'pause' in cm.group(1).split():
            pause_slides.append(sid)

    sb = SCRIPT_BLOCK.search(html)
    if not sb:
        raise ValueError('%s: <script id="deck-script"> 를 찾지 못했다' % path)
    try:
        script = json.loads(sb.group(1))
    except ValueError as e:
        # 대본에 </script> 가 들어가면 여기서 JSON 이 잘린 채로 온다. 원인을 같이 적어 준다.
        raise ValueError('%s: deck-script 의 JSON 을 읽지 못했다 — %s. '
                         '대본 안에 </script 가 들어 있지 않은지 보라' % (path, e))

    tm = DECK_TARGET_META.search(html)
    target, tol = (int(tm.group(1)), int(tm.group(2))) if tm else (TOTAL_TARGET, TOTAL_TOL)

    return Deck(html=html, slides=slides, main_slides=main_slides, script=script,
                target=target, tol=tol, pause_slides=pause_slides)


def seconds(paras):
    """대본 문단 목록의 예상 소요 시간(초). 공백은 세지 않는다.

    반올림하지 않고 원값을 돌려준다. 한때 여기서 소수 첫째 자리로 한 번 접고 _fmt 가
    다시 접었는데, 그 중간값을 쓰는 곳이 아무 데도 없으면서 덱과 답만 갈랐다 —
    파이썬의 round 는 .5 를 짝수로 붙이고 자바스크립트의 Math.round 는 위로 붙이므로,
    같은 대본·같은 SPEED 로도 67장 중 9장이 1초씩 달랐다(s06·s26·s28·s29·s32·
    a01·a03·a08·a10).

    두 번 접지 않으면 두 구현이 완전히 같아진다. chars/5.5 = 2*chars/11 이 정확히
    x.5 가 되려면 4*chars = 11*(2m+1) 이어야 하는데 오른쪽은 언제나 홀수다. 즉
    .5 동점 자체가 생기지 않아 짝수 반올림 규칙이 발동할 자리가 없다.
    tools/test_deck_behavior.py 의 test_the_deck_and_the_checker_agree_on_every_slide_time
    이 67장을 한 장씩 대조한다."""
    chars = sum(len(re.sub(r'\s', '', p)) for p in paras)
    return chars / SPEED


def _fmt(sec):
    sec = int(round(sec))
    return '%d:%02d' % (sec // 60, sec % 60)


def check_script_present(deck):
    problems = []
    for sid in deck.slides:
        paras = deck.script.get(sid)
        if sid in deck.pause_slides:
            if paras:
                problems.append('%s: pause 장인데 대본이 있다 — 대본을 지우거나 pause 를 빼라' % sid)
            continue
        if not paras:
            problems.append('%s: 대본이 없다' % sid)
    for sid in deck.script:
        if sid not in deck.slides:
            problems.append('%s: 대본만 있고 슬라이드가 없다' % sid)
    return problems


def check_slide_seconds(deck):
    problems = []
    for sid in deck.slides:
        if sid in deck.pause_slides:
            continue  # 대본이 없는 장이라 길이 규칙이 없다
        paras = deck.script.get(sid)
        if not paras:
            continue  # check_script_present 가 보고한다
        sec = seconds(paras)
        if sec > SLIDE_MAX:
            problems.append('%s: 대본 %s — 상한 %d초를 넘는다. 슬라이드를 쪼개라'
                            % (sid, _fmt(sec), SLIDE_MAX))
        elif sec < SLIDE_MIN:
            problems.append('%s: 대본 %s — 하한 %d초에 못 미친다. 앞뒤와 합쳐라'
                            % (sid, _fmt(sec), SLIDE_MIN))
    return problems


def _main_total(deck):
    # pause 장은 말이 없으므로 0초다. 대본이 잘못 달려 있어도 합계에는 넣지 않는다.
    return sum(seconds(deck.script.get(sid, [])) for sid in deck.main_slides
               if sid not in deck.pause_slides)


def check_total(deck):
    # 부록은 세지 않는다. 넣어 버리면 읽지도 않을 분량 때문에 본편을 깎게 된다.
    total = _main_total(deck)
    lo, hi = deck.target - deck.tol, deck.target + deck.tol
    if not (lo <= total <= hi):
        return ['본편 대본 합계 %s — 목표 %s ±%s 를 벗어난다 (허용 %s~%s)'
                % (_fmt(total), _fmt(deck.target), _fmt(deck.tol), _fmt(lo), _fmt(hi))]
    return []


DIA_FIG = re.compile(
    r'''<figure\b[^>]*\bclass\s*=\s*["'][^"']*\bdia\b[^"']*["'][^>]*\bid\s*=\s*["']([^"']+)["'](.*?)</figure>''',
    re.S)
DATA_AT = re.compile(r'''\bdata-at\s*=\s*["']([^"']+)["']''')
# 배열 리터럴이 아닌 호출(wireDia('diaRadiusRecap', radiusSteps()))도 잡는다. 단계 수는
# 그때 셀 수 없으므로 None 이 되고, figure 의 data-frames 선언이 그 자리를 대신한다.
WIRE_DIA = re.compile(r'''wireDia\(\s*['"](\w+)['"]\s*,\s*''')
# 실행 시 SVG 를 그리는 도해는 마크업에 data-at 이 없다. figure 가 프레임 수를 선언한다.
# 속성은 id 뒤에 와야 한다 — DIA_FIG 의 segment 가 id 다음부터 시작하기 때문이다.
DATA_FRAMES = re.compile(r'''\bdata-frames\s*=\s*["'](\d+)["']''')

# '이 자산이 어느 장에 사는가'를 선언하는 자리는 셋이고, 셋 다 같은 종류로 어긋난다.
# 선언과 마크업이 갈라져도 화면에는 아무 표시가 없다 — 등록된 장에는 자산이 없는데
# 비트 수만 자산의 것이라 → 를 눌러도 아무 일이 없고, 자산이 실제로 놓인 장에는
# 구동기가 없어 첫 프레임에 멈춘 채 넘어간다.
#   registerBeats('s07', wireDia('diaGate', [...]))
#   registerBeats('a02', createSequence('nativeSeq', {...}))
#   const seq17 = createSequence('mainSeq17', {...});  ON_ENTER['s17'] = seq17;
# 한때 첫 줄만 검사했다. 그래서 <div class="seq-mount" id="nativeSeq"> 를 a02 에서
# a03 으로 옮기면 검사기가 exit 0 · '✓ 통과' 를 내면서 a02 는 beatCount 9 짜리
# 플레이어 없는 장이 됐다 — wireDia 쪽 절반이 막으려고 존재하는 바로 그 실패다.

# 컨트롤러는 다섯 갈래다. 도해(wireDia)·시퀀스(createSequence)에 이 덱의 데모 넷
# (wireEl·wireAssembly·wireJudge·wireWord)이 더해졌다. 프론트엔드 성능 덱의 데모 열(wireLoad
# …wireRecap)도 같다. 전부 첫 인자가 마운트 id 다.
CONTROLLERS = (r'(?:wireDia|createSequence|wireEl|wireAssembly|wireJudge|wireWord|'
               r'wireLoad|wireRtt|wireScan|wireBlock|wireSrcset|wirePipe|wireBusy|wireShift|'
               r'wireThird|wireRecap)')
REGISTER_MOUNT = re.compile(
    r'''registerBeats\(\s*['"]([^'"]+)['"]\s*,\s*''' + CONTROLLERS + r'''\(\s*['"](\w+)['"]''')
# 변수를 거쳐 등록되는 길. const seq17=createSequence('mainSeq17',…) 로 마운트 id 를
# 알아낸 뒤 ON_ENTER['s17']=seq17 의 슬라이드와 짝짓는다.
ASSET_VAR = re.compile(
    r'''\b(?:const|let|var)\s+(\w+)\s*=\s*''' + CONTROLLERS + r'''\(\s*['"](\w+)['"]''')
# 오른쪽이 이름 하나일 때만 잡는다. ON_ENTER['s45']={enter(){…}} 처럼 그 자리에서
# 만든 객체는 마운트 id 가 없어 대조할 것이 없다.
ON_ENTER_ASSIGN = re.compile(r'''ON_ENTER\[\s*['"](\w+)['"]\s*\]\s*=\s*(\w+)\b''')
SECTION_ANY = re.compile(r'''<section\b([^>]*)>|</section\s*>''', re.I)


def _slide_spans(html):
    """슬라이드 <section> 하나가 차지하는 문자 구간을 id 별로 돌려준다.

    여는 태그를 만나면 쌓고 닫는 태그를 만나면 꺼내는 식으로 깊이를 센다. 슬라이드
    안에 다른 <section> 이 들어 있어도 바깥쪽 슬라이드의 끝을 먼저 만난 </section>
    으로 잘못 잡지 않는다."""
    block = SLIDES_BLOCK.search(html)
    region, base = (block.group(1), block.start(1)) if block else (html, 0)
    spans, stack = {}, []
    for m in SECTION_ANY.finditer(region):
        if m.group(0).startswith('</'):
            if stack:
                sid, start = stack.pop()
                if sid:
                    spans[sid] = (base + start, base + m.end())
        else:
            attrs = m.group(1)
            cm = CLASS_ATTR.search(attrs)
            im = ID_ATTR.search(attrs)
            ok = cm and 'slide' in cm.group(1).split() and im
            stack.append((im.group(1) if ok else None, m.start()))
    return spans


def _max_at(segment):
    """data-at 이 가리키는 최대 프레임 인덱스. '3+' 나 '1-4' 같은 표기를 푼다.
    figure 가 data-frames 를 선언했으면 그 값을 믿는다 — 실행 시 그려지는 그림이다."""
    m = DATA_FRAMES.search(segment)
    if m:
        return int(m.group(1)) - 1
    top = -1
    for spec in DATA_AT.findall(segment):
        for part in spec.split(','):
            part = part.strip()
            if not part:
                continue
            if part.endswith('+'):
                part = part[:-1]
            if '-' in part.lstrip('-'):
                part = part.split('-')[-1]
            if part.isdigit():
                top = max(top, int(part))
    return top


def _wiredia_step_counts(html):
    """wireDia(id, [ {c:...}, ... ]) 의 단계 수를 id 별로 센다.
    배열 리터럴이 아니면(함수 호출·변수) 셀 수 없으므로 None 을 둔다."""
    counts = {}
    for m in WIRE_DIA.finditer(html):
        i = m.end()
        if i >= len(html) or html[i] != '[':
            counts[m.group(1)] = None
            continue
        depth = 0
        while i < len(html):
            if html[i] == '[':
                depth += 1
            elif html[i] == ']':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        counts[m.group(1)] = len(re.findall(r'\{\s*c\s*:', html[m.end():i]))
    return counts


def _mount_bindings(html):
    """(슬라이드 id, 마운트 id) 짝을 전부 모은다.

    registerBeats 로 바로 등록한 것과, 변수를 거쳐 ON_ENTER 에 얹은 것 둘 다."""
    pairs = list(REGISTER_MOUNT.findall(html))
    by_var = dict(ASSET_VAR.findall(html))
    for sid, var in ON_ENTER_ASSIGN.findall(html):
        mount = by_var.get(var)
        if mount:
            pairs.append((sid, mount))
    return pairs


def check_dia_frames(deck):
    """SVG 의 data-at 최대 인덱스 + 1 과 wireDia 단계 수가 어긋나면 프레임이
    조용히 안 보이거나 빈 프레임이 생긴다. 눈에 잘 안 띄어서 검사로 잡는다."""
    problems = []
    counts = _wiredia_step_counts(deck.html)
    for fid, segment in DIA_FIG.findall(deck.html):
        frames = _max_at(segment) + 1
        declared = DATA_FRAMES.search(segment) is not None
        if fid not in counts:
            problems.append('%s: SVG 는 있는데 wireDia 호출이 없다' % fid)
        elif counts[fid] is None:
            if not declared:
                problems.append('%s: wireDia 단계 수를 셀 수 없다 — 배열 리터럴로 쓰거나 '
                                'figure 에 data-frames 를 적어라' % fid)
        elif frames != counts[fid]:
            problems.append('%s: data-at 프레임 %d개 ≠ wireDia 단계 %d개'
                            % (fid, frames, counts[fid]))
    for fid in counts:
        if not re.search(r'''id\s*=\s*["']%s["']''' % re.escape(fid), deck.html):
            problems.append('%s: wireDia 호출은 있는데 SVG 가 없다' % fid)

    # 선언된 '자산이 사는 장'과 마크업이 실제로 놓인 장이 같은지. 세 갈래를 한
    # 고리에서 본다 — 슬라이드 번호를 다시 매기는 작업에서 조용히 생기는 어긋남이다.
    spans = _slide_spans(deck.html)
    for sid, fid in _mount_bindings(deck.html):
        span = spans.get(sid)
        if span is None:
            problems.append('%s: 없는 슬라이드 %s 에 등록한다' % (fid, sid))
            continue
        segment = deck.html[span[0]:span[1]]
        if not re.search(r'''\bid\s*=\s*["']%s["']''' % re.escape(fid), segment):
            problems.append('%s: %s 에 등록됐는데 %s 안에 그 자산이 없다 — '
                            '발표자는 자산 없는 장에서 → 를 %d번 누르게 된다'
                            % (fid, sid, sid, (counts.get(fid) or 1)))
    return problems


def check_no_external(deck):
    """덱도 단일 파일·외부 요청 0건이어야 한다. 발표장 네트워크는 믿을 것이 못 된다.

    check_tutorial.py 를 그대로 덱에 돌릴 수는 없다 — 그쪽은 meta description 과
    섹션마다의 data-title 까지 요구해서 덱에서는 언제나 실패하고, 슬라이드가 예순 장
    넘어가면 위반 목록이 그 잡음으로 덮인다. 규칙(정규식)만 빌려 온다."""
    problems = []
    for m in ct.RESOURCE_LOAD.finditer(deck.html):
        problems.append('외부 리소스 로드: %s' % m.group(0)[:80])
    for m in ct.NET_CALL.finditer(deck.html):
        problems.append('네트워크 호출: %s' % m.group(0))
    for m in ct.CSS_REMOTE.finditer(deck.html):
        problems.append('CSS 원격 참조: %s' % m.group(0)[:60])
    return problems


def check_script_terminator(deck):
    """대본은 <script type="application/json" id="deck-script"> 안에 있다.
    그 안에 </script 가 한 번이라도 더 나오면 HTML 파서가 거기서 요소를 끊는다.
    덱은 아무 오류 메시지 없이 통째로 죽고, 원인은 대본 한 문장 안에 숨는다.
    XSS 를 다루는 장에서 실제로 나올 수 있는 문자열이라 검사로 잡는다.

    검사 방법은 '세어 본다'가 아니라 '브라우저가 하는 대로 잘라 본다'이다. HTML 파서는
    첫 </script 에서 요소를 끊으므로, 거기서 자른 조각이 온전한 JSON 이면 대본은
    무사한 것이고 아니면 대본 안에 종결자가 들어간 것이다. 여는 태그(<script)는
    파서를 끊지 않으므로 이 검사에 걸리지 않는다 — XSS 를 설명하는 대본은
    "<script> 한 줄을 넣으면" 같은 문장을 실제로 쓴다."""
    m = DECK_SCRIPT_OPEN.search(deck.html)
    if not m:
        return []                     # read_deck 이 이미 걸렀다
    end = CLOSE_SCRIPT.search(deck.html, m.end())
    if not end:
        return ['deck-script 가 닫히지 않았다']
    try:
        json.loads(deck.html[m.end():end.start()])
    except ValueError:
        return ['대본 안에 </script 가 들어 있다 — HTML 파서가 거기서 대본을 끊는다']
    return []


FONT_FLOOR = 24          # px, 1280 좌표계 기준 본문 하한
FONT_FLOOR_MONO = 20     # px, 코드 하한
INLINE_FONT = re.compile(
    r'''<([a-zA-Z][\w-]*)\b[^>]*\bstyle\s*=\s*["'][^"']*font-size\s*:\s*(\d+(?:\.\d+)?)px''')


def check_font_floor(deck):
    """인라인 style 의 font-size 하한. 무대에서 뒷자리가 못 읽는 글자를 막는다.

    **이 함수는 지금 이 덱에서 0개를 잡는다.** 슬라이드 마크업에 손으로 박은
    font-size 가 하나도 없기 때문이다. 그물은 쳐 두되, 그것이 활자 하한을 지키고
    있다고 착각하면 안 된다.

    CSS 규칙 쪽까지 정규식으로 훑는 길은 닫혀 있다. 이 덱은 ASSET:CSS 가 이식해 온
    값(.seq-cap 11.5px · .dia .cap-l 9.5px …)을 DECK:STAGE:CSS 가 .slide 접두사로
    덮어쓰는 구조라, 규칙만 세면 실제로는 지켜지는 38개를 위반이라고 부른다. 진짜
    크기를 알려면 상속·구체성·캐스케이드를 다 풀어야 하고 그건 정규식이 아니라
    브라우저의 일이다.

    그래서 24/20 계약을 실제로 강제하는 곳은 하나뿐이다:
    tools/test_deck_behavior.py 의 test_every_visible_text_is_at_or_above_the_font_floor.
    그쪽은 chromium 이 없으면 skip 하지 않고 **실패한다** — 물러서면 계약이 통째로
    증발하면서 초록불이 뜨기 때문이다. 여기 이 함수는 그 앞의 그물일 뿐이고,
    잡는 것은 앞으로 누가 새로 박을 인라인 값이다."""
    problems = []
    block = SLIDES_BLOCK.search(deck.html)
    if not block:
        return problems
    for tag, size in INLINE_FONT.findall(block.group(1)):
        floor = FONT_FLOOR_MONO if tag in ('code', 'pre') else FONT_FLOOR
        if float(size) < floor:
            problems.append('<%s> 인라인 font-size %spx — 하한 %dpx 미만'
                            % (tag, size, floor))
    return problems


# 설계 7절 「용어 규칙」. 청중이 방어적 프로그래밍을 몰라서 못 하는 개발자라 본편에서
# 쓰는 개념어를 다섯(경계·격리·빨리 죽기와 버티기·폴백·요건 문장)으로 제한했다.
# 아래 열둘은 부록으로 내린 개념의 이름이고 본편 슬라이드·대본 어디에도 나오면 안 된다.
# 설계 문서의 목록과 한 글자씩 같아야 한다.
BANNED_MAIN = ['불변식', '사전조건', '사후조건', '격벽', '회로 차단기', '멱등',
               '백오프', '지터', '값 타입', '검사 예외', '비검사 예외', '리플렉션']
HTML_COMMENT = re.compile(r'<!--.*?-->', re.S)
ANY_TAG = re.compile(r'<[^>]+>')


def _banned_pattern(word):
    # '비검사 예외'가 '검사 예외'로 한 번 더 잡히지 않게 한다.
    if word == '검사 예외':
        return re.compile(r'(?<!비)검사 예외')
    # 프론트엔드 성능 덱의 '컴포지터'가 '지터'로 잡히지 않게 한다.
    if word == '지터':
        return re.compile(r'(?<!컴포)지터')
    return re.compile(re.escape(word))


def check_banned_words(deck):
    """본편 슬라이드 텍스트와 본편 대본의 부록 용어. 주석은 세지 않는다 — 다음 사람에게
    남기는 설명에는 그 이름이 필요하다."""
    problems = []
    spans = _slide_spans(deck.html)
    for sid in deck.main_slides:
        span = spans.get(sid)
        text = ''
        if span:
            text = ANY_TAG.sub(' ', HTML_COMMENT.sub(' ', deck.html[span[0]:span[1]]))
        text += ' ' + ' '.join(deck.script.get(sid, []))
        for word in BANNED_MAIN:
            if _banned_pattern(word).search(text):
                problems.append('%s: 본편에 부록 용어 "%s" — 풀어 쓰거나 부록으로 보내라'
                                % (sid, word))
    return problems


CHECKS = [check_script_present, check_slide_seconds, check_total,
          check_dia_frames, check_no_external, check_script_terminator,
          check_font_floor, check_banned_words]


def main(argv):
    paths = argv[1:]
    if not paths:
        print(__doc__)
        return 2
    failed = False
    for path in paths:
        deck = read_deck(path)
        problems = []
        for check in CHECKS:
            problems.extend(check(deck))
        n_app = len(deck.slides) - len(deck.main_slides)
        total = _main_total(deck)
        print('%s — 본편 %d장(%s) + 부록 %d장'
              % (path, len(deck.main_slides), _fmt(total), n_app))
        for p in problems:
            print('  ✗ %s' % p)
        if problems:
            failed = True
        else:
            print('  ✓ 통과')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

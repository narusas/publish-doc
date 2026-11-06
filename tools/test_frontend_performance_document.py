#!/usr/bin/env python3
"""frontend_performance.html 의 문서 규약 검사.

check_tutorial.py 는 시리즈 공통 규칙만 본다. 이 파일은 그 위에 이 문서의 규칙을 얹는다.

  1. 장의 순서와 제목 (계획 '장 목록')
  2. 사내 식별자·제품 설정·글쓰기 규범 누출 금지 (설계 3·7절)
  3. 장 끝 진행 예고 금지 (설계 7절) — 이 문서는 시리즈의 .nextq 규칙을 쓰지 않는다
  4. 모델값 표시 (설계 3절)

사용법: python3 -m pytest tools/test_frontend_performance_document.py -v
"""
import html
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_tutorial as ct        # noqa: E402  (같은 tools/ 안의 표준 라이브러리 전용 모듈)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, 'frontend_performance.html')

TITLE = '프론트엔드 성능 — 서버는 빨랐는데 화면은 왜 느렸나'

FORBIDDEN = ['cheil', 'ssfshop', 'dspCnr', 'ConttImg', 'Image Manager']

LEAKS = ['열린 긴장', '군더더기 문장', '인지 리듬', '나열의 착지', '화제 테스트', '긴장 점검표',
         '그래프는 평평했다. 응답 시간은 안정적인 것처럼 보였다.',
         '느린 쿼리 진단의 전형을 보여주는 사례로 이보다 나은 것은 없다',
         '남는다, 구멍 두 개가.', '그 답은 운영 서버의 EXPLAIN 한 줄이 쥐고 있다']

CHAPTERS = [
    ('intro',        '개요'),
    ('triage',       '네 가지 증상'),
    ('ttfb',         '서버 시간과 TTFB'),
    ('connection',   '연결과 슬로 스타트'),
    ('cache',        '압축과 캐시'),
    ('parser',       '파서와 프리로드 스캐너'),
    ('cssom',        'CSS와 렌더 블로킹'),
    ('firstpaint',   '첫 픽셀까지의 경로'),
    ('pipeline',     '렌더링 파이프라인'),
    ('mainthread',   '메인 스레드와 이벤트 루프'),
    ('forcedlayout', '강제 동기 레이아웃'),
    ('limits',       '브라우저의 한계'),
    ('jspdoc',       'HTML 구성과 스크립트'),
    ('jscost',       'JS의 비용'),
    ('events',       '이벤트 처리'),
    ('thirdparty',   '광고와 서드파티'),
    ('imgsize',      '이미지 크기'),
    ('imgformat',    '포맷과 이미지 CDN'),
    ('lcpimage',     'LCP 이미지 우선순위'),
    ('layoutshift',  '자리 예약과 CLS'),
    ('spa',          'Vue·React'),
    ('recap',        '같은 페이지를 다시 연다'),
    ('ap-devtools',  '부록 A · DevTools 점검 카드'),
    ('ap-metrics',   '부록 B · 성능 지표 사전'),
    ('ap-checklist', '부록 C · 페이지 작성 체크리스트'),
]

# 🔵 은 심화 장이다. 나머지 장은 🟢 이고, 개요와 부록에는 배지가 없다.
ADVANCED = {'forcedlayout', 'limits', 'spa'}
NO_LEVEL = {'intro', 'ap-devtools', 'ap-metrics', 'ap-checklist'}

SECTION_OPEN = re.compile(r'<section\b([^>]*)>', re.I)
PARAGRAPH = re.compile(r'<p\b[^>]*>(.*?)</p>', re.S | re.I)
H2 = re.compile(r'<h2\b[^>]*>(.*?)</h2>', re.S | re.I)
DIV_TAG = re.compile(r'<(/?)div\b[^>]*>', re.I)
# 이 문서에서 시간·크기로 읽히는 수치
MEASURE = re.compile(r'(\d+(?:\.\d+)?)\s*(ms|초|KB|MB|kb)')


@pytest.fixture(scope='module')
def src():
    with open(DOC, encoding='utf-8') as fh:
        return fh.read()


@pytest.fixture(scope='module')
def sections(src):
    """{장 id: 본문}. 이 문서의 섹션은 중첩되지 않는다."""
    found = {}
    for m in SECTION_OPEN.finditer(src):
        sid = ct.ID_ATTR.search(m.group(1))
        end = src.find('</section>', m.end())
        found[sid.group(1) if sid else None] = src[m.end():end if end > 0 else len(src)]
    return found


def text_of(fragment):
    return html.unescape(re.sub(r'<[^>]+>', '', fragment)).strip()


def div_body(src, start):
    """start 에서 열린 div 의 본문을 중첩 깊이를 세어 돌려준다."""
    depth = 1
    for m in DIV_TAG.finditer(src, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return src[start:m.start()]
    return src[start:]


def without_quizzes(body):
    for _, quiz in ct.iter_quiz_blocks(body):
        body = body.replace(quiz, '')
    return body


def test_checker_passes():
    problems, _ = ct.check(DOC, allow_missing_anchors=False)
    assert problems == [], '\n'.join(problems)


def test_title(src):
    assert '<title>%s</title>' % TITLE in src


def test_chapters_in_order(src):
    found = []
    for attrs in SECTION_OPEN.findall(src):
        sid = ct.ID_ATTR.search(attrs)
        title = ct.DATA_TITLE.search(attrs)
        found.append((sid.group(1) if sid else None,
                      title.group(1) if title else None))
    assert found == CHAPTERS


def test_chapter_headings_carry_the_level_badge(sections):
    wrong = []
    for cid, _ in CHAPTERS:
        if cid in NO_LEVEL:
            continue
        badge = '🔵' if cid in ADVANCED else '🟢'
        heading = H2.search(sections[cid])
        if not heading or not heading.group(1).rstrip().endswith(
                '<span class="lvl">%s</span>' % badge):
            wrong.append(cid)
    assert wrong == []


def test_at_most_one_oneline_per_chapter(sections):
    assert [c for c, b in sections.items() if b.count('class="oneline"') > 1] == []


def test_forbidden_absent(src):
    low = src.lower()
    assert [w for w in FORBIDDEN if w.lower() in low] == []


def test_writing_leaks_absent(src):
    assert [w for w in LEAKS if w in src] == []


def test_no_nextq(src):
    assert 'class="nextq"' not in src


def test_no_trailing_preview(sections):
    """퀴즈 해설은 본문의 끝이 아니므로 빼고 본다."""
    offenders = []
    for cid, body in sections.items():
        paragraphs = PARAGRAPH.findall(without_quizzes(body))
        last = text_of(paragraphs[-1]) if paragraphs else ''
        if '다음 장' in last or '다음은' in last:
            offenders.append((cid, last))
    assert offenders == []


def test_model_values_are_labelled(src):
    marked = [m for m in ct.TAG_OPEN.finditer(src) if 'data-model="1"' in m.group(0)]
    assert marked, 'data-model="1" 이 하나도 없으면 이 검사는 아무것도 보지 않는다'
    missing = []
    for m in marked:
        assert 'demo' in ct.CLASS_ATTR.search(m.group(0)).group(1).split()
        if 'class="model-note"' not in div_body(src, m.end()):
            missing.append(m.group(0))
    assert missing == []


def test_hero_prose_states_only_the_story_numbers(sections):
    """D1 이 생기기 전의 Hero 가 모델값을 먼저 말하면 안 된다. 200ms 와 3초만 허용한다."""
    hero = sections['intro']
    sim = hero.find('id="heroSim"')
    assert sim > 0
    close = hero.find('>', sim) + 1
    prose = hero[:sim] + hero[close + len(div_body(hero, close)):]
    assert {v + u for v, u in MEASURE.findall(text_of(prose))} == {'200ms', '3초'}


def test_triage_chapter_meets_the_chapter_contract(sections):
    body = sections['triage']
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert body.count('class="oneline"') == 1


@pytest.mark.parametrize('cid', ['parser', 'cssom', 'firstpaint'])
def test_browser_chapters_meet_the_chapter_contract(sections, cid):
    body = sections[cid]
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert '<ol>' in div_body(body, body.index('class="devtools"'))
    assert body.count('class="oneline"') == 1
    assert '집필 중' not in body


@pytest.mark.parametrize('cid,link', [('cssom', '#parser'), ('firstpaint', '#cssom')])
def test_chapters_link_their_browser_premise(sections, cid, link):
    head = re.search(r'<p class="prereq">(.*?)</p>', sections[cid], re.S)
    assert head and 'href="%s"' % link in head.group(1)


def test_chapter_7_heading_is_a_problem(sections):
    assert '첫 픽셀까지의 경로' not in H2.search(sections['firstpaint']).group(1)


def test_chapter_7_does_not_oversell_defer(sections):
    prose = text_of(without_quizzes(sections['firstpaint']))
    assert '첫 입력' in prose and '늦' in prose
    assert '0.03' in prose


def test_chapter_7_does_not_say_rendering_waits_for_the_whole_dom(sections):
    """사실 노트 V17: 렌더 차단은 head 쪽의 일이고, 그리기는 파싱 끝을 기다리지 않을 수 있다."""
    prose = text_of(sections['firstpaint'])
    assert '둘 중 늦은 쪽' not in prose
    assert '늦은 쪽을 기다립니다' not in prose
    assert '파싱된 DOM' in prose
    assert 'head의 동기 스크립트' in prose
    assert '가장 늦은 줄이 정합니다' not in prose
    assert '단순화' in prose


def test_chapter_7_states_when_the_font_shift_disappears(sections):
    assert '이동이 없습니다' in text_of(sections['firstpaint'])


def test_chapter_5_does_not_date_the_network_process(sections):
    """사실 노트 V14: 2018년의 '네트워크 스레드'는 현행 구조가 아니다."""
    prose = text_of(sections['parser'])
    assert '네트워크 스레드' not in prose
    assert '네트워크 서비스' in prose


def test_d4_and_d5_are_in_their_chapters(sections):
    assert 'id="scanDemo"' in sections['parser']
    assert 'id="blockDemo"' in sections['firstpaint']
    assert 'data-model="1"' in sections['firstpaint']


def test_hero_note_says_the_folded_sentence(sections):
    assert '실측이 아니라 가정으로 계산한 값' in sections['intro']


PART3_LATE = ['pipeline', 'mainthread', 'forcedlayout', 'limits']


@pytest.mark.parametrize('cid', PART3_LATE)
def test_late_browser_chapters_meet_the_chapter_contract(sections, cid):
    body = sections[cid]
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert '<ol>' in div_body(body, body.index('class="devtools"'))
    assert body.count('class="oneline"') == 1
    assert '집필 중' not in body


@pytest.mark.parametrize('cid,link', [('pipeline', '#firstpaint'), ('mainthread', '#pipeline'),
                                      ('forcedlayout', '#pipeline'), ('forcedlayout', '#mainthread'),
                                      ('limits', '#pipeline')])
def test_late_chapters_link_their_browser_premise(sections, cid, link):
    head = re.search(r'<p class="prereq">(.*?)</p>', sections[cid], re.S)
    assert head and 'href="%s"' % link in head.group(1)


@pytest.mark.parametrize('cid,demo', [('pipeline', 'pipeDemo'), ('mainthread', 'busyDemo'),
                                      ('forcedlayout', 'thrashDemo')])
def test_measured_demos_are_in_their_chapters(sections, cid, demo):
    body = sections[cid]
    at = body.index('id="%s"' % demo)
    text = text_of(div_body(body, body.index('>', at) + 1))
    assert '빠른 기기에서는 차이가 작을 수 있습니다' in text
    assert '이 기기' in text


def test_measured_demos_are_not_model_values(sections):
    """D6~D8은 실제 실행이다. 모델값 표시를 달면 뜻이 뒤집힌다."""
    for cid in PART3_LATE:
        assert 'data-model="1"' not in sections[cid]


def test_d7_does_not_claim_a_scroll_distance(sections):
    """끝난 뒤에 읽는 거리는 점유 중의 스크롤과 점유 뒤의 스크롤을 가르지 못한다."""
    body = sections['mainthread']
    assert '스크롤된 거리' not in text_of(body)
    assert 'data-k="scroll"' not in body


def test_d7_tells_readers_which_duration_to_use_for_scrolling(sections):
    body = sections['mainthread']
    text = text_of(div_body(body, body.index('>', body.index('id="busyDemo"')) + 1))
    assert '스크롤을 확인하려면 1000ms를 고르고' in text


@pytest.mark.parametrize('claim', ['탭을 비운 만큼 어긋납니다', '이쪽 비용도 함께 늘어납니다'])
def test_late_chapters_keep_review_softenings(sections, claim):
    assert [c for c in PART3_LATE if claim in text_of(sections[c])] == []


def test_d6_states_the_compositor_condition(sections):
    body = sections['pipeline']
    text = text_of(div_body(body, body.index('>', body.index('id="pipeDemo"')) + 1))
    assert '조건' in text and '메인 스레드' in text


@pytest.mark.parametrize('claim', ['컴포지터에서만', '컴포지터만', '항상 컴포지터', '언제나 컴포지터',
                                   '메인 스레드와 무관', '공짜로 돈다', 'GPU가 공짜',
                                   '컴포지터 쪽 슬라이드', '컴포지터가 돌렸', '컴포지터가 처리했',
                                   '컴포지터에서 돌았', '컴포지터에서 처리됩니다', '컴포지터가 돌립니다'])
def test_compositor_claims_stay_conditional(sections, claim):
    assert [c for c in PART3_LATE if claim in text_of(sections[c])] == []


@pytest.mark.parametrize('word', ['주인공', '값을 치르', '값을 치를', '거래', '짚어야 합니다', '항목이 가리', '가리킵니다'])
def test_late_chapters_avoid_flagged_wording(sections, word):
    assert [c for c in PART3_LATE if word in text_of(sections[c])] == []


@pytest.mark.parametrize('term', ['컴포지터', '래스터', '레이어', '이벤트 루프', '태스크', '마이크로태스크',
                                  '리페인트', '강제 동기 레이아웃', '레이아웃 스래싱', '렌더링 기회'])
def test_glossary_has_the_late_chapter_terms(src, term):
    assert re.search(r'^\s*"%s":' % re.escape(term), src, re.M)


PART2 = ['ttfb', 'connection', 'cache']
PART3 = ['parser', 'cssom', 'firstpaint', 'pipeline', 'mainthread', 'forcedlayout', 'limits']


@pytest.mark.parametrize('cid', PART2)
def test_network_chapters_meet_the_chapter_contract(sections, cid):
    body = sections[cid]
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert '<ol>' in div_body(body, body.index('class="devtools"'))
    assert body.count('class="oneline"') == 1
    assert '집필 중' not in body


def prose_length(body):
    return len(re.sub(r'\s+', '', text_of(without_quizzes(body))))


def test_part_2_is_shorter_than_part_3(sections):
    assert sum(prose_length(sections[c]) for c in PART2) < sum(prose_length(sections[c]) for c in PART3)
    assert max(prose_length(sections[c]) for c in PART2) < max(prose_length(sections[c]) for c in PART3)


def test_d3_is_a_labelled_model_demo_in_chapter_3(sections):
    body = sections['connection']
    tag = re.search(r'<div[^>]*id="slowDemo"[^>]*>', body)
    assert tag and 'data-model="1"' in tag.group(0)
    assert '실측이 아니라 가정으로 계산한 값' in div_body(body, tag.end())


def test_chapter_2_separates_the_three_clocks(sections):
    prose = text_of(sections['ttfb'])
    for word in ('Waiting for server response', 'Waiting (TTFB)', 'Content download',
                 'Server-Timing', '0.8초', 'Core Web Vitals'):
        assert word in prose


def test_timing_labels_are_the_current_ui_strings(src):
    """사실 노트 V50: Waiting (TTFB) 는 문서의 이름이고, 현행 UI 문자열은 RequestTimingView.ts 의 값이다."""
    assert 'Content Download' not in src
    assert 'DNS Lookup' not in src
    assert 'Timing 탭을 열고 Waiting (TTFB)를' not in src
    assert '이름이 같아도' not in src


def test_chapter_4_reads_cache_hits_from_status_and_size_not_row_count(sections):
    """캐시에서 온 요청도 Network 패널에 줄로 남는다. 사실 노트 V50."""
    prose = text_of(sections['cache'])
    for word in ('(disk cache)', '(memory cache)', 'Status', '304', '줄은 남'):
        assert word in prose
    for claim in ('줄 수가 그대로', '줄이 그대로', '줄에서 사라'):
        assert claim not in prose


def test_chapter_2_states_the_commit_cost_with_the_flush(sections):
    """사실 노트 V8·V40: flush 를 권하는 자리에 커밋의 대가가 같이 있어야 한다."""
    prose = text_of(sections['ttfb'])
    assert '커밋' in prose and '오류 페이지' in prose and 'sendRedirect' in prose
    assert '8kb 이상' in prose
    assert '8KB입니다' not in prose


@pytest.mark.parametrize('claim', ['HTTP 표준이 6개', '표준이 6개', '모든 서버', '반드시 왕복 한 번'])
def test_chapter_3_avoids_v7_claims(sections, claim):
    assert claim not in text_of(sections['connection'])


def test_chapter_3_keeps_v7_conditions(sections):
    prose = text_of(without_quizzes(sections['connection']))
    for word in ('RFC 6928', '실험', '서버 구현', '14600', 'TLS'):
        assert word in prose


def test_chapter_3_does_not_oversell_hints(sections):
    prose = text_of(sections['connection'])
    assert '힌트' in prose
    assert '내비게이션' in prose and 'Safari' in prose


def test_chapter_4_tells_no_cache_from_no_store(sections):
    prose = text_of(sections['cache'])
    for word in ('no-cache', 'no-store', 'max-age', 'ETag', 'If-None-Match', '304', 'pageshow'):
        assert word in prose
    assert 'Chrome' in prose


@pytest.mark.parametrize('term', ['슬로 스타트', '혼잡 윈도우', '다중화', '도메인 샤딩', '재검증', 'bfcache'])
def test_glossary_has_the_network_terms(src, term):
    assert '"%s":' % term in src


PART4 = ['jspdoc', 'jscost', 'events', 'thirdparty']


@pytest.mark.parametrize('cid', PART4)
def test_part_4_chapters_meet_the_chapter_contract(sections, cid):
    body = sections[cid]
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert '<ol>' in div_body(body, body.index('class="devtools"'))
    assert body.count('class="oneline"') == 1
    assert '집필 중' not in body


@pytest.mark.parametrize('cid,link', [('jspdoc', '#parser'), ('jspdoc', '#cssom'), ('jscost', '#mainthread'),
                                      ('events', '#mainthread'), ('thirdparty', '#mainthread'),
                                      ('thirdparty', '#jspdoc')])
def test_part_4_chapters_link_their_browser_premise(sections, cid, link):
    head = re.search(r'<p class="prereq">(.*?)</p>', sections[cid], re.S)
    assert head and 'href="%s"' % link in head.group(1)


@pytest.mark.parametrize('cid', PART4)
def test_part_4_stays_in_the_formal_register(sections, cid):
    prose = text_of(re.sub(r'<pre\b.*?</pre>', ' ', sections[cid], flags=re.S))
    slips = re.findall(r'\S*(?:해요|에요|예요|네요|거든요|는데요|고요|세요|군요|죠)[.?!]', prose)
    assert slips == []


@pytest.mark.parametrize('cid', PART4)
def test_part_4_has_no_end_of_chapter_pointer(sections, cid):
    body = without_quizzes(sections[cid])
    tail = text_of(body[body.index('class="oneline"'):])
    assert '다음 장' not in tail and '다음은' not in tail
    for later in ('jscost', 'events', 'thirdparty', 'imgsize'):
        assert 'href="#%s"' % later not in body[body.index('class="oneline"'):]


def test_chapter_12_uses_the_generic_include_example(sections):
    body = html.unescape(sections['jspdoc'])
    assert 'header.jsp' in body and 'footer.jsp' in body


def test_d9_is_a_labelled_model_demo_in_chapter_12(sections):
    body = sections['jspdoc']
    assert 'id="scriptDemo"' in body
    at = body.index('id="scriptDemo"')
    assert 'data-model="1"' in body[at - 40:at + 60]
    assert 'class="model-note"' in div_body(body, body.index('>', at) + 1)


def test_chapter_12_keeps_the_standard_order_of_defer(sections):
    """V52: Fetch Priority 글의 'after DOMContentLoaded' 는 표준과 반대다."""
    prose = text_of(sections['jspdoc'])
    assert 'DOMContentLoaded' in prose
    assert 'DOMContentLoaded 뒤' not in prose and 'DOMContentLoaded 이후' not in prose


def test_chapter_12_says_module_is_deferred_and_defer_skips_inline(sections):
    prose = text_of(sections['jspdoc'])
    assert 'type=module' in prose or 'type="module"' in prose
    assert '인라인' in prose


def test_chapter_12_does_not_repeat_the_mdn_render_claim(sections):
    """V53: head 의 동기 스크립트는 표준과 Chromium 모두 렌더링 차단으로 다룬다."""
    prose = text_of(sections['jspdoc'])
    assert '렌더링은 막지 않' not in prose
    assert 'In-body parser blocking' in prose


def test_chapter_12_separates_preload_from_preconnect(sections):
    prose = text_of(sections['jspdoc'])
    assert 'preload' in prose and 'preconnect' in prose
    assert '실행하지 않' in prose


def test_chapter_13_does_not_call_unused_bytes_dead_code(sections):
    prose = text_of(sections['jscost'])
    assert 'Unused bytes' in prose
    assert '죽은 코드' not in prose
    assert '아직' in prose


def test_chapter_13_dates_the_v8_claim(sections):
    prose = text_of(sections['jscost'])
    assert '2019' in prose
    assert '2023' in prose


def test_chapter_13_does_not_state_the_timer_clamp(sections):
    """web.dev 5ms 와 표준 4ms 가 어긋난다(V57). 숫자는 11장에 둔다."""
    assert '5ms' not in text_of(sections['jscost']).replace('15ms', '')
    assert 'href="#limits"' in sections['jscost']


def test_chapter_14_links_thrashing_to_chapter_10(sections):
    assert 'href="#forcedlayout"' in sections['events']


def test_chapter_14_keeps_the_scroll_rate_correction(sections):
    """V58: 표준에서 scroll 은 렌더링 갱신마다 대상당 한 번까지다."""
    prose = text_of(sections['events'])
    assert '픽셀마다' not in prose
    assert '렌더링 갱신' in prose
    assert '디바운스' in prose and '스로틀' in prose


def test_chapter_14_keeps_the_passive_conditions(sections):
    prose = text_of(sections['events'])
    assert 'preventDefault' in prose
    assert 'passive: false' in prose
    assert '메인 스레드에서' in prose


def test_chapter_15_states_who_decides_the_trade_off(sections):
    prose = text_of(sections['thirdparty'])
    assert '기획' in prose and '동의' in prose and '측정' in prose


def test_chapter_15_does_not_oversell_deferring(sections):
    prose = text_of(sections['thirdparty'])
    assert '배너' in prose and '늦' in prose
    assert '모든 지표' not in prose
    assert 'id="thirdDemo"' in sections['thirdparty']


def test_chapter_15_states_the_isolation_limits(sections):
    prose = text_of(sections['thirdparty'])
    assert 'iframe' in prose and 'worker' in prose
    assert 'DOM' in prose and '프로세스' in prose


def test_chapter_15_leaves_out_the_removed_audit(sections):
    assert 'Lighthouse' not in sections['thirdparty'].split('class="devtools"')[1].split('</ol>')[0]


def test_chapter_15_does_not_send_readers_to_a_flagged_checkbox(sections):
    """V67: Highlight ads 는 호스트 플래그에 따라 Rendering 탭에서 사라진다."""
    assert 'Highlight ads' not in sections['thirdparty']


@pytest.mark.parametrize('wrong', ['Layout Shift Regions', 'Scrolling Performance Issues', 'Evaluate Script',
                                   'network request blocking'])
def test_part_4_uses_the_current_ui_strings(sections, wrong):
    for cid in PART4:
        assert wrong not in sections[cid]


@pytest.mark.parametrize('cid,labels', [
    ('jspdoc', ['Render-blocking', 'Initiator', 'Render-blocking requests']),
    ('jscost', ['Show Coverage', 'Unused bytes', 'Evaluate script']),
    ('events', ['Scrolling performance issues', 'Event Listeners']),
    ('thirdparty', ['3rd parties', '1st / 3rd party', 'Request conditions', 'Layout shift regions']),
])
def test_part_4_devtools_blocks_name_the_labels(sections, cid, labels):
    block = text_of(div_body(sections[cid], sections[cid].index('class="devtools"')))
    for label in labels:
        assert label in block


@pytest.mark.parametrize('term', ['파서 차단', '코드 분할', '디바운스', '스로틀', 'passive 리스너', '이벤트 위임',
                                  'IntersectionObserver', '서드파티', '태그 관리자', '파사드'])
def test_glossary_has_the_part_4_terms(src, term):
    assert '"%s":' % term in src


PART5 = ['imgsize', 'imgformat', 'lcpimage', 'layoutshift']


@pytest.mark.parametrize('cid', PART5)
def test_part_5_chapters_meet_the_chapter_contract(sections, cid):
    body = sections[cid]
    assert 'class="term"' in body
    assert 'class="quiz"' in body
    assert 'class="devtools"' in body
    assert '<ol>' in div_body(body, body.index('class="devtools"'))
    assert body.count('class="oneline"') == 1
    assert '집필 중' not in body


@pytest.mark.parametrize('cid,link', [('imgsize', '#limits'), ('imgformat', '#limits'), ('imgformat', '#cache'),
                                      ('lcpimage', '#parser'), ('lcpimage', '#mainthread'),
                                      ('layoutshift', '#pipeline'), ('layoutshift', '#firstpaint')])
def test_part_5_chapters_link_their_browser_premise(sections, cid, link):
    head = re.search(r'<p class="prereq">(.*?)</p>', sections[cid], re.S)
    assert head and 'href="%s"' % link in head.group(1)


@pytest.mark.parametrize('cid', PART5)
def test_part_5_stays_in_the_formal_register(sections, cid):
    prose = text_of(re.sub(r'<pre\b.*?</pre>', ' ', sections[cid], flags=re.S))
    slips = re.findall(r'\S*(?:해요|에요|예요|네요|거든요|는데요|고요|세요|군요|죠)[.?!]', prose)
    assert slips == []


@pytest.mark.parametrize('cid', PART5)
def test_part_5_has_no_end_of_chapter_pointer(sections, cid):
    body = without_quizzes(sections[cid])
    tail = text_of(body[body.index('class="oneline"'):])
    assert '다음 장' not in tail and '다음은' not in tail
    for later in ('imgformat', 'lcpimage', 'layoutshift', 'spa'):
        assert 'href="#%s"' % later not in body[body.index('class="oneline"'):]


def section_of(src, cid):
    start = src.index('<section id="%s"' % cid)
    return src[start:src.index('</section>', start)]


def test_no_jxl_or_avif_percentages(src):
    """V3·V4·V72: 포맷의 지원율과 절감 비율을 백분율로 쓰지 않는다."""
    assert not re.search(r'\d\s*%', text_of(section_of(src, 'imgformat')))
    for line in text_of(src[:src.index('<script')]).splitlines():
        if re.search(r'JPEG XL|AVIF|WebP', line):
            assert not re.search(r'\d\s*%', line), line
    assert '지원율' not in src


@pytest.mark.parametrize('claim', ['Edge 15', 'Edge는 15', '주요 브라우저 모두 JPEG XL'])
def test_chapter_17_keeps_the_jpeg_xl_verdict(sections, claim):
    assert claim not in text_of(sections['imgformat'])


def test_chapter_17_states_the_jpeg_xl_scope(sections):
    prose = text_of(sections['imgformat'])
    for word in ('155', '158', 'Safari', '17', 'caniuse', '정지 이미지', '점진 표시'):
        assert word in prose


def test_chapter_17_keeps_the_image_cdn_a_concept(sections, src):
    body = sections['imgformat']
    prose = text_of(body)
    assert src.count('Akamai') <= 1
    for word in ('캐시 키', 'Vary', '품질', '변환', 'Accept'):
        assert word in prose
    assert not re.search(r'[?&](?:w|width|imwidth|fm|format|q|quality|auto)=', html.unescape(body))


def test_chapter_17_does_not_repeat_the_stale_accept_sentence(sections):
    assert 'HTML 요청에만' not in text_of(sections['imgformat'])


def test_chapter_18_names_the_four_parts(sections):
    prose = text_of(sections['lcpimage'])
    for word in ('Time to first byte', 'Resource load delay', 'Resource load duration', 'Element render delay'):
        assert word in prose


def test_chapter_18_separates_discovery_from_priority(sections):
    prose = text_of(sections['lcpimage'])
    assert 'fetchpriority' in prose and 'preload' in prose and 'loading="lazy"' in prose
    assert 'decoding' in prose and '힌트' in prose
    assert '캐러셀' in prose and '배경 이미지' in prose
    assert '한두 장' in prose


def test_chapter_19_does_not_call_the_font_shift_certain(sections):
    prose = text_of(sections['layoutshift'])
    assert '첫 페인트에 맞춰' in prose and '이동이 없' in prose
    assert 'href="#firstpaint"' in sections['layoutshift']


def test_chapter_19_states_the_cls_rules(sections):
    prose = text_of(sections['layoutshift'])
    for word in ('영향 비율', '거리 비율', '1초', '5초', 'aspect-ratio', '스켈레톤', 'hadRecentInput'):
        assert word in prose


@pytest.mark.parametrize('cid', PART5)
def test_part_5_model_numbers_carry_the_label(sections, cid):
    """모델이 정한 시각을 쓰는 문단은 표시나 #heroSim 링크를 함께 둔다."""
    offenders = []
    body = re.sub(r'<div class="demo".*?(?=<h3|<div class="devtools")', ' ', without_quizzes(sections[cid]), flags=re.S)
    for block in re.findall(r'<(?:p|table)\b.*?</(?:p|table)>', body, flags=re.S):
        if re.search(r'\b(?:3049|2809|2801|2850|2695|2953|2048|1962|1765|2108|2300|2562|2044|4013)ms', block):
            if '모델값' not in block and '#heroSim' not in block:
                offenders.append(text_of(block)[:60])
    assert offenders == []


def test_part_5_says_the_phrase_once_per_chapter_with_numbers(sections):
    for cid in PART5:
        body = sections[cid]
        assert '실측이 아니라 가정으로 계산한 값' in body or 'href="#heroSim"' in body


def test_d12_is_a_labelled_model_demo_in_chapter_19(sections):
    body = sections['layoutshift']
    tag = re.search(r'<div[^>]*id="shiftDemo"[^>]*>', body)
    assert tag and 'data-model="1"' in tag.group(0)
    assert 'class="model-note"' in div_body(body, tag.end())


def test_d11_is_not_a_model_demo(sections):
    tag = re.search(r'<div[^>]*id="srcsetDemo"[^>]*>', sections['imgsize'])
    assert tag and 'data-model' not in tag.group(0)


@pytest.mark.parametrize('cid,labels', [
    ('imgsize', ['Rendered size', 'Intrinsic size', 'Current source', 'devicePixelRatio', 'Improve image delivery']),
    ('imgformat', ['Type', 'Headers', 'Vary', 'Accept', 'Improve image delivery']),
    ('lcpimage', ['LCP breakdown', 'LCP request discovery', 'Priority', 'Resource load delay', 'Element render delay']),
    ('layoutshift', ['Layout shift regions', 'Layout shifts', 'Layout shift culprits', 'Worst cluster']),
])
def test_part_5_devtools_blocks_name_the_labels(sections, cid, labels):
    block = text_of(div_body(sections[cid], sections[cid].index('class="devtools"')))
    for label in labels:
        assert label in block


@pytest.mark.parametrize('wrong', ['Layout Shift Regions', 'Layout Shift Culprits', 'Highlight ads', 'LCP by phase',
                                   'Image delivery의', 'Rendered Size', 'Intrinsic Size'])
def test_part_5_uses_the_current_ui_strings(sections, wrong):
    for cid in PART5:
        assert wrong not in sections[cid]


@pytest.mark.parametrize('term', ['DPR', 'CSS 픽셀', 'srcset', 'sizes', '이미지 CDN', '콘텐츠 협상', 'Vary', '캐시 키',
                                  '세션 윈도우', '스켈레톤', '불안정 요소'])
def test_glossary_has_the_part_5_terms(src, term):
    assert '"%s":' % term in src


# --- 20·21장, 부록, 용어집, 퀴즈 --------------------------------------------------

NUMBERED = [cid for cid, _ in CHAPTERS if cid not in NO_LEVEL]
SPEC_TERMS = ['TTFB', 'RTT', '슬로 스타트', '프리로드 스캐너', 'CSSOM', '렌더 트리', '리플로우', '리페인트',
              '컴포지터', '래스터', '레이어', '이벤트 루프', '태스크', '마이크로태스크', 'Long Task', 'LCP', 'INP',
              'CLS', 'TBT', '하이드레이션', 'DPR', '이미지 CDN']
LAST = ['spa', 'recap', 'ap-devtools', 'ap-metrics', 'ap-checklist']
REGISTER_SLIP = re.compile(r'\S*(?:해요|에요|예요|네요|거든요|는데요|고요|세요|군요|죠)[.?!]')


def glossary_keys(src):
    return set(ct.GLOSSARY_KEY.findall(ct.GLOSSARY_BLOCK.search(src).group(1)))


def test_every_chapter_has_a_quiz(sections):
    assert len(NUMBERED) == 21
    assert [cid for cid in NUMBERED if 'class="quiz"' not in sections[cid]] == []


def test_hero_has_no_quiz(sections):
    assert 'class="quiz"' not in sections['intro']


def test_quiz_count_at_least_22(src):
    assert len(ct.QUIZ_OPEN.findall(src)) >= 22


def test_at_least_twelve_demos(src):
    assert len(ct.DEMO_TAG.findall(src)) >= 12


def test_glossary_covers_spec_terms(src):
    assert [t for t in SPEC_TERMS if t not in glossary_keys(src)] == []


@pytest.mark.parametrize('term', ['CSR', 'SSR', 'SPA', '스트리밍 SSR', '소프트 내비게이션', 'LoAF', 'FCP'])
def test_glossary_has_the_last_chapter_terms(src, term):
    assert term in glossary_keys(src)


def test_loaf_is_expanded(src, sections):
    assert 'Long Animation Frames' in src[src.index('"LoAF":'):][:200]
    assert 'Long Animation Frames' in text_of(sections['ap-metrics'])


def test_no_chapter_is_left_unwritten(src):
    assert '집필 중' not in src


@pytest.mark.parametrize('cid', LAST)
def test_last_sections_stay_in_the_formal_register(sections, cid):
    prose = text_of(re.sub(r'<pre\b.*?</pre>', ' ', sections[cid], flags=re.S))
    assert REGISTER_SLIP.findall(prose) == []


@pytest.mark.parametrize('cid', ['spa', 'recap'])
def test_last_chapters_have_no_end_of_chapter_pointer(sections, cid):
    body = without_quizzes(sections[cid])
    tail = text_of(body[body.index('class="oneline"'):])
    assert '다음 장' not in tail and '다음은' not in tail
    assert sections[cid].count('class="oneline"') == 1


@pytest.mark.parametrize('word', ['이 장에서', '이 문서는', '이 문서에서', '앉아 있', '살펴보', '알아보', '지금까지', '마지막으로', '주인공', '값을 치르', '놀랍',
                                  '극적', '여정', '비로소'])
def test_last_chapters_avoid_flagged_wording(sections, word):
    for cid in ('spa', 'recap'):
        assert word not in text_of(without_quizzes(sections[cid]))


def test_spa_chapter_meets_the_chapter_contract(sections):
    body = sections['spa']
    assert 'class="term"' in body and 'class="devtools"' in body and 'class="quiz"' in body
    assert 'class="prereq"' in body
    assert '<span class="lvl">🔵</span>' in body


@pytest.mark.parametrize('link', ['#parser', '#mainthread', '#ttfb'])
def test_spa_chapter_links_its_premise(sections, link):
    prereq = re.search(r'<p class="prereq">.*?</p>', sections['spa'], flags=re.S).group(0)
    assert 'href="%s"' % link in prereq


@pytest.mark.parametrize('api', ['useEffect', 'useState', 'ref(', 'reactive(', 'createApp', 'createSSRApp', 'hydrateRoot',
                                 'renderToString', 'renderToPipeableStream', 'onMounted', 'Suspense', 'getServerSideProps',
                                 'useFetch', 'use client'])
def test_spa_chapter_has_no_api_detail(sections, api):
    assert api not in html.unescape(sections['spa'])


def test_spa_chapter_names_next_and_nuxt_without_settings(sections):
    prose = text_of(sections['spa'])
    assert 'Next' in prose and 'Nuxt' in prose
    assert 'next.config' not in prose and 'nuxt.config' not in prose


def test_spa_chapter_answers_the_deferred_case(sections):
    prose = text_of(without_quizzes(sections['spa']))
    for word in ('CSR', 'SSR', '하이드레이션', '스트리밍'):
        assert word in prose
    assert 'API' in prose and '백엔드' in prose and 'fetch&#40;' in sections['spa']
    assert 'fetch(' not in sections['spa']


def test_spa_chapter_keeps_the_v82_v85_limits(sections):
    prose = text_of(without_quizzes(sections['spa']))
    assert 'SPA' in prose and '곧 CSR' in prose          # V82: SPA 가 곧 CSR 은 아니다
    assert '상태 코드' in prose                            # V85: 스트리밍의 대가
    assert 'TBT' in prose and 'INP' in prose               # V83·V84: 일찍 보여도 일은 줄지 않는다
    assert 'Chrome 151' in prose and '실험' in prose        # V86
    for claim in ('2027', '몇 배', '수 분', '몇 분'):
        assert claim not in prose


def test_spa_chapter_says_what_stays_and_what_changes(sections):
    body = sections['spa']
    table = next(t for t in re.findall(r'<table\b.*?</table>', body, flags=re.S) if '그대로' in t)
    for link in ('#cache', '#pipeline', '#mainthread', '#thirdparty', '#imgsize', '#lcpimage', '#layoutshift'):
        assert 'href="%s"' % link in table


def test_spa_chapter_is_short(sections):
    lengths = [prose_length(sections[c]) for c in ('mainthread', 'jscost', 'lcpimage')]
    assert prose_length(sections['spa']) < min(lengths)


def test_spa_chapter_has_no_model_numbers(sections):
    prose = text_of(without_quizzes(sections['spa']))
    assert not re.search(r'\b\d{3,4}ms', prose)


def test_spa_devtools_block_names_the_labels(sections):
    block = text_of(div_body(sections['spa'], sections['spa'].index('class="devtools"')))
    for label in ('Initiator', 'Waterfall', 'LCP request discovery', 'Request is discoverable in initial document',
                  'Evaluate script'):
        assert label in block


def test_recap_has_a_quiz_but_no_devtools_block(sections):
    assert 'class="devtools"' not in sections['recap']
    assert 'class="quiz"' in sections['recap']


def test_recap_heading_is_a_problem(sections):
    assert re.search(r'<h2>[^<]*[까나]\s*<span class="lvl">🟢</span></h2>', sections['recap'])


def test_recap_demo_is_labelled_and_separate_from_hero(sections):
    tag = re.search(r'<div[^>]*id="recapSim"[^>]*>', sections['recap'])
    assert tag and 'data-model="1"' in tag.group(0) and 'class="demo"' in tag.group(0)
    assert 'class="model-note"' in div_body(sections['recap'], tag.end())


def test_recap_says_field_data_decides(sections):
    prose = text_of(without_quizzes(sections['recap']))
    assert '실측이 아니라 가정으로 계산한 값' in prose
    assert '실사용 데이터' in prose and '배포' in prose and '75퍼센타일' in prose
    assert 'href="#heroSim"' in sections['recap'] and 'href="#layoutshift"' in sections['recap']


@pytest.mark.parametrize('claim', ['합격했', '좋음 기준을 넘', '좋음입니다', 'CLS가 0', 'CLS는 0', 'CLS를 0', '% 개선', '%가 줄',
                                   '모두 빨라', '전부 빨라', '보장'])
def test_recap_does_not_overclaim(sections, claim):
    assert claim not in text_of(without_quizzes(sections['recap']))


def test_recap_model_numbers_carry_the_label(sections):
    """모델이 정한 시각을 쓰는 문단과 표는 표시나 #heroSim 링크를 함께 둔다."""
    offenders = []
    body = re.sub(r'<div[^>]*id="recapSim".*?(?=<h3|<div class="oneline")', ' ', without_quizzes(sections['recap']), flags=re.S)
    for block in re.findall(r'<(?:p|table|li)\b.*?</(?:p|table|li)>', body, flags=re.S):
        # 200ms 는 Hero의 서버 로그, 곧 이야기의 값이다.
        if re.search(r'\b(?!200ms)\d{3,4}ms|\b0\.(?:21|03)\b', text_of(block)):
            if '모델값' not in block and '#heroSim' not in block:
                offenders.append(text_of(block)[:60])
    assert offenders == []


def test_recap_closes_on_the_scene_and_the_readers_page(sections):
    body = without_quizzes(sections['recap'])
    assert body.count('elapsed=200ms') >= 1
    close = text_of(PARAGRAPH.findall(body[:body.index('class="oneline"')])[-1])
    assert '내 ' in close or '자기 ' in close or '여러분' in close


def test_appendix_a_covers_four_symptoms(src, sections):
    body = sections['ap-devtools']
    labels = re.findall(r"id: '\w+', label: '([^']+)', diagnosis", src)
    assert len(labels) == 4
    for label in labels:
        assert label in text_of(body)
    assert len(re.findall(r'<table\b', body)) == 4
    for head in ('패널', '표시', '판단'):
        assert body.count('<th>%s</th>' % head) == 4


@pytest.mark.parametrize('label', [
    'Waiting for server response', 'Render-blocking requests', 'FCP', 'Live metrics', 'LCP breakdown', 'LCP request discovery',
    'Resource load delay', 'Element render delay', 'Rendered size', 'Intrinsic size', 'Priority', 'Interactions', 'Long Task',
    'Input delay', 'Processing duration', 'Presentation delay', 'INP breakdown', '3rd parties', 'Evaluate script',
    'Layout shift regions', 'Layout shifts', 'Layout shift culprits', 'Worst cluster', 'Unsized image element'])
def test_appendix_a_reuses_the_verified_labels(sections, label):
    assert label in text_of(sections['ap-devtools'])


@pytest.mark.parametrize('wrong', ['Layout Shift Regions', 'Layout Shift Culprits', 'Waiting (TTFB)', 'LCP by phase', 'Highlight ads',
                                   'Rendered Size', '보라색'])
def test_appendix_a_avoids_the_stale_labels(sections, wrong):
    assert wrong not in sections['ap-devtools']


def test_appendix_a_links_the_chapters(sections):
    for cid in ('ttfb', 'lcpimage', 'mainthread', 'layoutshift'):
        assert 'href="#%s"' % cid in sections['ap-devtools']


@pytest.mark.parametrize('metric', ['TTFB', 'FCP', 'LCP', 'INP', 'CLS', 'TBT', 'Long Task', 'LoAF'])
def test_appendix_b_defines_every_metric(sections, metric):
    rows = re.findall(r'<tr>.*?</tr>', sections['ap-metrics'], flags=re.S)
    assert any(text_of(r).startswith(metric) for r in rows)


@pytest.mark.parametrize('value', ['0.8초', '1.8초', '3초', '2.5초', '4초', '200ms', '500ms', '0.1', '0.25', '50ms',
                                   '75퍼센타일', 'Chromium 계열'])
def test_appendix_b_uses_the_note_values(sections, value):
    assert value in text_of(sections['ap-metrics'])


def test_appendix_b_separates_core_web_vitals(sections):
    prose = text_of(sections['ap-metrics'])
    assert 'Core Web Vitals' in prose and '랩' in prose and '필드' in prose


def test_appendix_c_follows_the_jsp_order(sections):
    prose = text_of(sections['ap-checklist'])
    marks = ['header.jsp', 'head', '본문', 'footer.jsp', '응답 헤더', '배포']
    places = [prose.index(m) for m in marks]
    assert places == sorted(places)


@pytest.mark.parametrize('word', ['preconnect', 'Critical CSS', 'font-display', 'defer', 'fetchpriority', 'loading="lazy"', 'srcset',
                                  'sizes', 'width', 'height', 'picture', '자리', 'flush', 'Cache-Control'])
def test_appendix_c_has_the_html_and_image_items(sections, word):
    assert word in text_of(sections['ap-checklist'])


def test_appendix_c_is_a_checklist_with_chapter_links(sections):
    body = sections['ap-checklist']
    assert len(re.findall(r'<ul class="check">', body)) >= 5
    for cid in ('ttfb', 'connection', 'firstpaint', 'jspdoc', 'lcpimage', 'imgsize', 'layoutshift', 'thirdparty', 'cache'):
        assert 'href="#%s"' % cid in body


def test_progress_key_is_this_documents(src):
    assert 'feperf:' in src
    assert 'defprog:' not in src


# devtools-frontend main 의 UI 문자열과 다른 표기. 왼쪽을 쓰면 독자가 패널에서 찾지 못한다.
@pytest.mark.parametrize('wrong', [
    'Layout Shift Regions', 'Layer Borders', 'Compositing Reasons', 'Unused Bytes', 'Partially presented',
    'Early Hints Headers', 'processing time', 'back/forward cache 항목', 'Layout Shift 표시', '보라색'])
def test_document_avoids_labels_the_devtools_source_does_not_have(src, wrong):
    assert wrong not in src


@pytest.mark.parametrize('stale', ['래스터 스레드', '주인공', '값을 치', '함정에 빠', '셈이고요', '으니까요', '막는 중'])
def test_document_avoids_flagged_wording(src, stale):
    assert stale not in src


def test_script_initiator_steps_state_the_big_rows_condition(sections):
    for cid in ('parser', 'spa'):
        step = next(t for t in re.findall(r'<li>.*?</li>', sections[cid], flags=re.S) if 'Script' in t and 'Initiator' in t)
        assert 'Big request rows' in step


def test_loaf_is_expanded_where_the_body_names_it(sections):
    for cid in ('forcedlayout', 'thirdparty'):
        assert 'data-t="LoAF">LoAF</span>(Long Animation Frames)' in sections[cid]


def test_rtt_has_a_term_in_the_body(src):
    assert 'class="term" data-t="RTT"' in src


def test_no_process_words_in_the_source(src):
    for word in ('사실 노트', '사용자 결정', '확인하지 않았다', '설계 3절', '설계 5절'):
        assert word not in src


def test_devtools_names_carry_the_version_caveat(sections):
    for cid in ('triage', 'ap-devtools'):
        assert '2026년 11월의 Chrome 기준' in text_of(sections[cid])


def test_chapter_12_lead_agrees_with_the_inline_script(sections):
    assert '외부 <code>&lt;script src&gt;</code>가 한 줄도 없습니다' in sections['jspdoc']


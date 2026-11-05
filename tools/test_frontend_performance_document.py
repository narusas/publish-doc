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


def test_progress_key_is_this_documents(src):
    assert 'feperf:' in src
    assert 'defprog:' not in src

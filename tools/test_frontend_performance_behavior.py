#!/usr/bin/env python3
"""frontend_performance.html 의 동작 테스트. 브라우저가 없으면 skip 하지 않고 실패한다.

데모의 계산부는 window 에 노출된 순수 함수이고, 여기서 그 함수를 직접 부른다.
화면을 클릭해서 검사하는 것은 함수와 화면을 잇는 배선을 볼 때뿐이다.

픽스처:
  src      문서 원문
  page     기본 뷰포트로 한 번 연 페이지. 모듈 안에서 공유하므로 상태를 바꾸지 않는 검사용
  browser  조건을 바꿔 새 페이지를 여는 함수.
           browser(width=360, height=740, block_storage=True, reduced_motion=True,
                   storage={'feperf:키': '원문 문자열'})
           돌려준 페이지의 .errors 에 페이지 예외가 쌓인다.

고치는 법: python3 -m playwright install chromium
사용법: python3 -m pytest tools/test_frontend_performance_behavior.py -v
"""
import json
import os

import pytest

try:
    from playwright import sync_api as playwright_api
except ImportError as exc:                    # pragma: no cover - 설치 안 된 기계
    playwright_api = None
    IMPORT_ERROR = exc

NO_BROWSER = ('데모 테스트는 브라우저를 요구한다 — %s.\n'
              '설치: python3 -m playwright install chromium')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'frontend_performance.html')
DOC = 'file://' + PATH

# localStorage 를 읽는 것만으로 예외가 나는 환경(차단된 사이트 데이터)을 흉내 낸다.
BLOCK_STORAGE = """
Object.defineProperty(window, 'localStorage', {
  get() { throw new DOMException('blocked', 'SecurityError'); }
});
"""


@pytest.fixture(scope='module')
def src():
    with open(PATH, encoding='utf-8') as fh:
        return fh.read()


@pytest.fixture(scope='module')
def chromium():
    if playwright_api is None:
        pytest.fail(NO_BROWSER % IMPORT_ERROR)
    with playwright_api.sync_playwright() as p:
        try:
            instance = p.chromium.launch()
        except Exception as exc:              # pragma: no cover - 브라우저 미설치
            pytest.fail(NO_BROWSER % exc)
        yield instance
        instance.close()


@pytest.fixture(scope='module')
def page(chromium):
    pg = chromium.new_page()
    pg.goto(DOC)
    yield pg
    pg.close()


@pytest.fixture
def browser(chromium):
    contexts = []

    def open_page(width=1280, height=800, block_storage=False,
                  reduced_motion=False, storage=None):
        ctx = chromium.new_context(
            viewport={'width': width, 'height': height},
            reduced_motion='reduce' if reduced_motion else 'no-preference')
        contexts.append(ctx)
        if storage:
            ctx.add_init_script('Object.entries(%s).forEach(([k, v]) => '
                                'localStorage.setItem(k, v));' % json.dumps(storage))
        if block_storage:
            ctx.add_init_script(BLOCK_STORAGE)
        pg = ctx.new_page()
        pg.errors = []
        pg.on('pageerror', lambda e: pg.errors.append(str(e)))
        pg.goto(DOC)
        return pg

    yield open_page
    for ctx in contexts:
        ctx.close()


# --- 껍데기 -------------------------------------------------------------------

def test_the_page_loads_without_errors(browser):
    assert browser().errors == []


def test_toc_lists_every_section(page):
    assert page.evaluate("document.querySelectorAll('#toc a').length") == 25


def test_toc_numbers_appendices_by_letter(page):
    nums = page.evaluate("[...document.querySelectorAll('#toc a .num')].map(n => n.textContent)")
    assert nums[:3] == ['·', '1', '2']
    assert nums[21] == '21'
    assert nums[22:] == ['A', 'B', 'C']


def test_no_horizontal_scroll_at_360(browser):
    pg = browser(width=360, height=740)
    assert pg.evaluate("""() => {
        const d = document.documentElement;
        return d.scrollWidth <= d.clientWidth && document.body.scrollWidth <= document.body.clientWidth;
    }""")
    # html 의 overflow-x:hidden 이 넘침을 가릴 수 있으므로 본문 요소의 오른쪽 끝을 직접 잰다.
    # 표와 코드 블록은 자기 상자 안에서 밀리는 것이 정해진 동작이라 그 안쪽은 빼고 본다.
    over = pg.evaluate("""() => [...document.querySelectorAll('#content *')]
        .filter(el => !el.closest('.tw, pre'))
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


def test_table_scrolls_inside_its_box_at_360(browser):
    pg = browser(width=360, height=740)
    assert pg.evaluate("""() => [...document.querySelectorAll('.tw')].every(
        w => w.getBoundingClientRect().right <= document.documentElement.clientWidth + 1)""")


def test_shell_survives_blocked_storage(browser):
    pg = browser(block_storage=True)
    assert pg.errors == []
    assert pg.evaluate("document.querySelectorAll('#toc a').length") == 25
    pg.click('#triageDemo .pick[data-k="blank"]')
    assert pg.errors == []


def test_shell_survives_corrupted_storage(browser):
    pg = browser(storage={'feperf:visited': '{깨진 값', 'feperf:solved': '"문자열"'})
    assert pg.errors == []
    assert pg.evaluate("document.querySelector('#progPct').textContent").endswith('%')


def test_reset_clears_only_this_documents_keys(browser):
    pg = browser(storage={'feperf:visited': '["intro"]', 'defprog:visited': '["intro"]'})
    pg.on('dialog', lambda d: d.accept())
    with pg.expect_navigation():
        pg.click('#resetBtn')
    assert pg.evaluate("localStorage.getItem('defprog:visited')") == '["intro"]'
    assert pg.evaluate("Object.keys(localStorage).filter(k => k === 'feperf:solved')") == []


def test_quiz_grades_and_remembers(browser):
    pg = browser()
    answer = pg.evaluate("document.querySelector('#triage .quiz').dataset.answer")
    qid = pg.evaluate("document.querySelector('#triage .quiz').dataset.qid")
    pg.click('#triage .quiz .opt[data-opt="%s"]' % answer)
    assert pg.evaluate("document.querySelector('#triage .quiz .explain').classList.contains('show')")
    assert qid in json.loads(pg.evaluate("localStorage.getItem('feperf:solved')"))


def test_term_shows_its_definition(browser):
    pg = browser()
    pg.focus('#triage .term')
    assert pg.evaluate("document.querySelector('#tooltip').classList.contains('show')")


def test_glossary_opens_and_filters(browser):
    pg = browser()
    pg.click('#glossaryBtn')
    pg.fill('#gSearch', 'INP')
    assert pg.evaluate("document.querySelectorAll('#gList .g-item').length") >= 1


# --- D2 · 증상 분기기 ---------------------------------------------------------

def test_triage_has_four_symptoms(page):
    assert page.evaluate('Triage.SYMPTOMS.map(s => s.id)') == [
        'blank', 'lateimg', 'nointeract', 'shift']


@pytest.mark.parametrize('sid,chapters', [
    ('blank', ['ttfb', 'connection', 'cssom', 'firstpaint', 'jspdoc']),
    ('lateimg', ['parser', 'imgsize', 'imgformat', 'lcpimage']),
    ('nointeract', ['mainthread', 'jscost', 'events', 'thirdparty']),
    ('shift', ['thirdparty', 'layoutshift']),
])
def test_each_symptom_routes_to_existing_chapters(page, sid, chapters):
    route = page.evaluate('id => Triage.route(id)', sid)
    assert route['chapters'] == chapters
    assert page.evaluate('ids => ids.filter(i => !document.getElementById(i))', chapters) == []
    assert len(route['steps']) >= 3
    assert route['label'] and route['diagnosis']


def test_unknown_symptom_is_null(page):
    assert page.evaluate("Triage.route('x')") is None


@pytest.mark.parametrize('sid', ['blank', 'lateimg', 'nointeract', 'shift'])
def test_picking_a_symptom_draws_its_route(browser, sid):
    """장 링크는 프로퍼티로 붙으므로 check_tutorial.py 의 앵커 검사가 보지 못한다."""
    pg = browser()
    pg.click('#triageDemo .pick[data-k="%s"]' % sid)
    route = pg.evaluate('id => Triage.route(id)', sid)
    out = pg.evaluate("""() => ({
        diagnosis: document.querySelector('#triageOut .verdict').textContent,
        steps: document.querySelectorAll('#triageOut ol li').length,
        links: [...document.querySelectorAll('#triageOut a.link')].map(a => a.getAttribute('href')),
    })""")
    assert route['diagnosis'] in out['diagnosis']
    assert out['steps'] == len(route['steps'])
    assert out['links'] == ['#' + c for c in route['chapters']]


def test_symptom_buttons_come_from_the_data(page):
    labels = page.evaluate("[...document.querySelectorAll('#triageDemo .pick')].map(b => b.textContent)")
    assert labels == page.evaluate('Triage.SYMPTOMS.map(s => s.label)')


def test_picked_button_reports_its_state(browser):
    pg = browser()
    pg.click('#triageDemo .pick[data-k="shift"]')
    assert pg.evaluate("""[...document.querySelectorAll('#triageDemo .pick')]
        .map(b => b.getAttribute('aria-pressed'))""") == ['false', 'false', 'false', 'true']

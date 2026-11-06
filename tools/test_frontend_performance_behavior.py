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
import html
import json
import os
import re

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
            # 초기화 스크립트는 이동할 때마다 다시 돈다. 한 번만 심어야 새로고침 뒤의
            # 저장소 상태를 검사할 수 있다.
            ctx.add_init_script("if(!sessionStorage.getItem('test:seeded')){"
                                "sessionStorage.setItem('test:seeded', '1');"
                                'Object.entries(%s).forEach(([k, v]) => '
                                'localStorage.setItem(k, v));}' % json.dumps(storage))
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
    # html·body 의 overflow-x:clip 은 넘친 부분을 잘라 scrollWidth 에서 지운다. 잘린 내용은
    # 독자가 볼 수 없으므로 본문 요소의 오른쪽 끝을 직접 잰다.
    # 표와 코드 블록은 자기 상자 안에서 밀리는 것이 정해진 동작이라 그 안쪽은 빼고 본다.
    over = pg.evaluate("""() => [...document.querySelectorAll('#content *')]
        .filter(el => !el.closest('.tw, pre'))
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


def test_sidebar_stays_in_view_on_scroll(browser):
    """body 가 스크롤 컨테이너가 되면 sticky 가 풀려 목차와 진행률이 화면 밖으로 사라진다."""
    pg = browser(width=1280, height=800)
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, 1500)")
    assert pg.evaluate('window.scrollY') == 1500
    assert pg.evaluate("document.querySelector('#sidebar').getBoundingClientRect().top") == 0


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
    # feperf:probe 는 문서가 다시 쓰지 않는 키다. visited 는 새로고침 뒤 스크롤스파이가
    # 곧바로 다시 저장하므로, 지워졌는지를 판별하는 데 쓸 수 없다.
    pg = browser(storage={'feperf:probe': '1', 'defprog:visited': '["intro"]'})
    assert pg.evaluate("localStorage.getItem('feperf:probe')") == '1'
    pg.on('dialog', lambda d: d.accept())
    with pg.expect_navigation():
        pg.click('#resetBtn')
    assert pg.evaluate("localStorage.getItem('feperf:probe')") is None
    assert pg.evaluate("localStorage.getItem('defprog:visited')") == '["intro"]'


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
    ('nointeract', ['mainthread', 'forcedlayout', 'jscost', 'events', 'thirdparty']),
    ('shift', ['firstpaint', 'thirdparty', 'layoutshift']),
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


# --- D1 · 로드 모델 -----------------------------------------------------------

FIX_IDS = ['earlyFlush', 'preconnect', 'criticalCss', 'fontSwap', 'deferJs', 'splitJs',
           'deferThirdParty', 'reserveSlots', 'responsiveImg', 'modernFormat',
           'lcpPriority', 'noLazyLcp']


def simulate(page, net=None, fixes=None):
    return page.evaluate('([net, fixes]) => LoadModel.simulate({net, fixes})',
                         [net or {}, fixes or []])


def base(page):
    return simulate(page)


def transfer(page, size, warm=False, rtt=100, mbps=10):
    return page.evaluate('a => LoadModel.transfer(a)',
                         {'bytes': size, 'rttMs': rtt, 'mbps': mbps, 'warm': warm})


def rounds(page, size, warm=False):
    return transfer(page, size, warm)['rounds']


def test_defaults_and_fix_ids(page):
    assert page.evaluate('LoadModel.DEFAULTS') == {
        'rttMs': 100, 'mbps': 10, 'cpuX': 4, 'serverMs': 200}
    assert page.evaluate('LoadModel.FIXES.map(f => f.id)') == FIX_IDS


def test_each_fix_names_an_existing_chapter(page):
    fixes = page.evaluate('LoadModel.FIXES')
    assert all(f['label'] for f in fixes)
    assert page.evaluate('ids => ids.filter(i => !document.getElementById(i))',
                         [f['chapter'] for f in fixes]) == []


def test_transfer_counts_slow_start_rounds(page):
    # 초기 윈도우 10세그먼트 × 1460B. 매 왕복 두 배. 사실 노트 V7.
    assert rounds(page, 14600) == 1
    assert rounds(page, 14601) == 2
    assert rounds(page, 100000) == 3


def test_transfer_waits_a_round_trip_per_window_until_the_link_fills(page):
    # 왕복 1회분 바이트(10Mbps × 100ms = 125000B)보다 윈도우가 작으면 RTT 가 시간을 정한다.
    assert transfer(page, 14600)['ms'] == 12
    assert transfer(page, 14601)['ms'] == 100
    # 윈도우가 왕복 1회분을 넘어서면 대역폭이 시간을 정한다. RTT 를 바꿔도 전송 시간이 그대로다.
    big = 10 ** 7
    assert transfer(page, big, rtt=1)['ms'] == pytest.approx(big / 1250, rel=0.01)


def test_transfer_of_nothing_is_free(page):
    assert transfer(page, 0) == {'rounds': 0, 'ms': 0}


def test_warm_connection_costs_fewer_rounds(page):
    for size in (14600, 100000, 500000):
        assert rounds(page, size, warm=True) <= rounds(page, size)
    assert rounds(page, 100000, warm=True) < rounds(page, 100000)


def test_cold_ttfb_is_four_round_trips_plus_server(page):
    # DNS·TCP·TLS·요청
    assert base(page)['marks']['ttfb'] == 600


def test_baseline_matches_the_story(page):
    assert 2800 <= base(page)['marks']['lcp'] <= 3400


def test_marks_are_ordered(page):
    m = base(page)['marks']
    assert m['ttfb'] < m['fcp'] <= m['lcp']


def test_server_time_is_not_the_bottleneck(page):
    # 서버를 0ms 로 만들어도 LCP 는 정확히 200ms 만 준다. 이 테스트가 Hero의 논지다.
    slow = simulate(page, {'serverMs': 200})['marks']['lcp']
    fast = simulate(page, {'serverMs': 0})['marks']['lcp']
    assert slow - fast == 200


def test_same_input_same_output(page):
    assert simulate(page, fixes=['deferJs']) == simulate(page, fixes=['deferJs'])


def test_fix_order_does_not_matter(page):
    assert simulate(page, fixes=['deferJs', 'preconnect']) == simulate(
        page, fixes=['preconnect', 'deferJs'])


def test_cpu_multiplier_delays_first_input(page):
    assert (simulate(page, {'cpuX': 6})['marks']['firstInput']
            > simulate(page, {'cpuX': 1})['marks']['firstInput'])


def test_rtt_delays_ttfb(page):
    assert simulate(page, {'rttMs': 200})['marks']['ttfb'] == 1000


@pytest.mark.parametrize('fix,metric', [
    ('criticalCss', 'fcp'), ('deferJs', 'fcp'), ('lcpPriority', 'lcp'), ('noLazyLcp', 'lcp'),
    ('responsiveImg', 'lcp'), ('modernFormat', 'lcp'), ('splitJs', 'firstInput'),
    ('deferThirdParty', 'firstInput'), ('preconnect', 'lcp'),
])
def test_each_fix_moves_its_metric(page, fix, metric):
    assert simulate(page, fixes=[fix])['marks'][metric] < base(page)['marks'][metric]


def test_preconnect_saves_exactly_the_three_connection_round_trips(page):
    assert (base(page)['marks']['lcp'] - simulate(page, fixes=['preconnect'])['marks']['lcp']
            == 3 * page.evaluate('LoadModel.DEFAULTS.rttMs'))


def test_first_request_on_a_new_connection_pays_its_round_trip(page):
    spans = {s['id']: s for s in base(page)['spans']}
    assert spans['thumbs']['start'] == spans['imgConnect']['end']
    # 서드파티와 같은 규칙이다. 연결 뒤 요청 1왕복을 지나야 바이트가 온다.
    assert spans['thirdTag']['end'] - spans['thirdTag']['start'] > 100
    assert spans['thumbs']['end'] - spans['thumbs']['start'] == 100 + transfer(page, 120000)['ms']


def test_early_flush_moves_fcp(page):
    fixed = simulate(page, fixes=['earlyFlush'])['marks']
    assert fixed['fcp'] < base(page)['marks']['fcp']
    assert fixed['ttfb'] < base(page)['marks']['ttfb']


def test_every_fix_changes_the_result(page):
    start = base(page)
    keys = lambda r: (r['marks'], r['cls'])
    assert [f for f in FIX_IDS if keys(simulate(page, fixes=[f])) == keys(start)] == []


def test_reserving_slots_removes_banner_and_image_shift(page):
    assert base(page)['cls'] == 0.21
    assert simulate(page, fixes=['reserveSlots'])['cls'] == 0.03


def test_font_replacement_shift_is_there_with_or_without_swap(page):
    """사실 노트 V21: FOIT 와 FOUT 는 CLS 에 같은 영향을 준다. swap 이 이동을 새로 만들지 않는다."""
    assert simulate(page, fixes=['fontSwap'])['cls'] == base(page)['cls']


def test_all_fixes_leave_the_font_shift(page):
    assert simulate(page, fixes=FIX_IDS)['cls'] == 0.03


def test_font_swap_moves_fcp_and_keeps_cls(page):
    fixed = simulate(page, fixes=['fontSwap'])
    assert fixed['marks']['fcp'] < base(page)['marks']['fcp']
    assert fixed['cls'] > 0


def test_font_swap_shift_survives_reserved_slots(page):
    # 설계 7장: 폰트 교체의 CLS. 슬롯을 예약해도 글꼴이 바뀌며 생기는 이동은 남는다.
    assert simulate(page, fixes=['fontSwap', 'reserveSlots'])['cls'] > 0


def test_all_fixes_beat_each_single_fix(page):
    everything = simulate(page, fixes=FIX_IDS)['marks']
    for fix in FIX_IDS:
        single = simulate(page, fixes=[fix])['marks']
        assert everything['lcp'] <= single['lcp']


def test_no_single_fix_delays_a_mark_at_default_net(page):
    """기본 조건에서만 성립한다. 다른 조건의 예외는 아래 test_trade_offs_are_on_screen 이 본다."""
    start = base(page)['marks']
    for fix in FIX_IDS:
        after = simulate(page, fixes=[fix])['marks']
        assert [k for k in after if after[k] > start[k]] == [], fix


def test_no_fix_raises_cls(page):
    start = base(page)['cls']
    assert [f for f in FIX_IDS if simulate(page, fixes=[f])['cls'] > start] == []


# 한 번 켤 때 나빠지는 전이를 전부 모은다. 값은 [켜기 전 개선, 켠 개선, 지표, 전, 후, 켠 뒤 가정].
WORSE = """([ids, nets]) => {
    const out = [];
    const read = r => ({...r.marks, cls: r.cls});
    nets.forEach(net => {
        for(let mask = 0; mask < (1 << ids.length); mask++){
            const fixes = ids.filter((_, i) => mask & (1 << i));
            const before = read(LoadModel.simulate({net, fixes}));
            ids.forEach((id, i) => {
                if(mask & (1 << i)) return;
                const r = LoadModel.simulate({net, fixes: [...fixes, id]});
                const after = read(r);
                Object.keys(after).forEach(k => {
                    if(after[k] > before[k]) out.push([fixes, id, k, before[k], after[k], r.assumptions]);
                });
            });
        }
    });
    return out;
}"""

# Sim 은 장 사이에 공유된다. 7장 D5 와 15장 D10 의 토글은 한 상태 위에서 섞인다.
SHARED_TOGGLES = ['criticalCss', 'fontSwap', 'deferJs', 'deferThirdParty', 'reserveSlots']
NET_GRID = [{'rttMs': r, 'mbps': m, 'cpuX': c, 'serverMs': v}
            for r in (10, 100, 400) for m in (1, 10, 100) for c in (1, 4, 6) for v in (0, 200, 1000)]
# 표시에서 지표를 부르는 말
METRIC_WORD = {'fcp': '첫 픽셀', 'lcp': 'LCP', 'firstInput': '첫 입력', 'cls': 'CLS'}
TRADE_OFF_LINE = {'deferJs': 'defer:', 'criticalCss': 'Critical CSS:', 'fontSwap': 'font-display: swap:'}


@pytest.mark.parametrize('nets', [[{}], NET_GRID], ids=['default-net', 'net-grid'])
def test_trade_offs_are_on_screen(page, nets):
    """토글을 어떤 순서로 켜도, 지표가 나빠지면 그 개선의 가정 줄이 그 지표를 말하고 있어야 한다."""
    worse = page.evaluate(WORSE, [SHARED_TOGGLES, nets])
    assert worse, '예외가 없다면 이 검사는 아무것도 보지 않는다'
    unexplained = []
    for fixes, fix, key, before, after, assumptions in worse:
        line = [a for a in assumptions if a.startswith(TRADE_OFF_LINE.get(fix, '없음'))]
        if not line or METRIC_WORD[key] not in line[0]:
            unexplained.append((fixes, fix, key, before, after))
    assert unexplained == []


def test_default_net_exceptions_are_exactly_the_known_ones(page):
    worse = page.evaluate(WORSE, [SHARED_TOGGLES, [{}]])
    assert {(w[1], w[2]) for w in worse} == {
        ('deferJs', 'firstInput'), ('criticalCss', 'fcp'), ('criticalCss', 'lcp')}


@pytest.mark.parametrize('fixes,fix,metric,before,after', [
    (['criticalCss'], 'deferJs', 'firstInput', 2264, 2312),
    (['splitJs'], 'deferJs', 'firstInput', 1672, 1832),
    (['deferJs', 'deferThirdParty'], 'criticalCss', 'fcp', 1248, 1284),
])
def test_reported_trade_offs_hold(page, fixes, fix, metric, before, after):
    """본문을 쓰는 태스크가 이 수치를 인용한다. 모델이 바뀌면 여기서 먼저 안다."""
    assert simulate(page, fixes=fixes)['marks'][metric] == before
    assert simulate(page, fixes=fixes + [fix])['marks'][metric] == after


def test_every_combination_stays_near_its_neighbours(page):
    """12개 전체 조합은 페인트가 태스크 경계로 밀려 예외가 더 있다. 그 사실은 상시 가정 줄이 말하고
    여기서는 폭만 묶는다."""
    worse = page.evaluate(WORSE.replace(', r.assumptions', ''), [FIX_IDS, [{}]])
    assert max(w[4] - w[3] for w in worse if w[2] != 'cls') <= 160
    assert '늦어지는 경우' in ' '.join(base(page)['assumptions'])


def test_turning_fixes_on_in_order_keeps_paint_moving_forward(page):
    """21장은 개선을 차례로 켠다."""
    previous = base(page)['marks']
    for n in range(1, len(FIX_IDS) + 1):
        marks = simulate(page, fixes=FIX_IDS[:n])['marks']
        assert marks['fcp'] <= previous['fcp'] and marks['lcp'] <= previous['lcp'], FIX_IDS[n - 1]
        previous = marks


def test_unknown_fix_is_ignored(page):
    assert simulate(page, fixes=['없는개선']) == base(page)


def test_missing_net_fields_use_defaults(page):
    assert simulate(page, {'rttMs': 100}) == base(page)


def test_spans_have_the_declared_shape(page):
    for fixes in ([], FIX_IDS):
        spans = simulate(page, fixes=fixes)['spans']
        assert spans
        assert all(set(s) == {'id', 'lane', 'start', 'end', 'label'} for s in spans)
        assert all(0 <= s['start'] <= s['end'] for s in spans)
        assert len({s['id'] for s in spans}) == len(spans)


@pytest.mark.parametrize('fixes', [[], FIX_IDS, ['deferJs'], ['deferThirdParty'], ['criticalCss']])
def test_a_lane_does_one_thing_at_a_time(page, fixes):
    """타임라인은 레인마다 한 줄이다. 겹치면 막대가 서로를 가린다."""
    lanes = {}
    for s in simulate(page, fixes=fixes)['spans']:
        lanes.setdefault(s['lane'], []).append(s)
    for spans in lanes.values():
        spans.sort(key=lambda s: s['start'])
        for a, b in zip(spans, spans[1:]):
            assert a['end'] <= b['start'], (a, b)


def test_banner_lands_after_first_paint(page):
    """이동 점수를 매기려면 이미 그려진 화면이 있어야 한다."""
    for fixes in [[]] + [[f] for f in FIX_IDS]:
        r = simulate(page, fixes=fixes)
        banner = [s for s in r['spans'] if s['id'] == 'banner'][0]
        assert banner['end'] > r['marks']['fcp'], fixes


def test_assumptions_state_conditions_and_every_resource(page):
    text = ' '.join(simulate(page)['assumptions'])
    for needle in ('100ms', '10Mbps', '4×', '200ms', '14600', '실험', '서버 구현'):
        assert needle in text
    for res in page.evaluate('Object.values(LoadModel.RESOURCES)'):
        assert '%s %gKB' % (res['label'], res['bytes'] / 1000) in text
    assert '한 번' in text


@pytest.mark.parametrize('needle', [
    '첫 페인트는 폰트를 기다립니다', '폰트는 레이아웃 뒤에 요청', 'lazy 이미지는 레이아웃 뒤에 요청',
    '디코드 15ms', '페인트 5ms', '광고 서버 400ms', '초기값의 4배',
])
def test_assumptions_state_what_decides_the_numbers(page, needle):
    assert needle in ' '.join(base(page)['assumptions'])


@pytest.mark.parametrize('line,needles', [
    # 사실 노트의 'D1 모델 가정 대조'에서 단순화로 판정한 것들
    ('페인트:', ['block 기간', '3초', '렌더 트리 뒤']),
    ('파싱:', ['단순화', '도착하는 대로']),
    ('이미지:', ['단순화', '스캐너']),
    ('연결:', ['단순화', '캐시', 'TLS']),
    ('모델 CLS:', ['폰트 교체 0.03', 'swap 여부', '폰트보다 먼저 그려', '단순화', '이동이 없습니다']),
])
def test_assumptions_mark_simplifications(page, line, needles):
    found = [a for a in base(page)['assumptions'] if a.startswith(line)]
    assert len(found) == 1
    assert [n for n in needles if n not in found[0]] == []


def test_critical_css_line_states_the_font_face_condition(page):
    """V21: 나머지 CSS가 폰트 발견을 막지 않으려면 @font-face 가 인라인에 있어야 한다."""
    extra = simulate(page, fixes=['criticalCss'])['tradeOffs']
    assert len(extra) == 1 and '@font-face' in extra[0]


def test_trade_offs_are_the_lines_of_fixes_that_are_on(page):
    assert base(page)['tradeOffs'] == []
    both = simulate(page, fixes=['deferJs', 'fontSwap'])
    assert len(both['tradeOffs']) == 2
    assert all(line in both['assumptions'] for line in both['tradeOffs'])


def test_base_marks_can_be_rebuilt_from_the_assumptions(page):
    """가정 줄만으로 기준 FCP 와 배너 시점을 다시 계산할 수 있어야 한다."""
    r = base(page)
    spans = {s['id']: s for s in r['spans']}
    cpu = 4
    # 폰트 도착이 초기화 태스크(4개로 나뉨) 안에 떨어지면 그 태스크 끝에서 페인트한다.
    init, step = spans['init'], (spans['init']['end'] - spans['init']['start']) // 4
    boundary = next(init['start'] + step * i for i in range(1, 5)
                    if init['start'] + step * i > spans['font']['end'])
    assert r['marks']['fcp'] == boundary + 5 * cpu
    assert spans['adServer']['end'] == spans['tagRun']['end'] + 100 + 400
    assert spans['banner']['end'] == spans['adServer']['end'] + transfer(page, 40000, warm=True)['ms']
    assert r['marks']['lcp'] == spans['lcpImage']['end'] + (15 + 5) * cpu


@pytest.mark.parametrize('fix,words', [
    ('deferJs', ['첫 픽셀', '첫 입력', 'LCP']),
    ('criticalCss', ['첫 픽셀', 'LCP', '첫 입력']),
    ('fontSwap', ['첫 픽셀', 'CLS', '0.03']),
    ('deferThirdParty', ['배너']),
    ('earlyFlush', ['커밋', '오류 페이지']),
])
def test_conditional_lines_state_the_trade_off(page, fix, words):
    lines = simulate(page, fixes=[fix])['assumptions']
    extra = [a for a in lines if a not in base(page)['assumptions']]
    assert len(extra) == 1
    assert [w for w in words if w not in extra[0]] == []


def test_assumptions_follow_the_net(page):
    assert '250ms' in ' '.join(simulate(page, {'rttMs': 250})['assumptions'])


def test_resource_table_covers_the_plan(page):
    assert {'html', 'css', 'js', 'thirdParty', 'font', 'lcpImage'} <= set(
        page.evaluate('Object.keys(LoadModel.RESOURCES)'))


# --- D1 · 공유 상태 -----------------------------------------------------------

def test_sim_starts_at_defaults(browser):
    pg = browser()
    assert pg.evaluate('Sim.get()') == {'net': pg.evaluate('LoadModel.DEFAULTS'), 'fixes': []}


def test_sim_get_hands_out_a_copy(browser):
    pg = browser()
    pg.evaluate("Sim.get().fixes.push('deferJs'); Sim.get().net.rttMs = 1")
    assert pg.evaluate('Sim.get()')['fixes'] == []
    assert pg.evaluate('Sim.get()')['net']['rttMs'] == 100


def test_sim_notifies_subscribers(browser):
    pg = browser()
    assert pg.evaluate("""() => {
        const seen = [];
        const off = Sim.subscribe(s => seen.push(s.fixes.length));
        Sim.setFix('deferJs', true);
        Sim.setFix('deferJs', false);
        off();
        Sim.setFix('deferJs', true);
        return seen;
    }""") == [1, 0]


def test_sim_keeps_fixes_in_declared_order(browser):
    pg = browser()
    pg.evaluate("Sim.setFix('noLazyLcp', true); Sim.setFix('earlyFlush', true)")
    assert pg.evaluate('Sim.get().fixes') == ['earlyFlush', 'noLazyLcp']


def test_sim_ignores_unknown_fix_and_bad_net(browser):
    pg = browser()
    pg.evaluate("""Sim.setFix('없는개선', true);
                   Sim.setNet({rttMs: 'x', mbps: -1, cpuX: NaN, nope: 1});""")
    assert pg.evaluate('Sim.get()') == {'net': pg.evaluate('LoadModel.DEFAULTS'), 'fixes': []}


def test_sim_reset_restores_defaults_and_notifies(browser):
    pg = browser()
    assert pg.evaluate("""() => {
        Sim.setFix('deferJs', true); Sim.setNet({rttMs: 50});
        let calls = 0; Sim.subscribe(() => calls++);
        Sim.reset();
        return calls;
    }""") == 1
    assert pg.evaluate('Sim.get()') == {'net': pg.evaluate('LoadModel.DEFAULTS'), 'fixes': []}


def test_sim_persists_under_feperf_key(browser):
    pg = browser()
    pg.evaluate("Sim.setFix('deferJs', true); Sim.setNet({rttMs: 50})")
    saved = json.loads(pg.evaluate("localStorage.getItem('feperf:sim')"))
    assert saved['fixes'] == ['deferJs']
    pg.reload()
    state = pg.evaluate('Sim.get()')
    assert state['fixes'] == ['deferJs']
    assert state['net']['rttMs'] == 50


@pytest.mark.parametrize('raw', [
    '{깨진 값', '"문자열"', 'null', '[]', '{"fixes":"x","net":null}',
    '{"fixes":["없는개선"],"net":{"rttMs":"x","mbps":-1,"cpuX":0,"serverMs":1e9}}',
])
def test_corrupt_saved_sim_resets(browser, raw):
    pg = browser(storage={'feperf:sim': raw})
    assert pg.errors == []
    assert pg.evaluate('Sim.get()') == {'net': pg.evaluate('LoadModel.DEFAULTS'), 'fixes': []}


def test_saved_sim_keeps_the_valid_part(browser):
    pg = browser(storage={'feperf:sim': '{"fixes":["없는개선","deferJs"],"net":{"rttMs":50,"mbps":-1}}'})
    state = pg.evaluate('Sim.get()')
    assert state['fixes'] == ['deferJs']
    assert state['net'] == {'rttMs': 50, 'mbps': 10, 'cpuX': 4, 'serverMs': 200}


def test_blocked_storage_still_works(browser):
    pg = browser(block_storage=True)
    pg.evaluate("Sim.setFix('deferJs', true)")
    assert pg.evaluate('Sim.get().fixes') == ['deferJs']
    assert pg.errors == []


# --- D1 · 화면 ----------------------------------------------------------------

RUNNING = "document.querySelector('#heroSim .lv').dataset.running"
SCRUB = "document.querySelector('#heroSim input[type=range]').value"
SCRUB_MAX = "document.querySelector('#heroSim input[type=range]').max"

# 장에 들어갈 D1 을 흉내 낸다. 7·15·21장의 마운트가 이 모양이다.
MOUNT = """opts => {
    const d = document.createElement('div');
    d.className = 'demo';
    d.id = 'probe';
    document.querySelector('#triage').appendChild(d);
    LoadView.mount(d, opts);
}"""


def show_hero(pg):
    pg.evaluate("""document.documentElement.style.scrollBehavior = 'auto';
                   document.querySelector('#heroSim').scrollIntoView({block: 'center'})""")


def mark_text(pg, root, mark):
    return pg.evaluate("([r, m]) => document.querySelector(r + ' [data-mark=\"' + m + '\"]').textContent",
                       [root, mark])


def test_hero_placeholder_is_gone(src):
    assert '이 자리에 들어옵니다' not in src


def test_hero_shows_the_base_marks(browser):
    pg = browser()
    marks = pg.evaluate('LoadModel.simulate({}).marks')
    for key, value in marks.items():
        assert str(value) in mark_text(pg, '#heroSim', key)


def test_hero_numbers_match_the_model(page):
    """Hero 본문은 200ms 와 약 3초를 쓴다. 둘 다 모델의 기준 출력이어야 한다."""
    assert page.evaluate('LoadModel.DEFAULTS.serverMs') == 200
    r = base(page)
    assert round(r['marks']['lcp'] / 1000) == 3
    assert round(max(r['marks']['lcp'], r['marks']['firstInput']) / 1000) == 3


def test_hero_stays_base_when_fixes_on(browser):
    pg = browser()
    before = mark_text(pg, '#heroSim', 'lcp')
    pg.evaluate("""LoadModel.FIXES.forEach(f => Sim.setFix(f.id, true));
                   Sim.setNet({rttMs: 20, mbps: 100})""")
    assert mark_text(pg, '#heroSim', 'lcp') == before
    pg.reload()
    assert mark_text(pg, '#heroSim', 'lcp') == before


def test_hero_has_no_controls(browser):
    pg = browser()
    assert pg.evaluate("document.querySelectorAll('#heroSim [data-fix], #heroSim [data-net]').length") == 0


def test_model_note_survives_mount(browser):
    """소스만 보는 문서 검사는 마운트가 표시를 지워도 모른다. 설계 3절: 모델값은 늘 보여야 한다."""
    pg = browser()
    show_hero(pg)
    note = pg.locator('#heroSim .model-note')
    assert note.count() == 1
    assert note.is_visible()
    assert '모델값' in note.inner_text()
    assert '실측이 아니라 가정으로 계산한 값' in note.inner_text()
    items = pg.evaluate("[...document.querySelectorAll('#heroSim .model-note details li')].map(l => l.textContent)")
    assert items == pg.evaluate('LoadModel.simulate({}).assumptions')


def test_assumption_details_fold_and_open(browser):
    """사용자 결정: 표시와 한 문장은 늘 보이고, 가정 목록은 접어 둔다."""
    pg = browser()
    show_hero(pg)
    item = pg.locator('#heroSim .model-note details li').first
    assert pg.evaluate("document.querySelector('#heroSim .model-note details').open") is False
    assert not item.is_visible()
    pg.click('#heroSim .model-note summary')
    assert item.is_visible()


def test_trade_off_lines_stay_out_of_the_fold(browser):
    """조건부 트레이드오프는 해당할 때 보여야 한다. 접힌 목록에 숨기면 안 된다."""
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['deferJs']})
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#probe').scrollIntoView()")
    visible = pg.locator('#probe .model-note > ul')
    assert not visible.is_visible()
    pg.click('#probe [data-fix="deferJs"]')
    assert visible.is_visible()
    lines = pg.evaluate("[...document.querySelectorAll('#probe .model-note > ul li')].map(l => l.textContent)")
    assert lines == pg.evaluate("LoadModel.simulate({fixes: ['deferJs']}).tradeOffs")
    assert lines[0].startswith('defer:')
    folded = pg.evaluate("[...document.querySelectorAll('#probe .model-note details li')].map(l => l.textContent)")
    assert not set(lines) & set(folded)
    pg.click('#probe [data-fix="deferJs"]')
    assert not visible.is_visible()


def test_remount_leaves_one_note_body(browser):
    pg = browser()
    pg.evaluate("LoadView.mount(document.querySelector('#heroSim'), {frozen: 'base'})")
    assert pg.locator('#heroSim .model-note details').count() == 1
    assert pg.locator('#heroSim .model-note > ul').count() == 1


def test_toggle_keeps_the_playhead_where_the_reader_put_it(browser):
    pg = browser(reduced_motion=True)
    pg.evaluate(MOUNT, {'fixes': ['deferJs']})
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#probe').scrollIntoView()")
    pg.click('#probe [data-step][data-mark="ttfb"]')
    pg.click('#probe [data-fix="deferJs"]')
    assert pg.evaluate("document.querySelector('#probe .lv-scrub').value") == '600'


def test_mount_adds_a_model_note_when_the_markup_has_none(browser):
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['deferJs']})
    assert '모델값' in pg.locator('#probe .model-note').inner_text()
    assert pg.locator('#probe .model-note details li').count() >= 4


def test_timeline_draws_every_span(browser):
    pg = browser()
    assert pg.evaluate("document.querySelectorAll('#heroSim .lv-bar').length") == len(
        pg.evaluate('LoadModel.simulate({}).spans'))


def test_no_verdict_on_a_single_load(browser):
    """설계 3절: 로드 한 번에 합격 판정을 내리지 않는다."""
    text = browser().locator('#heroSim').inner_text()
    assert '합격' not in text.replace('합격 판정을 내리지 않습니다', '')
    for word in ('좋음', '나쁨', '개선 필요'):
        assert word not in text


def test_fix_toggle_drives_the_shared_state(browser):
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['deferJs', 'criticalCss'], 'net': False})
    assert pg.locator('#probe [data-fix]').count() == 2
    before = mark_text(pg, '#probe', 'fcp')
    pg.click('#probe [data-fix="deferJs"]')
    assert pg.evaluate('Sim.get().fixes') == ['deferJs']
    assert pg.get_attribute('#probe [data-fix="deferJs"]', 'aria-pressed') == 'true'
    assert mark_text(pg, '#probe', 'fcp') != before
    assert pg.errors == []


def test_two_views_share_one_state(browser):
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['deferThirdParty']})
    pg.evaluate("""() => {
        const d = document.createElement('div');
        d.className = 'demo'; d.id = 'probe2';
        document.querySelector('#recap').appendChild(d);
        LoadView.mount(d, {fixes: ['deferThirdParty']});
    }""")
    pg.click('#probe [data-fix="deferThirdParty"]')
    assert pg.get_attribute('#probe2 [data-fix="deferThirdParty"]', 'aria-pressed') == 'true'
    assert mark_text(pg, '#probe', 'firstInput') == mark_text(pg, '#probe2', 'firstInput')


def test_mount_ignores_unknown_fix_ids(browser):
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['없는개선', 'deferJs']})
    assert pg.locator('#probe [data-fix]').count() == 1
    assert pg.errors == []


def test_net_state_reaches_a_mounted_view(browser):
    pg = browser()
    pg.evaluate(MOUNT, {'fixes': ['deferJs']})
    assert pg.locator('[data-net]').count() == 0
    pg.evaluate('Sim.setNet({rttMs: 200})')
    assert pg.evaluate('Sim.get().net.rttMs') == 200
    assert '1000' in mark_text(pg, '#probe', 'ttfb')


def test_saved_state_reaches_a_new_view(browser):
    pg = browser(storage={'feperf:sim': '{"fixes":["deferJs"],"net":{}}'})
    pg.evaluate(MOUNT, {'fixes': ['deferJs']})
    assert pg.get_attribute('#probe [data-fix="deferJs"]', 'aria-pressed') == 'true'


def test_steps_move_the_playhead(browser):
    pg = browser(reduced_motion=True)
    show_hero(pg)
    pg.click('#heroSim [data-step][data-mark="ttfb"]')
    first = pg.evaluate("document.querySelector('#heroSim input[type=range]').value")
    pg.click('#heroSim [data-step][data-mark="lcp"]')
    second = pg.evaluate("document.querySelector('#heroSim input[type=range]').value")
    marks = pg.evaluate('LoadModel.simulate({}).marks')
    assert (int(first), int(second)) == (marks['ttfb'], marks['lcp'])


def test_scrub_reports_what_is_running(browser):
    pg = browser(reduced_motion=True)
    show_hero(pg)
    pg.fill('#heroSim input[type=range]', '550')
    assert '서버' in pg.locator('#heroSim .lv-now').inner_text()


def test_filmstrip_shows_the_page_filling_in(browser):
    pg = browser(reduced_motion=True)
    state = pg.evaluate("""() => Object.fromEntries(
        [...document.querySelectorAll('#heroSim [data-step]')]
            .map(b => [b.dataset.mark, b.querySelector('.lv-shot').dataset.s]))""")
    assert 'text' not in state['ttfb'].split()
    assert 'text' in state['fcp'].split()
    assert 'img' in state['lcp'].split()
    assert 'ready' in state['firstInput'].split()
    assert 'banner' in state['banner'].split()


def test_autoplay_starts_when_visible(browser):
    pg = browser()
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'")


def test_reduced_motion_has_no_autoplay(browser):
    pg = browser(reduced_motion=True)
    show_hero(pg)
    pg.wait_for_timeout(300)
    assert pg.evaluate(RUNNING) == 'false'
    assert pg.locator('#heroSim [data-step]').count() >= 4
    assert not pg.locator('#heroSim [data-play]').is_visible()
    pg.click('#heroSim [data-step][data-mark="fcp"]')
    assert pg.evaluate(RUNNING) == 'false'


def test_offscreen_demo_stops(browser):
    pg = browser()
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'")
    pg.evaluate("document.querySelector('#recap').scrollIntoView()")
    # 재생은 6초면 저절로 끝난다. 그보다 훨씬 빨리 멈췄는지, 재생선이 끝에 닿기 전인지를 봐야
    # 관찰자가 없어도 통과하는 일이 없다.
    pg.wait_for_function(RUNNING + " === 'false'", timeout=1500)
    held = pg.evaluate(SCRUB)
    assert int(held) < int(pg.evaluate(SCRUB_MAX))
    pg.wait_for_timeout(300)
    assert pg.evaluate(SCRUB) == held


def test_demo_resumes_when_scrolled_back(browser):
    pg = browser()
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'")
    pg.evaluate("document.querySelector('#recap').scrollIntoView()")
    pg.wait_for_function(RUNNING + " === 'false'", timeout=1500)
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'", timeout=1500)


def test_nothing_runs_before_the_demo_is_seen(browser):
    pg = browser(width=1280, height=300)
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, 0)")
    pg.wait_for_timeout(200)
    assert pg.evaluate(RUNNING) == 'false'


def test_play_button_toggles(browser):
    pg = browser()
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'")
    pg.click('#heroSim [data-play]')
    assert pg.evaluate(RUNNING) == 'false'
    pg.click('#heroSim [data-play]')
    assert pg.evaluate(RUNNING) == 'true'


def test_scrubbing_stops_playback(browser):
    pg = browser()
    show_hero(pg)
    pg.wait_for_function(RUNNING + " === 'true'")
    pg.fill('#heroSim input[type=range]', '1000')
    assert pg.evaluate(RUNNING) == 'false'


def test_timeline_fits_360(browser):
    pg = browser(width=360, height=740)
    pg.evaluate(MOUNT, {'fixes': FIX_IDS, 'net': True})
    assert pg.errors == []
    for root in ('#heroSim', '#probe'):
        over = pg.evaluate("""r => [...document.querySelectorAll(r + ', ' + r + ' *')]
            .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
            .map(el => el.tagName + '.' + el.className)""", root)
        assert over == []
    # 막대 안 글자가 프레임 밖으로 잘리는지가 아니라 프레임 자체가 들어오는지를 본다.
    assert pg.evaluate("""() => {
        const b = [...document.querySelectorAll('#heroSim [data-step]')]
            .map(el => el.getBoundingClientRect());
        return b.every(r => r.width >= 40) && new Set(b.map(r => Math.round(r.top))).size === 1;
    }""")


# --- D4 · 파서와 스캐너 -------------------------------------------------------

SCAN_STATE = "document.querySelector('#scanDemo').dataset"


def steps(page):
    return page.evaluate('Scanner.STEPS')


def found_by(page, i):
    return page.evaluate('i => Scanner.discoveredBy(i)', i)


def res_line(page, rid):
    return page.evaluate('id => Scanner.RESOURCES.find(r => r.id === id).line', rid)


def show_scan(pg):
    pg.evaluate("""document.documentElement.style.scrollBehavior = 'auto';
                   document.querySelector('#scanDemo').scrollIntoView({block: 'center'})""")


def test_scanner_steps_have_the_declared_shape(page):
    all_steps = steps(page)
    assert len(all_steps) >= 8
    assert all({'line', 'parser', 'discovered'} <= set(s) for s in all_steps)
    assert all(isinstance(s['discovered'], list) for s in all_steps)
    assert all(s['line'] >= s['parser'] for s in all_steps)
    assert all(s['note'] for s in all_steps)


def test_scanner_lines_only_move_forward(page):
    all_steps = steps(page)
    for a, b in zip(all_steps, all_steps[1:]):
        assert b['line'] >= a['line'] and b['parser'] >= a['parser']


def test_scanner_finds_html_image_before_parser_reaches_it(page):
    i = next(n for n in range(len(steps(page))) if 'hero' in found_by(page, n))
    assert steps(page)[i]['parser'] < res_line(page, 'hero')


def test_scanner_reads_on_while_the_parser_stands_still(page):
    stopped = [s for s in steps(page) if s['blocked']]
    assert len({s['parser'] for s in stopped}) == 1
    assert len({s['line'] for s in stopped}) >= 3


def test_scanner_never_finds_js_created_image(page):
    last = len(steps(page)) - 1
    assert 'js-image' not in found_by(page, last)
    assert 'hero' in found_by(page, last)
    # 요청 자체는 일어난다. 스크립트가 돈 뒤다.
    assert 'js-image' in steps(page)[last]['late']


def test_scanner_never_finds_css_background(page):
    all_steps = steps(page)
    assert all('css-bg' not in found_by(page, n) for n in range(len(all_steps)))
    late = next(n for n, s in enumerate(all_steps) if 'css-bg' in s['late'])
    ready = next(n for n, s in enumerate(all_steps) if s['cssReady'])
    assert ready <= late


def test_discovered_by_accumulates_and_clamps(page):
    last = len(steps(page)) - 1
    assert found_by(page, -1) == found_by(page, 0)
    assert found_by(page, last + 5) == found_by(page, last)
    for n in range(last):
        assert set(found_by(page, n)) <= set(found_by(page, n + 1))


def test_d4_steps_forward_and_back(browser):
    pg = browser()
    show_scan(pg)
    assert pg.evaluate(SCAN_STATE + '.step') == '0'
    pg.click('#scanNext')
    pg.click('#scanNext')
    assert pg.evaluate(SCAN_STATE + '.step') == '2'
    assert pg.locator('#scanCode [data-who="parser"]').count() == 1
    assert pg.locator('#scanCode [data-who="scanner"]').count() == 1
    pg.click('#scanPrev')
    assert pg.evaluate(SCAN_STATE + '.step') == '1'
    assert pg.errors == []


def test_d4_shows_each_resource_state(browser):
    pg = browser()
    show_scan(pg)
    last = len(pg.evaluate('Scanner.STEPS')) - 1
    for _ in range(last):
        pg.click('#scanNext')
    state = pg.evaluate("""Object.fromEntries([...document.querySelectorAll('#scanRes li')]
        .map(l => [l.dataset.id, l.dataset.state]))""")
    assert state['hero'] == 'scanner'
    assert state['css-bg'] == 'late'
    assert state['js-image'] == 'late'
    assert pg.locator('#scanNext').is_disabled()


def test_d4_reduced_motion_has_no_play_button(browser):
    pg = browser(reduced_motion=True)
    show_scan(pg)
    assert not pg.locator('#scanPlay').is_visible()
    pg.click('#scanNext')
    assert pg.evaluate(SCAN_STATE + '.running') == 'false'
    assert pg.evaluate(SCAN_STATE + '.step') == '1'


def test_d4_play_runs_and_stops_offscreen(browser):
    pg = browser()
    show_scan(pg)
    assert pg.evaluate(SCAN_STATE + '.running') == 'false'
    pg.click('#scanPlay')
    assert pg.evaluate(SCAN_STATE + '.running') == 'true'
    pg.evaluate("document.querySelector('#recap').scrollIntoView()")
    pg.wait_for_function(SCAN_STATE + ".running === 'false'", timeout=1500)
    held = pg.evaluate(SCAN_STATE + '.step')
    pg.wait_for_timeout(1300)
    assert pg.evaluate(SCAN_STATE + '.step') == held


def test_d4_fits_360(browser):
    pg = browser(width=360, height=740)
    over = pg.evaluate("""() => [...document.querySelectorAll('#scanDemo, #scanDemo *')]
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


# --- D5 · 렌더 블로킹 토글 ----------------------------------------------------

D5_FIXES = ['criticalCss', 'fontSwap', 'deferJs']


def test_d5_shows_only_its_three_toggles(browser):
    pg = browser()
    assert pg.evaluate("[...document.querySelectorAll('#blockDemo [data-fix]')].map(b => b.dataset.fix)") == D5_FIXES
    assert pg.locator('#blockDemo [data-net]').count() == 0


def test_d5_toggle_updates_shared_sim(browser):
    pg = browser()
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#blockDemo').scrollIntoView()")
    before = mark_text(pg, '#blockDemo', 'fcp')
    pg.click('#blockDemo [data-fix="criticalCss"]')
    assert 'criticalCss' in pg.evaluate('Sim.get().fixes')
    assert mark_text(pg, '#blockDemo', 'fcp') != before
    pg.reload()
    assert pg.get_attribute('#blockDemo [data-fix="criticalCss"]', 'aria-pressed') == 'true'


def test_d5_shows_a_change_made_elsewhere(browser):
    pg = browser()
    pg.evaluate("Sim.setFix('deferJs', true)")
    assert pg.get_attribute('#blockDemo [data-fix="deferJs"]', 'aria-pressed') == 'true'


def test_d5_keeps_the_model_label(browser):
    pg = browser()
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#blockDemo').scrollIntoView()")
    note = pg.locator('#blockDemo .model-note')
    assert note.count() == 1 and note.is_visible()
    assert '실측이 아니라 가정으로 계산한 값' in note.inner_text()


def chapter_text(src, sid):
    start = src.index('id="%s"' % sid)
    body = src[start:src.index('</section>', start)]
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', body)).split())


@pytest.mark.parametrize('fixes,mark,expected', [
    ([], 'fcp', 2108),
    (['criticalCss'], 'fcp', 2044),
    (['deferJs'], 'fcp', 1652),
    (['criticalCss', 'deferJs'], 'fcp', 1652),
    (D5_FIXES, 'fcp', 1552),
    ([], 'firstInput', 2328),
    (['deferJs'], 'firstInput', 2312),
    (['criticalCss'], 'firstInput', 2264),
    (['criticalCss', 'deferJs'], 'firstInput', 2312),
    ([], 'lcp', 3049),
    (['deferJs'], 'lcp', 2633),
])
def test_chapter_7_prose_numbers_match_the_model(page, src, fixes, mark, expected):
    """7장은 이 값을 인용한다. 모델이 바뀌면 여기서 먼저 안다."""
    assert simulate(page, fixes=fixes)['marks'][mark] == expected
    assert '%dms' % expected in chapter_text(src, 'firstpaint')


def test_chapter_7_quotes_the_css_arrival(page, src):
    spans = {s['id']: s for s in base(page)['spans']}
    assert spans['css']['end'] == 817
    assert '817ms' in chapter_text(src, 'firstpaint')


# --- Prism --------------------------------------------------------------------

@pytest.mark.parametrize('lang', ['markup', 'css', 'javascript'])
def test_code_samples_are_highlighted(page, lang):
    assert page.evaluate("""l => [...document.querySelectorAll('pre > code.language-' + l)]
        .every(c => c.querySelector('.token'))""", lang)
    assert page.locator('pre > code.language-' + lang).count() >= 1


# --- D6 · 파이프라인 점등 -----------------------------------------------------

PIPE_STATE = "document.querySelector('#pipeDemo').dataset"


def show_demo(pg, sel):
    pg.evaluate("document.querySelector(%r).scrollIntoView({block: 'center', behavior: 'instant'})" % sel)


def lit_stages(pg):
    return pg.evaluate("""[...document.querySelectorAll('#pipeStages [data-stage]')]
        .filter(el => el.dataset.on === '1').map(el => el.dataset.stage)""")


@pytest.mark.parametrize('prop,stages', [
    ('top', ['style', 'layout', 'paint', 'composite']),
    ('background-color', ['style', 'paint', 'composite']),
    ('transform', ['style', 'composite']),
    ('opacity', ['style', 'composite']),
])
def test_pipeline_stages(page, prop, stages):
    assert page.evaluate('p => Pipeline.stagesFor(p)', prop) == stages


def test_pipeline_unknown_property_has_no_path(page):
    assert page.evaluate("Pipeline.stagesFor('no-such-prop')") == []


def test_pipeline_summary_reads_intervals(page):
    got = page.evaluate('Pipeline.summarize([10, 20, 30])')
    assert got == {'frames': 3, 'avg': 20, 'max': 30}
    assert page.evaluate('Pipeline.summarize([])') == {'frames': 0, 'avg': 0, 'max': 0}


def test_d6_does_not_run_on_its_own(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    pg.wait_for_timeout(300)
    assert pg.evaluate(PIPE_STATE + '.running') == 'false'


def test_d6_lights_the_stages_of_the_chosen_property(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    for prop, want in [('top', ['style', 'layout', 'paint', 'composite']),
                       ('transform', ['style', 'composite'])]:
        pg.click('#pipeProps [data-prop="%s"]' % prop)
        assert lit_stages(pg) == want


def test_d6_run_moves_the_box_and_reports_measured_frames(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    pg.click('#pipeProps [data-prop="top"]')
    pg.click('#pipeRun')
    assert pg.evaluate(PIPE_STATE + '.running') == 'true'
    assert pg.evaluate("document.querySelector('#pipeRun').disabled")
    pg.wait_for_timeout(200)
    assert pg.evaluate("document.querySelector('#pipeBox').style.top") != ''
    pg.wait_for_function(PIPE_STATE + ".running === 'false'", timeout=4000)
    row = pg.evaluate("document.querySelector('#pipeOut [data-prop=\"top\"]').dataset")
    assert int(row['frames']) > 0
    assert float(row['max']) > 0


def test_d6_transform_keeps_the_layer_only_while_running(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    pg.click('#pipeProps [data-prop="transform"]')
    assert pg.evaluate("document.querySelector('#pipeBox').style.willChange") == ''
    pg.click('#pipeRun')
    assert pg.evaluate("document.querySelector('#pipeBox').style.willChange") == 'transform'
    pg.wait_for_function(PIPE_STATE + ".running === 'false'", timeout=4000)
    assert pg.evaluate("document.querySelector('#pipeBox').style.willChange") == ''


def test_d6_stops_offscreen(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    pg.click('#pipeRun')
    assert pg.evaluate(PIPE_STATE + '.running') == 'true'
    pg.evaluate("document.querySelector('#recap').scrollIntoView({behavior: 'instant'})")
    pg.wait_for_function(PIPE_STATE + ".running === 'false'", timeout=1000)


def test_d6_reduced_motion_steps_instead_of_running(browser):
    pg = browser(reduced_motion=True)
    show_demo(pg, '#pipeDemo')
    assert not pg.locator('#pipeRun').is_visible()
    pg.click('#pipeProps [data-prop="transform"]')
    before = pg.evaluate("document.querySelector('#pipeBox').style.transform")
    pg.click('#pipeStep')
    assert pg.evaluate("document.querySelector('#pipeBox').style.transform") != before
    assert pg.evaluate(PIPE_STATE + '.running') == 'false'


# --- D7 · 메인 스레드 점유 ----------------------------------------------------

def test_busy_max_is_one_second(page):
    assert page.evaluate('Busy.MAX_MS') == 1000


def test_busy_is_capped(browser):
    pg = browser()
    got = pg.evaluate('Busy.run(5000)')
    assert got['started'] is True
    assert got['ms'] <= 1000
    assert got['elapsed'] < 1200


@pytest.mark.parametrize('bad', ['-5', 'NaN', '"x"', 'undefined'])
def test_busy_rejects_bad_durations(browser, bad):
    assert browser().evaluate('Busy.run(%s).ms' % bad) == 0


def test_busy_does_not_reenter(browser):
    pg = browser()
    got = pg.evaluate("""() => new Promise(done => {
        const first = Busy.request(50, r => done({ first, second, third, r }));
        const second = Busy.request(50);
        const third = Busy.run(50);
    })""")
    assert got['first']['started'] is True
    assert got['second']['started'] is False
    assert got['third']['started'] is False
    assert got['r']['started'] is True
    assert pg.evaluate('Busy.run(10).started') is True


def test_busy_button_mashing_blocks_once(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.click('#busyPick [data-ms="300"]')
    box = pg.locator('#busyStart').bounding_box()
    x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    for _ in range(4):
        pg.mouse.click(x, y)
    pg.wait_for_function("document.querySelector('#busyDemo').dataset.runs !== '0'"
                         " && document.querySelector('#busyDemo').dataset.state === 'idle'", timeout=3000)
    # 막힌 동안 쌓인 클릭이 곧바로 다시 막지 못하게 한 냉각 시간이 끝나야 버튼이 돌아온다.
    assert pg.evaluate("document.querySelector('#busyStart').disabled") is True
    pg.wait_for_timeout(500)
    assert pg.evaluate("document.querySelector('#busyDemo').dataset.runs") == '1'
    assert pg.evaluate("document.querySelector('#busyStart').disabled") is False


def test_click_waits_for_busy(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.click('#busyPick [data-ms="1000"]')
    box = pg.locator('#busyPing').bounding_box()
    pg.click('#busyStart')
    # 대기는 페이지 밖에서 한다. 점유 중에는 페이지 안의 폴링도 돌지 못한다.
    pg.wait_for_timeout(150)
    pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
    pg.wait_for_function("document.querySelector('#busyOut [data-k=\"ping\"]').dataset.ms", timeout=3000)
    delay = float(pg.evaluate("document.querySelector('#busyOut [data-k=\"ping\"]').dataset.ms"))
    assert 600 < delay <= 1100


def test_click_is_quick_when_nothing_blocks(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.click('#busyPing')
    pg.wait_for_function("document.querySelector('#busyOut [data-k=\"ping\"]').dataset.ms", timeout=1000)
    assert float(pg.evaluate("document.querySelector('#busyOut [data-k=\"ping\"]').dataset.ms")) < 200


def test_queued_timer_reports_the_wait(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.click('#busyPick [data-ms="300"]')
    pg.click('#busyStart')
    pg.wait_for_function("document.querySelector('#busyOut [data-k=\"timer\"]').dataset.ms", timeout=3000)
    assert float(pg.evaluate("document.querySelector('#busyOut [data-k=\"timer\"]').dataset.ms")) >= 250


def test_busy_does_not_start_on_its_own(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.wait_for_timeout(300)
    assert pg.evaluate("document.querySelector('#busyDemo').dataset.runs") == '0'


def test_busy_scroll_box_has_no_listeners_in_the_way(src):
    assert "busyScroll').addEventListener" not in src
    assert "scrollBox.addEventListener" not in src


@pytest.mark.parametrize('dpr', [1, 2])
def test_d7_box_scrolls_off_the_main_thread_during_a_block(chromium, tmp_path, dpr):
    """둥근 클립 안의 상자는 스크롤 시작이 메인 스레드를 기다렸다. 대비가 실제로 성립하는지 트레이스로 본다.
    첫 합성 제스처는 렌더러 초기화를 기다리므로 점유 전에 한 번 보낸다."""
    ctx = chromium.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=dpr)
    pg = ctx.new_page()
    pg.goto(DOC)
    pg.wait_for_timeout(300)
    pg.locator('#busyScroll').scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    box = pg.locator('#busyScroll').bounding_box()
    x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    pg.mouse.move(x, y)
    cdp = ctx.new_cdp_session(pg)

    def gesture(dist):
        cdp.send('Input.synthesizeScrollGesture', {'x': x, 'y': y, 'yDistance': dist, 'speed': 1200,
                                                   'gestureSourceType': 'mouse'})
    gesture(-60)
    pg.wait_for_timeout(300)
    gesture(60)
    pg.wait_for_timeout(300)
    path = str(tmp_path / 'scroll.json')
    chromium.start_tracing(page=pg, path=path, categories=['devtools.timeline', 'input', 'cc'])
    pg.wait_for_timeout(200)
    pg.evaluate('setTimeout(() => Busy.run(1000), 100)')
    pg.wait_for_timeout(350)
    gesture(-200)
    pg.wait_for_timeout(1200)
    chromium.stop_tracing()
    ctx.close()
    with open(path, encoding='utf-8') as fh:
        events = json.load(fh)['traceEvents']
    names = {e['tid']: e['args']['name'] for e in events
             if e.get('name') == 'thread_name' and e.get('ph') == 'M'}
    block = max((e for e in events if e.get('name') == 'FunctionCall' and e.get('ph') == 'X'),
                key=lambda e: e.get('dur', 0))
    assert block['dur'] >= 900000
    start, end = block['ts'], block['ts'] + block['dur']
    updates = [e for e in events if e.get('name') == 'InputHandler::ScrollUpdate']
    inside = [e for e in updates if start <= e['ts'] <= end]
    assert inside, 'ScrollUpdate 가 점유 안에 없다'
    assert {names.get(e['tid']) for e in inside} == {'Compositor'}
    assert not [e for e in events if e.get('name') == 'WidgetInputHandlerManager::FindScrollTargetOnMainThread']


# --- D8 · 스래싱 측정 ---------------------------------------------------------

def test_thrash_counts_forced_layouts(browser):
    pg = browser()
    inter = pg.evaluate("Thrash.run('interleaved', 50)")
    batch = pg.evaluate("Thrash.run('batched', 50)")
    assert inter['forcedLayouts'] == 50
    assert batch['forcedLayouts'] <= 1
    assert inter['ms'] >= 0 and batch['ms'] >= 0


def test_thrash_counts_match_real_layouts(chromium, tmp_path):
    """표시하는 횟수가 코드의 계산일 뿐이면 안 된다. 브라우저 트레이스의 Layout 이벤트와 맞춰 본다."""
    ctx = chromium.new_context()
    pg = ctx.new_page()
    pg.goto(DOC)
    pg.wait_for_timeout(300)
    got, reported = {}, {}
    for mode in ['interleaved', 'batched']:
        path = str(tmp_path / (mode + '.json'))
        chromium.start_tracing(page=pg, path=path, categories=['devtools.timeline'])
        reported[mode] = pg.evaluate("m => Thrash.run(m, 40).forcedLayouts", mode)
        chromium.stop_tracing()
        with open(path, encoding='utf-8') as fh:
            events = json.load(fh)['traceEvents']
        got[mode] = sum(1 for e in events if e.get('name') == 'Layout')
    ctx.close()
    # 기록 구간에는 측정 전 정리용 계산과 일반 프레임의 레이아웃이 한두 번 섞일 수 있다.
    assert reported == {'interleaved': 40, 'batched': 1}
    assert 40 <= got['interleaved'] <= 43, got
    assert 1 <= got['batched'] <= 3, got


def test_thrash_writes_are_real_after_a_longer_run(chromium, tmp_path):
    """앞선 긴 실행이 행을 목표 폭에 남겨 두면 쓰기가 값을 바꾸지 않아 Layout 이 돌지 않는다."""
    ctx = chromium.new_context()
    pg = ctx.new_page()
    pg.goto(DOC)
    pg.wait_for_timeout(300)
    seen = []
    for i, count in enumerate([300, 100, 300]):
        path = str(tmp_path / ('seq%d.json' % i))
        chromium.start_tracing(page=pg, path=path, categories=['devtools.timeline'])
        forced = pg.evaluate("n => Thrash.run('interleaved', n).forcedLayouts", count)
        chromium.stop_tracing()
        with open(path, encoding='utf-8') as fh:
            events = json.load(fh)['traceEvents']
        seen.append((count, forced, sum(1 for e in events if e.get('name') == 'Layout')))
    ctx.close()
    for count, forced, layouts in seen:
        assert forced == count, seen
        assert count <= layouts <= count + 3, seen


def test_thrash_capped_run_leaves_the_next_run_honest(chromium, tmp_path):
    """상한에서 끊긴 실행은 행의 폭을 섞어 둔다. 그 뒤의 실행도 쓰기마다 값이 바뀌어야 한다."""
    ctx = chromium.new_context()
    pg = ctx.new_page()
    pg.goto(DOC)
    pg.wait_for_timeout(300)
    pg.evaluate("""() => {
        Thrash.run('batched', 200);
        const real = performance.now.bind(performance);
        let fake = real();
        performance.now = () => (fake += 30);
        const r = Thrash.run('interleaved', 200);
        performance.now = real;
        if(!r.capped) throw new Error('not capped');
    }""")
    path = str(tmp_path / 'after-cap.json')
    chromium.start_tracing(page=pg, path=path, categories=['devtools.timeline'])
    forced = pg.evaluate("Thrash.run('interleaved', 200).forcedLayouts")
    chromium.stop_tracing()
    with open(path, encoding='utf-8') as fh:
        layouts = sum(1 for e in json.load(fh)['traceEvents'] if e.get('name') == 'Layout')
    ctx.close()
    assert forced == 200
    assert 200 <= layouts <= 203, layouts


def test_thrash_stops_at_the_time_cap(browser):
    pg = browser()
    got = pg.evaluate("""() => {
        const real = performance.now.bind(performance);
        let fake = real();
        performance.now = () => (fake += 400);
        const r = Thrash.run('interleaved', 500);
        performance.now = real;
        return r;
    }""")
    assert got['done'] < 500
    assert got['capped'] is True


def test_thrash_clamps_the_count(browser):
    pg = browser()
    assert pg.evaluate("Thrash.run('batched', 999999).done") <= pg.evaluate('Thrash.MAX_COUNT')


def test_d8_buttons_report_measured_rows(browser):
    pg = browser()
    show_demo(pg, '#thrashDemo')
    pg.click('#thrashPick [data-count="100"]')
    pg.click('#thrashInterleaved')
    pg.click('#thrashBatched')
    rows = pg.evaluate("""[...document.querySelectorAll('#thrashOut [data-mode]')]
        .map(el => ({ mode: el.dataset.mode, forced: el.dataset.forced, ms: el.dataset.ms }))""")
    assert {r['mode'] for r in rows} == {'interleaved', 'batched'}
    by = {r['mode']: r for r in rows}
    assert by['interleaved']['forced'] == '100'
    assert int(by['batched']['forced']) <= 1
    assert float(by['interleaved']['ms']) >= 0


def test_d8_does_not_run_on_its_own(browser):
    pg = browser()
    show_demo(pg, '#thrashDemo')
    pg.wait_for_timeout(200)
    assert pg.evaluate("document.querySelectorAll('#thrashOut [data-ms]').length") == 0


@pytest.mark.parametrize('sel', ['#pipeDemo', '#busyDemo', '#thrashDemo'])
def test_measured_demos_fit_360(browser, sel):
    pg = browser(width=360, height=740)
    over = pg.evaluate("""s => [...document.querySelectorAll(s + ', ' + s + ' *')]
        .filter(el => !el.closest('.tw') || el.classList.contains('tw'))
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""", sel)
    assert over == []


# --- 2~4장 · D3 첫 왕복 계산기 --------------------------------------------------

def set_d3(pg, rtt=None, kb=None):
    pg.evaluate("""([rtt, kb]) => {
      const put = (name, v) => {
        if(v === null) return;
        const el = document.querySelector('#slowDemo [data-cw="' + name + '"]');
        el.value = v;
        el.dispatchEvent(new Event('input', {bubbles: true}));
      };
      put('rtt', rtt);
      put('kb', kb);
    }""", [rtt, kb])


def d3_text(pg, name):
    return pg.evaluate("n => document.querySelector('#slowDemo [data-out=\"' + n + '\"]').textContent", name)


@pytest.mark.parametrize('rtt,kb', [(100, 60), (100, 10), (20, 500), (300, 1000), (50, 380)])
def test_d3_uses_loadmodel_transfer(browser, rtt, kb):
    pg = browser()
    set_d3(pg, rtt, kb)
    got = transfer(pg, kb * 1000, rtt=rtt)
    assert d3_text(pg, 'rounds') == '%d번' % got['rounds']
    assert d3_text(pg, 'after') == '%dms' % got['ms']
    assert d3_text(pg, 'arrive') == '%dms' % (rtt + got['ms'])
    assert pg.errors == []


def test_d3_warm_connection_uses_the_warm_transfer(browser):
    pg = browser()
    set_d3(pg, 100, 380)
    cold = transfer(pg, 380000)
    pg.click('#slowDemo [data-cw="warm"]')
    warm = transfer(pg, 380000, warm=True)
    assert warm['rounds'] < cold['rounds']
    assert d3_text(pg, 'rounds') == '%d번' % warm['rounds']
    assert pg.get_attribute('#slowDemo [data-cw="warm"]', 'aria-pressed') == 'true'


def test_d3_draws_a_row_per_round_that_adds_up_to_the_file(browser):
    pg = browser()
    for kb in (10, 60, 380):
        set_d3(pg, 100, kb)
        sizes = pg.evaluate("""[...document.querySelectorAll('#slowDemo [data-bytes]')]
                               .map(e => Number(e.dataset.bytes))""")
        assert len(sizes) == transfer(pg, kb * 1000)['rounds']
        assert sum(sizes) == kb * 1000
    assert sizes[0] == 14600 and sizes[1] == 29200


def test_d3_presets_are_the_model_resources(browser):
    pg = browser()
    pg.click('#slowDemo [data-preset="lcpImage"]')
    size = pg.evaluate('LoadModel.RESOURCES.lcpImage.bytes')
    assert pg.input_value('#slowDemo [data-cw="kb"]') == str(size // 1000)
    assert d3_text(pg, 'rounds') == '%d번' % transfer(pg, size)['rounds']


def test_d3_leaves_the_shared_sim_alone(browser):
    pg = browser()
    before = pg.evaluate('Sim.get()')
    set_d3(pg, 300, 500)
    pg.click('#slowDemo [data-cw="warm"]')
    assert pg.evaluate('Sim.get()') == before


def test_d3_assumptions_are_folded_and_state_the_model_constants(page):
    fold = page.evaluate("document.querySelector('#slowDemo .model-note details').textContent")
    window = page.evaluate('LoadModel.WINDOW')
    assert window == {'segment': 1460, 'initSegments': 10, 'warmFactor': 4}
    for word in ('14600', 'RFC 6928', '실험', '두 배', '%d배' % window['warmFactor'],
                 '%dMbps' % page.evaluate('LoadModel.DEFAULTS.mbps'), 'TLS'):
        assert word in fold


def test_d3_warm_label_says_it_is_a_model_value(page):
    label = page.evaluate("""document.querySelector('#slowDemo [data-cw="warm"]').textContent""")
    assert '4배' in label and '모델값' in label


def test_series_links_exist(src):
    links = sorted(set(re.findall(r'href="((?:network_basics|https_tutorial)\.html#[\w-]+)"', src)))
    assert len(links) == 7
    for link in links:
        name, anchor = link.split('#')
        with open(os.path.join(ROOT, name), encoding='utf-8') as fh:
            assert 'id="%s"' % anchor in fh.read()


def test_chapter_2_numbers_are_the_model_output(page, src):
    """2장 본문의 600ms·왕복 네 번은 모델의 기준 출력이다."""
    body = src[src.index('<section id="ttfb"'):src.index('<section id="connection"')]
    r = base(page)
    assert r['marks']['ttfb'] == 600
    spans = {s['id']: s for s in r['spans']}
    assert spans['server']['start'] == 4 * page.evaluate('LoadModel.DEFAULTS.rttMs')
    assert '600ms' in body and '모델값' in body
    assert '실측이 아니라 가정으로 계산한 값' in body
    assert 'href="#heroSim"' in body


# --- D9 · 스크립트 타임라인 ---------------------------------------------------

def timeline(page, mode, slow=False):
    return page.evaluate('([m, s]) => ScriptTimeline.simulate(m, {slow: s})', [mode, slow])


def show_d9(pg):
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#scriptDemo').scrollIntoView()")


def test_sync_blocks_parsing(page):
    r = timeline(page, 'sync')
    assert len(r['parseGaps']) == 1
    gap = r['parseGaps'][0]
    assert gap['start'] < r['execStart'] < gap['end']
    assert gap['end'] == r['execEnd']
    assert r['afterParse'] is False


def test_defer_runs_after_parse(page):
    r = timeline(page, 'defer')
    assert r['afterParse'] is True
    assert r['parseGaps'] == []
    assert r['execStart'] >= r['parseEnd']


def test_async_may_interrupt_parsing(page):
    r = timeline(page, 'async')
    assert r['execStart'] == r['downloadEnd']
    assert r['afterParse'] is False
    assert r['parseGaps'] == [{'start': r['execStart'], 'end': r['execEnd']}]


def test_async_arriving_after_parse_interrupts_nothing(page):
    r = timeline(page, 'async', slow=True)
    assert r['parseGaps'] == []
    assert r['afterParse'] is True
    assert r['execStart'] == r['downloadEnd']


def test_defer_waits_for_a_late_download(page):
    r = timeline(page, 'defer', slow=True)
    assert r['execStart'] == r['downloadEnd'] > r['parseEnd']


def test_dom_ready_comes_after_defer_but_need_not_wait_for_async(page):
    d = timeline(page, 'defer', slow=True)
    a = timeline(page, 'async', slow=True)
    assert d['domReady'] >= d['execEnd']
    assert a['domReady'] == a['parseEnd'] < a['execStart']


def test_every_mode_does_the_same_amount_of_work(page):
    """파서를 막지 않는 방식도 실행 시간이 줄지는 않는다. 13장의 전제다."""
    runs = [timeline(page, m) for m in ('sync', 'async', 'defer')]
    assert len({r['execEnd'] - r['execStart'] for r in runs}) == 1


def test_script_timeline_is_deterministic(page):
    assert timeline(page, 'async') == timeline(page, 'async')


def test_script_timeline_refuses_an_unknown_mode(page):
    assert page.evaluate("""() => { try { ScriptTimeline.simulate('later'); return 'no throw'; }
                                    catch(e){ return e.name; } }""") == 'RangeError'


def test_script_timeline_events_are_in_time_order(page):
    for mode in ('sync', 'async', 'defer'):
        for slow in (False, True):
            times = [e['t'] for e in timeline(page, mode, slow)['events']]
            assert times == sorted(times) and len(times) >= 4


def test_d9_changes_with_the_mode(browser):
    pg = browser()
    show_d9(pg)
    out = lambda k: pg.locator('#scriptOut [data-k="%s"] .mx-v' % k).inner_text()
    pg.click('#scriptMode [data-mode="sync"]')
    r = timeline(pg, 'sync')
    assert out('gap') == '%dms' % (r['parseGaps'][0]['end'] - r['parseGaps'][0]['start'])
    assert out('exec') == '%dms' % r['execStart']
    pg.click('#scriptMode [data-mode="defer"]')
    assert out('gap') == '0ms'
    assert pg.get_attribute('#scriptMode [data-mode="defer"]', 'aria-pressed') == 'true'
    assert pg.get_attribute('#scriptMode [data-mode="sync"]', 'aria-pressed') == 'false'


def test_d9_draws_parser_gaps(browser):
    pg = browser()
    show_d9(pg)
    pg.click('#scriptMode [data-mode="sync"]')
    assert pg.locator('#scriptTime [data-id="parse"]').count() == 2
    pg.click('#scriptMode [data-mode="defer"]')
    assert pg.locator('#scriptTime [data-id="parse"]').count() == 1


def test_d9_slow_toggle_changes_async(browser):
    pg = browser()
    show_d9(pg)
    pg.click('#scriptMode [data-mode="async"]')
    assert pg.locator('#scriptOut [data-k="gap"] .mx-v').inner_text() != '0ms'
    pg.click('#scriptSlow')
    assert pg.get_attribute('#scriptSlow', 'aria-pressed') == 'true'
    assert pg.locator('#scriptOut [data-k="gap"] .mx-v').inner_text() == '0ms'


def test_d9_steps_move_the_note_and_stop_at_the_ends(browser):
    pg = browser()
    show_d9(pg)
    assert pg.is_disabled('#scriptPrev')
    first = pg.locator('#scriptNote').inner_text()
    pg.click('#scriptNext')
    assert pg.locator('#scriptNote').inner_text() != first
    while not pg.is_disabled('#scriptNext'):
        pg.click('#scriptNext')
    events = pg.evaluate("ScriptTimeline.simulate(document.querySelector('#scriptDemo').dataset.mode).events")
    assert pg.locator('#scriptNote').inner_text() == events[-1]['note']


def test_d9_reduced_motion_has_no_play_button(browser):
    pg = browser(reduced_motion=True)
    show_d9(pg)
    assert not pg.is_visible('#scriptPlay')
    pg.wait_for_timeout(300)
    assert pg.get_attribute('#scriptDemo', 'data-running') == 'false'
    pg.click('#scriptNext')
    assert pg.get_attribute('#scriptDemo', 'data-step') == '1'


def test_d9_does_not_start_by_itself(browser):
    pg = browser()
    show_d9(pg)
    pg.wait_for_timeout(300)
    assert pg.get_attribute('#scriptDemo', 'data-running') == 'false'


def test_d9_stops_off_screen_and_resumes(browser):
    pg = browser()
    show_d9(pg)
    pg.click('#scriptPlay')
    assert pg.get_attribute('#scriptDemo', 'data-running') == 'true'
    pg.evaluate("document.querySelector('#intro').scrollIntoView()")
    pg.wait_for_function("document.querySelector('#scriptDemo').dataset.running === 'false'")
    show_d9(pg)
    pg.wait_for_function("document.querySelector('#scriptDemo').dataset.running === 'true'")


def test_d9_keeps_the_model_label(browser):
    pg = browser()
    show_d9(pg)
    note = pg.locator('#scriptDemo .model-note')
    assert note.count() == 1 and note.is_visible()
    assert '실측이 아니라 가정으로 계산한 값' in note.inner_text()


def test_d9_fits_a_phone(browser):
    pg = browser(width=360, height=740)
    show_d9(pg)
    over = pg.evaluate("""() => [...document.querySelectorAll('#scriptDemo, #scriptDemo *')]
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


# --- D10 · 서드파티 격납고 ----------------------------------------------------

D10_FIXES = ['deferThirdParty', 'reserveSlots']


def show_d10(pg):
    pg.evaluate("document.documentElement.style.scrollBehavior = 'auto'; "
                "document.querySelector('#thirdDemo').scrollIntoView()")


def test_d10_shows_only_its_two_toggles_and_no_net_sliders(browser):
    pg = browser()
    assert pg.evaluate("[...document.querySelectorAll('#thirdDemo [data-fix]')].map(b => b.dataset.fix)") == D10_FIXES
    assert pg.locator('#thirdDemo [data-net]').count() == 0


def test_d10_toggle_updates_shared_sim(browser):
    pg = browser()
    show_d10(pg)
    before = mark_text(pg, '#thirdDemo', 'fcp')
    pg.click('#thirdDemo [data-fix="deferThirdParty"]')
    assert 'deferThirdParty' in pg.evaluate('Sim.get().fixes')
    assert mark_text(pg, '#thirdDemo', 'fcp') != before
    assert pg.get_attribute('#blockDemo [data-fix="criticalCss"]', 'aria-pressed') == 'false'
    pg.reload()
    assert pg.get_attribute('#thirdDemo [data-fix="deferThirdParty"]', 'aria-pressed') == 'true'


def test_d10_shows_a_change_made_elsewhere(browser):
    pg = browser()
    pg.evaluate("Sim.setFix('reserveSlots', true)")
    assert pg.get_attribute('#thirdDemo [data-fix="reserveSlots"]', 'aria-pressed') == 'true'
    assert '0.03' in pg.locator('#thirdDemo .lv-cls').inner_text()


def test_d10_shows_the_banner_trade_off_when_deferred(browser):
    pg = browser()
    show_d10(pg)
    pg.click('#thirdDemo [data-fix="deferThirdParty"]')
    assert '배너도 그만큼 늦게' in pg.locator('#thirdDemo .model-note').inner_text()


def test_d10_keeps_the_model_label(browser):
    pg = browser()
    show_d10(pg)
    note = pg.locator('#thirdDemo .model-note')
    assert note.count() == 1 and note.is_visible()
    assert '실측이 아니라 가정으로 계산한 값' in note.inner_text()


def test_d10_fits_a_phone(browser):
    pg = browser(width=360, height=740)
    show_d10(pg)
    over = pg.evaluate("""() => [...document.querySelectorAll('#thirdDemo, #thirdDemo *')]
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


# --- 12~15장의 수치는 모델 출력이다 -------------------------------------------

def model(page, fixes):
    return page.evaluate('f => LoadModel.simulate({fixes: f})', fixes)


def span_of(result, sid):
    return next(s for s in result['spans'] if s['id'] == sid)


@pytest.mark.parametrize('fixes', [[], ['deferThirdParty'], ['reserveSlots'],
                                   ['deferThirdParty', 'reserveSlots']])
def test_chapter_15_table_is_the_model_output(page, src, fixes):
    r = model(page, fixes)
    label = {(): '없음', ('deferThirdParty',): '서드파티 지연', ('reserveSlots',): '자리 예약',
             ('deferThirdParty', 'reserveSlots'): '둘 다'}[tuple(fixes)]
    body = src[src.index('id="thirdparty"'):]
    row = next(t for t in re.findall(r'<tr>.*?</tr>', body, flags=re.S) if t.startswith('<tr><td>%s</td>' % label))
    cells = re.findall(r'<td>(.*?)</td>', row)
    assert cells[1:] == ['%dms' % r['marks']['fcp'], '%dms' % r['marks']['lcp'], '%dms' % r['marks']['firstInput'],
                         '%dms' % span_of(r, 'banner')['end'], str(r['cls'])]


def test_chapter_15_cls_floor_is_the_model_value(page, src):
    all_fixes = page.evaluate('LoadModel.FIXES.map(f => f.id)')
    assert model(page, [])['cls'] == 0.21
    assert model(page, all_fixes)['cls'] == 0.03
    text = chapter_text(src, 'thirdparty')
    assert '0.21' in text and '0.03' in text


def test_chapter_15_deferring_moves_the_banner_later(page, src):
    before, after = model(page, []), model(page, ['deferThirdParty'])
    assert span_of(after, 'banner')['end'] > span_of(before, 'banner')['end']
    assert after['cls'] == before['cls']
    assert '%dms' % (span_of(after, 'banner')['end'] - span_of(before, 'banner')['end']) in chapter_text(src, 'thirdparty')


def test_chapter_15_combination_is_the_model_output(page, src):
    """지연이 어느 조합에서나 좋다고 쓰지 않는다. 다 켠 상태의 LCP는 지연을 끈 쪽이 조금 빠르다."""
    all_fixes = page.evaluate('LoadModel.FIXES.map(f => f.id)')
    on = model(page, all_fixes)
    off = model(page, [f for f in all_fixes if f != 'deferThirdParty'])
    assert off['marks']['lcp'] < on['marks']['lcp'] and on['marks']['fcp'] < off['marks']['fcp']
    text = chapter_text(src, 'thirdparty')
    for value in (on['marks']['fcp'], off['marks']['fcp'], on['marks']['lcp'], off['marks']['lcp']):
        assert '%dms' % value in text


def test_chapter_13_table_adds_up_to_the_model_gap(page, src):
    r = model(page, [])
    js, first = span_of(r, 'js')['end'], r['marks']['firstInput']
    parts = [span_of(r, i) for i in ('appRun', 'tagRun', 'parse', 'init')]
    assert sum(p['end'] - p['start'] for p in parts) == first - js
    text = chapter_text(src, 'jscost')
    for value in [js, first, first - js] + [p['end'] - p['start'] for p in parts]:
        assert '%dms' % value in text


def test_chapter_13_split_numbers_are_the_model_output(page, src):
    r = model(page, ['splitJs'])
    text = chapter_text(src, 'jscost')
    assert '%dms' % r['marks']['firstInput'] in text
    assert '%dKB' % (page.evaluate('LoadModel.RESOURCES.js.bytes') // 1000) in text
    split_line = next(t for t in r['tradeOffs'] if t.startswith('코드 분할'))
    assert re.search(r'\d+KB', split_line).group(0) in text


def test_chapter_12_demo_numbers_are_the_timeline_output(page, src):
    text = chapter_text(src, 'jspdoc')
    for mode in ('sync', 'async', 'defer'):
        r = timeline(page, mode)
        assert '%dms' % r['domReady'] in text


def test_scheduler_yield_has_fallback_text(src):
    """V5: Safari 미지원. 폴백 없이 쓰면 안 된다."""
    body = src[src.index('<section id="jscost"'):src.index('<section id="events"')]
    code = html.unescape(body)
    assert 'scheduler.yield' in code
    assert 'globalThis.scheduler?.yield' in code
    assert 'setTimeout(resolve, 0)' in code
    assert 'Safari' in chapter_text(src, 'jscost')


# --- D11 · srcset 선택기 ------------------------------------------------------

CANDS = [{'name': 'a.jpg', 'w': 400}, {'name': 'b.jpg', 'w': 800}, {'name': 'c.jpg', 'w': 1200}]


def srcset_pick(page, slot, dpr, candidates=CANDS):
    return page.evaluate('a => Srcset.pick(a)', {'candidates': candidates, 'slotPx': slot, 'dpr': dpr})


def test_srcset_picks_smallest_that_covers(page):
    r = srcset_pick(page, 400, 2)
    assert r == {'name': 'b.jpg', 'w': 800, 'neededPx': 800}
    assert srcset_pick(page, 401, 2)['name'] == 'c.jpg'


def test_srcset_ignores_candidate_order(page):
    assert srcset_pick(page, 400, 2, list(reversed(CANDS)))['name'] == 'b.jpg'


def test_srcset_falls_back_to_largest(page):
    r = srcset_pick(page, 1000, 3)
    assert r == {'name': 'c.jpg', 'w': 1200, 'neededPx': 3000}


def test_srcset_matches_the_web_dev_example(page):
    """V68: 320 CSS 픽셀 × DPR 3 = 960, 1000w 를 고른다."""
    cands = [{'name': 'i500', 'w': 500}, {'name': 'i1000', 'w': 1000}, {'name': 'i1500', 'w': 1500}]
    assert srcset_pick(page, 320, 3, cands)['name'] == 'i1000'


@pytest.mark.parametrize('sizes,viewport,slot', [('full', 360, 360), ('half', 1000, 500),
                                                 ('list', 1000, 400), ('list', 767, 767), ('list', 768, 400)])
def test_srcset_slot_follows_the_first_matching_size(page, sizes, viewport, slot):
    assert page.evaluate('a => Srcset.slotPx(a)', {'sizes': sizes, 'viewport': viewport}) == slot


def show_d11(pg):
    pg.evaluate("document.querySelector('#srcsetDemo').scrollIntoView()")


def test_d11_changes_with_dpr_and_sizes(browser):
    pg = browser()
    show_d11(pg)
    pg.click('#srcsetDemo [data-sizes="list"]')
    pg.click('#srcsetDemo [data-dpr="1"]')
    assert pg.get_attribute('#srcsetOut', 'data-pick') == 'hero-400.jpg'
    pg.click('#srcsetDemo [data-dpr="2"]')
    assert pg.get_attribute('#srcsetOut', 'data-pick') == 'hero-800.jpg'
    pg.click('#srcsetDemo [data-sizes="full"]')
    assert pg.get_attribute('#srcsetOut', 'data-needed') != '800'
    assert pg.errors == []


def test_d11_slider_moves_the_viewport(browser):
    pg = browser()
    show_d11(pg)
    pg.click('#srcsetDemo [data-sizes="full"]')
    pg.click('#srcsetDemo [data-dpr="1"]')
    pg.evaluate("""() => { const r = document.querySelector('#srcsetView');
        r.value = 500; r.dispatchEvent(new Event('input', {bubbles: true})); }""")
    assert pg.get_attribute('#srcsetOut', 'data-needed') == '500'
    assert pg.get_attribute('#srcsetOut', 'data-pick') == 'hero-800.jpg'


def test_d11_says_real_browsers_can_differ(src):
    start = src.index('id="srcsetDemo"')
    assert '실제 브라우저의 결과는 다를 수 있습니다' in src[start:src.index('</section>', start)]


def test_d11_shows_the_decoded_size_from_the_four_byte_rule(browser):
    pg = browser()
    show_d11(pg)
    pg.click('#srcsetDemo [data-sizes="list"]')
    pg.click('#srcsetDemo [data-dpr="2"]')
    text = pg.locator('#srcsetOut').inner_text()
    assert '800×600' in text and '1.9MB' in text


def test_d11_fits_a_phone(browser):
    pg = browser(width=360, height=740)
    show_d11(pg)
    over = pg.evaluate("""() => [...document.querySelectorAll('#srcsetDemo, #srcsetDemo *')]
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


# --- CLS 계산 -----------------------------------------------------------------

def shift_score(page, impact, distance):
    return page.evaluate('a => Cls.shiftScore(a)', {'impact': impact, 'distance': distance})


def session(page, shifts):
    return page.evaluate('s => Cls.session(s)', [{'t': t, 'score': v} for t, v in shifts])


def test_shift_score_is_impact_times_distance(page):
    assert shift_score(page, 0.75, 0.25) == pytest.approx(0.1875)
    assert shift_score(page, 0.5, 0.14) == pytest.approx(0.07)


def test_cls_window_splits_after_one_second_gap(page):
    assert session(page, [(0, 0.1), (999, 0.1)]) == pytest.approx(0.2)
    assert session(page, [(0, 0.1), (1000, 0.1)]) == pytest.approx(0.1)


def test_cls_window_caps_at_five_seconds(page):
    shifts = [(t, 0.1) for t in range(0, 7200, 900)]            # 0, 900, ... 6300
    assert session(page, shifts) == pytest.approx(0.6)          # 0~4500 이 여섯 개, 뒤가 둘
    assert session(page, [(0, 0.1), (900, 0.1), (1800, 0.1), (2700, 0.1), (3600, 0.1), (4500, 0.1),
                          (4999, 0.1)]) == pytest.approx(0.7)
    assert session(page, [(0, 0.1), (900, 0.1), (1800, 0.1), (2700, 0.1), (3600, 0.1), (4500, 0.1),
                          (5000, 0.1)]) == pytest.approx(0.6)


def test_cls_takes_largest_window(page):
    assert session(page, [(0, 0.05), (2000, 0.1), (2500, 0.1), (9000, 0.15)]) == pytest.approx(0.2)


def test_cls_session_sorts_and_handles_nothing(page):
    assert session(page, []) == 0
    assert session(page, [(500, 0.1), (0, 0.1)]) == pytest.approx(0.2)


def shifts_of(page, **opts):
    return page.evaluate('o => Cls.shifts(o)', opts)


def test_d12_geometry_reproduces_the_load_model_shifts(page):
    """영향 × 거리가 LoadModel 의 값과 어긋나면 두 시뮬레이터가 다른 말을 한다."""
    expected = page.evaluate('LoadModel.SHIFT')
    got = {s['id']: s['score'] for s in shifts_of(page, reserved=False, deferred=False)}
    assert got.keys() == expected.keys()
    for key, value in expected.items():
        assert got[key] == pytest.approx(value)


def test_d12_base_session_equals_the_model_cls(page):
    shifts = shifts_of(page, reserved=False, deferred=False)
    assert page.evaluate('s => Cls.session(s)', shifts) == pytest.approx(model(page, [])['cls'])
    assert page.evaluate('s => Cls.windows(s).length', shifts) == 1


def test_d12_reserved_session_equals_the_model_cls(page):
    shifts = shifts_of(page, reserved=True, deferred=False)
    assert [s['id'] for s in shifts] == ['font']
    assert page.evaluate('s => Cls.session(s)', shifts) == pytest.approx(model(page, ['reserveSlots'])['cls'])


def test_d12_font_shift_is_never_before_the_first_paint(page):
    for deferred, fixes in ((False, []), (True, ['deferThirdParty'])):
        font = next(s for s in shifts_of(page, reserved=False, deferred=deferred) if s['id'] == 'font')
        assert font['t'] >= model(page, fixes)['marks']['fcp']


def test_d12_times_are_the_load_model_output(page):
    r = model(page, [])
    by_id = {s['id']: s['t'] for s in shifts_of(page, reserved=False, deferred=False)}
    assert by_id['banner'] == span_of(r, 'banner')['end']
    assert by_id['images'] == span_of(r, 'thumbs')['end']


def test_d12_deferred_banner_splits_the_window(page):
    """V80: 이동을 벌리면 윈도우가 갈라진다. D1 의 단순 합은 그대로다."""
    shifts = shifts_of(page, reserved=False, deferred=True)
    assert page.evaluate('s => Cls.windows(s).length', shifts) == 2
    assert page.evaluate('s => Cls.session(s)', shifts) == pytest.approx(0.12)
    assert model(page, ['deferThirdParty'])['cls'] == 0.21


def show_d12(pg):
    pg.evaluate("document.querySelector('#shiftDemo').scrollIntoView()")


def test_d12_steps_through_the_shifts_without_growing(browser):
    pg = browser(reduced_motion=True)
    show_d12(pg)
    before = pg.evaluate("document.querySelector('#shiftDemo').getBoundingClientRect().height")
    for _ in range(3):
        pg.click('#shiftNext')
    assert pg.evaluate("document.querySelector('#shiftDemo').getBoundingClientRect().height") == before
    assert 'img' in pg.get_attribute('#shiftView', 'data-s')
    assert 'banner' in pg.get_attribute('#shiftView', 'data-s')
    assert pg.errors == []


def test_d12_reserved_view_keeps_the_button_in_place(browser):
    pg = browser(reduced_motion=True)
    show_d12(pg)
    pg.click('#shiftReserve')
    top = lambda: pg.evaluate("document.querySelector('.ls-cta').getBoundingClientRect().top")
    first = top()
    assert pg.is_disabled('#shiftNext') is False
    pg.click('#shiftNext')
    assert top() != first       # 남는 것은 폰트 교체 이동이다
    assert '0.03' in pg.locator('#shiftTotal').inner_text()


def test_d12_shows_both_the_session_value_and_the_plain_sum(browser):
    pg = browser()
    show_d12(pg)
    text = pg.locator('#shiftTotal').inner_text()
    assert '0.21' in text
    pg.click('#shiftDefer')
    text = pg.locator('#shiftTotal').inner_text()
    assert '0.12' in text and '0.21' in text


def test_d12_note_stays_visible_and_folds_assumptions(browser):
    pg = browser()
    show_d12(pg)
    note = pg.locator('#shiftDemo .model-note')
    assert '실측이 아니라 가정으로 계산한 값' in note.inner_text()
    assert pg.locator('#shiftDemo .model-note details').count() == 1
    assert pg.locator('#shiftDemo .model-note details[open]').count() == 0


def test_d12_hides_play_with_reduced_motion(browser):
    pg = browser(reduced_motion=True)
    show_d12(pg)
    assert not pg.locator('#shiftPlay').is_visible()


def test_d12_stops_offscreen(browser):
    pg = browser()
    show_d12(pg)
    pg.click('#shiftPlay')
    assert pg.get_attribute('#shiftDemo', 'data-running') == 'true'
    pg.evaluate("window.scrollTo(0, 0)")
    pg.wait_for_function("document.querySelector('#shiftDemo').dataset.running === 'false'")


def test_d12_fits_a_phone(browser):
    pg = browser(width=360, height=740)
    show_d12(pg)
    over = pg.evaluate("""() => [...document.querySelectorAll('#shiftDemo, #shiftDemo *')]
        .filter(el => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
        .map(el => el.tagName + '.' + el.className)""")
    assert over == []


# --- 16~19장의 수치는 모델 출력이다 -------------------------------------------

def test_chapter_16_numbers_are_the_model_output(page, src):
    text = chapter_text(src, 'imgsize')
    assert '%dms' % model(page, [])['marks']['lcp'] in text
    assert '%dms' % model(page, ['responsiveImg'])['marks']['lcp'] in text
    assert '%dms' % model(page, ['deferThirdParty'])['marks']['lcp'] in text
    line = next(t for t in model(page, ['responsiveImg'])['tradeOffs'] if t.startswith('이미지'))
    assert re.search(r'\d+KB', line).group(0) in text


def test_chapter_17_numbers_are_the_model_output(page, src):
    text = chapter_text(src, 'imgformat')
    for fixes in (['modernFormat'], ['responsiveImg', 'modernFormat']):
        r = model(page, fixes)
        assert '%dms' % r['marks']['lcp'] in text
        line = next(t for t in r['tradeOffs'] if t.startswith('이미지'))
        assert re.search(r'\d+KB', line).group(0) in text


def lcp_parts(result):
    image = span_of(result, 'lcpImage')
    ttfb, lcp = result['marks']['ttfb'], result['marks']['lcp']
    return [ttfb, image['start'] - ttfb, image['end'] - image['start'], lcp - image['end']]


@pytest.mark.parametrize('fixes', [[], ['responsiveImg', 'modernFormat'], ['noLazyLcp'],
                                   ['noLazyLcp', 'responsiveImg', 'modernFormat']])
def test_chapter_18_breakdown_adds_up_to_the_model_lcp(page, src, fixes):
    r = model(page, fixes)
    parts = lcp_parts(r)
    assert sum(parts) == r['marks']['lcp']
    text = chapter_text(src, 'lcpimage')
    for value in parts + [r['marks']['lcp']]:
        assert '%dms' % value in text


def test_chapter_18_smaller_image_moves_time_into_render_delay(page):
    """V74: 한 구간을 줄여도 다른 구간으로 옮겨 갈 뿐일 수 있다."""
    a = model(page, ['noLazyLcp'])
    b = model(page, ['noLazyLcp', 'responsiveImg', 'modernFormat'])
    assert a['marks']['lcp'] == b['marks']['lcp']
    assert lcp_parts(b)[2] < lcp_parts(a)[2] and lcp_parts(b)[3] > lcp_parts(a)[3]


def test_chapter_18_priority_numbers_are_the_model_output(page, src):
    text = chapter_text(src, 'lcpimage')
    assert '%dms' % model(page, ['lcpPriority'])['marks']['lcp'] in text
    assert model(page, ['noLazyLcp', 'lcpPriority'])['marks'] == model(page, ['noLazyLcp'])['marks']


def test_chapter_19_numbers_are_the_model_output(page, src):
    text = chapter_text(src, 'layoutshift')
    assert '%.2f' % model(page, [])['cls'] in text
    assert '%.2f' % model(page, ['reserveSlots'])['cls'] in text
    for s in shifts_of(page, reserved=False, deferred=False):
        assert '%dms' % s['t'] in text
    assert '0.12' in text and '0.1875' in text


@pytest.mark.parametrize('root', ['#heroSim', '#blockDemo', '#thirdDemo'])
def test_d1_readout_states_the_plain_sum_outside_the_fold(browser, root):
    """세션 윈도우 값과 어긋날 수 있으므로 접힌 가정이 아니라 보이는 표시에 적는다."""
    pg = browser()
    readout = pg.locator('%s .lv-cls' % root)
    assert readout.is_visible()
    assert re.fullmatch(r'모델 CLS \d+(\.\d+)? · 단순 합', readout.inner_text())
    assert pg.locator('%s details .lv-cls' % root).count() == 0


# --- 21장 · 같은 페이지를 다시 연다 --------------------------------------------

ALL_FIXES = ['earlyFlush', 'preconnect', 'criticalCss', 'fontSwap', 'deferJs', 'splitJs', 'deferThirdParty',
             'reserveSlots', 'responsiveImg', 'modernFormat', 'lcpPriority', 'noLazyLcp']
# 21장 표의 순서. 자리를 먼저 잡고 서드파티를 늦춰야 윈도우가 벌어진 CLS가 표에 나오지 않는다(19장).
RECAP_STEPS = [
    ['earlyFlush', 'criticalCss', 'fontSwap', 'deferJs'],
    ['preconnect', 'noLazyLcp', 'lcpPriority', 'responsiveImg', 'modernFormat'],
    ['reserveSlots'],
    ['splitJs', 'deferThirdParty'],
]


def show_recap(pg):
    pg.evaluate("document.querySelector('#recapSim').scrollIntoView()")
    return pg.locator('#recapSim')


def all_on_button(pg):
    return pg.locator('#recapSim [data-all]')


def test_recap_model_stays_the_story(page):
    """지시서의 값. 모델이 바뀌면 21장 본문을 다시 읽어야 한다."""
    base, full = model(page, [])['marks'], model(page, ALL_FIXES)['marks']
    assert (base['ttfb'], base['fcp'], base['firstInput'], base['lcp']) == (600, 2108, 2328, 3049)
    assert (full['ttfb'], full['fcp'], full['firstInput'], full['lcp']) == (420, 961, 1301, 1381)
    assert model(page, [])['cls'] == 0.21 and model(page, ALL_FIXES)['cls'] == 0.03
    assert page.evaluate('LoadModel.FIXES.map(f => f.id)') == ALL_FIXES


def test_recap_shows_every_fix(browser):
    pg = browser()
    assert pg.locator('#recapSim [data-fix]').count() == len(ALL_FIXES)
    assert pg.locator('#recapSim details li').count() > 0


def test_recap_can_turn_all_fixes_on(browser):
    pg = browser()
    show_recap(pg)
    before = mark_text(pg, '#recapSim', 'lcp')
    all_on_button(pg).click()
    assert pg.evaluate('Sim.get().fixes') == ALL_FIXES
    assert mark_text(pg, '#recapSim', 'lcp') != before
    assert '%dms' % model(pg, ALL_FIXES)['marks']['lcp'] in mark_text(pg, '#recapSim', 'lcp')
    assert pg.locator('#recapSim [data-fix][aria-pressed="true"]').count() == len(ALL_FIXES)
    assert pg.locator('#recapSim .lv-cls').inner_text() == '모델 CLS 0.03 · 단순 합'


def test_recap_keeps_hero_base(browser):
    pg = browser()
    before = mark_text(pg, '#heroSim', 'lcp')
    show_recap(pg)
    all_on_button(pg).click()
    assert mark_text(pg, '#heroSim', 'lcp') == before
    assert pg.locator('#heroSim .lv-cls').inner_text() == '모델 CLS 0.21 · 단순 합'
    assert pg.locator('#heroSim [data-all]').count() == 0


def test_recap_all_on_notifies_once(browser):
    pg = browser()
    calls = pg.evaluate("""() => {
        let n = 0; const off = Sim.subscribe(() => { n += 1; });
        document.querySelector('#recapSim [data-all]').click();
        document.querySelector('#recapSim [data-all]').click();
        off(); return n; }""")
    assert calls == 1


def test_sim_set_fixes_ignores_unknown_ids_and_keeps_order(browser):
    pg = browser()
    pg.evaluate("Sim.setFixes(['noLazyLcp', 'nope', 'earlyFlush'])")
    assert pg.evaluate('Sim.get().fixes') == ['earlyFlush', 'noLazyLcp']


def test_recap_shares_sim_with_other_demos(browser):
    pg = browser()
    show_recap(pg)
    all_on_button(pg).click()
    assert pg.locator('#blockDemo [data-fix][aria-pressed="false"]').count() == 0
    assert pg.locator('#thirdDemo [data-fix][aria-pressed="false"]').count() == 0
    pg.reload()
    assert pg.evaluate('Sim.get().fixes') == ALL_FIXES
    assert pg.locator('#recapSim [data-fix][aria-pressed="true"]').count() == len(ALL_FIXES)


def test_recap_reset_clears_all(browser):
    pg = browser()
    show_recap(pg)
    all_on_button(pg).click()
    pg.locator('#recapSim [data-reset]').click()
    assert pg.evaluate('Sim.get().fixes') == []
    assert pg.locator('#recapSim .lv-cls').inner_text() == '모델 CLS 0.21 · 단순 합'


def test_recap_keeps_the_label_and_trade_offs_in_view(browser):
    pg = browser()
    show_recap(pg)
    all_on_button(pg).click()
    assert pg.locator('#recapSim .model-note').is_visible()
    assert '모델값' in pg.locator('#recapSim .model-note').inner_text()
    lines = pg.locator('#recapSim .model-note > ul > li')
    assert lines.count() == len(model(pg, ALL_FIXES)['tradeOffs'])
    assert lines.first.is_visible()


def test_recap_fits_a_phone(browser):
    pg = browser(width=360, height=740)
    show_recap(pg)
    all_on_button(pg).click()
    over = pg.evaluate("""() => document.documentElement.scrollWidth - document.documentElement.clientWidth""")
    assert over <= 0


def test_recap_all_on_needs_no_storage(browser):
    pg = browser(block_storage=True)
    show_recap(pg)
    all_on_button(pg).click()
    assert pg.evaluate('Sim.get().fixes') == ALL_FIXES
    assert pg.errors == []


def test_chapter_21_base_timeline_is_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    r = model(page, [])
    for sid, edge in (('request', 'end'), ('server', 'start'), ('server', 'end'), ('js', 'end'), ('tagRun', 'end'),
                      ('imgConnect', 'start'), ('lcpImage', 'start')):
        assert '%d' % span_of(r, sid)[edge] in text
    server = span_of(r, 'server')
    assert server['end'] - server['start'] == 200
    assert '%dms' % (r['marks']['lcp'] - 200) in text


def test_chapter_21_result_table_is_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    for fixes in ([], ALL_FIXES):
        r = model(page, fixes)
        for mark in ('ttfb', 'fcp', 'firstInput', 'lcp'):
            assert '%d' % r['marks'][mark] in text
        assert str(r['cls']) in text


def test_chapter_21_steps_are_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    on = []
    for step in RECAP_STEPS:
        on = on + step
        r = model(page, on)
        for mark in ('fcp', 'lcp', 'firstInput'):
            assert '%d' % r['marks'][mark] in text
        assert str(r['cls']) in text
    assert sorted(on) == sorted(ALL_FIXES)


def test_chapter_21_step_table_never_hides_a_split_window(page):
    """서드파티를 늦춘 줄은 자리 예약 뒤에 있어서, 모든 줄에서 단순 합과 세션 계산이 같다."""
    on = []
    for step in RECAP_STEPS:
        on = on + step
        r = model(page, on)
        scored = [{'t': max(span_of(r, 'font')['end'], r['marks']['fcp']), 'score': page.evaluate('LoadModel.SHIFT.font')}]
        if 'reserveSlots' not in on:
            scored += [{'t': span_of(r, 'banner')['end'], 'score': page.evaluate('LoadModel.SHIFT.banner')},
                       {'t': span_of(r, 'thumbs')['end'], 'score': page.evaluate('LoadModel.SHIFT.images')}]
        assert page.evaluate('s => Cls.session(s)', scored) == pytest.approx(r['cls'])


def test_chapter_21_single_effects_do_not_add_up(page, src):
    base = model(page, [])['marks']['lcp']
    summed = sum(base - model(page, [f])['marks']['lcp'] for f in ALL_FIXES)
    actual = base - model(page, ALL_FIXES)['marks']['lcp']
    assert summed > actual
    text = chapter_text(src, 'recap')
    assert '%dms' % summed in text and '%dms' % actual in text


def test_chapter_21_trade_offs_are_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    without = lambda fix: model(page, [f for f in ALL_FIXES if f != fix])
    full = model(page, ALL_FIXES)
    # defer 는 전부 켠 조합에서 첫 입력을 늦춘다.
    assert without('deferJs')['marks']['firstInput'] < full['marks']['firstInput']
    assert '%dms' % without('deferJs')['marks']['firstInput'] in text
    assert '%dms' % without('deferJs')['marks']['fcp'] in text
    # Critical CSS 는 전부 켠 조합에서 첫 픽셀을 늦춘다.
    assert without('criticalCss')['marks']['fcp'] < full['marks']['fcp']
    assert '%dms' % without('criticalCss')['marks']['fcp'] in text
    # 배너는 고치기 전보다 늦게 온다.
    assert span_of(full, 'banner')['end'] > span_of(model(page, []), 'banner')['end']
    assert '%dms' % span_of(full, 'banner')['end'] in text
    # noLazyLcp 뒤의 lcpPriority 는 값을 바꾸지 않는다.
    assert without('lcpPriority')['marks'] == full['marks']


def test_chapter_21_says_the_tag_task_moves_past_first_input(page, src):
    """서드파티 지연은 Long Task를 없애지 않고 옮긴다. 첫 입력은 init 의 끝만 보므로 이 태스크를 보지 못한다."""
    base, full = model(page, []), model(page, ALL_FIXES)
    tag = span_of(full, 'tagRun')
    length = tag['end'] - tag['start']
    assert length == span_of(base, 'tagRun')['end'] - span_of(base, 'tagRun')['start']
    assert length > 50
    assert full['marks']['firstInput'] == span_of(full, 'init')['end']
    assert tag['start'] > full['marks']['firstInput'] and tag['start'] > full['marks']['lcp']
    text = chapter_text(src, 'recap')
    moved = '%d~%dms' % (tag['start'], tag['end'])
    assert '%dms' % length in text
    assert text.count(moved) == 2
    note = next(t for t in re.findall(r'<p\b[^>]*>(.*?)</p>', src[src.index('id="recap"'):], flags=re.S) if moved in t)
    for word in ('모델값', 'Long Task', '첫 입력', '보지 못'):
        assert word in note
    row = next(t for t in re.findall(r'<tr>.*?</tr>', src[src.index('id="recap"'):], flags=re.S) if '서드파티 지연 로드</td><td>첫 픽셀' in t)
    assert moved in row


def test_chapter_21_remaining_cls_is_the_font_and_matches_the_session(page, src):
    shifts = shifts_of(page, reserved=True, deferred=True)
    assert [s['id'] for s in shifts] == ['font']
    assert page.evaluate('LoadModel.SHIFT.font') == model(page, ALL_FIXES)['cls']
    text = chapter_text(src, 'recap')
    assert '폰트' in text and '%dms' % span_of(model(page, ALL_FIXES), 'font')['end'] in text


def test_chapter_21_order_values_are_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    for fix in ('noLazyLcp', 'preconnect'):
        assert '%dms' % model(page, [fix])['marks']['lcp'] in text
    assert '%dms' % model(page, ['deferJs'])['marks']['fcp'] in text


def test_window_sizes_add_up_and_match_the_round_count(page):
    for size, warm in ((0, False), (14600, False), (14601, False), (380000, False), (380000, True)):
        sizes = page.evaluate('a => LoadModel.windowSizes(a[0], a[1])', [size, warm])
        assert sum(sizes) == size
        assert len(sizes) == transfer(page, size, warm)['rounds']


def test_d3_rows_are_the_shared_window_sizes(browser):
    pg = browser()
    pg.click('#slowPresets [data-preset="js"]')
    got = pg.evaluate("[...document.querySelectorAll('#slowDemo .cw-rounds li')].map(li => Number(li.dataset.bytes))")
    assert got == pg.evaluate('LoadModel.windowSizes(380000, false)')


def test_sim_change_keeps_the_playhead_after_a_step(browser):
    pg = browser(reduced_motion=True)
    show_demo(pg, '#heroSim')
    pg.evaluate("""() => {
        const d = document.createElement('div');
        d.id = 'probe'; d.className = 'demo';
        document.querySelector('#triage').appendChild(d);
        LoadView.mount(d, {fixes: ['deferJs']});
        d.scrollIntoView({block: 'center', behavior: 'instant'});
    }""")
    step = pg.locator('#probe [data-step]').first
    step.click()
    before = pg.evaluate("document.querySelector('#probe .lv-now').textContent")
    pg.evaluate("Sim.setFix('deferJs', true)")
    assert pg.evaluate("document.querySelector('#probe .lv-now').textContent") != ''
    pg.evaluate("Sim.setFix('deferJs', false)")
    assert pg.evaluate("document.querySelector('#probe .lv-now').textContent") == before


def test_view_mounts_again_after_destroy(browser):
    pg = browser()
    pg.evaluate("""() => {
        const d = document.createElement('div');
        d.id = 'probe'; d.className = 'demo';
        document.querySelector('#triage').appendChild(d);
        LoadView.mount(d, {fixes: ['deferJs']});
        d._loadView.destroy();
        LoadView.mount(d, {fixes: ['deferJs']});
    }""")
    assert pg.locator('#probe .model-note').count() == 1
    pg.evaluate("Sim.setFix('deferJs', true)")
    assert pg.errors == []


def test_every_model_demo_shows_the_label_after_mount(page):
    notes = page.evaluate("""[...document.querySelectorAll('[data-model]')].map(d =>
        [d.id, (d.querySelector('.model-note') || {}).textContent || ''])""")
    assert len(notes) >= 6
    for demo, text in notes:
        assert '모델값' in text and '실측이 아니라' in text, demo


def test_thrash_cap_counts_the_setup(page):
    """준비에 상한을 다 쓰면 측정할 쓰기를 시작하지 않는다."""
    got = page.evaluate("""() => {
        const real = performance.now.bind(performance);
        let calls = 0;
        performance.now = () => real() + (calls++ ? 2000 : 0);
        try { return Thrash.run('interleaved', 10); } finally { delete performance.now; }
    }""")
    assert got['capped'] is True and got['done'] == 0


def test_d6_stops_when_the_tab_hides(browser):
    pg = browser()
    show_demo(pg, '#pipeDemo')
    pg.click('#pipeRun')
    pg.wait_for_function("document.querySelector('#pipeDemo').dataset.running === 'true'")
    pg.evaluate("""() => {
        Object.defineProperty(document, 'hidden', {configurable: true, get: () => true});
        document.dispatchEvent(new Event('visibilitychange'));
    }""")
    assert pg.evaluate("document.querySelector('#pipeDemo').dataset.running") == 'false'


def test_d7_pending_text_stays_true_while_blocked(browser):
    pg = browser()
    show_demo(pg, '#busyDemo')
    pg.click('#busyStart')
    assert pg.evaluate("document.querySelector('#busyState').textContent") == '300ms 동안 막습니다'
    assert '막는 중' not in pg.content()


def test_chapter_21_leave_one_out_rows_are_the_model_output(page, src):
    body = src[src.index('id="recap"'):]
    full = model(page, ALL_FIXES)['marks']
    for head, fid in (('앱 JS <code>defer</code>', 'deferJs'), ('Critical CSS', 'criticalCss'), ('서드파티 지연 로드', 'deferThirdParty')):
        row = next(t for t in re.findall(r'<tr>.*?</tr>', body, flags=re.S) if t.startswith('<tr><td>%s</td>' % head))
        cells = re.findall(r'<td>(.*?)</td>', row)
        out = model(page, [f for f in ALL_FIXES if f != fid])['marks']
        for name, key in (('첫 픽셀', 'fcp'), ('LCP', 'lcp'), ('첫 입력', 'firstInput')):
            assert '%s %dms' % (name, full[key]) in cells[1]
            assert '%s %dms' % (name, out[key]) in cells[2]


def test_chapter_21_order_list_numbers_are_the_model_output(page, src):
    text = chapter_text(src, 'recap')
    assert 'lazy 제거는 LCP를 %dms로' % model(page, ['noLazyLcp'])['marks']['lcp'] in text
    assert '%dms로' % model(page, ['preconnect'])['marks']['lcp'] in text
    assert '첫 픽셀을 %dms로' % model(page, ['deferJs'])['marks']['fcp'] in text


DEAD_ROWS = [(0, []), (1, ['earlyFlush', 'criticalCss', 'fontSwap', 'deferJs'])]
DEAD_ROWS.append((2, DEAD_ROWS[1][1] + ['preconnect', 'noLazyLcp', 'lcpPriority', 'responsiveImg', 'modernFormat']))
DEAD_ROWS.append((3, DEAD_ROWS[2][1] + ['reserveSlots']))
DEAD_ROWS.append((4, DEAD_ROWS[3][1] + ['splitJs', 'deferThirdParty']))


def dead_window(page, fixes):
    marks = model(page, fixes)['marks']
    return marks['firstInput'] - marks['fcp']


@pytest.mark.parametrize('index,fixes', DEAD_ROWS)
def test_chapter_21_dead_window_column_is_the_model_output(page, src, index, fixes):
    body = src[src.index('id="recap"'):]
    table = next(t for t in re.findall(r'<table.*?</table>', body, flags=re.S) if '첫 픽셀 뒤 안 눌리는 시간' in t)
    row = re.findall(r'<tr>.*?</tr>', table, flags=re.S)[index + 1]
    cells = re.findall(r'<td>(.*?)</td>', row)
    assert cells[5] == '%dms' % dead_window(page, fixes)


def test_chapter_21_says_the_dead_window_grows(page, src):
    start = src.index('id="recap"')
    para = next(t for t in re.findall(r'<p\b[^>]*>(.*?)</p>', src[start:], flags=re.S) if '여섯째 열' in t)
    assert '%dms에서 %dms로' % (dead_window(page, []), dead_window(page, DEAD_ROWS[1][1])) in para
    assert '%dms' % dead_window(page, ALL_FIXES) in para
    assert '%dms' % dead_window(page, ['fontSwap', 'deferJs', 'deferThirdParty']) in para
    assert '모델값' in para and '#heroSim' in para
    step = next(t for t in re.findall(r'<li>(.*?)</li>', src[start:], flags=re.S) if '속성 몇 개로' in t)
    assert '%dms' % dead_window(page, ['deferJs']) in step and '%dms' % dead_window(page, ['fontSwap']) in step
    assert '모델값' in step


def test_other_chapter_fixes_are_listed_in_each_view(browser):
    pg = browser()
    pg.evaluate("LoadModel.FIXES.forEach(f => Sim.setFix(f.id, true))")
    block = pg.locator('#blockDemo .lv-others')
    third = pg.locator('#thirdDemo .lv-others')
    assert block.is_visible() and third.is_visible()
    assert '다른 장에서 켠 개선 9개' in block.inner_text()
    assert '다른 장에서 켠 개선 10개' in third.inner_text()
    assert '서드파티 지연 로드' in block.inner_text()
    assert pg.locator('#recapSim .lv-others').is_visible() is False
    assert pg.locator('#heroSim .lv-others').count() == 0
    pg.reload()
    assert '다른 장에서 켠 개선 9개' in pg.locator('#blockDemo .lv-others').inner_text()


def test_nothing_elsewhere_hides_the_list(browser):
    pg = browser()
    assert pg.locator('#blockDemo .lv-others').is_visible() is False
    pg.evaluate("Sim.setFix('deferJs', true)")
    assert pg.locator('#blockDemo .lv-others').is_visible() is False
    assert '1개' in pg.locator('#thirdDemo .lv-others').inner_text()


def test_chapter_reset_clears_only_the_fixes_it_shows(browser):
    pg = browser()
    show_demo(pg, '#blockDemo')
    pg.evaluate("Sim.setFixes(['deferJs', 'fontSwap', 'splitJs', 'noLazyLcp'])")
    pg.locator('#blockDemo [data-reset]').click()
    assert pg.evaluate('Sim.get().fixes') == ['splitJs', 'noLazyLcp']
    pg.locator('#blockDemo [data-clear]').click()
    assert pg.evaluate('Sim.get().fixes') == []
    assert pg.locator('#blockDemo .lv-others').is_visible() is False


def test_other_fix_list_keeps_360_and_blocked_storage(browser):
    pg = browser(width=360, height=740, block_storage=True)
    pg.evaluate("LoadModel.FIXES.forEach(f => Sim.setFix(f.id, true))")
    assert pg.locator('#blockDemo .lv-others').is_visible()
    assert pg.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')
    assert pg.errors == []


def test_chapter_13_deadline_stays_under_the_long_task_line(src):
    deadline = int(re.search(r'performance\.now\(\) - last &gt; (\d+)', src).group(1))
    assert deadline < 50


def test_visited_waits_for_a_dwell(browser):
    pg = browser()
    pg.evaluate("document.querySelector('#recap').scrollIntoView({behavior: 'instant'})")
    pg.wait_for_timeout(100)
    pg.evaluate("document.querySelector('#spa').scrollIntoView({behavior: 'instant'})")
    pg.wait_for_timeout(1100)
    visited = json.loads(pg.evaluate("localStorage.getItem('feperf:visited') || '[]'"))
    assert 'spa' in visited and 'recap' not in visited


def test_reduced_motion_turns_smooth_scrolling_off(browser):
    pg = browser(reduced_motion=True)
    assert pg.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == 'auto'


@pytest.mark.parametrize('sel', ['#heroSim', '#scriptDemo'])
def test_playhead_moves_by_transform(browser, sel):
    pg = browser(reduced_motion=True)
    head = pg.evaluate("s => { const h = document.querySelector(s + ' .lv-head'); return [h.style.left, h.style.transform]; }", sel)
    assert head[0] == ''
    if sel == '#heroSim':
        assert head[1].startswith('translateX')


@pytest.mark.parametrize('width', [1280, 360])
def test_hero_keeps_its_place_before_mount(browser, width):
    pg = browser(width=width, height=740)
    got = pg.evaluate("""() => {
        const el = document.querySelector('#heroSim');
        return [parseFloat(getComputedStyle(el).minHeight), el.getBoundingClientRect().height];
    }""")
    assert got[0] > 0 and got[1] - got[0] <= 2

"""frontend_performance_slides.html 의 데모 테스트. 브라우저가 없으면 skip 하지 않고 실패한다.

덱의 데모는 가이드(frontend_performance.html)의 엔진을 그대로 옮긴 것이다. 그래서 값은
가이드와 같아야 하고, 이 파일은 두 문서를 함께 열어 같은 입력의 출력을 비교한다.
엔진 계약(활자 하한 · 720px · 키보드)은 tools/test_deck_behavior.py 가 본다.

고치는 법: python3 -m playwright install chromium
사용법: python3 -m pytest tools/test_frontend_slides_behavior.py -v
"""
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
GUIDE = os.path.join(ROOT, 'frontend_performance.html')
DECK = os.path.join(ROOT, 'frontend_performance_slides.html')

# 1부 데모가 놓인 장과 마운트. 대장(docs/superpowers/notes/2026-11-06-frontend-performance-slides-ledger.md)의
# 자산 칸이 정한 자리다. srcset 선택기만 대장의 s40 이 아니라 s36 에 있다. 뼈대의 자리표 장이
# s36 까지라서다. 6번 작업이 실제 장을 세우면 s40 으로 옮기고 여기도 고친다.
DEMOS = [('s02', 'heroSim'), ('s10', 'slowDemo'), ('s22', 'scanDemo'),
         ('s30', 'blockDemo'), ('s36', 'srcsetDemo')]
SLIDE_OF = {mount: sid for sid, mount in DEMOS}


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


@pytest.fixture
def open_page(chromium):
    """open_page(path, storage=None) → 새 컨텍스트의 페이지. .errors 에 페이지 예외가 쌓인다."""
    contexts = []

    def opener(path, storage=None):
        ctx = chromium.new_context(viewport={'width': 1440, 'height': 900})
        contexts.append(ctx)
        if storage:
            # 초기화 스크립트는 이동할 때마다 다시 돈다. 한 번만 심는다.
            ctx.add_init_script("if(!sessionStorage.getItem('test:seeded')){"
                                "sessionStorage.setItem('test:seeded', '1');"
                                'Object.entries(%s).forEach(([k, v]) => '
                                'localStorage.setItem(k, v));}' % json.dumps(storage))
        pg = ctx.new_page()
        pg.errors = []
        pg.on('pageerror', lambda e: pg.errors.append(str(e)))
        pg.goto('file://' + path)
        return pg

    yield opener
    for ctx in contexts:
        ctx.close()


@pytest.fixture
def guide(open_page):
    return open_page(GUIDE)


@pytest.fixture
def deck(open_page):
    return open_page(DECK)


def go_slide(pg, sid, beat=0):
    pg.evaluate('''([sid, b]) => {
      Deck.go(Deck.slides.findIndex(s => s.id === sid));
      Deck.beat = b; applyBeat(Deck.slides[Deck.index], b);
    }''', [sid, beat])


def beat_count(pg, sid):
    return pg.evaluate('sid => beatCount(document.getElementById(sid))', sid)


def at(pg):
    return pg.evaluate('[Deck.slides[Deck.index].id, Deck.beat]')


def screen(pg, mount):
    """화면에 보이는 값. 글자와, 글자로 드러나지 않는 표시(켜진 버튼 · 단계 상태)를 함께 본다."""
    return pg.evaluate('''id => {
      const el = document.getElementById(id);
      const marks = [...el.querySelectorAll('[aria-pressed], [data-on], [data-state], [data-past]')]
        .map(e => [e.getAttribute('aria-pressed'), e.hasAttribute('data-on'),
                   e.dataset.state || '', e.dataset.past || '']);
      const ranges = [...el.querySelectorAll('input')].map(i => i.value);
      return JSON.stringify([el.innerText, marks, ranges, {...el.dataset}]);
    }''', mount)


# --- 엔진이 가이드와 같다 ------------------------------------------------------

# 문서 하나에서 엔진의 공개 값을 모은다. 로드 모델은 결과가 커서 문자열마다 FNV 해시로 줄인다.
COLLECT_ENGINES = r"""
() => {
  const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16); };
  const M = LoadModel;
  const ids = M.FIXES.map(f => f.id);
  const runs = [];
  for (let m = 0; m < (1 << ids.length); m++) {
    const fixes = ids.filter((_, i) => (m >> i) & 1);
    const r = M.simulate({ net: M.DEFAULTS, fixes });
    runs.push([fixes.join(','), r.marks, r.cls, fnv(JSON.stringify(r))]);
  }
  const transfers = [];
  for (const warm of [false, true])
    for (const bytes of [0, 1, 10000, 14600, 60000, 380000, 500000, 1000000])
      for (const rttMs of [10, 100, 400])
        transfers.push([M.transfer({ bytes, rttMs, mbps: M.DEFAULTS.mbps, warm }),
                        M.windowSizes(bytes, warm)]);
  const S = Scanner;
  const scan = { LINES: S.LINES, RESOURCES: S.RESOURCES, STEPS: S.STEPS,
                 by: S.STEPS.map((_, i) => [S.discoveredBy(i), S.lateBy(i)]) };
  const picks = [];
  for (const s of Srcset.SIZES)
    for (let v = 320; v <= 1600; v += 10) {
      const slotPx = Srcset.slotPx({ sizes: s.id, viewport: v });
      for (const dpr of Srcset.DPRS)
        picks.push([s.id, v, slotPx, Srcset.pick({ candidates: Srcset.CANDIDATES, slotPx, dpr })]);
    }
  return JSON.stringify({
    consts: [M.DEFAULTS, M.NET_FIELDS, M.FIXES, M.RESOURCES, M.SHIFT, M.LANES, M.WINDOW],
    base: M.simulate(), runs, transfers, scan,
    srcset: [Srcset.CANDIDATES, Srcset.SIZES.map(s => s.label), Srcset.DPRS, picks],
  });
}
"""


def test_load_model_matches_the_guide(guide, deck):
    """LoadModel.simulate 를 FIXES 의 모든 부분집합(4096개)과 기본 네트워크 값으로 돌려
    두 문서의 결과를 비교한다. Scanner · Srcset 의 공개 값도 같은 자리에서 본다."""
    g = json.loads(guide.evaluate(COLLECT_ENGINES))
    d = json.loads(deck.evaluate(COLLECT_ENGINES))
    assert len(g['runs']) == 4096
    for key in ('consts', 'base', 'transfers', 'scan', 'srcset'):
        assert d[key] == g[key], '%s 가 가이드와 다르다' % key
    diff = [gr[0] for gr, dr in zip(g['runs'], d['runs']) if gr != dr]
    assert diff == [], '가이드와 결과가 다른 조합 %d개: %s' % (len(diff), diff[:5])
    assert deck.errors == []


# 가이드와 덱의 첫 왕복 계산기를 같은 조작으로 움직이고 화면 값을 읽는다.
RTT_SET = r"""
([kb, rtt, warm]) => {
  const root = document.getElementById('slowDemo');
  const fire = (el, type) => el.dispatchEvent(new Event(type, { bubbles: true }));
  const kbIn = root.querySelector('[data-cw="kb"]'), rttIn = root.querySelector('[data-cw="rtt"]');
  kbIn.value = kb; fire(kbIn, 'input');
  rttIn.value = rtt; fire(rttIn, 'input');
  const w = root.querySelector('[data-cw="warm"]');
  if ((w.getAttribute('aria-pressed') === 'true') !== warm) w.click();
  const out = n => root.querySelector('[data-out="' + n + '"]').textContent;
  return [out('rounds'), out('after'), out('arrive'),
          [...root.querySelectorAll('.cw-rounds li')].map(li => [li.dataset.bytes, li.textContent]),
          [...root.querySelectorAll('[data-preset]')].map(b => b.getAttribute('aria-pressed')),
          root.querySelector('[data-show="rtt"]').textContent,
          root.querySelector('[data-show="kb"]').textContent];
}
"""


def test_first_round_trip_calculator_matches_the_guide(guide, deck):
    for kb in (10, 60, 80, 120, 380, 500, 1000):
        for rtt in (10, 100, 250, 400):
            for warm in (False, True):
                args = [kb, rtt, warm]
                assert deck.evaluate(RTT_SET, args) == guide.evaluate(RTT_SET, args), args
    note = 'el => el.querySelector(".model-note ul").innerHTML'
    assert deck.eval_on_selector('#slowDemo', note) == guide.eval_on_selector('#slowDemo', note)
    label = 'el => el.querySelector(\'[data-cw="warm"]\').textContent'
    assert deck.eval_on_selector('#slowDemo', label) == guide.eval_on_selector('#slowDemo', label)


def test_hero_filmstrip_matches_the_guide(guide, deck):
    """기본 로드를 그린 필름스트립의 장면과 시점이 가이드와 같다."""
    frames = '''el => [...el.querySelectorAll('.lv-frame')].map(f =>
      [f.dataset.mark, f.dataset.step, f.querySelector('.lv-shot').dataset.s, f.textContent])'''
    assert deck.eval_on_selector('#heroSim', frames) == guide.eval_on_selector('#heroSim', frames)


def _block(src, start, end):
    i = src.index(start)
    return src[i:src.index(end, i) + len(end)]


def test_engine_sources_are_copied_verbatim():
    """엔진 본문은 고치지 않는다. 가이드의 블록이 덱에 글자 그대로 들어 있어야 한다.
    Sim 만 저장소를 메모리로 바꾸므로 대신 저장소에 손대지 않는지 본다."""
    with open(GUIDE, encoding='utf-8') as fh:
        g = fh.read()
    with open(DECK, encoding='utf-8') as fh:
        d = fh.read()
    for start, end in [('const LoadModel = (() => {', 'window.LoadModel = LoadModel;'),
                       ('const LoadView = (() => {', 'window.LoadView = LoadView;'),
                       ('const Scanner = (() => {', 'window.Scanner = Scanner;'),
                       ('const Srcset = (() => {', 'window.Srcset = Srcset;')]:
        assert _block(g, start, end) in d, '%s 블록이 가이드와 다르다' % start
    sim = _block(d, 'const Sim = (() => {', 'window.Sim = Sim;')
    assert not re.search(r'Store|localStorage|sessionStorage', sim), \
        '덱의 Sim 이 저장소를 건드린다'


# --- 저장된 상태를 믿지 않는다 -------------------------------------------------

SAVED = {'feperf:sim': json.dumps({'net': {'rttMs': 400, 'mbps': 1, 'cpuX': 6, 'serverMs': 2000},
                                   'fixes': ['criticalCss', 'deferJs', 'noLazyLcp']})}


def test_deck_ignores_saved_sim_state(open_page):
    """가이드에서 시뮬레이터를 만진 브라우저로 리허설 뒤 덱을 열어도 기본 로드로 시작한다."""
    pg = open_page(DECK, storage=SAVED)
    assert pg.evaluate("localStorage.getItem('feperf:sim')") == SAVED['feperf:sim'], \
        '저장소에 값을 심지 못했다 — 테스트가 아무것도 재지 않는다'
    assert pg.evaluate('Sim.get()') == {
        'net': pg.evaluate('LoadModel.DEFAULTS'), 'fixes': []}
    go_slide(pg, 's02', beat_count(pg, 's02') - 1)
    assert pg.eval_on_selector('#heroSim .lv-frame[data-mark="fcp"] .lv-at', 'e => e.textContent') \
        == '2108ms'
    go_slide(pg, 's30', 0)
    assert pg.eval_on_selector('#blockDemo .lv-frame[data-mark="fcp"] .lv-at', 'e => e.textContent') \
        == '2108ms'
    # 비트를 다 밟아 개선을 켜도 저장소에는 쓰지 않는다
    go_slide(pg, 's30', beat_count(pg, 's30') - 1)
    assert pg.evaluate('Sim.get().fixes') != []
    assert pg.evaluate("localStorage.getItem('feperf:sim')") == SAVED['feperf:sim']
    assert pg.errors == []


# --- 비트와 화면 ---------------------------------------------------------------

def test_demos_sit_on_their_ledger_slides(deck):
    for sid, mount in DEMOS:
        assert deck.evaluate('([s, m]) => !!document.querySelector("#" + s + " #" + m)',
                             [sid, mount]), '%s 에 %s 가 없다' % (sid, mount)


def test_demo_state_is_stable_on_return(deck):
    """비트를 끝까지 간 뒤 다음 장으로 갔다가 ← 로 돌아오면 화면 값이 같다."""
    for sid, mount in DEMOS:
        go_slide(deck, sid, 0)
        n = beat_count(deck, sid)
        assert n > 1, '%s 에 비트가 없다' % sid
        for _ in range(n - 1):
            deck.keyboard.press('ArrowRight')
        assert at(deck) == [sid, n - 1]
        before = screen(deck, mount)
        deck.keyboard.press('ArrowRight')
        assert at(deck)[0] != sid
        deck.keyboard.press('ArrowLeft')
        assert at(deck) == [sid, n - 1]
        assert screen(deck, mount) == before, '%s 로 돌아왔더니 화면이 달라졌다' % sid


def test_each_beat_looks_the_same_however_it_is_reached(deck):
    """go(i) 는 처음부터 i 까지 다시 적용한다. → 로 밟아 온 비트와 바로 뛰어 온 비트가 같다.
    뛰기 전에 다른 비트와 다른 장을 거쳐 상태를 흐트러 놓는다."""
    for sid, mount in DEMOS:
        n = beat_count(deck, sid)
        stepped = []
        go_slide(deck, sid, 0)
        stepped.append(screen(deck, mount))
        for _ in range(n - 1):
            deck.keyboard.press('ArrowRight')
            stepped.append(screen(deck, mount))
        for b in reversed(range(n)):
            go_slide(deck, sid, n - 1)
            go_slide(deck, 's00', 0)
            go_slide(deck, sid, b)
            assert screen(deck, mount) == stepped[b], '%s 비트%d 가 길에 따라 다르다' % (sid, b)


def fcp_of(pg, mount):
    return pg.eval_on_selector('#%s .lv-frame[data-mark="fcp"] .lv-at' % mount,
                               'e => e.textContent')


def test_beats_show_the_ledger_values(deck):
    """대장이 대본에 적을 숫자를 비트가 실제로 보인다."""
    # s02: 기본 로드의 네 시점을 차례로 짚는다
    marks = []
    for b in range(beat_count(deck, 's02')):
        go_slide(deck, 's02', b)
        marks.append(deck.eval_on_selector('#heroSim .lv-now', 'e => e.textContent').split(' ')[0])
    assert marks == ['600ms', '2108ms', '2328ms', '3049ms']

    # s10: 왕복 수
    rounds = []
    for b in range(beat_count(deck, 's10')):
        go_slide(deck, 's10', b)
        rounds.append(deck.eval_on_selector('#slowDemo [data-out="rounds"]', 'e => e.textContent'))
    assert rounds == ['3번', '5번', '6번', '1번', '4번']

    # s22: 단계 1, 3, 4, 5, 10, 12
    steps = []
    for b in range(beat_count(deck, 's22')):
        go_slide(deck, 's22', b)
        steps.append(deck.eval_on_selector('#scanDemo', 'e => e.dataset.step'))
    assert steps == ['0', '2', '3', '4', '9', '11']

    # s30: 첫 픽셀
    fcps = []
    for b in range(beat_count(deck, 's30')):
        go_slide(deck, 's30', b)
        fcps.append(fcp_of(deck, 'blockDemo'))
    assert fcps == ['2108ms', '2044ms', '1652ms', '1652ms', '1552ms']

    # s40: 고른 후보
    picks = []
    sid = SLIDE_OF['srcsetDemo']
    for b in range(beat_count(deck, sid)):
        go_slide(deck, sid, b)
        picks.append(deck.eval_on_selector('#srcsetDemo .mx-list', 'e => e.dataset.pick'))
    assert picks == ['hero-400.jpg', 'hero-800.jpg', 'hero-1200.jpg', 'hero-1600.jpg']
    assert deck.errors == []


def test_model_values_are_marked(deck):
    """LoadView 가 놓인 장과 모델값을 내는 데모가 놓인 장에는 `모델값` 이 보인다."""
    ids = deck.evaluate('''Deck.slides.filter(s => s.querySelector('.lv, [data-model]'))
                           .map(s => s.id)''')
    assert set(ids) >= {'s02', 's10', 's30'}
    for sid in ids:
        go_slide(deck, sid, 0)
        assert '모델값' in deck.inner_text('#' + sid), '%s 에 모델값 표시가 없다' % sid

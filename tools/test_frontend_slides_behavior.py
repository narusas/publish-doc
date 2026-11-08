"""frontend_performance_slides.html 의 데모 테스트. 브라우저가 없으면 skip 하지 않고 실패한다.

덱의 데모는 가이드(frontend_performance.html)의 엔진을 그대로 옮긴 것이다. 그래서 값은
가이드와 같아야 하고, 이 파일은 두 문서를 함께 열어 같은 입력의 출력을 비교한다.
엔진 계약(활자 하한 · 720px · 키보드)은 tools/test_deck_behavior.py 가 본다.

고치는 법: python3 -m playwright install chromium
사용법: python3 -m pytest tools/test_frontend_slides_behavior.py -v
"""
import asyncio
import json
import os
import re
import threading

import pytest

try:
    from playwright import async_api as playwright_async
    from playwright import sync_api as playwright_api
except ImportError as exc:                    # pragma: no cover - 설치 안 된 기계
    playwright_api = playwright_async = None
    IMPORT_ERROR = exc

NO_BROWSER = ('데모 테스트는 브라우저를 요구한다 — %s.\n'
              '설치: python3 -m playwright install chromium')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(ROOT, 'frontend_performance.html')
DECK = os.path.join(ROOT, 'frontend_performance_slides.html')

# 데모가 놓인 장과 마운트. 대장(docs/superpowers/notes/2026-11-06-frontend-performance-slides-ledger.md)의
# 자산 칸이 정한 자리다.
DEMOS = [('s02', 'heroSim'), ('s10', 'slowDemo'), ('s22', 'scanDemo'),
         ('s30', 'blockDemo'), ('s40', 'srcsetDemo'),
         ('s56', 'pipeDemo'), ('s66', 'busyDemo'), ('s83', 'shiftDemo'),
         ('s89', 'thirdDemo'), ('s99', 'recapSim')]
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
                       ('const Srcset = (() => {', 'window.Srcset = Srcset;'),
                       ('const Pipeline = (() => {', 'window.Pipeline = Pipeline;'),
                       ('const Busy = (() => {', 'window.Busy = Busy;'),
                       ('const Cls = (() => {', 'window.Cls = Cls;')]:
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


# 재생선이 끝에 서 있지 않으면(비트가 시점을 짚으면) 그 시점의 값만, 끝에 서 있으면
# 필름스트립의 모든 시점 값을 '이 비트가 보이는 값'으로 읽는다.
POINTED_MS = r"""m => {
  const frames = [...document.querySelectorAll('#' + m + ' .lv-frame')];
  const ms = t => (t.match(/\d+ms/g) || []);
  if (frames.some(f => f.dataset.past === '0'))
    return ms(document.querySelector('#' + m + ' .lv-now').textContent).slice(0, 1);
  return frames.flatMap(f => ms(f.querySelector('.lv-at').textContent));
}"""


def test_load_demo_paragraph_k_talks_about_beat_k(deck):
    """LoadView 데모 장에서 대본 문단 k 는 비트 k 의 화면을 설명한다. 발표자는 문단마다
    → 를 누르므로, 문단이 ms 값을 말하면 그 가운데 하나는 비트 k 가 짚는 값이어야 한다.
    s02 에서 문단이 한 칸씩 밀려 600ms 를 말하는 동안 화면은 2108ms 를 짚은 적이 있다."""
    load_demos = [(sid, m) for sid, m in DEMOS
                  if deck.evaluate('m => !!document.querySelector("#" + m + " .lv")', m)]
    assert [sid for sid, _ in load_demos] == ['s02', 's30', 's89', 's99']
    wrong = []
    for sid, mount in load_demos:
        paras = deck.evaluate('sid => Deck.script[sid]', sid)
        n = beat_count(deck, sid)
        assert len(paras) == n, '%s: 문단 %d개, 비트 %d개' % (sid, len(paras), n)
        for k, para in enumerate(paras):
            named = re.findall(r'\d+ms', para)
            if not named:
                continue
            go_slide(deck, sid, k)
            shown = deck.evaluate('(%s)(%s)' % (POINTED_MS, json.dumps(mount)))
            if not set(named) & set(shown):
                wrong.append('%s 문단%d 은 %s 를 말하는데 비트%d 는 %s 를 짚는다'
                             % (sid, k, named, k, shown))
    assert wrong == [], '\n'.join(wrong)


def test_model_values_are_marked(deck):
    """LoadView 가 놓인 장과 모델값을 내는 데모가 놓인 장에는 `모델값` 이 보인다."""
    ids = deck.evaluate('''Deck.slides.filter(s => s.querySelector('.lv, [data-model]'))
                           .map(s => s.id)''')
    assert set(ids) >= {'s02', 's10', 's30'}
    for sid in ids:
        go_slide(deck, sid, 0)
        assert '모델값' in deck.inner_text('#' + sid), '%s 에 모델값 표시가 없다' % sid


# --- 2부 데모 (5번 작업) ----------------------------------------------------------

COLLECT_PART2 = r"""
() => {
  const P = Pipeline, C = Cls;
  const at = (t, score) => ({ t, score });
  const samples = [
    [], [at(0, 0.1)],
    [at(0, 0.1), at(3000, 0.05), at(3500, 0.05), at(9000, 0.2)],
    [at(0, 0.1), at(999, 0.1), at(1999, 0.1)], [at(0, 0.1), at(1000, 0.1)],
    [at(0, 0.1), at(900, 0.1), at(1800, 0.1), at(2700, 0.1), at(3600, 0.1), at(4500, 0.1), at(5000, 0.1)],
    [at(2562, 0.06), at(2108, 0.03), at(2300, 0.12)],
  ];
  const combos = [{}, { reserved: true }, { deferred: true }, { reserved: true, deferred: true }];
  return JSON.stringify({
    pipeline: [P.STAGES, P.PROPS, [...P.PROPS, 'width', ''].map(P.stagesFor),
               [[], [16.7], [16, 17, 33.4, 8]].map(P.summarize)],
    busy: [Busy.MAX_MS, ...[0, -1, 'x', NaN, 5].map(ms => { const r = Busy.run(ms); return [r.started, r.ms]; })],
    cls: [C.GEOMETRY, Object.values(C.GEOMETRY).map(C.shiftScore),
          samples.map(C.windows), samples.map(C.session),
          combos.map(o => [C.fixesFor(o), C.arrivals(o), C.shifts(o)])],
  });
}
"""


def test_pipeline_and_cls_match_the_guide(guide, deck):
    """Pipeline · Busy · Cls 의 공개 함수를 같은 입력으로 불러 두 문서의 결과를 비교한다."""
    g = json.loads(guide.evaluate(COLLECT_PART2))
    d = json.loads(deck.evaluate(COLLECT_PART2))
    for key in ('pipeline', 'busy', 'cls'):
        assert d[key] == g[key], '%s 가 가이드와 다르다' % key
    assert deck.errors == []


# 가이드와 덱의 파이프라인 점등에서 속성마다 켜지는 단계를 읽는다.
PIPE_LIGHTS = r"""
([props, stages]) => [...document.querySelectorAll(props + ' [data-prop]')].map(b => {
  b.click();
  return [b.dataset.prop, b.classList.contains('on'),
          [...document.querySelectorAll(stages + ' [data-stage]')].map(li => li.textContent + li.dataset.on)];
})
"""

# 가이드와 덱의 자리 예약 데모를 같은 조작으로 움직이고 단계마다 화면 값을 읽는다.
SHIFT_READ = r"""
([sel, reserved, deferred]) => {
  const q = k => document.querySelector(sel[k]);
  const set = (k, on) => { if ((q(k).getAttribute('aria-pressed') === 'true') !== on) q(k).click(); };
  set('reserve', reserved); set('defer', deferred);
  while (!q('prev').disabled) q('prev').click();
  const seen = [];
  for (;;) {
    seen.push([q('view').dataset.s, q('note').textContent, q('pos').textContent]);
    if (q('next').disabled) break;
    q('next').click();
  }
  return [seen, q('out').innerHTML, q('total').textContent, q('assume').innerHTML];
}
"""
SHIFT_PARTS = ('reserve', 'defer', 'prev', 'next', 'view', 'note', 'pos', 'out', 'total', 'assume')
SHIFT_GUIDE = dict(zip(SHIFT_PARTS, ('#shiftReserve', '#shiftDefer', '#shiftPrev', '#shiftNext',
                                     '#shiftView', '#shiftNote', '#shiftPos', '#shiftOut',
                                     '#shiftTotal', '#shiftAssume')))
SHIFT_DECK = {k: '#shiftDemo [data-sh="%s"]' % k for k in SHIFT_PARTS}


def test_pipeline_and_shift_screens_match_the_guide(guide, deck):
    go_slide(deck, SLIDE_OF['pipeDemo'], 0)
    assert deck.evaluate(PIPE_LIGHTS, ['#pipeDemo [data-pipe="props"]', '#pipeDemo [data-pipe="stages"]']) \
        == guide.evaluate(PIPE_LIGHTS, ['#pipeProps', '#pipeStages'])
    go_slide(deck, SLIDE_OF['shiftDemo'], 0)
    for reserved in (False, True):
        for deferred in (False, True):
            args = [reserved, deferred]
            assert deck.evaluate(SHIFT_READ, [SHIFT_DECK] + args) \
                == guide.evaluate(SHIFT_READ, [SHIFT_GUIDE] + args), args
    assert deck.errors == []


BUSY_DONE = """() => {
  const r = document.getElementById('busyDemo');
  return r.dataset.runs === '1' && r.dataset.state === 'idle'
    && r.querySelector('[data-k="timer"]').dataset.ms !== undefined;
}"""


def test_busy_run_blocks_for_real_and_is_not_marked_model(deck):
    """메인 스레드 점유는 이 탭을 실제로 막는다. 모델값이 아니므로 그 표시가 없고
    `이 기기의 측정값` 이 붙는다. 파이프라인 점등도 같다."""
    for mount in ('busyDemo', 'pipeDemo'):
        sid = SLIDE_OF[mount]
        go_slide(deck, sid, 0)
        text = deck.inner_text('#' + sid)
        assert '모델값' not in text, '%s 에 모델값 표시가 있다' % sid
        assert '이 기기의 측정값' in text, '%s 에 측정값 표시가 없다' % sid
        assert deck.evaluate('s => !document.querySelector("#" + s + " [data-model]")', sid)

    go_slide(deck, SLIDE_OF['busyDemo'], 1)
    assert deck.eval_on_selector('#busyDemo [data-busy="pick"] .on', 'e => e.dataset.ms') == '300'
    deck.click('#busyDemo [data-busy="start"]')
    deck.wait_for_function(BUSY_DONE)
    ran = float(deck.get_attribute('#busyDemo [data-k="run"]', 'data-ms'))
    timer = float(deck.get_attribute('#busyDemo [data-k="timer"]', 'data-ms'))
    assert ran >= 300, '점유 시간 %.1fms' % ran
    # 막기 직전에 넣은 0ms 타이머가 점유가 끝난 뒤에야 돌았다. 메인 스레드가 실제로 막혔다.
    assert timer >= 290, '0ms 타이머가 %.1fms 뒤에 돌았다' % timer
    assert deck.errors == []


PRESS_SETUP = """sid => {
  window.__keys = [];
  addEventListener('keydown', e => __keys.push(e.timeStamp), true);
  Deck.go(Deck.slides.findIndex(s => s.id === sid));
  const last = beatCount(Deck.slides[Deck.index]) - 1;
  Deck.beat = last; applyBeat(Deck.slides[Deck.index], last);
  return [Deck.index, Deck.beat, last];
}"""
PRESS_RESULT = """() => [[Deck.index, Deck.beat], Deck.held, __keys,
  document.querySelector('#busyDemo [data-k="run"]').dataset.ms]"""


def _press_during_busy(url, sid):
    """점유 중에 → 를 세 번 누른다. 동기 API 의 press 는 렌더러의 응답을 기다리므로 첫 키가
    점유가 끝날 때까지 묶이고 나머지 둘은 끝난 뒤에 간다. 세 키를 함께 보내야 발표자가
    멈춘 화면에서 키를 연타한 상황이 된다. 그래서 이 시험만 비동기 API 를 따로 띄운다."""
    async def main():
        async with playwright_async.async_playwright() as p:
            browser = await p.chromium.launch()
            ctx = await browser.new_context(viewport={'width': 1440, 'height': 900})
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(url)
            before = await pg.evaluate(PRESS_SETUP, sid)
            await pg.click('#busyDemo [data-busy="start"]')
            await asyncio.sleep(0.25)              # 60ms 뒤 1000ms 동안 막는다
            await asyncio.gather(*[pg.keyboard.press('ArrowRight') for _ in range(3)])
            await pg.wait_for_function("document.getElementById('busyDemo').dataset.state === 'idle'")
            after = await pg.evaluate(PRESS_RESULT)
            await pg.keyboard.press('ArrowRight')
            later = await pg.evaluate('[Deck.index, Deck.beat]')
            await browser.close()
            return before, after, later, errors

    out = []

    def run():
        try:
            out.append(asyncio.run(main()))
        except Exception as exc:              # 스레드의 예외를 시험 쪽으로 넘긴다
            out.append(exc)

    th = threading.Thread(target=run)
    th.start()
    th.join(90)
    assert out, '비동기 브라우저 시험이 끝나지 않았다'
    if isinstance(out[0], Exception):
        raise out[0]
    return out[0]


def test_keys_during_busy_do_not_jump_slides():
    """점유 중 → 를 세 번 눌러도, 끝난 뒤 넘어가는 것은 최대 한 장이다.
    다음 장(자리 예약)에도 비트가 있어서 장 번호만 보면 남은 두 키가 그 장의 비트를 넘긴 것을
    놓친다. 그래서 (장, 비트) 위치로 본다. 마지막 비트에서 시작하므로 한 걸음은 다음 장의 첫 비트다."""
    if playwright_async is None:
        pytest.fail(NO_BROWSER % IMPORT_ERROR)
    (start, beat, last), (pos, held, keys, ran), later, errors = \
        _press_during_busy('file://' + DECK, SLIDE_OF['busyDemo'])
    assert beat == last and float(ran) >= 1000
    assert len(keys) == 3, '키 %d개만 눌렸다' % len(keys)
    assert held and all(held[0] <= t <= held[1] for t in keys), \
        '키가 점유 구간(%s) 밖에서 눌렸다. 시험이 아무것도 재지 않는다: %s' % (held, keys)
    assert pos in ([start, last], [start + 1, 0]), \
        '점유가 끝난 뒤 [장, 비트] = %s 에 섰다. 시작은 %s' % (pos, [start, last])
    assert later != pos, '점유가 끝난 뒤의 → 가 듣지 않는다'
    assert errors == []


def pressed(pg, mount):
    return pg.evaluate('''m => [...document.querySelectorAll("#" + m + " [data-fix]")]
      .filter(b => b.getAttribute("aria-pressed") === "true").map(b => b.dataset.fix)''', mount)


def mark_of(pg, mount, mark):
    return pg.eval_on_selector('#%s .lv-frame[data-mark="%s"] .lv-at' % (mount, mark),
                               'e => e.textContent')


def test_third_and_recap_share_sim_state_within_the_deck(deck):
    """서드파티 격납고와 다시 열기 시뮬레이터는 같은 Sim 을 본다. 비트는 그 Sim 의 상태 전부를
    다시 쓰므로, 장을 오가도 화면은 서 있는 비트의 것이다. Hero 는 늘 고치기 전이다."""
    third, recap = SLIDE_OF['thirdDemo'], SLIDE_OF['recapSim']
    both = ['deferThirdParty', 'reserveSlots']
    go_slide(deck, third, beat_count(deck, third) - 1)
    assert deck.evaluate('Sim.get().fixes') == both
    # 화면 밖의 recapSim 도 같은 상태를 그리고 있다. 두 번째 Sim 이 없다.
    assert pressed(deck, 'recapSim') == both

    # 두 장 사이에는 6막의 나머지와 7막 앞부분이 있다. 다시 열기 장에 들어간 뒤, 격납고 다음 장에서
    # ← 로 격납고에 돌아온다.
    go_slide(deck, recap, 0)
    assert at(deck) == [recap, 0]
    assert deck.evaluate('Sim.get().fixes') == []
    assert pressed(deck, 'thirdDemo') == [] and fcp_of(deck, 'recapSim') == '2108ms'
    after_third = deck.evaluate('s => Deck.slides[Deck.slides.findIndex(x => x.id === s) + 1].id', third)
    go_slide(deck, after_third, 0)
    deck.keyboard.press('ArrowLeft')
    assert at(deck) == [third, beat_count(deck, third) - 1]
    assert pressed(deck, 'thirdDemo') == both and pressed(deck, 'recapSim') == both

    go_slide(deck, recap, beat_count(deck, recap) - 1)
    assert fcp_of(deck, 'recapSim') == '961ms'
    assert fcp_of(deck, 'heroSim') == '2108ms', 'Hero 는 고친 뒤와 견줄 기준이라 바뀌면 안 된다'
    # 발표자가 recapSim 에서 손으로 끈 개선은 서드파티 격납고에도 그대로 보인다
    deck.click('#recapSim [data-fix="deferThirdParty"]')
    assert pressed(deck, 'thirdDemo') == ['reserveSlots']
    assert fcp_of(deck, 'heroSim') == '2108ms'
    assert deck.errors == []


def test_recap_starts_from_the_base_load_on_a_fresh_open(open_page):
    """리허설 뒤 저장값이 남은 브라우저에서 다시 열기 장으로 바로 열어도 고치기 전에서 시작한다."""
    recap = SLIDE_OF['recapSim']
    pg = open_page(DECK + '#' + recap, storage=SAVED)
    assert pg.evaluate("localStorage.getItem('feperf:sim')") == SAVED['feperf:sim']
    assert at(pg) == [recap, 0]
    assert pg.evaluate('Sim.get().fixes') == []
    assert pressed(pg, 'recapSim') == []
    assert [mark_of(pg, 'recapSim', m) for m in ('fcp', 'lcp', 'firstInput')] \
        == ['2108ms', '3049ms', '2328ms']
    assert pg.eval_on_selector('#recapSim .lv-cls', 'e => e.textContent') == '모델 CLS 0.21 · 단순 합'
    assert pg.errors == []


LOAD_READ = """m => () => [...['fcp', 'lcp', 'firstInput', 'banner'].map(k =>
  document.querySelector('#' + m + ' .lv-frame[data-mark="' + k + '"] .lv-at').textContent),
  document.querySelector('#' + m + ' .lv-cls').textContent]"""


def test_part2_beats_show_the_ledger_values(deck):
    """대장 s56 · s66 · s83 · s89 · s99 가 대본에 적을 값을 비트가 보인다."""
    def each(mount, read):
        sid, vals = SLIDE_OF[mount], []
        for b in range(beat_count(deck, sid)):
            go_slide(deck, sid, b)
            vals.append(deck.evaluate(read))
        return vals

    # s56: 단계만 보인 뒤 top, background-color, transform, opacity
    assert each('pipeDemo', """() => { const r = document.getElementById('pipeDemo');
      const on = r.querySelector('[data-pipe="props"] .on');
      return [on ? on.dataset.prop : null,
              r.querySelectorAll('[data-pipe="stages"] [data-on="1"]').length]; }""") \
        == [[None, 0], ['top', 4], ['background-color', 3], ['transform', 2], ['opacity', 2]]
    # s66: 막는 시간을 고를 뿐 저절로 막지 않는다
    assert each('busyDemo', """() => { const r = document.getElementById('busyDemo');
      return [r.querySelector('[data-busy="pick"] .on').dataset.ms, r.dataset.runs]; }""") \
        == [['100', '0'], ['300', '0'], ['1000', '0']]
    # s83: 첫 픽셀, 폰트, 배너, 목록 이미지, 자리 예약
    shift = each('shiftDemo', """() => { const r = document.getElementById('shiftDemo');
      return [r.dataset.step, r.querySelector('[data-sh="view"]').dataset.s,
              r.querySelector('[data-sh="total"]').textContent.split(' (')[0]]; }""")
    assert shift == [['0', '', '세션 윈도우 계산 CLS 0.21'],
                     ['1', 'font', '세션 윈도우 계산 CLS 0.21'],
                     ['2', 'font banner', '세션 윈도우 계산 CLS 0.21'],
                     ['3', 'font banner img', '세션 윈도우 계산 CLS 0.21'],
                     ['3', 'font banner img reserved', '세션 윈도우 계산 CLS 0.03']]
    # s89: 없음, 지연, 예약, 둘 다
    third = each('thirdDemo', '(%s)("thirdDemo")()' % LOAD_READ)
    assert third == [['2108ms', '3049ms', '2328ms', '2300ms', '모델 CLS 0.21 · 단순 합'],
                     ['1868ms', '2809ms', '2088ms', '4013ms', '모델 CLS 0.21 · 단순 합'],
                     ['2108ms', '3049ms', '2328ms', '2300ms', '모델 CLS 0.03 · 단순 합'],
                     ['1868ms', '2809ms', '2088ms', '4013ms', '모델 CLS 0.03 · 단순 합']]
    # s99: 고치기 전, 흰 화면, 이미지, 밀림, 클릭
    recap = each('recapSim', '(%s)("recapSim")()' % LOAD_READ)
    assert [r[:3] + r[4:] for r in recap] == [
        ['2108ms', '3049ms', '2328ms', '모델 CLS 0.21 · 단순 합'],
        ['1372ms', '2453ms', '2132ms', '모델 CLS 0.21 · 단순 합'],
        ['1372ms', '1432ms', '2132ms', '모델 CLS 0.21 · 단순 합'],
        ['1372ms', '1432ms', '2132ms', '모델 CLS 0.03 · 단순 합'],
        ['961ms', '1381ms', '1301ms', '모델 CLS 0.03 · 단순 합']]
    assert pressed(deck, 'recapSim') == deck.evaluate('LoadModel.FIXES.map(f => f.id)')
    assert deck.errors == []


def test_no_demo_clips_its_own_content(deck):
    """데모 상자는 overflow:hidden 이고 장은 높이가 고정이라, 내용이 넘치면 상자가 줄어들며 아래를
    잘라 낸다. 잘린 것은 무대 밖으로 나가지 않으므로 test_deck_behavior 의 720px 검사가 보지 못한다.
    다시 열기 시뮬레이터에서 모델값 표시가 이렇게 잘렸다. 비트마다 상자 안의 내용 높이를 잰다."""
    clipped = []
    for sid, mount in DEMOS:
        for b in range(beat_count(deck, sid)):
            go_slide(deck, sid, b)
            h = deck.eval_on_selector('#' + mount, 'e => [e.scrollHeight, e.clientHeight]')
            if h[0] > h[1] + 1:
                clipped.append('%s 비트%d: 내용 %dpx, 상자 %dpx' % (sid, b, h[0], h[1]))
    assert clipped == [], '\n'.join(clipped)


# --- 막 슬라이드 (6·7번 작업) -----------------------------------------------------

# 대장의 막별 대본 목표(초). 막 합계는 ±60초 안이어야 한다.
ACT_TARGETS = {0: 300, 1: 720, 2: 900, 3: 840, 4: 600, 5: 840, 6: 720, 7: 600}
ACT_TOL = 60
# 막의 끝 두 장: 내 작업에서 생각할 것(.roles), 더 찾아볼 곳(.more 와 지도 #mapN).
ACT_ENDS = {1: ('s17', 's18'), 2: ('s34', 's35'), 3: ('s50', 's51'),
            4: ('s62', 's63'), 5: ('s79', 's80'), 6: ('s94', 's95')}


def test_act_seconds_match_the_plan(deck):
    """data-act 로 묶은 막의 대본 초가 대장의 목표 ±60초 안이다."""
    secs = deck.evaluate('''() => {
      const out = {};
      Deck.slides.filter(s => s.dataset.act !== undefined && Deck.isSpoken(s)).forEach(s => {
        out[s.dataset.act] = (out[s.dataset.act] || 0) + Deck.secOf(s.id); });
      return out;
    }''')
    for act, target in ACT_TARGETS.items():
        got = secs.get(str(act), 0)
        assert abs(got - target) <= ACT_TOL, \
            '%d막 대본 %.0f초 — 목표 %d초 ±%d' % (act, got, target, ACT_TOL)


def test_every_act_has_roles_and_more(deck):
    """1~6막의 끝에 세 직군 칸과 더 찾아볼 곳이 있고, 더 찾아볼 곳은 가이드로 이어진다."""
    for act, (roles_id, more_id) in ACT_ENDS.items():
        for role in ('designer', 'publisher', 'dev'):
            text = deck.evaluate(
                '([s, r]) => (document.querySelector("#" + s + " .roles .role-" + r) || {}).textContent || ""',
                [roles_id, role])
            assert text.strip(), '%d막 %s 에 %s 칸이 없다' % (act, roles_id, role)
        links = deck.evaluate(
            's => [...document.querySelectorAll("#" + s + " .more a")].map(a => a.getAttribute("href"))',
            more_id)
        assert links and all(h.startswith('frontend_performance.html#') for h in links), \
            '%d막 %s 의 더 찾아볼 곳에 가이드 링크가 없다: %s' % (act, more_id, links)
        assert deck.evaluate('([s, n]) => !!document.querySelector("#" + s + " #map" + n)',
                             [more_id, act]), '%s 에 #map%d 가 없다' % (more_id, act)


def test_map_fills_one_act_at_a_time(deck):
    """#mapN 은 1막부터 N막까지의 칸만 채운다. #map0 은 비어 있고 #map7 은 다 찼다."""
    maps = deck.evaluate('''() => [...document.querySelectorAll('[id^="map"]')]
      .filter(m => /^map\\d+$/.test(m.id))
      .map(m => [m.id, [...m.querySelectorAll('[data-act]')].map(c => [+c.dataset.act, c.classList.contains('on')])])''')
    ids = [m[0] for m in maps]
    assert {'map%d' % n for n in range(8)} <= set(ids), ids
    for mid, cells in maps:
        n = int(mid[3:])
        assert sorted(a for a, _ in cells) == [1, 2, 3, 4, 5, 6], '%s 의 칸이 여섯 막이 아니다' % mid
        filled = sorted(a for a, on in cells if on)
        assert filled == list(range(1, min(n, 6) + 1)), '%s 이 채운 막: %s' % (mid, filled)
        go_slide(deck, deck.evaluate('id => document.getElementById(id).closest(".slide").id', mid), 0)
        shown = deck.evaluate('''id => [...document.getElementById(id).querySelectorAll('[data-act]')]
          .filter(c => c.classList.contains('on')).map(c => c.textContent.trim())''', mid)
        assert all(shown), '%s 의 채운 칸에 글자가 없다' % mid


GUIDE_LINK = re.compile(r'''href=["']frontend_performance\.html#([^"']+)["']''')
GUIDE_ID = re.compile(r'''\bid=["']([^"']+)["']''')


def test_guide_links_resolve():
    """덱의 모든 frontend_performance.html#x 에서 x 는 가이드에 있는 id 다."""
    with open(DECK, encoding='utf-8') as f:
        deck_html = f.read()
    with open(GUIDE, encoding='utf-8') as f:
        guide_ids = set(GUIDE_ID.findall(f.read()))
    targets = GUIDE_LINK.findall(deck_html)
    assert targets, '덱에 가이드 링크가 하나도 없다'
    missing = sorted(set(t for t in targets if t not in guide_ids))
    assert missing == [], '가이드에 없는 id: %s' % missing


def test_quiz_reveals_its_answer_on_the_second_beat(deck):
    """막의 퀴즈는 비트 0 에 문제만, 비트 1 에 정답과 해설을 보인다. 되돌아가면 다시 감춘다."""
    for sid in ('s16', 's33', 's49', 's61', 's78', 's93'):
        assert beat_count(deck, sid) == 2, sid
        for b, want in ((1, True), (0, False)):
            go_slide(deck, sid, b)
            got = deck.evaluate('''s => { const q = document.querySelector('#' + s + ' .quiz');
              const good = q.querySelector('.opt[data-opt="' + q.dataset.answer + '"]');
              return [good.classList.contains('correct'), q.querySelector('.explain').classList.contains('show')]; }''', sid)
            assert got == [want, want], '%s 비트%d: %s' % (sid, b, got)


# --- 자기 점검과 부록 (7번 작업) ---------------------------------------------------

def test_self_check_lists_concepts_with_guide_links(deck):
    """check1, check2 는 개념 18~22개를 세 단계와 함께 보이고, 개념마다 가이드의 장으로 이어진다.
    링크가 가이드의 실제 id 인지는 test_guide_links_resolve 가 본다."""
    got = deck.evaluate('''() => ['check1', 'check2'].map(id => {
      const s = document.getElementById(id);
      return [[...s.querySelectorAll('.concepts li')].map(li => {
                const a = li.querySelector('a'); return [li.textContent.trim(), a ? a.getAttribute('href') : null]; }),
              [...s.querySelectorAll('.levels li')].map(li => li.textContent.trim())];
    })''')
    concepts = [c for items, _ in got for c in items]
    assert 18 <= len(concepts) <= 22, '개념 %d개' % len(concepts)
    assert all(c[0] for c in concepts), '이름이 빈 개념이 있다'
    bad = [c[0] for c in concepts if not (c[1] or '').startswith('frontend_performance.html#')]
    assert bad == [], '가이드 링크가 없는 개념: %s' % bad
    for sid, (_, levels) in zip(('check1', 'check2'), got):
        assert levels == ['남에게 설명할 수 있다', '들어 봤다', '처음 듣는다'], '%s 의 세 단계: %s' % (sid, levels)


def test_slides_order_ends_with_check_then_qa_then_appendix(deck):
    """6막 뒤에 2부 질문, 그 뒤 7막. 본편은 check1, check2 로 끝나고 질의응답, 부록이 잇는다.
    대장은 q2 를 6막과 7막 사이에 둔다. 7막의 재측정에서 자기 점검까지 끊지 않기 위해서다."""
    ids = deck.evaluate('Deck.slides.map(s => s.id)')
    assert ids.index('q2') == ids.index('s95') + 1 and ids.index('s96') == ids.index('q2') + 1, \
        'q2 가 6막과 7막 사이에 있지 않다'
    i = ids.index('check1')
    assert ids[i - 1] == 's103' and ids[i:i + 3] == ['check1', 'check2', 'qa'], ids[i - 1:i + 3]
    tail = ids[i + 3:]
    assert tail == ['a%02d' % n for n in range(1, 12)], tail
    assert deck.evaluate('''() => Deck.slides.filter(s => s.classList.contains('appendix'))
      .map(s => s.id)''') == tail, '부록이 아닌 장이 부록 뒤에 있거나 부록 표시가 빠졌다'
    acts = deck.evaluate('''() => Deck.slides.filter(s => Deck.isSpoken(s) && !s.classList.contains('appendix'))
      .filter(s => s.dataset.act === undefined).map(s => s.id)''')
    assert acts == [], '막 번호(data-act)가 없는 본편 장: %s' % acts


def test_no_placeholder_slides_remain(deck):
    """뼈대의 자리표 장과 대본은 모두 실제 장으로 바뀌었다."""
    left = deck.evaluate('''() => Deck.slides.filter(s =>
      /자리표/.test(s.querySelector('h2').textContent) ||
      (Deck.script[s.id] || []).some(p => /자리표/.test(p)) ||
      s.querySelector('[data-qid^="placeholder"], #placeholderSelect')).map(s => s.id)''')
    assert left == [], left


def test_appendix_quizzes_are_the_guide_blocks_and_reveal_on_click(guide, deck):
    """부록의 퀴즈 은행은 가이드 블록 그대로이고, 보기를 누르면 정답과 해설을 보인다."""
    want = {'a09': ['q-triage', 'q-field', 'q-ttfb', 'q-connection', 'q-parser', 'q-cssblock',
                    'q-rendertree', 'q-critical', 'q-fontshift'],
            'a10': ['q-willchange', 'q-inpparts', 'q-decodemem', 'q-unused', 'q-thirdtrade'],
            'a11': ['q-srcsetpick', 'q-nosizes', 'q-varyaccept', 'q-picturefallback', 'q-csr',
                    'q-hydrate', 'q-recapsum', 'q-recapfield']}
    read = '''qid => { const q = document.querySelector('.quiz[data-qid="' + qid + '"]');
      return q ? [q.dataset.answer, q.innerHTML.replace(/\\s+/g, ' ').trim()] : null; }'''
    for sid, qids in want.items():
        got = deck.evaluate('s => [...document.querySelectorAll("#" + s + " .quiz")].map(q => q.dataset.qid)', sid)
        assert got == qids, '%s: %s' % (sid, got)
        assert beat_count(deck, sid) == len(qids)
        for qid in qids:
            assert deck.evaluate(read, qid) == guide.evaluate(read, qid), '%s 가 가이드와 다르다' % qid
    go_slide(deck, 'a10', 1)
    deck.click('#a10 .quiz[data-qid="q-inpparts"] .opt[data-opt="a"]')
    assert deck.evaluate('''() => { const q = document.querySelector('.quiz[data-qid="q-inpparts"]');
      return [q.querySelector('[data-opt="a"]').classList.contains('wrong'),
              q.querySelector('[data-opt="c"]').classList.contains('correct'),
              q.querySelector('.explain').classList.contains('show')]; }''') == [True, True, True]
    # 다른 장에 갔다가 같은 비트로 돌아오면 표시는 지워져 있다. 정답이 미리 보이면 안 된다.
    go_slide(deck, 'a09', 0)
    go_slide(deck, 'a10', 1)
    assert deck.evaluate('''() => [...document.querySelectorAll('#a10 .opt.correct, #a10 .opt.wrong, #a10 .explain.show')]
      .length''') == 0, '다시 들어온 퀴즈 은행에 정답 표시가 남아 있다'
    assert deck.errors == []

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_bench.py — end-to-end audit of the CARD LIST as the Boss actually sees
it. display_bench.py proves byScore / assignRanks / tierBadge in isolation;
this one proves the whole render path: real update(), real DOM string, real
order, on data shaped exactly like coeffs.json + the Binance ticker.

Invariant 21: no production logic is copied. The <script> block of index.html
is executed by node behind a tolerant DOM stub that RECORDS what update()
writes into #results, and the emitted HTML is then parsed and audited.

Checks per scenario
  1  update() completes without throwing
  2  card order is non-increasing in score (0.05 tie window, as in byScore)
  3  ranks run 1..N, contiguous, in list order
  4  every card carrying a score prints BOTH its rank and its score
  5  the state glyph matches the verdict, and only 'wait' pulses
  6  degraded rows (no pair / dead market / no bot metrics) take no rank
     and print no badge, and never abort the render
  8  one book rendered LONG and SHORT ranks no coin on both (TZ-95)
  9  a ranked coin's board flipped to the other side states the refusal
 10  the ticker is the perpetuals' 24-hour list; no spot API host remains
 11  the 90- and 30-day levels on every row are the perpetual's own (TZ-97)
 12  a pair whose levels were not read keeps the bot's, and the list names it
 13  the source-mismatch test still reads the bot's levels, not the perpetual's
 14  funding prints its true interval, and a 4-hour coin's week costs twice as
     much as an 8-hour coin's at the same rate
 15  prices that stopped updating say so: header, list and open board
 16  the system's sentence and the plan line keep clear of the card's right column
 17  an entry prints where the press's own card stands unrefused today and nowhere
     else, with that card's numbers, alike on the card and on the board
 18  every coin says what the system does, and stands on one side at most
 19  a file that is missing, broken or a day old prints no entry anywhere, and
     the list says why
 20  a day's stop once seen, a day bar not read and a confirmed event refuse the
     entry; the file is asked for only while the layer is closed
 21  the board of the trade the system enters is that trade: its stop, its target,
     the press's own leverage and not a word of the August engine's; where it holds
     a coin or its entry is past, the board says which stop leads the position
 22  words in a board's right column wrap: nothing runs past a phone's screen (TZ-109)
Checks 11-15 and 17-22 run production's own fetchers on a stub network (inv.
48), 17-22 on the states vps/states.py writes and the cards vps/press.py deals.

Scenarios: LONG and SHORT x {normal book, degraded rows present,
off-side rows expanded}, plus an empty-bot-data run.
"""
import datetime, io, json, math, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, 'vps'))
import states                                   # noqa: E402  the program that writes states.json

SCORE_EPS = 0.05          # byScore tie window — production, not a tolerance


def script_of(path):
    src = io.open(path, encoding='utf-8').read()
    a = src.index('<script>') + len('<script>')
    return src[a:src.index('</script>', a)]


HARNESS = r"""
// ── DOM stub that RECORDS instead of rendering ─────────────────────────────
var CAPTURED = {};
function recEl(id) {
    var e = { _id:id, style:{}, innerText:'', value:'', className:'',
              classList:{ add:function(){}, remove:function(){} },
              addEventListener:function(){}, appendChild:function(){},
              setAttribute:function(){}, getAttribute:function(){ return null; },
              oninput:null, onclick:null, onchange:null, checked:false,
              scrollIntoView:function(){}, focus:function(){}, blur:function(){},
              remove:function(){}, querySelector:function(){ return recEl('q'); },
              querySelectorAll:function(){ return []; },
              getElementsByClassName:function(){ return []; },
              getBoundingClientRect:function(){
                  return { top:0, left:0, width:0, height:0, bottom:0, right:0 }; },
              scrollTop:0, scrollHeight:0, offsetTop:0, offsetHeight:0,
              parentNode:null, children:[] };
    Object.defineProperty(e, 'innerHTML', {
        get:function(){ return CAPTURED[id] || ''; },
        set:function(v){ CAPTURED[id] = String(v); }
    });
    return e;
}
var EL_CACHE = {};
global.document = {
    getElementById:function(id){
        if (!EL_CACHE[id]) EL_CACHE[id] = recEl(id);
        return EL_CACHE[id];
    },
    addEventListener:function(){},
    querySelector:function(){ return recEl('q'); },
    querySelectorAll:function(){ return []; },
    createElement:function(){ return recEl('new'); },
    body:recEl('body')
};
global.localStorage = { getItem:function(){ return null; },
                        setItem:function(){}, removeItem:function(){} };
global.window = global;
global.navigator = { userAgent:'bench' };
function deadPromise(){ var d={}; d.then=function(){return d;};
    d.catch=function(){return d;}; d.finally=function(){return d;}; return d; }
global.fetch = function(){ return deadPromise(); };
global.setInterval = function(){ return 0; };
global.setTimeout  = function(){ return 0; };
global.alert = function(){};

__SCRIPT__

// ── TZ-97: production's own fetchers on a stub network ─────────────────────
// A thenable that settles at once: the request, the parse, the store and the
// render are production's, and only the answer comes from the fixture.
function settled(ok, v) {
    var p = {
        then:function(f){
            if (!ok) return p;
            try { var r = f(v); return (r && typeof r.then === 'function') ? r : settled(true, r); }
            catch (e) { return settled(false, e); }
        },
        catch:function(f){
            if (ok) return p;
            try { return settled(true, f(v)); } catch (e) { return settled(false, e); }
        },
        finally:function(f){ f(); return p; }
    };
    return p;
}
function probe97(s) {
    var o = { name:s.name, probe:true, ok:true, err:null };
    o.missing = ['levelsUrl','levelsOf','levelsFor','withLevels','fetchLevels','levelsBanner',
                 'fundPer8h','fetchFundingHours','tickStaleMin','tickBanner'].filter(function(n){
        return eval('typeof ' + n) !== 'function'; });
    if (o.missing.length) return o;
    var asked = [], down = {};
    tokens.forEach(function(t){ if (!s.bars[t.s]) s.bars[t.s] = s.spare; });
    global.fetch = function(url){
        asked.push(url);
        if (down.all) return settled(false, new Error('net'));
        var body = null, m = /\/fapi\/v1\/klines\?symbol=([A-Z0-9]+)&/.exec(url);
        if (m) body = down[m[1]] ? null : s.bars[m[1]];
        else if (url.indexOf('/fapi/v1/fundingInfo') > 0) body = s.hours;
        else if (url.indexOf('/fapi/v1/ticker/24hr') > 0) body = s.market;
        return settled(true, { ok:!!body, status:body ? 200 : 500,
                               json:function(){ return settled(true, body); } });
    };
    function snap(){
        var out = { rows:[], html:CAPTURED['results'] || '', btc:CAPTURED['btc-range'] || '',
                    stamp:document.getElementById('last-update').innerText,
                    dot:document.getElementById('status-dot').style.backgroundColor };
        lastRows.forEach(function(r){
            if (r.state !== 'ok') return;
            out.rows.push({ name:r.t.name, s:r.t.s, lo90:r.cd.min_price, hi90:r.cd.max_price,
                            lo30:r.cd.min30, hi30:r.cd.max30 });
        });
        return out;
    }
    function board(sym, side){
        boardSym = sym; boardSide = side; CAPTURED['board'] = '';
        renderBoard();
        var h = CAPTURED['board'] || ''; boardSym = null;
        return h;
    }
    try {
        s.botData.generated_at = new Date().toISOString();
        o.names = tokens.map(function(t){ return t.name; });
        botData = s.botData; cachedFunding = s.funding; currentSide = s.side;
        currentStress = 'normal'; currentLev = 3; showOff = true; boardSym = null; entryState = {};
        var before = JSON.stringify(botData);
        // before any level was asked: the bot's, and nothing is claimed
        refreshMarketData();
        o.first = snap();
        o.fund8q = board('ONDO', s.side);
        // the first pass
        asked = [];
        fetchLevels();
        o.asked = asked.slice(0);
        o.perp = snap();
        o.untouched = JSON.stringify(botData) === before;
        // one pair's set expires and its read fails; no other pair is asked again
        perpLevels['SUIUSDT'].at = Date.now() - LEVEL_MAX_AGE_MS - 1;
        down.SUIUSDT = true; asked = [];
        fetchLevels();
        o.askedOne = asked.slice(0);
        o.one = snap();
        delete down.SUIUSDT;
        fetchLevels();
        o.back = snap();
        // no pair answers
        var kept = perpLevels; perpLevels = {}; down.all = true;
        fetchLevels();
        o.none = snap();
        perpLevels = kept; delete down.all;
        // production's reading of short, malformed and over-long answers
        var good = s.bars.BTCUSDT, bad = good.slice(0);
        bad[40] = [0, '1', '1', 'x', '1'];
        o.of = { good:levelsOf(good), short:levelsOf(good.slice(1)), bad:levelsOf(bad), nil:levelsOf(null),
                 error:levelsOf({ code:-1121, msg:'Invalid symbol.' }),
                 long:levelsOf([[0, '1', '1e9', '0.001', '1']].concat(good)) };
        // the bot's file carries a wrong coin's range: the perpetual's levels may not hide it
        var cd = null;
        botData.analysis_data.forEach(function(c){ if (c.symbol === 'SUI') cd = c; });
        var keepMin = cd.min_price, keepMax = cd.max_price, px = 0;
        lastRows.forEach(function(r){ if (r.t.name === 'SUI') px = r.cur; });
        cd.min_price = px / 4; cd.max_price = px / 2;
        update();
        o.mismatch = snap().html;
        cd.min_price = keepMin; cd.max_price = keepMax;
        update();
        o.matched = snap().html;
        // the funding interval
        cachedFundHours = {};
        update();
        o.fund8 = board('ONDO', s.side);
        cachedFundHours = null;
        fetchFundingHours();
        o.fund4 = board('ONDO', s.side);
        o.labels = snap().html;
        o.fee = 2 * FEE_TAKER;
        // the age of the prices
        var T = 1e12;
        o.stale = [[null, false], [null, true], [T, true], [T - 90000, true], [T - 90001, true],
                   [T - 90001, false], [T - 360000, true]].map(function(c){
            return String(tickStaleMin(c[0], c[1], T)); });
        botOk = true;
        refreshMarketData();
        o.live = snap(); o.liveBoard = board('SUI', s.side);
        tickAt = Date.now() - 360000; down.all = true;
        refreshMarketData();
        o.old = snap(); o.oldBoard = board('SUI', s.side);
        delete down.all;
        refreshMarketData();
        o.again = snap();
        tickAt = null; cachedMarketData = []; down.all = true; CAPTURED['results'] = '';
        refreshMarketData();
        o.never = snap();
    } catch (e) {
        o.ok = false;
        o.err = String(e && e.stack || e);
    }
    return o;
}

// ── TZ-107: the system's layer on a stub network and a clock of its own ────
function probe107(s) {
    var o = { name:s.name, probe:true, ok:true, err:null, seen:{} }, clock = s.now, asked = [], answer = null;
    o.missing = ['systemApply','loadSystem','systemLive','systemStatus','systemVerdict','systemLine','systemBanner',
                 'regimeFact','cardLev','dayOf'].filter(function(n){ return eval('typeof ' + n) !== 'function'; });
    if (o.missing.length) return o;
    var real = Date.now;
    Date.now = function(){ return clock; };
    global.fetch = function(url){
        asked.push(url);
        var m = /\/fapi\/v1\/klines\?symbol=([A-Z0-9]+)&/.exec(url);
        if (m && s.bars[m[1]]) return settled(true, { ok:true, json:function(){ return settled(true, s.bars[m[1]]); } });
        if (url.indexOf('/fapi/v1/ticker/24hr') > 0) {
            return settled(true, { ok:true, json:function(){ return settled(true, s.market); } });
        }
        if (url.indexOf('states.json?') === 0 && answer) {
            return settled(true, { ok:answer[0] === 200, status:answer[0], text:function(){ return settled(true, answer[1]); } });
        }
        return settled(false, new Error('net'));
    };
    function lines(html){
        return { sys:(/<div class="sys-line">([\s\S]*?)<\/div>/.exec(html) || [])[1] || null,
                 plan:(/<div class="plan-line">([\s\S]*?)<\/div><\/div>/.exec(html) || [])[1] || null };
    }
    function words(html){ return html.replace(/<[^>]+>/g, '|').replace(/\|+/g, '|'); }
    function tight(html){                          // values beside a label, too long for one line and kept on one
        var out = [], m, re = /<span class="bd-k"[^>]*>([\s\S]*?)<\/span>\s*<span class="bd-v( bd-txt)?"[^>]*>([\s\S]*?)<\/span><\/div>/g;
        while ((m = re.exec(html))) {
            var t = m[3].replace(/<[^>]+>/g, '');
            if (m[1] && !m[2] && t.length > s.wide) out.push(t);
        }
        return out;
    }
    function shot(name){
        var out = {};
        ['none', 'long', 'short'].forEach(function(side){
            currentSide = side; showOff = true; boardSym = null; CAPTURED['results'] = '';
            update();
            var html = CAPTURED['results'], cards = {}, rows = {}, boards = {}, flips = {};
            html.split('token-name tap"').forEach(function(c, i, parts){        // a card's badge stands before its name
                if (!i) return;
                var one = cards[/^[^>]*>([A-Z0-9]+)</.exec(c)[1]] = lines(c);
                one.badge = (/<span class="tier-badge"[^>]*>([^<]*)/.exec(parts[i - 1]) || [])[1] || '';
            });
            lastRows.forEach(function(r){
                if (r.state !== 'ok') return;
                rows[r.t.name] = { action:r.vd ? r.vd.action : null, why:r.vd ? r.vd.why : null, enter:!!(r.vd && r.vd.enter),
                                   note:r.vd ? r.vd.note : null, closed:!!(r.vd && r.vd.closed), off:!!r.off, no:r.no || 0 };
                if (side === 'none') return;
                boardSym = r.t.name; boardSide = side === 'long' ? 'short' : 'long'; CAPTURED['board'] = '';
                renderBoard();
                flips[r.t.name] = lines(CAPTURED['board']);
                if (name === 'live') flips[r.t.name].text = words(CAPTURED['board']);
                boardSide = side; CAPTURED['board'] = '';
                renderBoard();
                var b = CAPTURED['board'];
                boards[r.t.name] = lines(b);
                if (name === 'live') { boards[r.t.name].text = words(b); boards[r.t.name].tight = tight(b); }
                boards[r.t.name].bad = (/<div class="bd-bad">(\u043d\u0435\u0442 \u0441\u0434[^<]*)<\/div>/.exec(b) || [])[1] || null;
                boards[r.t.name].closed = b.indexOf('ops-line') >= 0 ? /<div class="ops-line"[^>]*>([^<]*)</.exec(b)[1] : null;
                boardSym = null;
            });
            out[side] = { top:(html.match(/<div class="ops-line"[^>]*>[^<]*</g) || []).concat(
                              [html.slice(0, html.indexOf('token-name tap"')).replace(/<[^>]+>/g, '|')]),
                          cards:cards, rows:rows, boards:boards, flips:flips, shown:lastShownSyms.slice(0), entries:html.split(s.entry).length - 1 };
        });
        o.seen[name] = JSON.parse(JSON.stringify(out));      // a copy: a slice would hold the page it was cut from
    }
    function price(pair, p){
        s.market.forEach(function(t){ if (t.symbol === pair) t.lastPrice = String(p); });
        refreshMarketData();
    }
    try {
        botData = s.botData; cachedFunding = {}; currentStress = 'normal'; currentLev = 3; currentSide = 'none'; boardSym = null;
        botOk = true; entryState = {}; perpLevels = {}; perpDay = {}; SYS = null; SYS_ERR = null; sysTouched = {}; CATALYSTS = {};
        refreshMarketData();
        [['net', null], ['404', [404, '']], ['broken', [200, '<html>']], ['schema', [200, '{"v":2,"k":"states"}']],
         ['old', [200, s.old]]].forEach(function(c){
            answer = c[1]; loadSystem(); shot(c[0]);
        });
        clock = tickAt = s.midnight; shot('midnight'); clock = tickAt = s.now;
        answer = [200, s.states]; asked = []; perpLevels = {}; perpDay = {};
        loadSystem();
        o.askedFirst = asked.slice(0);
        shot('live');
        asked = []; loadSystem(); o.askedLive = asked.slice(0);
        // an entry price of the owner's own: under half-way to the stop, past the open and past the stop
        o.own = (s.own || []).map(function(c){
            currentSide = boardSide = c[1]; boardSym = c[0];
            setEntry(c[0], c[2]);
            return words(CAPTURED['board']);
        });
        entryState = {}; boardSym = null;
        // the levels' clock: a pair the system enters is asked again after four minutes, any other after the hour
        clock = s.now + 300000; asked = []; fetchLevels(); o.asked5 = asked.slice(0);
        clock = s.now + 3700000; asked = []; fetchLevels(); o.asked60 = asked.slice(0);
        clock = s.now;
        // a day bar that is yesterday's, or did not parse, says nothing of today's stop
        var kept = perpDay;
        perpDay = {};
        Object.keys(kept).forEach(function(p, i){
            perpDay[p] = i % 2 ? { t:kept[p].t - 86400000, hi:1e9, lo:0 } : { t:kept[p].t, hi:NaN, lo:kept[p].lo };
        });
        shot('nobar');
        perpDay = kept;
        // states written before they carried a score: the entry stands all the same
        var full = SYS.rows; SYS.rows = JSON.parse(JSON.stringify(full));
        Object.keys(SYS.rows).forEach(function(p){ delete SYS.rows[p].score; delete SYS.rows[p].grade; delete SYS.rows[p].stars; });
        shot('unscored'); SYS.rows = full;
        // an event of the registry against the entry's side: confirmed it is said, disputed it is not
        catalystsApply(s.veto); shot('veto');
        catalystsApply(s.disputed); shot('disputed');
        catalystsApply('{"v":1,"items":{}}');
        // the price itself seen at the stop, and back
        if (s.touch) { price(s.touch[0], s.touch[1]); price(s.touch[0], s.touch[2]); }
        shot('touched');
        // the day closes under an open page
        clock = tickAt = s.next; shot('next');
        asked = []; answer = null; loadSystem(); o.askedNext = asked.slice(0);
    } catch (e) {
        o.ok = false;
        o.err = String(e && e.stack || e);
    }
    Date.now = real;
    return o;
}

// ── driver ────────────────────────────────────────────────────────────────
var SC = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));
var OUT = [];
for (var i = 0; i < SC.length; i++) {
    var s = SC[i];
    if (s.probe) { OUT.push(s.states ? probe107(s) : probe97(s)); continue; }
    var rec = { name:s.name, ok:true, err:null, html:'', rows:[],
                ticker:(typeof marketTickerUrl === 'function') ? marketTickerUrl() : null };
    try {
        botData          = s.botData;
        cachedMarketData = s.market;
        cachedFutTickers = s.fut || {};
        cachedFunding    = s.funding || {};
        currentSide      = s.side;
        currentStress    = 'normal';
        currentLev       = 3;
        showOff          = !!s.showOff;
        boardSym         = null;
        entryState       = {};
        document.getElementById('slider').value = String(s.target);
        CAPTURED['results'] = '';
        update();
        rec.html = CAPTURED['results'] || '';
        // lastShownSyms / lastRows are production state, not a bench copy.
        for (var r = 0; r < lastRows.length; r++) {
            var row = lastRows[r];
            rec.rows.push({ name:row.t.name, state:row.state,
                            score:(row.sc ? row.sc.score : null),
                            no:row.no || 0, off:!!row.off,
                            action:(row.vd ? row.vd.action : null) });
        }
        rec.shown = lastShownSyms.slice(0);
        // Доска — вторая поверхность того же вердикта. Открываем её по каждой
        // показанной монете и снимаем то, что она реально печатает.
        rec.boards = [];
        if (s.side !== 'none') {
            boardSide = s.side;
            for (var b = 0; b < lastShownSyms.length; b++) {
                boardSym = lastShownSyms[b];
                CAPTURED['board'] = '';
                renderBoard();
                rec.boards.push({ sym:boardSym, html:CAPTURED['board'] || '' });
            }
            // TZ-95: the same coins opened on the OTHER side.
            rec.flipped = [];
            boardSide = (s.side === 'long') ? 'short' : 'long';
            for (var fb = 0; fb < lastShownSyms.length; fb++) {
                boardSym = lastShownSyms[fb];
                CAPTURED['board'] = '';
                renderBoard();
                rec.flipped.push({ sym:boardSym, html:CAPTURED['board'] || '' });
            }
            boardSide = s.side;
            boardSym = null;
        }
    } catch (e) {
        rec.ok = false;
        rec.err = String(e && e.stack || e);
    }
    OUT.push(rec);
}
console.log(JSON.stringify(OUT));
"""


def run(cases):
    js = HARNESS.replace('__SCRIPT__', script_of(HTML))
    rp = os.path.join(HERE, '_render_run.js')
    cp = os.path.join(HERE, '_render_cases.json')
    io.open(rp, 'w', encoding='utf-8').write(js)
    io.open(cp, 'w', encoding='utf-8').write(json.dumps(cases))
    r = subprocess.run(['node', rp, cp], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit('node failed')
    return json.loads(r.stdout)


# ── synthetic book, shaped like coeffs.json ────────────────────────────────
SYMS = ['SUI', 'ONDO', 'LINK', 'RENDER', 'NEAR', 'YFI', 'AAVE', 'AVAX',
        'FET', 'ENA', 'TAO', 'GRAM', 'XRP', 'ADA', 'TRX', 'SOL', 'BCH',
        'HYPE', 'SKY', 'ETH', 'HBAR', 'XLM', 'ALGO', 'BNB', 'ZEC', 'UNI',
        'LIT', 'DOGE']


def coin_row(rnd, sym, broken=False):
    price = round(rnd.uniform(0.05, 900), 4)
    lo = price * rnd.uniform(0.35, 0.92)
    hi = price * rnd.uniform(1.08, 3.0)
    if broken:
        return {'symbol': sym, 'error': True}
    b = round(rnd.uniform(0.2, 2.0), 3)
    return {
        'symbol': sym, 'error': False,
        'up_beta': b, 'up_r2': round(rnd.uniform(0.02, 0.9), 3),
        'down_beta': round(b * rnd.uniform(0.7, 1.3), 3),
        'down_r2': round(rnd.uniform(0.02, 0.9), 3),
        'up_beta_90': round(b * rnd.uniform(0.8, 1.2), 3),
        'up_r2_90': round(rnd.uniform(0.02, 0.9), 3),
        'down_beta_90': round(b * rnd.uniform(0.8, 1.2), 3),
        'down_r2_90': round(rnd.uniform(0.02, 0.9), 3),
        'corr_90': round(rnd.uniform(0.2, 0.95), 3),
        'r7': round(rnd.uniform(-0.25, 0.25), 4),
        'r14': round(rnd.uniform(-0.35, 0.35), 4),
        'r30': round(rnd.uniform(-0.5, 0.5), 4),
        'vol7': round(rnd.uniform(0.004, 0.03), 4),
        'eff14': round(rnd.uniform(-2, 2), 3),
        'vol_ratio': round(rnd.uniform(0.6, 1.7), 3),
        'volatility': round(rnd.uniform(0.003, 0.028), 4),
        'min_price': round(lo, 6), 'max_price': round(hi, 6),
        'min30': round(lo * 1.05, 6), 'max30': round(hi * 0.95, 6),
        'price_pos': round(rnd.uniform(0, 100), 1),
        'rank': rnd.randint(1, 200),
        'rank_prev': rnd.randint(1, 200),
        'fdv_mc': round(rnd.uniform(1.0, 4.5), 2),
        '_price': price,
    }


def ticker(sym, price, rnd, dead=False):
    return {
        'symbol': sym + 'USDT',
        'lastPrice': str(price),
        'priceChangePercent': str(round(rnd.uniform(-9, 9), 2)),
        'quoteVolume': str(round(rnd.uniform(2e6, 9e8), 2)),
        'highPrice': str(round(price * rnd.uniform(1.001, 1.09), 6)),
        'lowPrice': str(round(price * rnd.uniform(0.91, 0.999), 6)),
        'count': '0' if dead else str(rnd.randint(20000, 900000)),
        'bidPrice': '0' if dead else str(round(price * 0.999, 6)),
        'askPrice': '0' if dead else str(round(price * 1.001, 6)),
    }


def build(seed, side, degraded=False, show_off=False, empty_bot=False):
    rnd = random.Random(seed)
    btc = 68000.0
    rows, market, fut, funding = [], [], {}, {}
    market.append(ticker('BTC', btc, rnd))
    for i, s in enumerate(SYMS):
        broken = degraded and i % 9 == 3
        cr = coin_row(rnd, s, broken=broken)
        rows.append({k: v for k, v in cr.items() if k != '_price'})
        price = cr.get('_price', round(rnd.uniform(0.05, 900), 4))
        dead = degraded and i % 9 == 5
        nopair = degraded and i % 9 == 7
        if nopair:
            continue
        t = ticker(s, price, rnd, dead=dead)
        if s == 'HYPE':
            fut[s + 'USDT'] = t
        else:
            market.append(t)
        funding[s + 'USDT'] = round(rnd.uniform(-0.0009, 0.0009), 6)
    bot = {'generated_at': '2026-08-19T17:00:00Z',
           'btc': {'min_price': 58244.0, 'max_price': 77847.0,
                   'volatility': 0.0102, 'r7': round(rnd.uniform(-.08, .08), 4),
                   'r14': round(rnd.uniform(-.12, .12), 4)},
           'analysis_data': rows}
    if empty_bot:
        bot = {'generated_at': None, 'analysis_data': []}
    tag = '%s%s%s%s' % (side, '-degraded' if degraded else '',
                        '-showoff' if show_off else '',
                        '-nobot' if empty_bot else '')
    return {'name': 'seed%d-%s' % (seed, tag), 'side': side,
            'botData': bot, 'market': market, 'fut': fut, 'funding': funding,
            'target': round(btc * (1 + rnd.uniform(-0.05, 0.05)), 2),
            'showOff': show_off}


BADGE_RE = re.compile(
    r'<span class="tier-badge" style="color:([^"]+);">(.*?)</span>\s*</span>|'
    r'<span class="tier-badge" style="color:([^"]+);">([^<]*)</span>')
CARD_BADGE_RE = re.compile(r'<span class="tier-badge"[^>]*>(.*?)(?=<div|<span class="rank-badge"|$)',
                           re.S)


def badges(html):
    """Pull the tier badges out of the rendered list, in DOM order."""
    out = []
    for m in re.finditer(r'<span class="tier-badge" style="color:([^"]*?);">', html):
        start = m.end()
        # badge ends at the first </span> that is not opened inside it
        depth, i = 1, start
        while depth and i < len(html):
            nxt_open = html.find('<span', i)
            nxt_close = html.find('</span>', i)
            if nxt_close == -1:
                break
            if nxt_open != -1 and nxt_open < nxt_close:
                depth += 1
                i = nxt_open + 5
            else:
                depth -= 1
                i = nxt_close + 7
        out.append((m.group(1), html[start:i - 7]))
    return out


# Badge layout, invariants 33-34, edition 20.08.2026:
#     <tier> [#<no>] \u2014 <round(score)><glyph>
# The rank sits AFTER the tier word and before the em dash. The earlier
# expectation put it first, which was the 19.08 (3) layout; invariant 34
# reversed that on the same day and the expectation was never updated. The
# lowest tier word is 'Фон', not 'Наблюдать': the word names the ATTENTION
# QUEUE, not a trade recommendation.
NUM_RE = re.compile(r'^(\S+)(?: #(\d+))? \u2014 (\d+)')
TIER_WORDS = {'Сильный': (70, 1e9), 'Средний': (50, 70),
              'Кандидат': (35, 50), 'Фон': (-1, 35)}


def js_round(x):
    return int(math.floor(x + 0.5))


def audit(rec):
    fails, checks = [], 0
    if not rec['ok']:
        return 1, ['%s: update() threw\n%s' % (rec['name'], rec['err'])]

    scored = [r for r in rec['rows'] if r['score'] is not None]
    ranked = [r for r in rec['rows'] if r['no'] > 0]

    # 3. ranks contiguous over the shown, scored, on-side rows
    # Display order is lastShownSyms, NOT lastRows order: with the off-side
    # block expanded the two differ, and auditing the wrong one compares a
    # badge against a different coin.
    by_name = dict((r['name'], r) for r in rec['rows'])
    shown = [by_name[n] for n in rec['shown'] if n in by_name]
    order = [r for r in shown if r['score'] is not None and not r['off']]
    checks += 1
    if [r['no'] for r in order] != list(range(1, len(order) + 1)):
        fails.append('%s: ranks not 1..N in order: %s'
                     % (rec['name'], [r['no'] for r in order]))
    checks += 1
    if any(r['no'] != 0 for r in rec['rows']
           if r['score'] is None or r['off']):
        fails.append('%s: a scoreless or off-side row took a rank' % rec['name'])

    # 2. order non-increasing in score
    prev = None
    for r in order:
        checks += 1
        if prev is not None and r['score'] > prev + SCORE_EPS + 1e-9:
            fails.append('%s: %s score %.2f after %.2f'
                         % (rec['name'], r['name'], r['score'], prev))
        prev = r['score']

    # 4/5. badges: one per scored shown row, carrying rank + score + glyph
    bl = badges(rec['html'])
    want = [r for r in shown if r['score'] is not None]
    checks += 1
    if len(bl) != len(want):
        fails.append('%s: %d badges for %d scored cards'
                     % (rec['name'], len(bl), len(want)))
        return checks, fails
    for (color, body), r in zip(bl, want):
        checks += 2
        txt = re.sub(r'<[^>]+>', '', body).strip()
        m = NUM_RE.match(txt)
        if not m:
            fails.append('%s: unparsable badge %r' % (rec['name'], txt))
            continue
        word, no, val = m.group(1), m.group(2), int(m.group(3))
        if r['off']:
            if no is not None:
                fails.append('%s: off row %s shows rank' % (rec['name'], r['name']))
        elif no is None or int(no) != r['no']:
            fails.append('%s: %s rank %s in badge, %s in model'
                         % (rec['name'], r['name'], no, r['no']))
        if val != js_round(r['score']):
            fails.append('%s: %s score %s in badge, %.2f in model'
                         % (rec['name'], r['name'], val, r['score']))
        checks += 1
        if word not in TIER_WORDS:
            fails.append('%s: %s unknown tier word %r' % (rec['name'], r['name'], word))
        else:
            lo, hi = TIER_WORDS[word]
            if not (lo <= r['score'] < hi):
                fails.append('%s: %s tier %s wrong for %.2f'
                             % (rec['name'], r['name'], word, r['score']))
        checks += 1
        act = r['action']
        if act == 'trade' and ('\u2715' in body or '\u007e' in body):
            fails.append('%s: %s tradable card carries a glyph' % (rec['name'], r['name']))
        if act == 'wait' and ('\u007e' not in body or 'light-blink' not in body):
            fails.append('%s: %s wait lost its pulse' % (rec['name'], r['name']))
        if act == 'none' and ('\u2715' not in body or 'light-blink' in body):
            fails.append('%s: %s refusal glyph wrong' % (rec['name'], r['name']))

    # 7. board: same rank, same score, same glyph, verdict stated in words
    # Anchor on the score line's own key, not on the first bd-v in the board.
    BD_RE = re.compile(
        r'\u041e\u0446\u0435\u043d\u043a\u0430 \u043a\u0430\u043a[^<]*</span>'
        r'\s*<span class="bd-v" style="color:([^"]*?);">(.*?)</span></div>', re.S)
    for bd in rec.get('boards', []):
        r = by_name.get(bd['sym'])
        if r is None or r['score'] is None:
            continue
        m = BD_RE.search(bd['html'])
        checks += 1
        if not m:
            fails.append('%s: board for %s prints no score line'
                         % (rec['name'], bd['sym']))
            continue
        body = m.group(2)
        txt = re.sub(r'<[^>]+>', '', body)
        parts = [p.strip() for p in txt.split('\u00b7')]
        checks += 3
        if r['no'] > 0 and ('#%d' % r['no']) not in txt:
            fails.append('%s: board for %s lost rank #%d (%r)'
                         % (rec['name'], bd['sym'], r['no'], txt))
        if str(js_round(r['score'])) not in txt:
            fails.append('%s: board for %s lost score (%r)'
                         % (rec['name'], bd['sym'], txt))
        act = r['action']
        if act == 'wait' and '\u007e' not in body:
            fails.append('%s: board for %s lost the wait glyph' % (rec['name'], bd['sym']))
        if act == 'none' and '\u2715' not in body:
            fails.append('%s: board for %s lost the refusal glyph' % (rec['name'], bd['sym']))
        if act == 'trade' and ('\u2715' in body or '\u007e' in body):
            fails.append('%s: board for %s shows a glyph on a tradable coin'
                         % (rec['name'], bd['sym']))
        checks += 1
        if act == 'none' and 'bd-bad' not in bd['html']:
            fails.append('%s: board for %s never says there is no trade'
                         % (rec['name'], bd['sym']))

    # 9. A flipped board speaks for its own side (TZ-95, inv. 30, 33): a coin
    #    ranked on one side and opened on the other carries the engine's
    #    refusal there -- the glyph on its score line, the verdict in words --
    #    and no rank, so no surface offers one coin both ways.
    NO_TRADE = '<div class="bd-bad">\u043d\u0435\u0442 \u0441\u0434\u0435\u043b\u043a\u0438: '
    for bd in rec.get('flipped', []):
        r = by_name.get(bd['sym'])
        if r is None or r['score'] is None or r['off']:
            continue
        m = BD_RE.search(bd['html'])
        checks += 1
        if not m:
            fails.append('%s: flipped board for %s prints no score line'
                         % (rec['name'], bd['sym']))
            continue
        body = m.group(2)
        txt = re.sub(r'<[^>]+>', '', body)
        checks += 3
        if '\u2715' not in body:
            fails.append('%s: flipped board for %s lost the refusal glyph'
                         % (rec['name'], bd['sym']))
        if re.search(r'#\d', txt):
            fails.append('%s: flipped board for %s carries a rank (%r)'
                         % (rec['name'], bd['sym'], txt))
        if NO_TRADE not in bd['html']:
            fails.append('%s: flipped board for %s never says there is no trade'
                         % (rec['name'], bd['sym']))

    # 6. degraded rows produce a no-data card and no badge
    for r in rec['rows']:
        if r['state'] in ('nopair', 'dead', 'nodata'):
            checks += 1
            if r['no'] != 0 or r['score'] is not None:
                fails.append('%s: degraded row %s got a rank/score'
                             % (rec['name'], r['name']))
    return checks, fails


# ── TZ-97: the perpetual's levels, the funding interval, the prices' age ────
FOUR_H = ['ONDO', 'RENDER', 'ENA', 'TAO', 'GRAM', 'HYPE', 'SKY', 'LIT']
LEVELS_TXT = '\u0423\u0420\u041e\u0412\u041d\u0418 90\u0414'          # УРОВНИ 90Д
ALL_TXT = '\u0432\u0441\u0435 \u043c\u043e\u043d\u0435\u0442\u044b'   # все монеты
FROZEN_TXT = '\u041d\u0415 \u041e\u0411\u041d\u041e\u0412\u041b\u042f\u042e\u0422\u0421\u042f'
NO_PRICE_TXT = '\u0426\u0415\u041d BINANCE FUTURES \u041d\u0415\u0422'
MISMATCH_TXT = '\u0420\u0430\u0441\u0445\u043e\u0436\u0434\u0435\u043d\u0438\u0435 \u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u043e\u0432'


def daily_bars(rnd, price):
    """90 fapi-shaped daily bars around a price. The 90-day extremes stand
    before the last 30 bars, so the two windows never share an edge."""
    bars = []
    for i in range(90):
        wide = 0.55 if i < 60 else 0.25
        lo = price * (1 - rnd.uniform(0.02, wide))
        hi = price * (1 + rnd.uniform(0.02, wide))
        bars.append([i * 86400000, str(price), '%.8f' % hi, '%.8f' % lo, str(price)])
    return bars


def probe_case():
    c = build(97, 'long')
    rnd = random.Random(9797)
    c['name'], c['probe'] = 'tz97', True
    # fapi's list is one array: the book's futures-only row stands in it too.
    c['market'] = c['market'] + list(c['fut'].values())
    c['bars'] = {}
    for t in c['market']:
        c['bars'][t['symbol']] = daily_bars(rnd, float(t['lastPrice']))
    c['spare'] = daily_bars(rnd, 1.0)
    # A day low under every bar: the ticker's own range is newer than the set.
    for t in c['market']:
        if t['symbol'] == 'ETHUSDT':
            t['lowPrice'] = '%.8f' % (min(float(b[3]) for b in c['bars']['ETHUSDT']) * 0.99)
    c['hours'] = [{'symbol': s + 'USDT', 'fundingIntervalHours': 4} for s in FOUR_H]
    c['hours'].append({'symbol': 'ZZZUSDT', 'fundingIntervalHours': 1})
    c['funding'] = dict((s + 'USDT', 0.0005) for s in SYMS)
    return c


def audit97(rec, case):
    """Checks 11-15. The reference is the fixture: a level is the least low or
    the greatest high of the bars the stub served, joined with the ticker's
    day; twice the payments cost twice the money."""
    fails, n = [], [0]

    def ck(ok, what):
        n[0] += 1
        if not ok:
            fails.append('tz97: ' + what)

    ck(not rec['missing'], 'the page has no %s' % ', '.join(rec['missing']))
    if rec['missing']:
        return n[0], fails
    ck(rec['ok'], 'the probe threw\n%s' % rec['err'])
    if not rec['ok']:
        return n[0], fails

    bot = dict((r['symbol'], r) for r in case['botData']['analysis_data'])
    tick = dict((t['symbol'], t) for t in case['market'])
    book = [s for s in SYMS if s in rec['names']]
    ck(len(book) > 20, 'only %d of the coins stand in the book' % len(book))

    def own(r):
        b, t = case['bars'][r['s']], tick[r['s']]
        lo = [float(x[3]) for x in b]
        hi = [float(x[2]) for x in b]
        d = float(t['lowPrice']), float(t['highPrice'])
        return (min(lo + [d[0]]), max(hi + [d[1]]),
                min(lo[60:] + [d[0]]), max(hi[60:] + [d[1]]))

    def bots(r):
        b = bot[r['name']]
        return b['min_price'], b['max_price'], b['min30'], b['max30']

    def rows(snap, want, but=()):
        ck(sorted(r['name'] for r in snap['rows']) == sorted(book), 'the rows are %r' % snap['rows'])
        for r in snap['rows']:
            exp = bots(r) if r['name'] in but else want(r)
            got = (r['lo90'], r['hi90'], r['lo30'], r['hi30'])
            for g, e, k in zip(got, exp, ('min90', 'max90', 'min30', 'max30')):
                ck(g is not None and abs(g - e) <= 1e-9 * abs(e),
                   '%s %s is %r, the fixture says %r' % (r['name'], k, g, e))

    def levels_line(snap):
        m = re.search(r'<div class="ops-line"[^>]*>(%s[^<]*)</div>' % LEVELS_TXT, snap['html'])
        return m.group(1) if m else ''

    # 11. the perpetual's levels on every row, and on BTC's own line
    rows(rec['first'], bots)
    ck(not levels_line(rec['first']), 'the list names pairs before the first pass has ended')
    asked = rec['asked']
    ck(len(asked) == len(set(asked)) == len(rec['names']) + 1, 'the first pass asked %r' % asked)
    ck(all(re.match(r'^https://fapi\.binance\.com/fapi/v1/klines\?symbol=[A-Z0-9]+USDT'
                    r'&interval=1d&limit=90$', u) for u in asked), 'a level request left fapi: %r' % asked[:2])
    rows(rec['perp'], own)
    ck(rec['untouched'], "the bot's object was written")
    ck(not levels_line(rec['perp']), 'the list names a pair whose levels were read')
    lo, hi = own({'s': 'BTCUSDT'})[:2]
    for v in (lo, hi):
        ck('$%s<' % format(js_round(v), ',') in rec['perp']['btc'],
           "BTC's line lost %d: %r" % (js_round(v), rec['perp']['btc']))
    of, (l9, h9, l3, h3) = rec['of'], [f(float(b[k]) for b in w) for f, k, w in (
        (min, 3, case['bars']['BTCUSDT']), (max, 2, case['bars']['BTCUSDT']),
        (min, 3, case['bars']['BTCUSDT'][60:]), (max, 2, case['bars']['BTCUSDT'][60:]))]
    want = {'min90': l9, 'max90': h9, 'min30': l3, 'max30': h3}
    ck(of['good'] == want, 'levelsOf returned %r for %r' % (of['good'], want))
    ck(of['long'] == want, 'levelsOf read a bar older than 90 days')
    for k in ('short', 'bad', 'nil', 'error'):
        ck(of[k] is None, 'levelsOf accepted a %s answer: %r' % (k, of[k]))

    # 12. an unread pair keeps the bot's levels and is named, alone
    ck(len(rec['askedOne']) == 1 and 'symbol=SUIUSDT&' in rec['askedOne'][0],
       'a fresh set was asked again: %r' % rec['askedOne'])
    rows(rec['one'], own, but=('SUI',))
    ck(levels_line(rec['one']).split(': ')[-1] == 'SUI', 'the list says %r' % levels_line(rec['one']))
    rows(rec['back'], own)
    ck(not levels_line(rec['back']), 'the line outlived its cause')
    rows(rec['none'], bots)
    ck(levels_line(rec['none']).split(': ')[-1] == ALL_TXT, 'the list says %r' % levels_line(rec['none']))

    # 13. the mismatch test reads the bot's levels (inv. 11)
    ck(rec['mismatch'].count(MISMATCH_TXT) == 1, 'a wrong coin in the bot\'s file is not flagged')
    ck(MISMATCH_TXT not in rec['matched'], 'a right coin is flagged')

    # 14. funding: the interval on the card and the board, and its money
    lab = dict(re.findall(r'token-name tap"[^>]*>([A-Z0-9]+)<(?:(?!token-name).)*?Fund: [+-][\d.]+%/([^<]+)<',
                          rec['labels'], re.S))
    ck(sorted(lab) == sorted(book), 'funding labels stand on %r' % sorted(lab))
    for s in book:
        ck(lab.get(s) == ('4h' if s in FOUR_H else '8h'), '%s funding reads /%s' % (s, lab.get(s)))

    def money(html):
        a = re.search(r'Funding \+0\.0500%/([^<]+)</span>.*?\$([\d\u00a0]+\.\d\d) / 7', html, re.S)
        b = re.search(r'\u0438\u0437\u0434\u0435\u0440\u0436\u043a\u0438 ([\d.]+)% ', html)
        return (a.group(1), float(a.group(2).replace('\u00a0', '')), float(b.group(1)) / 100) if a and b else None
    q, m8, m4 = money(rec['fund8q']), money(rec['fund8']), money(rec['fund4'])
    ck(q and m8 and m4, 'a board prints no funding: %r %r %r' % (q, m8, m4))
    if q and m8 and m4:
        ck((q[0], m8[0], m4[0]) == ('8?\u0447', '8\u0447', '4\u0447'), 'the board reads %r' % ((q[0], m8[0], m4[0]),))
        ck(m8[1] > 0 and abs(m4[1] - 2 * m8[1]) <= 0.011, 'a week costs %r at 4 h, %r at 8 h' % (m4[1], m8[1]))
        ck(q[1] == m8[1], 'an unread interval is not priced at 8 h')
        ck(abs((m4[2] - rec['fee']) - 2 * (m8[2] - rec['fee'])) <= 0.00016,
           'break-even costs %r at 4 h, %r at 8 h' % (m4[2], m8[2]))

    # 15. the age of the prices, on its three surfaces
    ck(rec['stale'] == ['null', 'Infinity', 'null', 'null', '2', '2', '6'], 'tickStaleMin reads %r' % rec['stale'])
    for k, board in (('live', 'liveBoard'), ('again', None)):
        ck(FROZEN_TXT not in rec[k]['html'] and 'var(--green)' == rec[k]['dot'], '%s prices read as frozen' % k)
        ck('Binance' not in rec[k]['stamp'] and '! ' != rec[k]['stamp'][:2], '%s stamp: %r' % (k, rec[k]['stamp']))
        ck(board is None or FROZEN_TXT not in rec[board], 'the board calls live prices frozen')
    old = rec['old']
    ck(re.search(FROZEN_TXT + ' 6 ', old['html']), 'the list is silent about 6-minute-old prices')
    ck(re.search(FROZEN_TXT + ' 6 ', rec['oldBoard']), 'the board is silent about 6-minute-old prices')
    ck(re.search(r'^! \S+ 6 ', old['stamp']) and old['dot'] == 'var(--red)',
       'the header is silent: %r %r' % (old['stamp'], old['dot']))
    rows(old, own)
    nev = rec['never']
    ck(NO_PRICE_TXT in nev['html'] and 'Binance' in nev['stamp'] and nev['dot'] == 'var(--red)',
       'a page that never had a price says %r' % nev['stamp'])
    return n[0], fails


# ── TZ-107: the tested system on the page ──────────────────────────────────
BOOK, PRESS, DAY = states.book, states.press, states.book.DAY_MS
NOW107 = int(datetime.datetime(2026, 12, 31, 9, tzinfo=datetime.timezone.utc).timestamp() * 1000)
CARD107 = {'lev_min': 3, 'lev_max': 15}
WIDE = 24         # characters beside a label that stand on one line: figures take up to 21, words from 48 on (TZ-109)
ENTRY_TXT = '\u0412\u0425\u041e\u0414 \u0421\u0415\u0419\u0427\u0410\u0421'                 # ВХОД СЕЙЧАС
WHY_TXT = {'forming-day': 'стоп системы сегодня сработал', 'nobar': 'система входит, но свеча дня ещё не прочитана',
           'exit': 'система вышла сегодня'}
LOW_TXT, WILD_TXT = 'в архиве такие входы теряли, размера нет', 'волатильность выше предела, размера нет'
NEAR_TXT, TAKEN_TXT, EVENT_TXT = 'цена прошла больше половины пути к стопу', 'цель сигнала сегодня уже взята', 'событие против: EVENT'
LEADS_TXT = 'Открытую позицию ведёт эта строка, всё ниже — расчёт новой сделки.'
AUGUST_TXT = ('ПРОТИВ СТРУКТУРЫ', 'ВНИМАНИЕ', 'СОЗРЕЕТ', 'ЗАЩИТА ПОЗИЦИИ', 'ОТКУДА ПЛЕЧО', 'Жёстче всего', 'структурн',
              'выше порога', 'в порог ', 'горизонт 7 дней', 'катализаторов')
SYSTEM_TXT = ('стопом системы', 'стоп системы|', 'Половина на цели', 'от капитала', 'закрой половину', 'даёт система')
ENTRIES = [('enter', side, m) for side in (1, -1) for m in (0.0, 0.5, -0.5, -0.97, -1.03, 1.9, 3.9, 4.1)]
KINDS = ENTRIES + [('touched', 1, 0.3), ('touched', -1, 0.3), ('wild', 1, 0.0), ('wild', -1, 0.0), ('wild', -1, 1.5), ('wilder', 1, 0.0), ('wilder', -1, 0.0),
                   ('taken', 1, 0.5), ('taken', -1, 0.5), ('flat', 0, 0.3),
                   ('flat', 0, -0.3), ('flat', 0, 0.7), ('hold', 1, 0.1), ('hold', -1, 0.1), ('stopped', -1, 0.1),
                   ('scaled', 1, 0.1), ('exit', 1, 0.0), ('short', 0, 0.0), ('unread', 0, 0.0),
                   ('young', 1, 0.0)]            # entered under ninety days old, as GRAM was on 27.09.2026


def world107(kind, side, m, rnd, px):
    """(closed bars, today's bar) of a coin whose book stands, at the last close, where `kind` says: ninety quiet days,
    then closes moved by so many quiet days' ranges. m places the price now: in ATR from today's open where the coin is
    entered, in quiet ranges from its close elsewhere."""
    a = {'wild': 0.14, 'wilder': 0.34}.get(kind) or rnd.uniform(0.02, 0.06)
    moves = {'enter': [0.9], 'young': [0.9], 'touched': [0.9], 'taken': [0.9], 'wild': [0.9], 'wilder': [0.9], 'hold': [0.9, 0.2, -0.1, 0.1], 'stopped': [0.9, 0.2, -0.1, 0.1],
             'scaled': [0.9] + [0.7] * 8, 'exit': [0.9] + [0.7] * 8 + [0.05] * 22 + [-1.2]}.get(kind, [])
    days = [(px, px * (1 + a / 2), px * (1 - a / 2), px)] * {'short': 50, 'young': 60}.get(kind, 90)
    c = px
    for k in moves:
        o, c = c, c * (1 + side * k * a)
        days.append((o, max(o, c) * (1 + a / 20), min(o, c) * (1 - a / 20), c))
    t0 = NOW107 // DAY * DAY
    bars = [(t0 - (len(days) - i) * DAY,) + d for i, d in enumerate(days)]
    o = c * (1 + side * a / 20)
    st = BOOK.state_of('X', bars, o, BOOK.SCALE_R)[0]
    now = o + side * m * st['atr20'] if kind in ('enter', 'touched', 'taken', 'wild', 'wilder') else c * (1 + (side or 1) * m * a)
    hi, lo = max(o, now) * 1.0001, min(o, now) * 0.9999
    if kind in ('touched', 'stopped'):
        hi, lo = (hi, st['stop'] * 0.999) if side > 0 else (st['stop'] * 1.001, lo)
    if kind == 'taken':                            # the day went to the target and came back
        hi, lo = (st['target'] * 1.001, lo) if side > 0 else (hi, st['target'] * 0.999)
    return bars, (t0, o, hi, lo, now)


def case107(seed):
    """One book: a world a coin, its row of states.json by vps/states.py and its card by the press's own functions."""
    c, rnd = build(seed, 'long'), random.Random(seed * 7)
    names = [t['symbol'] for t in c['market'][1:]] + list(c['fut'])
    kinds = list(KINDS)
    rnd.shuffle(kinds)
    kinds = dict(zip(names, kinds + kinds))
    worlds = dict((s, world107(*kinds[s], rnd, 10 ** rnd.uniform(-0.7, 3))) for s in names)
    c['market'] = c['market'][:1] + [
        dict(t, lastPrice=repr(worlds[t['symbol']][1][4]), highPrice=repr(worlds[t['symbol']][1][2]),
             lowPrice=repr(worlds[t['symbol']][1][3])) for t in c['market'][1:] + list(c['fut'].values())]
    prices = dict((s, worlds[s][1][4]) for s in names)
    read = PRESS.read_book(names, prices, NOW107, lambda s, now: worlds[s])
    cards = PRESS.candidates(names, read, prices, {}, {})
    PRESS.liquidation(cards, CARD107, io.open(HTML, encoding='utf-8').read())
    plan = dict((s, BOOK.state_of(s, worlds[s][0], worlds[s][1][1], BOOK.SCALE_R)[0]) for s in names)
    rows = dict((s, states.row_of(plan[s], rnd.random())) for s in names if kinds[s][0] != 'unread')
    doc = states.document(rows, [s for s in names if s not in rows], CARD107, NOW107)
    midnight = NOW107 // DAY * DAY
    c.update(name='tz107-%d' % seed, probe=True, now=NOW107, entry=ENTRY_TXT, wide=WIDE, states=json.dumps(doc),
             midnight=midnight + 600000, next=midnight + DAY + 5000,
             old=json.dumps(dict(doc, asof=states.stamp(midnight - 2 * DAY))),
             bars=dict((s, [[t, repr(o), repr(h), repr(l), repr(p), '0'] for t, o, h, l, p in w[0][-89:] + [w[1]]])
                       for s, w in worlds.items()))
    c['bars']['BTCUSDT'] = daily_bars(rnd, 68000.0)
    now = dict((cd['sym'], cd) for cd in cards if cd['kind'] == 'now' and cd['sym'] in rows)
    trade = sorted(s for s in now if now[s]['refusal'] is None)
    if trade:
        x = next(s for s in trade if now[s]['lmax'] > 0 and now[s]['target'] > 0)
        st = plan[x]
        item = {'d': states.stamp(NOW107 + 3 * DAY), 't': 'EVENT', 'dir': 'short' if st['state'] == 'long' else 'long'}
        c['veto'], c['disputed'] = [json.dumps({'v': 1, 'items': {x[:-4]: [dict(item, conf=w)]}}) for w in ('confirmed', 'disputed')]
        c['touch'] = [x, st['stop'], prices[x]]
        c['own'] = [[x[:-4], st['state'], p] for p in ((rows[x]['limit'] + st['stop']) / 2, 2 * st['entry'] - rows[x]['limit'],
                                                     2 * st['stop'] - rows[x]['limit'])]
    else:
        c['veto'] = c['disputed'] = '{"v":1,"items":{}}'
    return c, dict(names=names, prices=prices, plan=plan, rows=rows, now=now, trade=trade, today=dict(
        (s, w[1]) for s, w in worlds.items()))


def audit107(rec, case, want):
    fails, n = [], [0]

    def ck(ok, what):
        n[0] += 1
        if not ok:
            fails.append('%s: %s' % (rec['name'], what))
        return ok
    if not ck(not rec['missing'], 'the page has no %s' % ', '.join(rec['missing'])) or not ck(rec['ok'], 'the probe threw\n%s' % rec['err']):
        return n[0], fails
    listed = [s for s in want['names'] if s[:-4] in rec['seen']['live']['none']['rows']]
    ck(len(listed) > 20, 'only %d of the coins stand in the book' % len(listed))
    usd = lambda v: '$%.4f' % v                                                                   # noqa: E731
    text = lambda h: re.sub(r'<[^>]+>', '', h).replace('&lt;', '<') if h else h                    # noqa: E731
    plan, rows, live = want['plan'], want['rows'], rec['seen']['live']

    def kind(s):
        """What the coin's day is, by the press's own test of it."""
        st, day = plan[s], want['today'][s]
        if s not in rows or st['state'] == 'short-history':
            return 'none'
        if st['state'] == 'flat':
            return 'wait'
        gone = PRESS.gone(dict(st, side=1 if st['state'] == 'long' else -1), day)
        return gone or ('enter' if st['entry_due'] else 'hold')

    def refusal(s):
        return want['now'][s]['refusal']

    def notes(s):
        """What the page says beside an entry, as the press's own card has it (TZ-113)."""
        cd = want['now'][s]
        return [t for t, due in ((LOW_TXT, rows[s]['grade'] == 'low'), (WILD_TXT, cd['lmax'] < 1 or cd['target'] <= 0), (NEAR_TXT, cd['near']),
                                 (TAKEN_TXT, cd['taken'])) if due]

    def deal(s, side):
        """Whether the press's card of the coin stands unrefused on this side."""
        return bool(kind(s) in ('enter', 'stop') and plan[s].get('entry_due') and plan[s]['state'] == side and refusal(s) is None)

    # 17. the entry is the press's card, no more and no less
    for s in listed:
        for side in ('long', 'short'):
            r, b = live[side]['rows'][s[:-4]], live[side]['boards'][s[:-4]]
            card, mine = live[side]['cards'].get(s[:-4]), plan[s].get('state') == side
            trade = deal(s, side)
            ck((r['action'] == 'trade') == trade, '%s %s is %s (%s), the press says %r'
               % (s, side, r['action'], r['why'], want['now'][s]['refusal'] if s in want['now'] else None))
            flip = live['short' if side == 'long' else 'long']['flips'][s[:-4]]
            for where, got in (('card', card), ('board', b), ('board opened from the other list', flip)):
                line = text(got['plan']) if got else None
                exp = ' \u00b7 '.join(['%s %s %d' % ('СЛАБЫЙ ВХОД' if rows[s]['grade'] == 'low' else ENTRY_TXT, rows[s]['stars'], rows[s]['score']),
                                       'СТОП ' + usd(rows[s]['stop'])] + ['ЦЕЛЬ ' + usd(want['now'][s]['target'])] * (
                                           want['now'][s]['target'] > 0)) + ''.join(
                                           '\u26a0 ' + t for t in notes(s)) if trade else None
                ck((line or '').split('Сначала')[0] == (exp or '') and (not trade or 'Анализ рынка' in line),
                   '%s %s: the %s prints %r for %r' % (s, side, where, line, exp))
            # 24. one score on the entry's day, the order's own: the badge and the board's line name it, and no other card does
            at = ('#%d' % r['no']) if r['no'] else ''
            if card and card['badge']:
                ck(card['badge'].startswith('Сигнал') == trade and (not trade or card['badge'] == ' '.join(
                    x for x in ('Сигнал', at, '\u2014 %d' % rows[s]['score']) if x)), '%s %s: the badge reads %r' % (s, side, card['badge']))
            ck(('|Оценка входа|%s%s \u00b7 %d|' % (at + ' \u00b7 ' if at else '', rows[s]['stars'], rows[s]['score']) in b['text']) if trade
               else 'Оценка входа' not in b['text'], '%s %s: the board scores the entry as %r' % (s, side, b['text'][:400]))
            if not trade and mine and plan[s].get('entry_due') and s in rows:
                ck(r['why'] == WHY_TXT[refusal(s)], '%s %s is refused for %r, the press for %r' % (s, side, r['why'], refusal(s)))
            ck(b['bad'] == (None if trade else 'нет сделки: ' + r['why']), '%s %s: the board says %r' % (s, side, b['bad']))

    # 18. the sentence, the side and the order
    for s in listed:
        k, st, row = kind(s), plan[s], rows.get(s)
        name = {'long': 'ЛОНГ', 'short': 'ШОРТ'}.get(st['state'])
        said = text(live['none']['cards'][s[:-4]]['sys'])
        side = 1 if st['state'] == 'long' else -1
        want_txt = {'none': 'СИСТЕМА: НЕТ ДАННЫХ', 'wait': 'СИСТЕМА ЖДЁТ', 'exit': 'СИСТЕМА ВЫШЛА СЕГОДНЯ',
                    'stop': 'СТОП СИСТЕМЫ СРАБОТАЛ', 'enter': 'СИСТЕМА ВХОДИТ СЕГОДНЯ: %s' % name, 'hold': 'СИСТЕМА: %s' % name}[k]
        ck(said.startswith(want_txt), '%s is %s and the card says %r' % (s, k, said))
        for v in ([st['long_trigger'], st['short_trigger']] if k == 'wait' else [row['stop']] if k in ('stop', 'hold', 'enter') else []):
            ck(usd(v) in said, '%s lost %s: %r' % (s, usd(v), said))
        if k == 'hold':
            ck((usd(row['exit_level']) in said) == (side * (row['exit_level'] - row['stop']) > 0),
               '%s: an exit behind the stop is no exit: %r' % (s, said))
            ck(('цель взята' in said) == ('scale_date' in row), '%s and its target: %r' % (s, said))
        for sd in ('long', 'short'):
            r = live[sd]['rows'][s[:-4]]
            here = said.replace(' \u00b7 стоп ' + usd(row['stop']), '') if deal(s, sd) else said      # the plan line under it says the stop
            for where, got in (('card', live[sd]['cards'].get(s[:-4])), ('board', live[sd]['boards'][s[:-4]])):
                ck(got is None or text(got['sys']) == here, '%s %s: the %s says %r' % (s, sd, where, got['sys']))
            if k in ('enter', 'hold'):
                ck(r['closed'] == (sd != st['state']), '%s held %s is %s on the %s list' % (s, st['state'], r['closed'], sd))
            if k == 'enter':
                ck(r['enter'] == (sd == st['state']) and (sd != st['state'] or not r['off']), '%s left the list it enters' % s)
        ck(not (live['long']['rows'][s[:-4]]['no'] and live['short']['rows'][s[:-4]]['no']), '%s is ranked on both sides' % s)
        if k == 'wait':
            for w, v, there in (('лонг выше ', st['long_trigger'], want['prices'][s] > st['long_trigger']),
                                ('шорт ниже ', st['short_trigger'], want['prices'][s] < st['short_trigger'])):
                ck((w + usd(v) + ' (цена уже там)' in said) == there, '%s: %r' % (s, said))
            up = st['long_trigger'] - want['prices'][s] <= want['prices'][s] - st['short_trigger']
            ck(live['long']['rows'][s[:-4]]['closed'] != up and live['short']['rows'][s[:-4]]['closed'] == up,
               '%s waits on the farther side' % s)
    for sd in ('long', 'short'):
        order = [(live[sd]['rows'][x]['enter'], rows[x + 'USDT']['score'] if live[sd]['rows'][x]['enter'] else 0)
                 for x in live[sd]['shown'] if x in live[sd]['rows'] and not live[sd]['rows'][x]['off']]
        ck(order == sorted(order, reverse=True), 'the %s list opens on a coin the system does not enter, or out of the order: %r' % (sd, order[:6]))
        ck(live[sd]['entries'] == sum(1 for x, r in live[sd]['rows'].items() if r['action'] == 'trade' and rows[x + 'USDT']['grade'] != 'low'),
           '%s entries over the list' % sd)
        ck(any('фон рынка' in t for t in live[sd]['top']), 'the regime still speaks as a permission')
    top = [t for t in live['none']['top'] if 'СИСТЕМА, закрытие 30.12' in t and t.startswith('<div')]
    held = lambda side: sum(1 for s in listed if s in rows and plan[s]['state'] == side and not plan[s].get('entry_due')           # noqa: E731
                            and not plan[s].get('exit_due'))
    ck(len(top) == 1 and all('%s %d' % (w, held(k)) in top[0] for w, k in (('в лонге', 'long'), ('в шорте', 'short'), (
        'ждут сигнала', 'flat'))), 'the list says %r' % top)
    enter = [s for s in listed if s in rows and plan[s].get('entry_due')]
    said = re.search('входит сегодня: (.*?) \u00b7', top[0])
    ck(not enter or said and said[1].split(', ')[:len(enter)] == ['%s %s %s' % (s[:-4], 'ЛОНГ' if plan[s]['state'] == 'long' else 'ШОРТ', rows[s]['stars'])
       for s in sorted(enter, key=lambda s: (-rows[s]['score'], s[:-4]))], 'the list names %r of %r' % (top, enter))

    # 21. the board of the trade the system enters is that trade and no other
    for s in listed:
        for side, other in (('long', 'short'), ('short', 'long')):
            b, flip = live[side]['boards'][s[:-4]]['text'], live[other]['flips'][s[:-4]]['text']
            ck(re.sub(r'#\d+ · ', '', b) == re.sub(r'#\d+ · ', '', flip), '%s %s: two boards of one trade' % (s, side))
            ours = deal(s, side)
            for w in AUGUST_TXT if ours else SYSTEM_TXT:
                ck(w not in b, '%s %s, %s: the board still says «%s»' % (s, side, 'entered' if ours else kind(s), w))
            ck((LEADS_TXT in b) == (not ours and kind(s) in ('hold', 'enter') and plan[s]['state'] == side),
               '%s %s, %s: which stop leads is %s' % (s, side, kind(s), 'said' if LEADS_TXT in b else 'not said'))
            if not ours:
                continue
            st, cd, px = rows[s], want['now'][s], want['prices'][s]
            gap, far, qty = abs(px - st['stop']), abs(cd['target'] - px), 300 / px                    # 100 USDT at 3X
            for line in ('ПОТОЛОК|%dX|Ликвидация остаётся за стопом системы' % min(cd['lmax'], 7) if cd['lmax'] else
                         '|БЕЗ БЕЗОПАСНОГО ПЛЕЧА|Волатильность выше предела.|',
                         'ПОРА ВЫХОДИТЬ|%s|%.1f%% от входа · стоп системы|' % (usd(st['stop']), gap / px * 100),
                         'Выход по стопу %s|−$%.2f|' % (usd(st['stop']), qty * gap)) + ((
                             'Половина на цели %s|+$%.2f|' % (usd(cd['target']), qty * far * 0.5),
                             'Риск / прибыль|1 : %.1f|На цели закрой половину' % (far / gap)) if cd['target'] > 0 else (
                                 'Для такой цены входа у системы нет цели.',)):
                ck(line in b, '%s %s: the board lost «%s»' % (s, side, line))
    if case.get('own'):
        (x, side, _), (late, own, past) = case['own'][0], rec['own']
        mine = BOOK.card_of(plan[x + 'USDT'], case['own'][1][2])['target']
        ck('ПОТОЛОК|' in late and 'УПУЩЕН' not in late, '%s entered half-way to its stop: %r' % (x, late[:300]))
        ck('|Половина на цели %s|' % usd(mine) in own and '|1 : 2.0|' in own, '%s entered at a price of his own: its target is not %s' % (x, usd(mine)))
        ck('|Для такой цены входа у системы нет цели.|' in past and '|ЦЕНА ЗА СТОПОМ|' in past and 'ПОТОЛОК' not in past,
           '%s entered past its stop: %r' % (x, past[:300]))

    # 22. words beside a label wrap
    for side in ('long', 'short'):
        long_ = sorted({t for b in live[side]['boards'].values() for t in b['tight']})
        ck(len(live[side]['boards']) == len(listed) and not long_, '%s: kept on one line past the screen: %r' % (side, long_[:3]))

    # 19. a closed layer: no entry anywhere, and the reason over the list and on the board
    for step, why in (('net', 'нет связи'), ('404', 'HTTP 404'), ('broken', 'файл не разобрался'), ('schema', 'версия схемы не 1'),
                      ('old', 'последний расчёт на закрытие 29.12'), ('midnight', 'день закрылся, идёт пересчёт'),
                      ('next', 'день закрылся, идёт пересчёт')):
        got = rec['seen'][step]
        for sd in ('none', 'long', 'short'):
            line = [t for t in got[sd]['top'] if 'СОСТОЯНИЕ СИСТЕМЫ НЕДОСТУПНО' in t and t.startswith('<div')]
            ck(len(line) == 1 and why in line[0], '%s: the %s list says %r' % (step, sd, got[sd]['top'][:3]))
            ck(got[sd]['entries'] == 0 and not any(c['plan'] or c['sys'] for c in got[sd]['cards'].values()), '%s: an entry or a state prints' % step)
            for name, b in got[sd]['boards'].items():
                ck(not b['plan'] and not b['sys'] and why in (b['closed'] or ''), '%s: the board of %s prints %r' % (step, name, b))
                ck(got[sd]['rows'][name]['action'] == 'none' and b['bad'], '%s: %s is %r' % (step, name, got[sd]['rows'][name]))
        both = [x for x in got['long']['rows'] if got['long']['rows'][x]['no'] and got['short']['rows'][x]['no']]
        ck(not both, '%s: ranked on both sides %r' % (step, both))

    # 20. what refuses an entry beside the press's card, and what the page asks for
    x = case['touch'][0] if case.get('touch') else None
    for step, why in (('nobar', WHY_TXT['nobar']), ('touched', WHY_TXT['forming-day'])):
        for s in want['trade']:
            r = rec['seen'][step][plan[s]['state']]['rows'].get(s[:-4])
            if r is None:
                continue
            hit = step == 'nobar' or s == x
            ck(r['action'] == ('none' if hit else 'trade') and (not hit or r['why'] == why), '%s: %s is %s for %r' % (step, s, r['action'], r['why']))
    for s in want['trade']:
        got = rec['seen']['unscored'][plan[s]['state']]['cards'].get(s[:-4])
        ck(got is None or (text(got['plan']) or '').startswith(ENTRY_TXT + ' \u00b7 СТОП ') and 'Сигнал' not in got['badge'],
           '%s without a score: %r' % (s, got))
    for s in want['trade']:                                          # an event warns beside the trade and refuses none (TZ-113)
        for step in ('veto', 'disputed'):
            got = rec['seen'][step][plan[s]['state']]
            r, line = got['rows'].get(s[:-4]), text(got['cards'].get(s[:-4], {}).get('plan'))
            ck(r is None or r['action'] == 'trade' and (EVENT_TXT in (line or '')) == (step == 'veto' and s == x),
               '%s: %s is %r, its line %r' % (step, s, r, line))
    pairs = lambda urls: sorted(set(re.search(r'symbol=([A-Z0-9]+)&', u).group(1) for u in urls if 'klines' in u) & set(want['names']))   # noqa: E731
    ck(rec['askedFirst'][0].startswith('states.json?t=') and len(rec['askedFirst']) > 20, 'the file brings no levels: %r' % rec['askedFirst'][:2])
    ck(rec['askedLive'] == [], 'a day already read is asked for again')
    young = [s for s in want['names'] if plan[s]['state'] == 'short-history']                     # under ninety days no set stands
    ck(pairs(rec['asked5']) == sorted(s for s in pairs(rec['asked60']) if s in young or s in rows and plan[s].get('entry_due')), 'after five minutes the page asks %r, the system enters %r' % (rec['asked5'], enter))
    ck(set(listed) <= set(pairs(rec['asked60'])), 'after an hour the page asks %d pairs' % len(rec['asked60']))
    ck(len(rec['askedNext']) == 1 and rec['askedNext'][0].startswith('states.json?t='), 'a new day asks %r' % rec['askedNext'])
    return n[0], fails


def main():
    cases = []
    for seed in range(11, 31):
        for side in ('long', 'short'):
            cases.append(build(seed, side))
            cases.append(build(seed + 100, side, degraded=True))
            cases.append(build(seed + 200, side, show_off=True))
    cases.append(build(999, 'long', empty_bot=True))
    cases.append(build(999, 'short', empty_bot=True))
    cases.append(build(998, 'none'))

    case97, probes = probe_case(), [case107(seed) for seed in range(301, 309)]
    recs = run(cases + [case97] + [c for c, _ in probes])
    recs, rec97, recs107 = recs[:len(cases)], recs[len(cases)], recs[len(cases) + 1:]
    total, fails = 0, []
    for rec in recs:
        c, f = audit(rec)
        total += c
        fails += f

    # 8. One coin, one list (TZ-95; the owner's rule of 11.12.2026, inv. 30).
    # build() draws a book from its seed alone, so the LONG and SHORT scenarios
    # of one seed and kind carry identical data and differ only in the side:
    # no coin may hold a rank on both. One comparison per coin of the book.
    pairs = {}
    for rec in recs:
        m = re.match(r'^seed(\d+)-(long|short)(.*)$', rec['name'])
        if m and rec['ok']:
            pairs.setdefault((m.group(1), m.group(3)), {})[m.group(2)] = rec
    paired = 0
    for key in sorted(pairs):
        p = pairs[key]
        if 'long' not in p or 'short' not in p:
            continue
        paired += 1
        short_no = dict((r['name'], r['no']) for r in p['short']['rows'])
        for r in p['long']['rows']:
            total += 1
            if r['no'] > 0 and short_no.get(r['name'], 0) > 0:
                fails.append('seed%s%s: %s ranked #%d LONG and #%d SHORT'
                             % (key[0], key[1], r['name'], r['no'],
                                short_no[r['name']]))
    if paired == 0:
        fails.append('one coin, one list: no LONG/SHORT pair was compared')

    # 10. The board's prices are the perpetuals' (TZ-95, the owner's decision
    # of 11.12.2026, inv. 12): the ticker it requests is fapi's full 24-hour
    # list -- the endpoint vps/writer.py reads -- and the page names no spot
    # API host. fapi's own host contains 'api.binance.com', hence the slashes.
    total += 1
    url = recs[0].get('ticker') if recs else None
    if url != 'https://fapi.binance.com/fapi/v1/ticker/24hr':
        fails.append('the board requests %r, not the perpetuals\' ticker' % (url,))
    total += 1
    if '//api.binance.com' in script_of(HTML):
        fails.append('the page still names the spot API host')

    # 11-15. TZ-97, on one book and production's own fetchers.
    c, f = audit97(rec97, case97)
    total += c
    fails += f

    # 16. The system's sentence and the plan line keep clear of the card's right
    # column: they reserve at least what .reason-line, the line under them, does.
    src = io.open(HTML, encoding='utf-8').read()
    need, got = [re.search(sel + r' \{[^}]*padding-right: (\d+)px', src) for sel in (
        r'\.reason-line', r'\.sys-line, \.plan-line')]
    total += 1
    if not need or not got or int(got.group(1)) < int(need.group(1)):
        fails.append('the system\'s lines run under the right column')
    # 22. The rule that wraps them: every value under an empty label, and the class of the ones beside a label.
    total += 1
    if '.bd-k:empty + .bd-v, .bd-v.bd-txt { white-space: normal;' not in src:
        fails.append('no rule wraps the words of a board')

    # 17-20. TZ-107, on eight books of thirty states each.
    trades = 0
    for (case, want), rec in zip(probes, recs107):
        c, f = audit107(rec, case, want)
        total += c
        fails += f
        trades += len(want['trade'])
    if trades == 0:
        fails.append('no entry was compared')
    print('render_bench: %d scenarios, %d checks, %d failures'
          % (len(recs), total, len(fails)))
    print('render_bench: one coin, one list -- %d book pairs compared' % paired)
    print('render_bench: the system\'s layer -- %d books, %d entries compared' % (len(probes), trades))
    for f in fails[:20]:
        print('  FAIL', f)
    # Invariant 22: a validator that passes with no data is a failed validator.
    # Required before this bench may stand in the gate (contract 7.12).
    if total == 0:
        print('  FAIL bench compared nothing')
        return 1
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())

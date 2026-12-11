"""Backtest di strategie forex classiche sugli ultimi 5 anni.

Dati: tassi di cambio giornalieri H.10 della Federal Reserve (via datasets/exchange-rates su GitHub).
Solo chiusure giornaliere: niente massimi/minimi intraday, quindi niente strategie intraday.

Regole comuni a tutte le strategie:
- I segnali si calcolano sulla chiusura di oggi e si eseguono sulla chiusura di domani (niente look-ahead).
- Size a volatilità costante: ogni coppia punta al 10% di volatilità annua (dev. std di 60 giorni, leva max 4x).
- Costo: 2 punti base per ogni unità di nozionale scambiata (spread + slippage di un broker retail sulle major).
- Swap/carry overnight NON inclusi (i dati sui tassi non ci sono): vedi il report.
- Portafoglio: media semplice delle 7 coppie (1/7 del rischio a ciascuna).
Parametri: i valori classici dei libri, non ottimizzati su questi dati.
"""
import json
import sys

import numpy as np
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "daily.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "risultati.json"
START, END = "2021-12-06", "2026-12-04"
COST = 0.0002
VOL_TARGET, VOL_WIN, MAX_LEV = 0.10, 60, 4.0

# serie FRED in "valuta per 1 USD" -> quotazioni di mercato standard
PAIRS = {
    "EUR/USD": ("Euro", True), "GBP/USD": ("United Kingdom", True),
    "AUD/USD": ("Australia", True), "NZD/USD": ("New Zealand", True),
    "USD/JPY": ("Japan", False), "USD/CHF": ("Switzerland", False),
    "USD/CAD": ("Canada", False),
}

raw = pd.read_csv(SRC, parse_dates=["Date"])
wide = raw.pivot(index="Date", columns="Country", values="Exchange rate")
px = pd.DataFrame({k: (1 / wide[c] if inv else wide[c]) for k, (c, inv) in PAIRS.items()})
px = px.dropna(how="all").ffill().loc["2019-01-01":END]   # storia extra per riscaldare gli indicatori
ret = px.pct_change()


def rsi(s, n):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def stateful(entry_long, exit_long, entry_short, exit_short):
    """Posizione -1/0/+1 che resta aperta finché scatta l'uscita."""
    pos = np.zeros(len(entry_long))
    cur = 0
    el, xl, es, xs = (np.asarray(a, bool) for a in (entry_long, exit_long, entry_short, exit_short))
    for i in range(len(pos)):
        if cur == 1 and xl[i]:
            cur = 0
        elif cur == -1 and xs[i]:
            cur = 0
        if cur == 0:
            cur = 1 if el[i] else (-1 if es[i] else 0)
        pos[i] = cur
    return pos


def per_pair(fn):
    return pd.DataFrame({k: pd.Series(fn(px[k]), index=px.index) for k in px}, index=px.index)


S = {}
# 1. Trend: incrocio medie mobili 50/200 (golden/death cross), sempre in mercato
S["SMA 50/200"] = per_pair(lambda p: np.sign(p.rolling(50).mean() - p.rolling(200).mean()))
# 2. Trend veloce: EMA 20/50
S["EMA 20/50"] = per_pair(lambda p: np.sign(p.ewm(span=20).mean() - p.ewm(span=50).mean()))
# 3. MACD 12/26/9: linea MACD sopra/sotto la linea di segnale
def macd(p):
    m = p.ewm(span=12).mean() - p.ewm(span=26).mean()
    return np.sign(m - m.ewm(span=9).mean())
S["MACD 12/26/9"] = per_pair(macd)
# 4. Breakout di Donchian 55/20 (stile Turtle, sulle chiusure)
def donchian(p, n_in=55, n_out=20):
    hi, lo = p.rolling(n_in).max().shift(1), p.rolling(n_in).min().shift(1)
    xhi, xlo = p.rolling(n_out).max().shift(1), p.rolling(n_out).min().shift(1)
    return stateful(p > hi, p < xlo, p < lo, p > xhi)
S["Donchian 55/20"] = per_pair(donchian)
S["Donchian 20/10"] = per_pair(lambda p: donchian(p, 20, 10))
# 5. Momentum a 12 mesi (time-series momentum): segno del rendimento a 252 giorni, ribilancio mensile
def tsmom(p, n=252):
    sig = np.sign(p / p.shift(n) - 1)
    return sig.resample("ME").last().reindex(p.index, method="ffill")
S["Momentum 12 mesi"] = per_pair(tsmom)
S["Momentum 3 mesi"] = per_pair(lambda p: tsmom(p, 63))
# 6. Momentum relativo: ogni mese compra le 2 valute più forti a 3 mesi contro USD, vendi le 2 più deboli
def xs_mom(n=63, k=2):
    strength = pd.DataFrame({k_: (px[k_] / px[k_].shift(n) - 1) * (1 if PAIRS[k_][1] else -1) for k_ in px})
    m = strength.resample("ME").last()
    rank = m.rank(axis=1)
    w = (rank > len(px.columns) - k).astype(float) - (rank <= k).astype(float)
    w[m.isna()] = 0
    w = w.reindex(px.index, method="ffill").fillna(0)
    # la "valuta forte" per EUR/USD è il long, per USD/JPY è lo short
    return w * pd.Series({k_: (1 if PAIRS[k_][1] else -1) for k_ in px}) * (len(px.columns) / (2 * k))
S["Momentum relativo 3m (top2/bottom2)"] = xs_mom()
# 7. Mean reversion RSI(2) di Connors con filtro di trend SMA 200
def rsi2(p):
    r, ma200, ma5 = rsi(p, 2), p.rolling(200).mean(), p.rolling(5).mean()
    return stateful((r < 10) & (p > ma200), p > ma5, (r > 90) & (p < ma200), p < ma5)
S["RSI(2) Connors"] = per_pair(rsi2)
# 8. Mean reversion Bande di Bollinger 20/2: entra fuori banda, esci alla media
def boll(p):
    m, sd = p.rolling(20).mean(), p.rolling(20).std()
    return stateful(p < m - 2 * sd, p >= m, p > m + 2 * sd, p <= m)
S["Bollinger 20/2 reversion"] = per_pair(boll)
# 9. RSI(14) 30/70 classico
def rsi14(p):
    r = rsi(p, 14)
    return stateful(r < 30, r > 50, r > 70, r < 50)
S["RSI(14) 30/70"] = per_pair(rsi14)
# Riferimenti: sempre long USD (compro il dollaro contro tutte) e sempre short USD
usd_long = pd.DataFrame({k: (-1.0 if PAIRS[k][1] else 1.0) for k in px}, index=px.index)
S["Benchmark: sempre long USD"] = usd_long
S["Benchmark: sempre short USD"] = -usd_long


def run(sig, start=START, end=END, cost=COST):
    vol = ret.rolling(VOL_WIN).std() * np.sqrt(252)
    lev = (VOL_TARGET / vol).clip(upper=MAX_LEV)
    w = (sig * lev).shift(1)                      # esecuzione alla chiusura successiva
    gross = w.shift(1) * ret                      # posizione tenuta durante la giornata
    tc = w.diff().abs() * cost
    pnl = (gross - tc).loc[start:end].fillna(0)
    port = pnl.mean(axis=1)
    return pnl, port, w.loc[start:end]


def stats(r):
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    dd = (eq / eq.cummax() - 1).min()
    return dict(totale=eq.iloc[-1] - 1, cagr=cagr, vol=vol,
                sharpe=(r.mean() * 252) / vol if vol else 0, maxdd=dd,
                calmar=cagr / -dd if dd < 0 else 0)


def trades(sig_col, ret_col):
    """Statistiche dei singoli trade, segnale grezzo (+1/-1/0) in esecuzione t+1."""
    s = sig_col.shift(1).loc[START:END].fillna(0)
    r = ret_col.loc[START:END].fillna(0)
    held = s.shift(1).fillna(0)
    out, cur, acc = [], 0, 0.0
    for pos, rr, nxt in zip(held, r, s):
        if pos != 0:
            acc = (1 + acc) * (1 + pos * rr) - 1
        if pos != 0 and nxt != pos:
            out.append(acc - 2 * COST)
            acc = 0.0
    return out


res = {"periodo": [START, END], "giorni": int(len(px.loc[START:END])), "strategie": {}}
for name, sig in S.items():
    pnl, port, w = run(sig)
    st = stats(port)
    first = stats(port.loc[:"2024-06-01"]); second = stats(port.loc["2024-06-01":])
    st0 = stats(run(sig, cost=0)[1])
    tr = [t for k in px for t in trades(np.sign(sig[k]), ret[k])]
    wins = [t for t in tr if t > 0]; losses = [t for t in tr if t <= 0]
    pf = sum(wins) / -sum(losses) if losses and sum(losses) < 0 else None
    per = {k: stats(pnl[k])["totale"] for k in px}
    yearly = {str(y): float((1 + port[port.index.year == y]).prod() - 1) for y in sorted(set(port.index.year))}
    res["strategie"][name] = dict(
        **{k: float(v) for k, v in st.items()},
        sharpe_senza_costi=float(st0["sharpe"]),
        sharpe_1a_meta=float(first["sharpe"]), sharpe_2a_meta=float(second["sharpe"]),
        trade=len(tr), win_rate=len(wins) / len(tr) if tr else None,
        profit_factor=pf, turnover_annuo=float(w.diff().abs().sum(axis=1).mean() * 252 / len(px.columns)),
        per_coppia=per, per_anno=yearly,
        equity=[float(x) for x in (1 + port).cumprod().resample("W").last().values],
        equity_date=[d.strftime("%Y-%m-%d") for d in (1 + port).cumprod().resample("W").last().index],
    )

# Robustezza dei vincitori: stesse regole con parametri vicini
rob = {}
for a, b in [(30, 150), (40, 160), (50, 200), (60, 250), (100, 300)]:
    rob[f"SMA {a}/{b}"] = stats(run(per_pair(lambda p: np.sign(p.rolling(a).mean() - p.rolling(b).mean())))[1])["sharpe"]
for a, b in [(40, 15), (55, 20), (70, 25), (100, 50)]:
    rob[f"Donchian {a}/{b}"] = stats(run(per_pair(lambda p: donchian(p, a, b)))[1])["sharpe"]
for n in [126, 189, 252, 315]:
    rob[f"Momentum {n}g"] = stats(run(per_pair(lambda p: tsmom(p, n)))[1])["sharpe"]
res["robustezza_sharpe"] = {k: float(v) for k, v in rob.items()}
res["movimento_coppie"] = {k: float(px[k].loc[END] / px[k].loc[START:].iloc[0] - 1) for k in px}

with open(OUT, "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

rows = sorted(res["strategie"].items(), key=lambda kv: -kv[1]["cagr"])
print(f"{'strategia':38s} {'tot':>7s} {'cagr':>6s} {'shrp':>5s} {'s0':>5s} {'maxdd':>7s} {'h1':>5s} {'h2':>5s} {'trd':>4s} {'win':>4s} {'pf':>5s}")
for n, s in rows:
    print(f"{n:38s} {s['totale']:7.1%} {s['cagr']:6.1%} {s['sharpe']:5.2f} {s['sharpe_senza_costi']:5.2f} {s['maxdd']:7.1%} "
          f"{s['sharpe_1a_meta']:5.2f} {s['sharpe_2a_meta']:5.2f} {s['trade']:4d} {(s['win_rate'] or 0):4.0%} {(s['profit_factor'] or 0):5.2f}")
print(json.dumps(res["robustezza_sharpe"], indent=0))
print(json.dumps(res["movimento_coppie"]))

"""Backtest forex sugli ultimi 5 anni con i costi di un conto retail vero.

Costi inclusi:
1. Spread: metà dello spread tipico di un conto standard, pagata a ogni ingresso e a ogni uscita.
2. Slippage: un'aggiunta fissa per ogni eseguito.
3. Swap overnight: differenziale tra i tassi delle due valute, accreditato o addebitato ogni giorno di calendario
   (week-end compresi), meno il ricarico del broker (MARKUP_SWAP all'anno sul nozionale, in entrambe le direzioni).

Esecuzione: il segnale si calcola sulla chiusura di oggi e si esegue sulla chiusura di domani.
Size: si punta al 10% di volatilità annua, e la size si ricalcola solo quando il segnale cambia
o al primo giorno di ogni mese, come farebbe un trader vero, invece di ritoccarla ogni giorno.
Ogni posizione è un'esposizione "valuta contro USD": comprare USD/JPY = vendere JPY contro USD.

Uso: python3 backtest_costi_reali.py dati-fed-h10.csv risultati_costi_reali.json [markup_swap] [moltiplicatore_spread]
"""
import json
import sys

import numpy as np
import pandas as pd

from tassi import daily_rates

SRC = sys.argv[1] if len(sys.argv) > 1 else "dati-fed-h10.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "risultati_costi_reali.json"
MARKUP_SWAP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01
SPREAD_X = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
START, END = "2021-12-06", "2026-12-04"
VOL_TARGET, VOL_WIN, MAX_LEV = 0.10, 60, 4.0

# valuta: (nome FRED, quotazione di mercato con la valuta come base?, spread tipico in pip, slippage in pip, pip)
CCY = {
    "EUR": ("Euro", True, 1.2, 0.3, 1e-4), "GBP": ("United Kingdom", True, 1.6, 0.3, 1e-4),
    "AUD": ("Australia", True, 1.4, 0.3, 1e-4), "NZD": ("New Zealand", True, 2.0, 0.4, 1e-4),
    "JPY": ("Japan", False, 1.4, 0.3, 1e-2), "CHF": ("Switzerland", False, 1.7, 0.3, 1e-4),
    "CAD": ("Canada", False, 2.0, 0.3, 1e-4),
    "MXN": ("Mexico", False, 60, 20, 1e-4), "ZAR": ("South Africa", False, 120, 40, 1e-4),
}
MAJORS = ["EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"]
G10 = MAJORS                       # + USD implicito
G10_EM = MAJORS + ["MXN", "ZAR"]
PAIR_NAME = {c: (f"{c}/USD" if CCY[c][1] else f"USD/{c}") for c in CCY}

raw = pd.read_csv(SRC, parse_dates=["Date"])
wide = raw.pivot(index="Date", columns="Country", values="Exchange rate").ffill()
per_usd = pd.DataFrame({c: wide[CCY[c][0]] for c in CCY}).dropna(how="all").ffill().loc["2019-01-01":END]
val = 1 / per_usd                                    # valore di 1 unità di valuta in USD
ret = val.pct_change()                               # rendimento di "long valuta contro USD"
quote = pd.DataFrame({c: (val[c] if CCY[c][1] else per_usd[c]) for c in CCY})  # quotazione di mercato
sgn = pd.Series({c: (1.0 if CCY[c][1] else -1.0) for c in CCY})               # long coppia -> esposizione valuta

rates = daily_rates(per_usd.index)
dt = pd.Series(per_usd.index, index=per_usd.index).diff().dt.days.fillna(1) / 365.0
carry = rates[list(CCY)].sub(rates["USD"], axis=0)  # long valuta contro USD incassa r_valuta - r_usd

avg_q = quote.loc[START:END].mean()
cost_side = pd.Series({c: SPREAD_X * (CCY[c][2] / 2 + CCY[c][3]) * CCY[c][4] / avg_q[c] for c in CCY})


def run(expo_sig, sizing="per_coppia", rebal_monthly=True, cross=False):
    """expo_sig: esposizioni grezze per valuta (+1 long valuta, -1 short, frazioni ammesse).
    Restituisce il P&L giornaliero del portafoglio e il dettaglio dei costi."""
    cols = list(expo_sig.columns)
    r, c = ret[cols], carry[cols]
    if sizing == "per_coppia":
        vol = r.rolling(VOL_WIN).std() * np.sqrt(252)
        lev = (VOL_TARGET / vol).clip(upper=MAX_LEV) / len(cols)
    elif sizing == "fisso":  # nozionale fisso: 1x, diviso tra le gambe
        lev = pd.DataFrame(1.0, index=r.index, columns=cols)
    else:  # volatilità del portafoglio intero
        raw_p = (expo_sig.shift(1) * r).sum(axis=1)
        pv = raw_p.rolling(VOL_WIN).std() * np.sqrt(252)
        lev = pd.DataFrame({k: (VOL_TARGET / pv).clip(upper=MAX_LEV) for k in cols})
    # la size si ricalcola solo quando il segnale cambia o a inizio mese
    month_start = pd.Series(per_usd.index.month, index=per_usd.index).diff().fillna(1).ne(0)
    change = expo_sig.diff().abs().gt(1e-12) | (month_start.values[:, None] if rebal_monthly else False)
    lev_held = lev.where(change).ffill()
    w = (expo_sig * lev_held).shift(1).fillna(0)     # eseguito alla chiusura successiva
    held = w.shift(1).fillna(0)                      # posizione tenuta durante il giorno
    price = held * r
    # ricarico del broker: su ogni coppia contro USD; per il carry, che si esegue sui cross (MXN/JPY...),
    # una volta sola per cross, cioè sul maggiore tra il totale long e il totale short
    gross = (held.clip(lower=0).sum(axis=1).combine(-held.clip(upper=0).sum(axis=1), max) if cross
             else held.abs().sum(axis=1))
    markup = gross * dt * MARKUP_SWAP
    swap = held.mul(dt, axis=0) * c
    swap = swap.sub(markup / len(cols), axis=0)
    trade = w.diff().abs().fillna(w.abs()) * cost_side[cols]
    sl = slice(START, END)
    pnl = (price + swap - trade).loc[sl].fillna(0)
    parts = {k: float(v.loc[sl].fillna(0).sum(axis=1).sum()) for k, v in
             [("prezzo", price), ("swap_netto", swap), ("spread_slippage", -trade)]}
    parts["di_cui_ricarico_broker"] = float(-markup.loc[sl].sum())
    return pnl.sum(axis=1), parts, w.loc[sl]


def stats(r):
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    dd = (eq / eq.cummax() - 1).min()
    return dict(totale=float(eq.iloc[-1] - 1), cagr=float(cagr), vol=float(vol),
                sharpe=float(r.mean() * 252 / vol) if vol else 0.0, maxdd=float(dd))


# ---------- segnali tecnici sulla quotazione di mercato, convertiti in esposizione valuta ----------
def rsi(s, n):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def stateful(el, xl, es, xs):
    pos, cur = np.zeros(len(el)), 0
    el, xl, es, xs = (np.asarray(a, bool) for a in (el, xl, es, xs))
    for i in range(len(pos)):
        if (cur == 1 and xl[i]) or (cur == -1 and xs[i]):
            cur = 0
        if cur == 0:
            cur = 1 if el[i] else (-1 if es[i] else 0)
        pos[i] = cur
    return pos


def tech(fn, ccys=MAJORS):
    return pd.DataFrame({c: pd.Series(fn(quote[c]), index=quote.index) * sgn[c] for c in ccys}).fillna(0)


def monthly(sig):
    return sig.resample("ME").last().reindex(sig.index, method="ffill")


def donchian(p, a, b):
    hi, lo = p.rolling(a).max().shift(1), p.rolling(a).min().shift(1)
    xhi, xlo = p.rolling(b).max().shift(1), p.rolling(b).min().shift(1)
    return stateful(p > hi, p < xlo, p < lo, p > xhi)


def macd(p):
    m = p.ewm(span=12).mean() - p.ewm(span=26).mean()
    return np.sign(m - m.ewm(span=9).mean())


def boll(p):
    m, sd = p.rolling(20).mean(), p.rolling(20).std()
    return stateful(p < m - 2 * sd, p >= m, p > m + 2 * sd, p <= m)


def rsi14(p):
    r = rsi(p, 14)
    return stateful(r < 30, r > 50, r > 70, r < 50)


def rsi2(p):
    r, ma200, ma5 = rsi(p, 2), p.rolling(200).mean(), p.rolling(5).mean()
    return stateful((r < 10) & (p > ma200), p > ma5, (r > 90) & (p < ma200), p < ma5)


# ---------- carry ----------
def carry_rank(ccys, k, trend_filter=False):
    """Fine mese: classifica le valute (USD compreso) per tasso. Long le k più alte, short le k più basse.
    Con il filtro di trend, una gamba si apre solo se il cambio a 3 mesi le dà ragione."""
    r_m = rates[ccys + ["USD"]].resample("ME").last()
    mom = (val[ccys] / val[ccys].shift(63) - 1).resample("ME").last()
    w = pd.DataFrame(0.0, index=r_m.index, columns=ccys + ["USD"])
    for d, row in r_m.iterrows():
        order = row.sort_values()
        lo, hi = list(order.index[:k]), list(order.index[-k:])
        for c in hi:
            w.loc[d, c] = 1.0 / k
        for c in lo:
            w.loc[d, c] = -1.0 / k
    if trend_filter:
        for c in ccys:
            w.loc[(w[c] > 0) & (mom[c] < 0), c] = 0.0
            w.loc[(w[c] < 0) & (mom[c] > 0), c] = 0.0
    # l'USD è la valuta di conto: la sua gamba è implicita nelle altre
    return w[ccys].reindex(per_usd.index, method="ffill").fillna(0)


def single_cross(long_c, short_c):
    """Long long_c / short short_c, 1x nozionale, aperto il primo giorno e chiuso l'ultimo, senza size a volatilità."""
    sl = slice(START, END)
    v = lambda c: 1.0 if c == "USD" else val[c]
    cross_ret = (v(long_c) / v(short_c))
    cross_ret = cross_ret.pct_change() if isinstance(cross_ret, pd.Series) else None
    swap = ((rates[long_c] - rates[short_c]) - MARKUP_SWAP) * dt
    cost = cost_side.get(long_c, 0.0) + cost_side.get(short_c, 0.0)
    pnl = (cross_ret + swap).loc[sl].fillna(0)
    pnl.iloc[0] -= cost
    pnl.iloc[-1] -= cost
    price_only = (1 + cross_ret.loc[sl].fillna(0)).prod() - 1
    return pnl, float(price_only), float(swap.loc[sl].sum())


S = {
    "RSI(14) 30/70": (tech(rsi14), "per_coppia"),
    "MACD 12/26/9": (tech(macd), "per_coppia"),
    "Bollinger 20/2 reversion": (tech(boll), "per_coppia"),
    "RSI(2) Connors": (tech(rsi2), "per_coppia"),
    "EMA 20/50": (tech(lambda p: np.sign(p.ewm(span=20).mean() - p.ewm(span=50).mean())), "per_coppia"),
    "SMA 50/200": (tech(lambda p: np.sign(p.rolling(50).mean() - p.rolling(200).mean())), "per_coppia"),
    "Donchian 20/10": (tech(lambda p: donchian(p, 20, 10)), "per_coppia"),
    "Donchian 55/20": (tech(lambda p: donchian(p, 55, 20)), "per_coppia"),
    "Momentum 3 mesi": (tech(lambda p: monthly(np.sign(p / p.shift(63) - 1))), "per_coppia"),
    "Momentum 12 mesi": (tech(lambda p: monthly(np.sign(p / p.shift(252) - 1))), "per_coppia"),
    "Carry G10 (long 3 / short 3)": (carry_rank(G10, 3), "portafoglio"),
    "Carry G10 + trend 3 mesi": (carry_rank(G10, 3, True), "portafoglio"),
    "Carry G10+EM (long 3 / short 3)": (carry_rank(G10_EM, 3), "portafoglio"),
    "Carry G10+EM + trend 3 mesi": (carry_rank(G10_EM, 3, True), "portafoglio"),
    "Carry estremo G10+EM (long 1 / short 1), 1x": (carry_rank(G10_EM, 1), "fisso"),
    "Carry G10+EM (long 2 / short 2), 1x": (carry_rank(G10_EM, 2), "fisso"),
    "Carry G10+EM (long 3 / short 3), 1x": (carry_rank(G10_EM, 3), "fisso"),
    "Benchmark: sempre long USD": (pd.DataFrame(-1.0, index=per_usd.index, columns=MAJORS), "per_coppia"),
}

res = {"periodo": [START, END], "markup_swap": MARKUP_SWAP, "moltiplicatore_spread": SPREAD_X,
       "costo_per_eseguito_bps": {PAIR_NAME[c]: round(v * 1e4, 2) for c, v in cost_side.items()},
       "strategie": {}, "trade_singoli": {}}
for name, (sig, sizing) in S.items():
    pnl, parts, w = run(sig, sizing, cross=name.startswith("Carry"))
    st = stats(pnl)
    st.update(costi=parts, per_anno={str(y): float((1 + pnl[pnl.index.year == y]).prod() - 1)
                                     for y in sorted(set(pnl.index.year))},
              nozionale_medio=float(w.abs().sum(axis=1).mean()),
              eseguiti=int((w.diff().abs() > 1e-9).sum().sum()),
              equity=[round(float(x), 4) for x in (1 + pnl).cumprod().resample("W").last().values])
    res["strategie"][name] = st
res["equity_date"] = [d.strftime("%Y-%m-%d") for d in (1 + pnl).cumprod().resample("W").last().index]

for lc, sc in [("MXN", "JPY"), ("MXN", "CHF"), ("MXN", "EUR"), ("MXN", "USD"), ("ZAR", "JPY"),
               ("AUD", "JPY"), ("GBP", "JPY"), ("USD", "JPY"), ("USD", "CHF"), ("NZD", "JPY")]:
    pnl, po, sw = single_cross(lc, sc)
    st = stats(pnl)
    st.update(solo_prezzo=float(po), swap_netto_sommato=sw,
              equity=[round(float(x), 4) for x in (1 + pnl).cumprod().resample("W").last().values])
    res["trade_singoli"][f"Long {lc}/{sc}"] = st

with open(OUT, "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

print(f"markup swap {MARKUP_SWAP:.2%}/anno, spread x{SPREAD_X}")
print("costo per eseguito (bp):", res["costo_per_eseguito_bps"])
print(f"{'strategia':34s} {'tot':>7s} {'cagr':>6s} {'shrp':>5s} {'maxdd':>7s} {'prezzo':>7s} {'swap':>7s} {'spread':>7s} {'ricar.':>7s} {'nozion':>6s}")
for n, s in sorted(res["strategie"].items(), key=lambda kv: -kv[1]["totale"]):
    c = s["costi"]
    print(f"{n:34s} {s['totale']:7.1%} {s['cagr']:6.1%} {s['sharpe']:5.2f} {s['maxdd']:7.1%} {c['prezzo']:7.1%} "
          f"{c['swap_netto']:7.1%} {c['spread_slippage']:7.1%} {c['di_cui_ricarico_broker']:7.1%} {s['nozionale_medio']:6.2f}")
print("\nTrade singoli, 1x nozionale, sempre aperti:")
for n, s in sorted(res["trade_singoli"].items(), key=lambda kv: -kv[1]["totale"]):
    print(f"{n:18s} tot {s['totale']:7.1%}  annuo {s['cagr']:6.1%}  sharpe {s['sharpe']:5.2f}  maxdd {s['maxdd']:7.1%}  "
          f"prezzo {s['solo_prezzo']:7.1%}  swap netto {s['swap_netto_sommato']:6.1%}")

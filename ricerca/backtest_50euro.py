"""Le stesse strategie con un conto da 50 euro e i vincoli di un broker vero.

Cosa cambia rispetto a backtest_costi_reali.py:
- Conto in EUR: profitti, perdite e swap vengono convertiti in euro ogni giorno.
- Size minima 0,01 lotti = 1.000 unità della valuta base, e la size cresce solo a gradini di 1.000 unità.
- Margine ESMA per i clienti retail: 1:30 sulle major, 1:20 sulle altre coppie.
  Stop out: se il patrimonio scende sotto il 50% del margine usato, il broker chiude tutto.
- Se dopo uno stop out il capitale non basta per il margine di 0,01 lotti, il conto è morto: non si riapre più nulla.
Costi: spread, slippage e swap con ricarico come in backtest_costi_reali.py.
Sui cross con MXN o ZAR lo spread è il doppio della somma delle due gambe, per prudenza.

Uso: python3 backtest_50euro.py dati-fed-h10.csv risultati_50euro.json [capitale]
"""
import json
import sys

import numpy as np
import pandas as pd

import contextlib
import io
import os

SRC = sys.argv[1] if len(sys.argv) > 1 else "dati-fed-h10.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "risultati_50euro.json"
CAPITALE = float(sys.argv[3]) if len(sys.argv) > 3 else 50.0
sys.argv = [sys.argv[0], SRC, os.devnull]       # backtest_costi_reali prepara dati, tassi e costi
with contextlib.redirect_stdout(io.StringIO()):
    import backtest_costi_reali as B  # noqa: E402

LOT = 1000
idx = B.per_usd.loc[B.START:B.END].index
eur_val = lambda c: (1 / B.val["EUR"]) if c == "USD" else (B.val[c] / B.val["EUR"])   # 1 unità di c in EUR
MAJ = set(B.MAJORS) | {"USD"}


def spread_side(base, quote):
    c = B.cost_side.get(base, 0.0) + B.cost_side.get(quote, 0.0)
    return c * 2 if ({base, quote} & {"MXN", "ZAR"}) and "USD" not in (base, quote) else c


def simulate(target, size_rule="1x"):
    """target: Series con una tupla (base, quote, direzione) oppure None, decisa alla chiusura ed eseguita
    alla chiusura successiva. size_rule "1x": tanti blocchi da 1.000 unità quanti ne stanno nel capitale
    (almeno uno), ricalcolati a inizio mese; size_rule "min": sempre 0,01 lotti."""
    eq, pos, dead, stopouts, trades = CAPITALE, None, False, 0, 0
    curve, lev_used, dead_day = [], [], None
    tgt = target.shift(1)
    month = pd.Series(idx.month, index=idx)
    new_month = month.ne(month.shift(1))
    prev = None
    for d in idx:
        if pos is not None:                                  # P&L e swap da ieri a oggi, in euro
            b, q, sd, n = pos
            pb, pq = eur_val(b), eur_val(q)
            pnl = sd * n * (pb.loc[d] / pq.loc[d] - pb.loc[prev] / pq.loc[prev]) * pq.loc[d]
            days = (d - prev).days
            swap = n * pb.loc[d] * (sd * (B.rates.loc[d, b] - B.rates.loc[d, q]) - B.MARKUP_SWAP) * days / 365
            eq += pnl + swap
            lev = 30 if (b in MAJ and q in MAJ) else 20
            margin = n * pb.loc[d] / lev
            if eq < 0.5 * margin:                            # stop out ESMA
                eq -= n * pb.loc[d] * spread_side(b, q)
                pos, stopouts, trades = None, stopouts + 1, trades + 1
                if eq < LOT * pb.loc[d] / lev:
                    dead, dead_day = True, d
        want = tgt.loc[d]
        if not dead:
            new = None
            if isinstance(want, tuple):
                b, q, sd = want
                unit = eur_val(b).loc[d]
                if pos is not None and pos[:3] == want and not new_month.loc[d]:
                    new = pos                                # stessa posizione: la size si rivede solo a inizio mese
                else:
                    lots = 1 if size_rule == "min" else max(1, int(eq // (LOT * unit)))
                    n = lots * LOT
                    lev = 30 if (b in MAJ and q in MAJ) else 20
                    if eq >= n * unit / lev:
                        new = (b, q, sd, n)
                    elif pos is not None and pos[:3] == want:
                        new = pos                            # margine insufficiente: non si ingrandisce, ma non si chiude
                    elif lots == 1:
                        # non basta il margine nemmeno per 0,01 lotti: senza posizioni il capitale non cambia più,
                        # quindi il conto resta bloccato per sempre
                        dead, dead_day = True, d
            if new != pos:
                if pos is not None and (new is None or pos[:3] != new[:3]):
                    eq -= pos[3] * eur_val(pos[0]).loc[d] * spread_side(pos[0], pos[1]); trades += 1
                    old_n = 0
                else:
                    old_n = pos[3] if pos is not None else 0
                if new is not None:
                    eq -= abs(new[3] - old_n) * eur_val(new[0]).loc[d] * spread_side(new[0], new[1]); trades += 1
                pos = new
        if pos is not None:
            lev_used.append(pos[3] * eur_val(pos[0]).loc[d] / max(eq, 1e-9))
        curve.append(eq)
        prev = d
    s = pd.Series(curve, index=idx)
    return dict(finale=round(float(s.iloc[-1]), 2), minimo=round(float(s.min()), 2),
                max_calo=float((s / s.cummax() - 1).min()), stop_out=stopouts, eseguiti=trades,
                conto_bloccato=bool(dead), bloccato_dal=dead_day.strftime("%Y-%m-%d") if dead_day is not None else None, leva_media=round(float(np.mean(lev_used)), 1) if lev_used else 0.0,
                curva=[round(float(x), 2) for x in s.resample("W").last().values])


def carry_target(ccys, k=1):
    """Fine mese: long la valuta col tasso più alto, short quella col più basso (USD compreso)."""
    r_m = B.rates[ccys + ["USD"]].resample("ME").last()
    out, cur = {}, None
    for d, row in r_m.iterrows():
        order = row.sort_values()
        hi, lo = order.index[-1], order.index[0]
        # a parità di tasso tieni la posizione che hai già
        if cur and row[cur[0]] == row[hi]:
            hi = cur[0]
        if cur and row[cur[1]] == row[lo]:
            lo = cur[1]
        cur = (hi, lo, 1)
        out[d] = cur
    m = pd.Series(out)
    pos_idx = m.index.searchsorted(B.per_usd.index, side="left") - 1   # ultima decisione di fine mese già presa
    full = pd.Series([m.iloc[i] if i >= 0 else None for i in pos_idx], index=B.per_usd.index, dtype=object)
    return full


def tech_target(fn, c="EUR"):
    """Strategia tecnica su una sola coppia, 0,01 lotti per segnale (long coppia = long valuta base)."""
    sig = pd.Series(fn(B.quote[c]), index=B.quote.index).fillna(0)
    b, q = (c, "USD") if B.CCY[c][1] else ("USD", c)
    return pd.Series([(b, q, int(x)) if x != 0 else None for x in sig], index=sig.index, dtype=object)


if __name__ == "__main__":
    res = {"capitale": CAPITALE, "strategie": {}}
    res["strategie"]["Carry estremo (micro lotti, leva ~1:1)"] = simulate(carry_target(B.G10_EM))
    for lc, sc in [("MXN", "JPY"), ("ZAR", "JPY"), ("MXN", "CHF")]:
        t = pd.Series([(lc, sc, 1)] * len(B.per_usd.index), index=B.per_usd.index, dtype=object)
        res["strategie"][f"Long {lc}/{sc} sempre aperto (micro lotti)"] = simulate(t)
    tech = {
        "RSI(14) 30/70": B.rsi14, "Bollinger 20/2": B.boll, "MACD 12/26/9": B.macd, "RSI(2) Connors": B.rsi2,
        "SMA 50/200": lambda p: np.sign(p.rolling(50).mean() - p.rolling(200).mean()),
        "Donchian 55/20": lambda p: B.donchian(p, 55, 20),
    }
    for n, fn in tech.items():
        res["strategie"][f"{n} su EUR/USD, 0,01 lotti"] = simulate(tech_target(fn), size_rule="min")
    # con 50 euro si può tenere una sola coppia: quanto conta quale coppia scegli?
    res["tecniche_per_coppia"] = {}
    for n, fn in tech.items():
        rows = {B.PAIR_NAME[c]: simulate(tech_target(fn, c), size_rule="min") for c in B.MAJORS}
        fin = [r["finale"] for r in rows.values()]
        res["tecniche_per_coppia"][n] = dict(
            mediana=float(np.median(fin)), migliore=max(fin), peggiore=min(fin),
            bloccati=sum(r["conto_bloccato"] for r in rows.values()),
            per_coppia={k: r["finale"] for k, r in rows.items()})
    res["equity_date"] = [d.strftime("%Y-%m-%d") for d in pd.Series(0, index=idx).resample("W").last().index]

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(f"\nCapitale iniziale: €{CAPITALE:.0f}")
    for n, s in sorted(res["strategie"].items(), key=lambda kv: -kv[1]["finale"]):
        print(f"{n:48s} finale €{s['finale']:8.2f}  minimo €{s['minimo']:7.2f}  calo max {s['max_calo']:6.1%}  "
              f"leva {s['leva_media']:5.1f}x  stop out {s['stop_out']}  eseguiti {s['eseguiti']:3d}  {('BLOCCATO dal ' + s['bloccato_dal']) if s['conto_bloccato'] else ''}")

    print("\nStrategie tecniche su ognuna delle 7 major, una coppia alla volta, 0,01 lotti:")
    for n, r in res["tecniche_per_coppia"].items():
        print(f"{n:16s} mediana €{r['mediana']:7.2f}  migliore €{r['migliore']:7.2f}  peggiore €{r['peggiore']:7.2f}  "
              f"conti bloccati {r['bloccati']}/7   {r['per_coppia']}")

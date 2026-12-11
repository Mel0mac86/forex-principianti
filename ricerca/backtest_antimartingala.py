"""Le strategie con la gestione della size anti-martingala: si aumenta la size dopo un guadagno e la si riduce dopo una perdita.

Conto in EUR, micro lotti da 1.000 unità, margine e stop out ESMA, spread, slippage e swap: come in backtest_50euro.py.
Size di partenza: nozionale pari al capitale (leva 1:1) su una sola posizione alla volta.

Gestioni della size confrontate:
- "Lotti fissi": la size resta quella calcolata sul capitale iniziale, per tutto il periodo.
- "Proporzionale": la size è sempre pari al capitale attuale. È già un'anti-martingala leggera:
  quando il conto cresce la size cresce, quando scende la size scende.
- "Paroli 1-2-4": dopo ogni giro vinto la size raddoppia (1x, 2x, 4x). Dopo il terzo giro vinto di fila,
  o dopo qualsiasi perdita, si torna a 1x.
- "Raddoppia/dimezza": dopo un giro vinto la size raddoppia (massimo 4x), dopo un giro perso si dimezza (minimo 0,5x).
I moltiplicatori di Paroli e Raddoppia/dimezza si applicano alla size proporzionale.

Che cos'è un "giro": per le strategie tecniche è un trade (dall'apertura alla chiusura).
Per il carry e per le posizioni sempre aperte è un mese: conta se il conto è salito o sceso nel mese.

Uso: python3 backtest_antimartingala.py dati-fed-h10.csv risultati_antimartingala.json [capitale]
"""
import json
import os
import sys

import numpy as np
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "dati-fed-h10.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "risultati_antimartingala.json"
CAPITALE = float(sys.argv[3]) if len(sys.argv) > 3 else 5000.0
sys.argv = [sys.argv[0], SRC, os.devnull]
import backtest_50euro as S  # noqa: E402

B, LOT, idx, eur_val, MAJ, spread_side = S.B, S.LOT, S.idx, S.eur_val, S.MAJ, S.spread_side
month = pd.Series(idx.month, index=idx)
NEW_MONTH = month.ne(month.shift(1))
MM = ["Lotti fissi", "Proporzionale", "Paroli 1-2-4", "Raddoppia/dimezza"]
# confronto: stessa leva media dell'anti-martingala, ma costante (per capire se conta il metodo o solo la leva)
LEVA_FISSA = {"Leva fissa 1,7x": 1.7, "Leva fissa 2,7x": 2.7}


def simulate(target, mm, giro):
    eq, pos, dead = CAPITALE, None, False
    m, streak, eq_open, eq_month = 1.0, 0, None, CAPITALE
    stopouts, trades, curve, lev_used, mult_used = 0, 0, [], [], []
    tgt = target.shift(1)
    prev = None

    def update(result):
        nonlocal m, streak
        if mm == "Paroli 1-2-4":
            streak = streak + 1 if result > 0 else 0
            if streak == 3:
                streak = 0
            m = 2.0 ** streak
        elif mm == "Raddoppia/dimezza":
            m = min(4.0, m * 2) if result > 0 else max(0.5, m / 2)

    def size(b, q, unit, d):
        ref = CAPITALE if mm == "Lotti fissi" else eq
        mult = m if mm in ("Paroli 1-2-4", "Raddoppia/dimezza") else (LEVA_FISSA.get(mm, 1.0))
        lots = max(1, int(ref * mult // (LOT * unit)))
        lev = 30 if (b in MAJ and q in MAJ) else 20
        lots = min(lots, int(eq * lev // (LOT * unit)))           # non oltre il margine disponibile
        return lots * LOT

    for d in idx:
        if pos is not None:
            b, q, sd, n = pos
            pb, pq = eur_val(b), eur_val(q)
            eq += sd * n * (pb.loc[d] / pq.loc[d] - pb.loc[prev] / pq.loc[prev]) * pq.loc[d]
            eq += n * pb.loc[d] * (sd * (B.rates.loc[d, b] - B.rates.loc[d, q]) - B.MARKUP_SWAP) * (d - prev).days / 365
            lev = 30 if (b in MAJ and q in MAJ) else 20
            if eq < 0.5 * n * pb.loc[d] / lev:                    # stop out ESMA
                eq -= n * pb.loc[d] * spread_side(b, q)
                pos, stopouts, trades = None, stopouts + 1, trades + 1
                if giro == "trade":
                    update(eq - eq_open)
                if eq < LOT * pb.loc[d] / lev:
                    dead = True
        if dead:
            curve.append(eq); prev = d; continue
        if giro == "mese" and NEW_MONTH.loc[d] and prev is not None:
            update(eq - eq_month)
            eq_month = eq
        want = tgt.loc[d]
        want = want if isinstance(want, tuple) else None
        # chiusura della posizione se il segnale cambia
        if pos is not None and (want is None or pos[:3] != want):
            eq -= pos[3] * eur_val(pos[0]).loc[d] * spread_side(pos[0], pos[1])
            trades += 1
            if giro == "trade":
                update(eq - eq_open)
            pos = None
        if want is not None:
            b, q, sd = want
            unit = eur_val(b).loc[d]
            resize = pos is None or (NEW_MONTH.loc[d] and (giro == "mese" or mm == "Proporzionale"))
            if resize:
                n = size(b, q, unit, d)
                if n == 0 and pos is not None:
                    n = pos[3]          # margine insufficiente per ridimensionare: la posizione resta com'è
                if n == 0:
                    dead = True         # non si può aprire nemmeno 0,01 lotti: conto bloccato
                else:
                    old_n = pos[3] if pos is not None else 0
                    if pos is None:
                        eq_open = eq
                    if n != old_n:
                        eq -= abs(n - old_n) * unit * spread_side(b, q)
                        trades += 1
                    pos = (b, q, sd, n)
        if pos is not None:
            lev_used.append(pos[3] * eur_val(pos[0]).loc[d] / max(eq, 1e-9))
            mult_used.append(m)
        curve.append(eq)
        prev = d
    s = pd.Series(curve, index=idx)
    return dict(finale=round(float(s.iloc[-1]), 2), minimo=round(float(s.min()), 2),
                max_calo=float((s / s.cummax() - 1).min()), stop_out=stopouts, eseguiti=trades,
                conto_bloccato=bool(dead), leva_media=round(float(np.mean(lev_used)), 2) if lev_used else 0.0,
                leva_max=round(float(np.max(lev_used)), 2) if lev_used else 0.0,
                curva=[round(float(x), 2) for x in s.resample("W").last().values])


res = {"capitale": CAPITALE, "carry": {}, "tecniche": {}}
carry = {
    "Carry estremo": S.carry_target(B.G10_EM),
    "Long MXN/JPY sempre aperto (scelto dopo)": pd.Series([("MXN", "JPY", 1)] * len(B.per_usd.index),
                                                           index=B.per_usd.index, dtype=object),
}
for n, t in carry.items():
    res["carry"][n] = {mm: simulate(t, mm, "mese") for mm in MM + list(LEVA_FISSA)}

tech = {
    "RSI(14) 30/70": B.rsi14, "Bollinger 20/2": B.boll, "MACD 12/26/9": B.macd, "RSI(2) Connors": B.rsi2,
    "SMA 50/200": lambda p: np.sign(p.rolling(50).mean() - p.rolling(200).mean()),
    "Donchian 55/20": lambda p: B.donchian(p, 55, 20),
}
for n, fn in tech.items():
    res["tecniche"][n] = {}
    for mm in MM:
        rows = {B.PAIR_NAME[c]: simulate(S.tech_target(fn, c), mm, "trade") for c in B.MAJORS}
        fin = [r["finale"] for r in rows.values()]
        res["tecniche"][n][mm] = dict(
            mediana=float(np.median(fin)), migliore=max(fin), peggiore=min(fin),
            calo_mediano=float(np.median([r["max_calo"] for r in rows.values()])),
            stop_out=sum(r["stop_out"] for r in rows.values()),
            bloccati=sum(r["conto_bloccato"] for r in rows.values()),
            per_coppia={k: r["finale"] for k, r in rows.items()})

with open(OUT, "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

print(f"Capitale iniziale €{CAPITALE:,.0f}\n\nCARRY (giro = mese)")
for n, d in res["carry"].items():
    print(n)
    for mm, r in d.items():
        print(f"   {mm:18s} finale €{r['finale']:10,.2f}  calo max {r['max_calo']:6.1%}  leva media {r['leva_media']:4.2f}x"
              f"  max {r['leva_max']:4.2f}x  stop out {r['stop_out']}  eseguiti {r['eseguiti']}")
print("\nTECNICHE su ognuna delle 7 major (giro = trade), mediana delle 7 coppie")
for n, d in res["tecniche"].items():
    print(n)
    for mm, r in d.items():
        print(f"   {mm:18s} mediana €{r['mediana']:9,.2f}  migliore €{r['migliore']:9,.2f}  peggiore €{r['peggiore']:9,.2f}"
              f"  calo mediano {r['calo_mediano']:6.1%}  stop out {r['stop_out']}  bloccati {r['bloccati']}/7")

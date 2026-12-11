# Quali strategie forex hanno guadagnato di più negli ultimi 5 anni?

Periodo: dal 6 dicembre 2021 al 4 dicembre 2026, 1.300 giorni di borsa.
Coppie: EUR/USD, GBP/USD, AUD/USD, NZD/USD, USD/JPY, USD/CHF, USD/CAD.
Dati: cambi giornalieri H.10 della Federal Reserve (`dati-fed-h10.csv`). Il codice è in `backtest.py` e i numeri completi in `risultati.json`.

> ⚠️ Solo a scopo educativo. Non è consulenza finanziaria. I risultati passati non dicono nulla di sicuro sul futuro.

## La risposta breve

1. **Nessuna delle strategie tecniche classiche ha fatto soldi veri sulle major.** La migliore, RSI(14) 30/70, ha reso il **+6,7% in 5 anni** (circa l'1,3% l'anno). È meno di un conto deposito. Le strategie di trend-following famose hanno perso dal 12% al 17%.
2. **Il dollaro ha battuto tutte le strategie tecniche.** Restare sempre comprati sul dollaro contro le 6 valute ha reso il +15% senza contare gli swap, e di più contando gli swap.
3. **Chi ha fatto davvero soldi l'ha fatto con il carry trade:** comprare valute ad alto tasso (peso messicano, real brasiliano, dollaro USA) contro valute a tasso quasi zero (soprattutto lo yen). MXN/JPY è salito del **+52% solo di prezzo**, e il differenziale di tasso incassato ogni giorno si somma a questo. In mezzo però c'è stato un crollo del 26%.

## Le regole comuni a tutti i test

- Il segnale si calcola sulla chiusura di oggi e l'ordine si esegue sulla chiusura di domani, quindi non si usano informazioni future.
- **Size a volatilità costante:** ogni coppia punta al 10% di volatilità annua. La volatilità è la deviazione standard degli ultimi 60 giorni, e la leva non supera mai 4x.
- **Costi:** 2 punti base per ogni unità scambiata, cioè circa 2 pip su EUR/USD tra spread e slippage.
- **Swap overnight esclusi**, perché non ho i dati storici dei tassi. Questo penalizza chi resta short sul dollaro e favorisce chi ne resta long.
- Il portafoglio dà lo stesso peso a ognuna delle 7 coppie.
- Uso i **parametri classici dei libri, senza ottimizzarli** su questi dati. Ottimizzarli darebbe numeri più belli ma falsi.

## La classifica

| # | Strategia | Totale 5 anni | Annuo | Sharpe | Max drawdown | Trade | Win rate | Profit factor |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| – | *Benchmark: sempre long USD* | *+15,1%* | *+2,9%* | *0,38* | *−13,0%* | – | – | – |
| 1 | RSI(14) 30/70 | +6,7% | +1,3% | 0,36 | −5,5% | 133 | 73% | 1,69 |
| 2 | MACD 12/26/9 | +4,9% | +1,0% | 0,18 | −13,5% | 646 | 41% | 1,08 |
| 3 | Bollinger 20/2, ritorno alla media | +4,3% | +0,8% | 0,20 | −6,5% | 330 | 64% | 1,22 |
| 4 | RSI(2) di Connors | −1,9% | −0,4% | −0,16 | −5,3% | 374 | 56% | 0,99 |
| 5 | EMA 20/50 | −2,2% | −0,4% | −0,03 | −14,2% | 164 | 30% | 0,80 |
| 6 | Momentum relativo a 3 mesi | −2,6% | −0,5% | −0,13 | −8,1% | 100 | 48% | 0,85 |
| 7 | Donchian 20/10 | −5,5% | −1,1% | −0,17 | −13,4% | 416 | 38% | 0,90 |
| 8 | Momentum a 3 mesi | −9,0% | −1,9% | −0,26 | −17,3% | 120 | 28% | 0,61 |
| 9 | SMA 50/200 (golden cross) | −12,6% | −2,7% | −0,39 | −29,3% | 69 | 19% | 0,32 |
| 10 | Momentum a 12 mesi | −12,9% | −2,7% | −0,41 | −24,7% | 88 | 24% | 0,45 |
| 11 | Donchian 55/20 (stile Turtle) | −16,7% | −3,6% | −0,67 | −20,5% | 189 | 29% | 0,51 |
| – | *Benchmark: sempre short USD* | *−16,8%* | *−3,6%* | *−0,40* | *−19,8%* | – | – | – |

**Anno per anno**, il trend-following ha guadagnato solo nel 2022 (SMA 50/200 +9,9%, quando il dollaro è salito per mesi), poi ha perso nel 2023, nel 2024 e nel 2025. Il ritorno alla media (RSI 14, Bollinger) è andato meglio dal 2024 in poi, quando il mercato è diventato più laterale.

**Robustezza:** ho rifatto i test con parametri vicini. SMA da 30/150 a 100/300: Sharpe sempre negativo, tra −0,52 e −0,17. Donchian da 40/15 a 100/50: sempre negativo. Momentum da 6 a 15 mesi: sempre negativo. La perdita del trend-following quindi non dipende dai numeri scelti.

**Attenzione al primo posto:** ho testato 11 strategie, e la prima di 11 ha sempre un po' di fortuna. Un rendimento dell'1,3% l'anno, con 133 trade, non si distingue con certezza dal caso.

## Tutte le regole, strategia per strategia

Notazione: "chiusura" vuol dire la chiusura giornaliera, e "esci" vuol dire tornare flat. Dove non è indicato, gli short sono lo specchio dei long.

### 1. RSI(14) 30/70: la migliore del test
- **Indicatore:** RSI a 14 periodi con la media di Wilder.
- **Long:** quando l'RSI chiude sotto 30.
- **Uscita dal long:** quando l'RSI torna sopra 50.
- **Short:** quando l'RSI chiude sopra 70. **Uscita dallo short:** quando l'RSI torna sotto 50.
- Non c'è uno stop loss fisso: il rischio è limitato dalla size a volatilità costante. Su un conto vero aggiungi uno stop di emergenza, per esempio a 3 volte la volatilità giornaliera.
- Il 73% dei trade chiude in guadagno, ma le perdite sono più grandi dei guadagni. Funziona male nei trend forti: su USD/JPY ha perso il 14%.

### 2. MACD 12/26/9
- **MACD** = EMA(12) − EMA(26). **Segnale** = EMA(9) del MACD.
- **Long** quando il MACD è sopra il segnale, **short** quando è sotto. Si è sempre in mercato.
- Fa molti trade (646 in 5 anni), quindi i costi pesano: senza costi lo Sharpe sarebbe 0,35 invece di 0,18.

### 3. Bande di Bollinger 20/2, ritorno alla media
- **Media** = SMA(20). **Bande** = media ± 2 deviazioni standard di 20 giorni.
- **Long** se la chiusura è sotto la banda inferiore. **Uscita** quando la chiusura torna sopra la media.
- **Short** se la chiusura è sopra la banda superiore. **Uscita** quando la chiusura torna sotto la media.

### 4. RSI(2) di Connors
- **Long:** RSI(2) sotto 10 **e** chiusura sopra la SMA(200). **Uscita:** chiusura sopra la SMA(5).
- **Short:** RSI(2) sopra 90 **e** chiusura sotto la SMA(200). **Uscita:** chiusura sotto la SMA(5).

### 5. EMA 20/50
- **Long** se l'EMA(20) è sopra l'EMA(50), **short** se è sotto. Si è sempre in mercato.

### 6. Momentum relativo a 3 mesi
- Alla fine di ogni mese misura quanto si è rafforzata ogni valuta contro l'USD negli ultimi 63 giorni.
- **Compra le 2 valute più forti** e **vendi le 2 più deboli** contro il dollaro, con lo stesso rischio su ciascuna. Il mese dopo ribilancia.

### 7 e 11. Breakout di Donchian (20/10 e 55/20)
- **Long** quando la chiusura supera la chiusura più alta degli ultimi N giorni (N = 20 oppure 55).
- **Uscita** quando la chiusura scende sotto la chiusura più bassa degli ultimi M giorni (M = 10 oppure 20).
- Lo short è lo specchio. È la versione sulle chiusure del sistema "Turtle".

### 8 e 10. Momentum a 3 e a 12 mesi
- Alla fine di ogni mese guarda il rendimento della coppia negli ultimi 63 giorni (3 mesi) o 252 giorni (12 mesi).
- **Long** se il rendimento è positivo, **short** se è negativo, e tieni la posizione per tutto il mese.

### 9. SMA 50/200 (golden cross e death cross)
- **Long** se la SMA(50) è sopra la SMA(200), **short** se è sotto. Si è sempre in mercato.

## Il carry trade: dove si sono fatti i soldi veri

Le regole sono semplici:
1. Scegli una valuta con un tasso d'interesse alto (MXN, BRL, USD) e una con un tasso molto basso (JPY, CHF).
2. **Compra la valuta ad alto tasso e vendi quella a basso tasso.** Il broker ti accredita lo swap ogni notte.
3. Tieni la posizione finché il differenziale di tasso resta ampio.
4. **Usa poca leva**, perché le chiusure di massa del carry trade sono violente.

Movimenti di prezzo dal 6 dicembre 2021 al 4 dicembre 2026, senza swap:

| Cross | Da | A | Prezzo | Peggior crollo |
|---|---:|---:|---:|---|
| MXN/JPY | 5,34 | 8,13 | **+52%** | −26,5% (aprile 2025) |
| BRL/JPY | 19,94 | 28,29 | +42% | −22,9% (aprile 2025) |
| GBP/JPY | 150,2 | 208,8 | +39% | −11,5% (5 agosto 2024) |
| AUD/JPY | 79,8 | 105,9 | +33% | −20,2% (aprile 2025) |
| USD/JPY | 113,3 | 160,6 | +42% | |

A questo si aggiunge lo swap: dal 2022 i tassi di Messico e Brasile sono rimasti intorno al 10% o più, mentre quelli del Giappone sono rimasti vicini a zero. Questi numeri sono **stime** e non fanno parte del backtest, perché mi mancano i dati storici dei tassi. Il broker inoltre ti accredita meno del differenziale pieno. Con queste cautele, MXN/JPY tenuto senza leva ha probabilmente reso **oltre il 100% in 5 anni**, cioè più di tutte le altre strategie, ma con due crolli intorno al 20-26% lungo la strada.

**Il rischio vero del carry trade:** il 31 luglio 2024 la Banca del Giappone ha alzato i tassi, e il 5 agosto il carry trade si è chiuso in massa. Lo yen è salito di colpo e chi aveva leva 1:30 su MXN/JPY ha bruciato in pochi giorni tutto il margine. Il carry trade guadagna poco e spesso, ma quando perde perde molto e tutto insieme.

## Cosa non è stato testato

- **Le strategie intraday** (breakout di Londra, opening range e simili) richiedono dati a 5 minuti o a 1 ora, che qui non ci sono. Le percentuali di vincita che si leggono online per queste strategie, per esempio "58-62%", **non sono verificate**: non fidarti senza un backtest su dati tick veri, con lo spread reale.
- Oro, indici e cripto: non fanno parte del dataset.

## Come rifare il test

```bash
cd ricerca
python3 backtest.py dati-fed-h10.csv risultati.json   # serve pandas
```

Il file `dati-fed-h10.csv` contiene solo le valute usate, dal 2019. Per riscaricarlo completo: `curl -o dati-fed-h10.csv https://raw.githubusercontent.com/datasets/exchange-rates/main/data/daily.csv`

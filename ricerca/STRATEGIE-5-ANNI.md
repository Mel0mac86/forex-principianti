# Quali strategie forex hanno guadagnato di più negli ultimi 5 anni, con i costi reali

Periodo: dal 6 dicembre 2021 al 4 dicembre 2026.
Valute: USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, più MXN (peso messicano) e ZAR (rand sudafricano).
Dati: cambi giornalieri H.10 della Federal Reserve (`dati-fed-h10.csv`) e tassi delle banche centrali (`tassi.py`).
Il codice è in `backtest_costi_reali.py` e i numeri completi in `risultati_costi_reali.json`.

> ⚠️ Solo a scopo educativo. Non è consulenza finanziaria. I risultati passati non dicono nulla di sicuro sul futuro.

## I costi reali inclusi nel test

| Costo | Come è modellato |
|---|---|
| **Spread** | Spread tipico di un conto standard retail: EUR/USD 1,2 pip, GBP/USD 1,6, AUD/USD 1,4, NZD/USD 2,0, USD/JPY 1,4, USD/CHF 1,7, USD/CAD 2,0, USD/MXN 60, USD/ZAR 120. Si paga metà spread in entrata e metà in uscita. |
| **Slippage** | 0,3 pip a ogni esecuzione sulle major (0,4 su NZD), 20 su USD/MXN, 40 su USD/ZAR. |
| **Swap overnight** | Ogni giorno di calendario, week-end compresi, si incassa o si paga la differenza tra i tassi delle due valute. Il broker aggiunge un **ricarico dell'1% l'anno sul nozionale**, in entrambe le direzioni. |
| **Esecuzione** | Il segnale si calcola sulla chiusura di oggi e l'ordine si esegue sulla chiusura di domani. |
| **Size** | Si ricalcola solo quando cambia il segnale o il primo giorno del mese, non ogni giorno. |

Costo di un'esecuzione, cioè metà spread più slippage: EUR/USD 0,8 punti base, USD/JPY 0,7, AUD/USD 1,5, NZD/USD 2,3, USD/MXN 2,7, USD/ZAR 5,7.

## La classifica

Per ogni strategia: quanto avresti partendo da **€10.000**, e da dove arriva il risultato (movimento del prezzo, swap, spread e slippage).

| # | Strategia | €10.000 diventano | Annuo | Sharpe | Max perdita dal picco | Prezzo | Swap netto | Spread e slippage |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | **Carry estremo: long 1 / short 1, leva 1x** | **€18.570** | **+12,7%** | **1,00** | −23,0% | +26% | +40% | −0,2% |
| 2 | Carry: long 2 / short 2, leva 1x | €15.410 | +8,7% | 0,89 | −16,1% | +13% | +33% | −0,0% |
| 3 | Carry: long 3 / short 3, size a volatilità 10% | €13.900 | +6,6% | 0,64 | −18,3% | +3% | +33% | −0,6% |
| 4 | Carry long 3 / short 3 con filtro di trend | €12.980 | +5,2% | 0,50 | −20,7% | +9% | +22% | −1,5% |
| 5 | Carry: long 3 / short 3, leva 1x | €12.830 | +4,9% | 0,67 | −12,7% | +3% | +23% | −0,1% |
| 6 | Carry solo valute G10, long 3 / short 3 | €12.320 | +4,1% | 0,42 | −22,1% | +3% | +21% | −0,4% |
| – | *Sempre long USD contro le 7 major* | *€11.370* | *+2,5%* | *0,33* | *−14,3%* | *+12%* | *+3%* | *−0,1%* |
| 7 | RSI(14) 30/70 | €10.110 | +0,2% | 0,07 | −6,1% | +5% | −3% | −0,7% |
| 8 | Bollinger 20/2, ritorno alla media | €10.060 | +0,1% | 0,05 | −6,8% | +7% | −4% | −1,5% |
| 9 | MACD 12/26/9 | €10.000 | 0,0% | 0,03 | −13,3% | +11% | −7% | −3,0% |
| 10 | Momentum a 12 mesi | €9.800 | −0,4% | −0,03 | −15,9% | +4% | −4% | −0,4% |
| 11 | RSI(2) di Connors | €9.740 | −0,5% | −0,22 | −5,8% | +1% | −2% | −1,8% |
| 12 | EMA 20/50 | €9.420 | −1,1% | −0,13 | −16,1% | +2% | −6% | −0,9% |
| 13 | Donchian 20/10 | €9.270 | −1,5% | −0,23 | −13,2% | −1% | −4% | −1,9% |
| 14 | Momentum a 3 mesi | €8.410 | −3,3% | −0,47 | −25,8% | −11% | −5% | −0,7% |
| 15 | Donchian 55/20 (stile Turtle) | €8.380 | −3,4% | −0,61 | −19,5% | −13% | −3% | −0,9% |
| 16 | SMA 50/200 (golden cross) | €8.000 | −4,2% | −0,62 | −34,8% | −15% | −6% | −0,4% |

La colonna dello swap netto include già il ricarico del broker. Prezzo, swap e spread sono sommati senza capitalizzazione, quindi possono non tornare esattamente con il totale.

**Cosa dicono i numeri:**
- **Tutte le strategie che hanno guadagnato davvero sono di carry.** I loro soldi arrivano soprattutto dallo swap, non dal movimento del prezzo.
- **Le strategie tecniche perdono ancora di più quando si conta lo swap.** Restano spesso short sulle valute ad alto tasso (MXN, USD) e quindi pagano gli interessi invece di incassarli. La migliore, RSI(14), resta a +1% in 5 anni.
- **Spread e slippage pesano poco** su strategie lente come queste, al massimo il 3% in 5 anni (MACD). **Lo swap e il ricarico del broker pesano molto di più.**
- **Il filtro di trend non ha aiutato il carry:** ha tolto swap e non ha evitato i crolli.

### Prova di robustezza dei costi

| Strategia | Ricarico swap 0,5% | **1% (scenario base)** | 2,5% | Spread raddoppiati |
|---|---:|---:|---:|---:|
| Carry estremo 1/1, 1x | +90% | **+86%** | +72% | +85% |
| Carry 2/2, 1x | +58% | **+54%** | +43% | +54% |
| Carry 3/3, volatilità 10% | +44% | **+39%** | +25% | +38% |
| RSI(14) 30/70 | | **+1%** | | 0% |

Anche con un broker caro, cioè ricarico del 2,5% l'anno, il carry resta in testa alla classifica. **Scegliere un broker con swap bassi conta più che scegliere uno spread basso.**

## Le regole della strategia vincente: carry estremo, long 1 / short 1

1. **L'ultimo giorno di borsa di ogni mese** scrivi il tasso di policy in vigore per USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, MXN e ZAR.
2. **Compra la valuta con il tasso più alto e vendi quella con il tasso più basso**, con un solo cross (per esempio MXN/JPY).
3. **Size: nozionale pari al capitale del conto**, cioè leva effettiva 1:1. Con €10.000 apri €10.000 di MXN/JPY. Il margine richiesto con la leva ESMA 1:20 sulle coppie non major è circa €500.
4. **Tieni la posizione tutto il mese.** Lo swap viene accreditato ogni notte, e il mercoledì il broker ne accredita 3 per coprire il week-end.
5. **Cambia posizione solo se a fine mese cambia la classifica.** Se due valute hanno lo stesso tasso, tieni quella che hai già.
6. **Nel test non c'è stop loss:** la protezione è la leva 1:1. Con leva più alta i crolli diventano perdite che azzerano il conto (vedi sotto).

Cosa ha scelto la regola, mese per mese:

| Dal | Posizione | Perché |
|---|---|---|
| dic 2021 | long MXN / short CHF | Banxico al 5%, BNS al −0,75% |
| lug 2022 | long MXN / short EUR | La BNS alza i tassi e la BCE resta al −0,50% |
| ago 2022 | long MXN / short CHF | La BCE alza a 0% |
| ott 2022 | long MXN / short JPY | La BNS passa a +0,50% e la BoJ resta al −0,10% |
| feb 2025 | long MXN / short CHF | La BoJ alza allo 0,50% e la BNS taglia verso lo 0% |
| apr 2026 | long ZAR / short CHF | Banxico taglia e il rand arriva al primo posto (data stimata) |

Anno per anno: dicembre 2021 +4,5%, 2022 +14,0%, 2023 +35,3%, 2024 −1,2%, 2025 +5,7%, 2026 +10,4%.

### Le varianti

- **Carry 2/2, leva 1x:** stessa regola, ma compra le 2 valute col tasso più alto e vendi le 2 col tasso più basso, metà capitale per gamba. Rende meno ma perde meno nei crolli (−16% invece di −23%).
- **Carry 3/3, size a volatilità:** compra le 3 valute col tasso più alto e vendi le 3 col tasso più basso, con la size scalata per avere il 10% di volatilità annua (dev. std di 60 giorni, leva massima 4x).
- **Carry con filtro di trend:** come il 3/3, ma salta una gamba se negli ultimi 3 mesi il cambio è andato contro quella posizione. Nel test ha reso meno.

## I singoli carry trade, tenuti 5 anni con leva 1x

Attenzione: questi cross li ho scelti **dopo**, sapendo come sono andati. Sono il massimo teorico e non una regola applicabile in anticipo. La regola applicabile in anticipo è il carry estremo qui sopra.

| Posizione | €10.000 diventano | Annuo | Max perdita dal picco | Solo prezzo | Swap netto |
|---|---:|---:|---:|---:|---:|
| Long MXN/JPY | **€22.640** | +17,1% | −22,5% | +54% | +38% |
| Long ZAR/JPY | €17.560 | +11,5% | −15,9% | +32% | +29% |
| Long USD/JPY | €16.260 | +9,8% | −14,1% | +42% | +13% |
| Long GBP/JPY | €15.870 | +9,3% | −11,3% | +40% | +13% |
| Long MXN/EUR | €15.010 | +8,2% | −19,1% | +13% | +28% |
| Long AUD/JPY | €14.920 | +8,0% | −18,4% | +34% | +11% |
| Long MXN/CHF | €14.540 | +7,5% | −21,6% | +1% | +37% |
| Long MXN/USD | €13.250 | +5,6% | −19,0% | +9% | +20% |

## Il rischio vero: agosto 2024

Il 31 luglio 2024 la Banca del Giappone ha alzato i tassi, e il 5 agosto il carry trade sullo yen si è chiuso in massa. **MXN/JPY ha perso il 22% dal picco di maggio 2024**, quasi tutto in poche settimane, con il fondo a inizio settembre 2024.
- Con **leva 1:1** hai perso il 22% e sei tornato al picco solo a novembre 2025, un anno e mezzo dopo.
- Con **leva 1:5** avresti perso più del 100%: lo stop out ti avrebbe chiuso la posizione e azzerato il conto.

Il carry guadagna poco e spesso, poi perde molto e tutto insieme. **Per questo la regola usa leva 1:1.**

## Le regole delle strategie tecniche

- **RSI(14) 30/70:** compra quando l'RSI chiude sotto 30 ed esci quando torna sopra 50. Vendi quando chiude sopra 70 ed esci quando torna sotto 50.
- **Bollinger 20/2:** compra se la chiusura scende sotto la banda inferiore (media a 20 giorni meno 2 deviazioni standard) ed esci quando torna sulla media. Lo short è lo specchio.
- **MACD 12/26/9:** il MACD è la differenza tra media esponenziale a 12 e a 26 giorni. Sei long quando sta sopra la sua media a 9 giorni e short quando sta sotto.
- **RSI(2) di Connors:** compra se l'RSI a 2 giorni è sotto 10 e il prezzo è sopra la media a 200 giorni. Esci quando la chiusura supera la media a 5 giorni. Lo short è lo specchio.
- **EMA 20/50 e SMA 50/200:** long quando la media veloce è sopra quella lenta, short quando è sotto.
- **Donchian N/M:** compra quando la chiusura supera la più alta degli ultimi N giorni, esci quando scende sotto la più bassa degli ultimi M. Lo short è lo specchio.
- **Momentum a 3 e 12 mesi:** a fine mese vai long se la coppia è salita negli ultimi 63 o 252 giorni, short se è scesa. Tieni la posizione per tutto il mese.
- Tutte girano sulle 7 major, con lo stesso rischio su ogni coppia: 10% di volatilità annua, leva massima 4x.

## Limiti del test

- **I tassi sono quelli di policy, non il tom-next esatto del broker.** La differenza è di pochi centesimi di punto l'anno. Il ricarico vero del tuo broker può essere diverso dall'1%: guarda la tabella degli swap prima di aprire una posizione.
- **2026:** le date di alcune mosse delle banche centrali sono stimate dai livelli di fine anno della compilazione BIS (sono segnate con `~2026` in `tassi.py`). Il cambio da MXN a ZAR del 2026 dipende da una di queste date.
- **Le valute testate sono solo quelle presenti nei dati della Fed.** Mancano per esempio la lira turca e il real brasiliano, che molti broker europei non offrono.
- **I prezzi sono i cambi di mezzogiorno di New York, non prezzi eseguibili.** Lo slippage durante le notizie può essere molto più alto di quello usato qui.
- **Non ho testato strategie intraday,** perché servono dati a 5 minuti.

## Come rifare il test

```bash
cd ricerca
python3 backtest_costi_reali.py dati-fed-h10.csv risultati_costi_reali.json          # ricarico 1%, spread normali
python3 backtest_costi_reali.py dati-fed-h10.csv prova.json 0.025 2                   # ricarico 2,5%, spread x2
python3 backtest.py dati-fed-h10.csv risultati.json                                   # primo test: solo costi fissi, senza swap
```

---

## Rifatto con un capitale iniziale di 50 euro

Script: `backtest_50euro.py`, risultati in `risultati_50euro.json`. Rispetto al test principale ci sono quattro vincoli in più, che con 50 euro pesano molto:

1. **Size minima 0,01 lotti, cioè 1.000 unità della valuta base**, e la size cresce solo a gradini di 1.000 unità.
   - 0,01 lotti di EUR/USD valgono circa **€1.000**: con €50 vuol dire **leva 20:1 obbligata**.
   - 0,01 lotti di MXN/JPY valgono circa **€45**: con €50 vuol dire **leva 1:1**.
2. **Margine ESMA:** 1:30 sulle major e 1:20 sulle altre coppie. Per 0,01 lotti di EUR/USD servono circa €33 di margine, quindi **puoi tenere una sola coppia major alla volta**.
3. **Stop out ESMA:** il broker chiude le posizioni quando il patrimonio scende sotto il 50% del margine usato.
4. **Conto bloccato:** se il capitale scende sotto il margine di 0,01 lotti (circa €33 sulle major), non puoi più aprire niente. Senza posizioni il capitale non si muove più, quindi il blocco è definitivo. Una posizione già aperta resta aperta fino allo stop out o al segnale di uscita.

Lo swap e i profitti sono convertiti in euro ogni giorno. Spread, slippage e ricarico dello swap restano quelli del test principale. Sui cross con MXN o ZAR lo spread è raddoppiato per prudenza.

### Risultati con €50

| Strategia | €50 diventano | Punto più basso | Calo massimo | Leva media | Esecuzioni | Esito |
|---|---:|---:|---:|---:|---:|---|
| Long MXN/JPY sempre aperto, 0,01 lotti (scelto dopo) | €88,07 | €49,97 | −14,5% | 0,6x | 1 | |
| **Carry estremo, micro lotti** | **€80,29** | €49,97 | −15,7% | 0,7x | 11 | |
| Long ZAR/JPY sempre aperto (scelto dopo) | €77,31 | €49,25 | −15,7% | 0,8x | 1 | |
| Long MXN/CHF sempre aperto (scelto dopo) | €67,00 | €49,97 | −17,2% | 0,8x | 1 | |
| RSI(2) Connors su EUR/USD | €148,59 | €49,92 | −25,6% | 8,4x | 114 | colpo di fortuna, vedi sotto |
| RSI(14) 30/70 su EUR/USD | €115,18 | €46,83 | −50,6% | 7,8x | 43 | colpo di fortuna |
| Bollinger 20/2 su EUR/USD | €78,82 | €37,95 | −62,4% | 9,6x | 111 | |
| MACD 12/26/9 su EUR/USD | €24,93 | €23,42 | −64,0% | 21,7x | 6 | **bloccato dal 21 febbraio 2022** |
| Donchian 55/20 su EUR/USD | €24,56 | €17,30 | −67,3% | 27,1x | 4 | **bloccato dall'11 febbraio 2022** |
| SMA 50/200 su EUR/USD | €16,41 | €16,41 | −92,4% | 11,6x | 6 | **stop out, bloccato dal 27 dicembre 2023** |

### Con €50 le strategie tecniche sono una lotteria

Ho rifatto ogni strategia tecnica su ognuna delle 7 major, una coppia alla volta, perché con €50 non se ne possono tenere di più:

| Strategia | Risultato tipico (mediana) | Migliore | Peggiore | Conti bloccati |
|---|---:|---:|---:|---:|
| RSI(14) 30/70 | €38,68 | €115,18 (EUR/USD) | €9,06 (USD/JPY) | 3 su 7 |
| Bollinger 20/2 | €14,86 | €129,41 (AUD/USD) | €9,78 (NZD/USD) | 5 su 7 |
| MACD 12/26/9 | €28,51 | €191,35 (NZD/USD) | €16,51 (AUD/USD) | 6 su 7 |
| RSI(2) Connors | €26,38 | €148,59 (EUR/USD) | €19,82 (AUD/USD) | 5 su 7 |
| SMA 50/200 | €13,39 | €19,47 (GBP/USD) | €7,40 (NZD/USD) | 7 su 7 |
| Donchian 55/20 | €24,39 | €187,66 (USD/JPY) | €15,47 (AUD/USD) | 6 su 7 |

**32 conti su 42 sono finiti bloccati,** quasi sempre già nel primo anno. Con 0,01 lotti su €50 la leva è tra 8x e 27x: un movimento di 3 centesimi di EUR/USD vale €30. I pochi conti in guadagno dipendono dalla coppia scelta, non dalla strategia: la stessa RSI(14) fa €115 su EUR/USD e €9 su USD/JPY.

### Cosa vuol dire per chi parte con 50 euro

- **L'unica strategia del test che con €50 funziona senza leva eccessiva è il carry su un cross col peso messicano o col rand**, perché 0,01 lotti di quei cross valgono circa €45-50.
- **Il risultato è più basso che con un conto grande:** €80 invece dei €93 che si otterrebbero in proporzione (+86%).
  - Il motivo è che la size non può crescere: per passare a 0,02 lotti servono circa €95, e il conto non ci arriva mai, quindi la leva scende piano piano a 0,6-0,7x.
  - Con un broker che permette size in unità libere, cioè CFD frazionati, i rendimenti tornano quelli del test principale: €50 diventano €92,85 con il carry estremo.
- **Su €50 i costi fissi pesano più dei costi di trading.** Una commissione di prelievo di €5, o una commissione di inattività di €10 al mese, cancella in un attimo i €30 guadagnati in 5 anni. Prima di aprire il conto controlla il deposito minimo, le commissioni di prelievo e quelle di inattività: il carry fa solo 11 operazioni in 5 anni.
- **In euro: €30 di guadagno in 5 anni,** circa €6 l'anno. Con €50 il forex non cambia la vita. Serve per imparare con soldi veri e pochi rischi, a patto di usare leva 1:1.

---

## Rifatto con un capitale iniziale di 500 euro

Stesso script e stessi vincoli della sezione da €50: micro lotti, margine e stop out ESMA. Comando: `python3 backtest_50euro.py dati-fed-h10.csv risultati_500euro.json 500`.

Con €500 0,01 lotti di EUR/USD (circa €1.000) valgono **2 volte il conto, non 20**. Il carry invece si riesce a dimensionare con precisione a 1:1, per esempio 11 micro lotti di MXN/JPY.

### Risultati con €500

| Strategia | €500 diventano | Punto più basso | Calo massimo | Leva media | Esecuzioni |
|---|---:|---:|---:|---:|---:|
| Long MXN/JPY sempre aperto (scelto dopo) | €1.018,88 | €499,69 | −22,6% | 1,0x | 26 |
| **Carry estremo, micro lotti** | **€868,06** | €499,63 | −22,2% | 1,0x | 25 |
| Long ZAR/JPY sempre aperto (scelto dopo) | €804,71 | €493,98 | −15,6% | 1,0x | 20 |
| Long MXN/CHF sempre aperto (scelto dopo) | €697,88 | €499,63 | −21,3% | 1,0x | 4 |
| RSI(2) Connors su EUR/USD | €598,59 | €499,92 | −5,9% | 1,7x | 114 |
| RSI(14) 30/70 su EUR/USD | €565,18 | €496,83 | −15,1% | 1,7x | 43 |
| MACD 12/26/9 su EUR/USD | €560,57 | €371,34 | −29,1% | 2,0x | 211 |
| Bollinger 20/2 su EUR/USD | €528,82 | €487,95 | −17,9% | 1,8x | 111 |
| SMA 50/200 su EUR/USD | €400,29 | €282,34 | −57,6% | 2,4x | 17 |
| Donchian 55/20 su EUR/USD | €386,01 | €350,68 | −30,8% | 2,3x | 59 |

Nessuno stop out e nessun conto bloccato.

### Le strategie tecniche su tutte e 7 le major, una coppia alla volta (0,01 lotti)

| Strategia | Risultato tipico (mediana) | Migliore | Peggiore | Conti bloccati |
|---|---:|---:|---:|---:|
| RSI(14) 30/70 | €558,91 | €565,18 (EUR/USD) | €366,97 (USD/JPY) | 0 su 7 |
| MACD 12/26/9 | €543,18 | €641,35 (NZD/USD) | €427,84 (USD/JPY) | 0 su 7 |
| Bollinger 20/2 | €528,28 | €602,96 (GBP/USD) | €411,80 (USD/JPY) | 0 su 7 |
| RSI(2) Connors | €489,85 | €598,59 (EUR/USD) | €405,84 (USD/CAD) | 0 su 7 |
| SMA 50/200 | €395,03 | €429,42 (AUD/USD) | €250,26 (USD/CHF) | 0 su 7 |
| Donchian 55/20 | €377,19 | €637,66 (USD/JPY) | €289,46 (NZD/USD) | 0 su 7 |

### Cosa cambia rispetto a €50

- **Il carry estremo fa +74%** (€868). È vicino al +80% che si ottiene con un capitale molto grande, dove gli arrotondamenti dei lotti non contano più. Con €50 si fermava a +61%, perché la size non poteva crescere.
- **Le strategie tecniche non saltano più,** perché la leva scende a circa 2x, ma restano vicine allo zero.
  - La migliore come mediana, RSI(14), fa circa +12% in 5 anni, poco più del 2% l'anno.
  - Trend-following (SMA 50/200, Donchian) perde tra il 20% e il 25%.
  - La coppia scelta cambia ancora molto il risultato: per esempio RSI(14) va da −27% su USD/JPY a +13% su EUR/USD.
- **Non ho testato le tecniche su tutte e 7 le coppie insieme:** con 0,01 lotti per coppia sarebbe una leva di circa 14x su €500.
- **Su €500 i costi fissi pesano meno, ma pesano ancora.** Il guadagno del carry è circa €370 in 5 anni, e una commissione di inattività di €10 al mese per 4 anni (€480) se lo mangerebbe tutto. Controlla le condizioni del broker.

---

## Anti-martingala con un capitale iniziale di 50 euro

Script: `backtest_antimartingala.py`, risultati in `risultati_antimartingala_50euro.json`. I vincoli sono quelli della sezione da €50: micro lotti, margine e stop out ESMA, e tutti i costi.

**Anti-martingala** vuol dire aumentare la size dopo un guadagno e ridurla dopo una perdita, il contrario della martingala. Ho confrontato quattro gestioni della size, partendo da un nozionale pari al capitale (leva 1:1):

| Gestione | Regola |
|---|---|
| **Lotti fissi** | La size resta quella calcolata sul capitale iniziale. |
| **Proporzionale** | La size segue il capitale attuale. È già un'anti-martingala leggera. |
| **Paroli 1-2-4** | Dopo un giro vinto la size raddoppia: 1x, 2x, 4x. Dopo il terzo giro vinto di fila, o dopo una perdita, torna a 1x. |
| **Raddoppia/dimezza** | Dopo un giro vinto la size raddoppia (massimo 4x). Dopo un giro perso si dimezza (minimo 0,5x). |

Un **giro** è un trade per le strategie tecniche. Per il carry e per le posizioni sempre aperte è un mese: conta se il conto è salito o sceso nel mese.

### Risultato 1: sulle strategie tecniche l'anti-martingala con €50 non cambia nulla

Le 6 strategie tecniche danno risultati **identici** con tutte e quattro le gestioni, su tutte e 7 le major. Il motivo è che la size non si può aumentare:
- 0,01 lotti di una major valgono già circa €1.000, cioè 20 volte il conto.
- Per aprire 0,02 lotti servono circa €67 di margine, che il conto non ha, oppure un capitale di almeno €1.000 per volerli davvero con la regola 1x.

Restano quindi i risultati della sezione da €50: 32 conti bloccati su 42.

### Risultato 2: sul carry l'anti-martingala moltiplica il guadagno, e anche le perdite

| Carry estremo, €50 di partenza | €50 diventano | Calo massimo | Leva media | Leva massima | Esecuzioni |
|---|---:|---:|---:|---:|---:|
| Lotti fissi o proporzionale | €80,29 | −15,7% | 0,7x | 0,9x | 11 |
| **Paroli 1-2-4** | **€140,40** | −35,3% | 1,6x | 4,4x | 61 |
| **Raddoppia/dimezza** | **€243,46** | −39,8% | 2,6x | 5,2x | 59 |
| *Confronto: leva fissa 1,7x* | *€118,69* | *−31,5%* | *1,4x* | *1,7x* | *12* |
| *Confronto: leva fissa 2,7x* | *€189,85* | *−50,5%* | *2,4x* | *3,1x* | *27* |

| MXN/JPY sempre aperto (scelto dopo), €50 di partenza | €50 diventano | Calo massimo | Leva media |
|---|---:|---:|---:|
| Lotti fissi o proporzionale | €88,07 | −14,5% | 0,6x |
| Paroli 1-2-4 | €183,95 | −35,5% | 1,7x |
| Raddoppia/dimezza | €363,45 | −43,4% | 2,7x |

Andamento di fine anno del carry estremo con Raddoppia/dimezza: 2022 €69, 2023 €123, 2024 €150, 2025 €187, 2026 €243.

### Perché ha funzionato, e perché non è garantito

- **Gran parte del guadagno viene dalla leva più alta, non dal metodo.** Il carry incassa swap quasi ogni mese, quindi la regola resta a 4x per la maggior parte del tempo.
- **A parità di leva media l'anti-martingala ha fatto meglio della leva fissa:** €243 contro €190, con un calo massimo del −40% invece del −51%. Le perdite del carry arrivano a grappoli, e dimezzare dopo un mese negativo riduce la size proprio quando ne arriva un altro.
- **Questa volta l'ordine degli eventi è stato fortunato.** Nel 2024 il primo colpo è stato il crollo del peso dopo le elezioni messicane di giugno: con la size a 4x il conto è sceso da €206 a €156 (−24%). La regola ha dimezzato più volte la size, e quando a inizio agosto è arrivata la chiusura del carry sullo yen la leva era già scesa a 0,3x.
- **Se il crollo di agosto fosse arrivato per primo, con la size a 4x,** un calo del 15% del cambio sarebbe valso circa il −60% del conto. Sarebbe stato vicino allo stop out.
- **Sono pochi episodi.** In 5 anni i crolli veri del carry sono stati 2 o 3: troppo pochi per dire che l'anti-martingala funziona sempre. Il rischio non scompare: aumenti la size proprio quando la posizione è più carica.
- **Con €50 è comunque poco denaro:** il caso migliore regola alla mano è +€193 in 5 anni, ma passando da un momento con il conto in calo del 40%.

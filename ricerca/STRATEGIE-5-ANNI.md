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

# Simulatori di letture

Il servizio `simulatore-inverter` (`impianti/`) genera le letture degli inverter. Il servizio
`simulatore-pod` (`pod/`) genera prelievi e immissioni in rete. Leggono `impianti` e `soci`
dall'Excel in `data/`, senza modificarlo.

## Avvio

Dalla radice del repository, [carica il dataset iniziale e avvia il worker](../app-HelioS/worker-dati/README.md#avvio-locale), poi avvia i simulatori.

```sh
docker compose -f modulo-ext-consumi-produzione/compose.yaml up --build -d
```

Per fermarli:

```sh
docker compose -f modulo-ext-consumi-produzione/compose.yaml down
```

Ogni simulatore pubblica una lettura ogni **15 minuti reali** (`passo_secondi` in `config.json`, 900 secondi),
allineata all'orologio (:00, :15, :30, :45 UTC). I profili seguono l'ora italiana; i messaggi usano UTC.

Al primo avvio orario e contatori ripartono dalla fine dello [storico](../script-genera-dataset/README.md) e i simulatori recuperano subito gli intervalli mancanti;
senza storico partono dal quarto d'ora corrente, con contatori a zero. Poi i volumi `stato-impianti` e `stato-pod`
conservano l'ultimo intervallo e i contatori, e ogni container riparte da lì.

Per ripartire da uno storico rigenerato, cancella i volumi `stato-impianti` e `stato-pod`:

```sh
docker compose -f modulo-ext-consumi-produzione/compose.yaml down -v
```

## Scenario simulato

- Impianti: **220, 440, 660 e 880 kWp**, con 2, 4, 6 e 8 inverter da 100 kW AC.
  La suddivisione degli inverter è un'ipotesi, modificabile in `config.json`.
- 120 soci consumer; `prosumer_kwp` è vuoto.
  Si aggiungono i 4 POD producer degli impianti. POD e cabine sono fittizi.
- Il collegamento socio-impianto dell'Excel definisce quattro configurazioni dimostrative.
- Di notte il fotovoltaico è zero, i consumi continuano. I producer consumano
  1 W per kWp per gli ausiliari.
  Meteo e consumi sono profili sintetici; niente batterie o calcoli economici.

**Profili di consumo.** Le famiglie hanno un picco serale e uno al mattino nei feriali, mentre nel weekend
e nei festivi sono a casa durante il giorno; in inverno consumano il 15 % in più e d'estate accendono il condizionatore nel pomeriggio.
Le imprese hanno un carico di base del 10 % (frigoriferi, server), lavorano 8–18 con pausa pranzo, il sabato solo la mattina,
la domenica e i festivi sono chiuse, e ad agosto fermano dal 10 al 24. Gli enti (uffici e scuole) hanno un 8 % di base e lavorano 7:30–17 nei feriali,
con chiusure ad agosto e a Natale. Le festività nazionali, Pasquetta compresa, seguono il profilo dei festivi.
Ogni socio varia del ±20 % e sposta le proprie abitudini fino a ±30 minuti; ogni giorno varia del ±15 %.
Il tutto è deterministico: stesso socio e stesso giorno danno sempre gli stessi valori.

## Letture pubblicate su Kafka

Ogni simulatore pubblica le misure su Kafka; il [worker](../app-HelioS/worker-dati/README.md) le salva in PostgreSQL.

**Impianti:** il contratto HelioS definito in `impianti/modello.json`, con `id_impianto`, `id_inverter`,
`inizio_intervallo`, `timestamp`, `potenza_ac_w`, `energia_ac_intervallo_wh`, `energia_ac_totale_wh`.
`inizio_intervallo` e `timestamp` delimitano il quarto d'ora (`timestamp` è la fine).
Potenza istantanea in W, riferita alla fine dell'intervallo.
`energia_ac_intervallo_wh` è l'energia prodotta nei 15 minuti tra `inizio_intervallo` e `timestamp`,
in Wh: basta sommarla per ottenere qualsiasi aggregazione. `energia_ac_totale_wh` è il
contatore cumulativo in Wh e resta come controllo: la differenza tra due contatori
consecutivi dello stesso inverter deve coincidere con `energia_ac_intervallo_wh`, a meno
degli arrotondamenti. Le grandezze seguono
[SolarEdge SunSpec](https://knowledge-center.solaredge.com/sites/kc/files/sunspec-implementation-technical-note.pdf):
questi nomi JSON sono la nostra normalizzazione dei registri Modbus.

**POD:** struttura JSON pubblica ENEA
[M1ElectricUserDevice 2.0](https://smartcityplatform.enea.it/UDWebLibrary/it/document/M1ElectricUserDevice),
definita in `pod/modello.json`. In `UrbanDataset.values.line` trovi periodo,
POD, CER, cabina, energie prelevate/immesse e relativi contatori cumulativi,
in kWh. Il campo `val` è una stringa come richiesto dal formato ENEA.
Questo è un modello di scambio reale con valori simulati, non un tracciato GSE.

Lo stato avanza solo dopo la conferma di tutti i messaggi; un errore di invio
ferma il generatore, da riavviare dopo aver ripristinato Kafka.
Un arresto durante il salvataggio può ripetere l'ultimo intervallo.

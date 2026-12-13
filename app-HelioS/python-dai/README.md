# Worker previsioni Python

Il worker calcola una previsione per il mese successivo all’avvio e all’inizio di ogni ora UTC. Si collega a `postgres/helios` come `ml_worker` tramite psycopg.

- Per ogni socio somma i POD dello stesso mese da `economico.rendiconti_mensili` e fa la media degli ultimi tre mesi disponibili, escluso il mese in corso. Stima prelievo e quota Buby in kWh.
- Per ogni impianto usa lo storico orario `misure.inverter_ora` e somma l’energia degli inverter nelle giornate UTC con 24 ore per ciascun inverter dell’impianto. Moltiplica la produzione media degli ultimi 30 giorni disponibili per i giorni del mese previsto.
- Con meno storico usa i periodi disponibili. Senza osservazioni conserva l’eventuale stima precedente. Salva tutti i risultati in una transazione in `analytics.previsioni`, con mese previsto e istante del calcolo.

Questa media storica è il modello di base del prototipo. Per avviare il worker e controllare il primo calcolo dalla radice del repository esegui

```sh
docker compose -f app-HelioS/compose.yaml up --build -d python-dai
docker compose -f app-HelioS/compose.yaml logs python-dai
```

Su un database vuoto, importa lo storico seguendo la [guida al dataset](../../script-genera-dataset/README.md). Per anticipare il calcolo successivo riavvia il worker.

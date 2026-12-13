# Worker dati

Il servizio Compose `worker-dati` ([acquisizione-letture](acquisizione-letture/README.md)) prepara i topic Kafka e salva le letture di inverter e POD in PostgreSQL.

## Avvio locale

Dalla radice del repository, [carica il dataset iniziale](../../PLEASE_ENTER_HUMAN/primo-avvio.html) e avvia l'acquisizione prima dei simulatori.

```sh
docker compose -f app-HelioS/compose.yaml up --build -d worker-dati
docker compose -f modulo-ext-consumi-produzione/compose.yaml up --build -d
```

I due Compose condividono la rete `helios-dati`. Kafka e PostgreSQL non espongono porte sull'host. Il worker si collega come `ingestione_dati_produzione`, con password `ingestione_locale` in ambiente locale.

Per controllare le righe salvate:

```sh
docker compose -f app-HelioS/compose.yaml exec postgres psql -U admin -d helios -c 'SELECT count(*) FROM misure.misure_inverter; SELECT count(*) FROM misure.misure_pod;'
docker compose -f app-HelioS/compose.yaml logs --tail 30 worker-dati
```

Per fermare tutto, in quest'ordine (i volumi del database e di Kafka restano):

```sh
docker compose -f modulo-ext-consumi-produzione/compose.yaml down
docker compose -f app-HelioS/compose.yaml down
```

## Regole del flusso

- Il worker salva una lettura per transazione e conferma l'offset Kafka solo dopo il salvataggio. Un riavvio può rileggere una misura: la chiave primaria la scarta (`ON CONFLICT DO NOTHING`), quindi resta la prima salvata.
- Gli aggregati orari, giornalieri e mensili sono continuous aggregate di TimescaleDB e si aggiornano da soli.
- Controlliamo campi obbligatori, numeri finiti e non negativi, fusi orari e intervalli. Non è una validazione completa dello schema ENEA, e gli identificativi non vengono ancora confrontati con l'anagrafica.
- Un dato errato o un errore di connessione ferma il worker senza saltare il messaggio. Il log indica topic, partizione e offset. Dopo aver risolto la causa: `docker compose -f app-HelioS/compose.yaml up -d worker-dati`.
- Kafka conserva i messaggi al massimo 24 ore o circa 128 MiB per topic: il worker deve recuperare prima, altrimenti perde gli arretrati. Lo storico sta in PostgreSQL; Kafka è solo il buffer.

Riferimenti: [client Kafka](https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html), [transazioni Psycopg](https://www.psycopg.org/psycopg3/docs/basic/transactions.html).

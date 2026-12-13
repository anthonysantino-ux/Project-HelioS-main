# Acquisizione letture

Quando Kafka e PostgreSQL sono pronti, `main.py` esegue in ordine due fasi nello stesso container.

1. `prepara_topic.py` crea i topic inverter e POD mancanti e applica a entrambi le impostazioni di conservazione. A ogni riavvio riutilizza i topic esistenti.
2. `consumer.py` legge i messaggi e li salva nelle tabelle `misure.misure_inverter` e `misure.misure_pod`. Si collega come `ingestione_dati_produzione`, che può solo inserire righe (`INSERT`).

In un ambiente con autenticazione, il worker deve essere autorizzato a creare e configurare i topic e a consumarne i messaggi. Lo schema delle tabelle è in `../../postgres/migrazioni/`.

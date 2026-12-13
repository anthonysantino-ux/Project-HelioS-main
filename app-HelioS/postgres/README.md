# PostgreSQL · database helios

PostgreSQL 17 con TimescaleDB 2.32 (immagine `timescale/timescaledb:2.32.1-pg17`), database `helios`, volume `postgres-dati`. Lo usano `worker-dati`, il backend C# e `python-dai`. Il superutente `admin` serve solo per le migrazioni e il backup. Ogni servizio usa il suo ruolo.

Diagramma: [schema e permessi](../../docs/diagrams/db/postgres/schema.svg)

## Schemi

| Schema | Contenuto |
| --- | --- |
| `anagrafica` | Soci, dipendenti, cabine, configurazioni, impianti, inverter e POD |
| `misure` | Letture di inverter e POD (hypertable), aggregati orari, giornalieri e mensili, viste di controllo |
| `attivita` | Segnalazioni dei soci, verbali delle assemblee, comunicazioni di guasto |
| `economico` | Bollette, rendiconti mensili per POD, rimborsi e incassi GSE |
| `analytics` | Previsioni di consumo e produzione |

## Ruoli e permessi

| Ruolo | anagrafica | misure | attivita | economico | analytics |
| --- | --- | --- | --- | --- | --- |
| `ingestione_dati_produzione` | – | I su `misure_inverter`, `misure_pod` | – | – | – |
| `portale_soci` | S, tranne `dipendenti` | S solo inverter | S, I | S | S |
| `portale_interno` | S, I, U | S | S, I, U | S | S |
| `economico_finanziario` | S | S | – | S, I, U | – |
| `ml_worker` | – | S | – | S solo `rendiconti_mensili` | S, I, U |

S = SELECT · I = INSERT · U = UPDATE. Nessun ruolo ha DELETE né CREATE, e lo schema `public` non è usato.

Password: `POSTGRES_PASSWORD` (admin), `INGESTIONE_PASSWORD`, `PORTALE_SOCI_PASSWORD`, `PORTALE_INTERNO_PASSWORD`, `ECONOMICO_PASSWORD`, `ML_PASSWORD`.

## Migrazioni

La cartella [migrazioni/](migrazioni/) viene montata nel container e i file girano in ordine alfabetico.

| File | Cosa fa |
| --- | --- |
| `001-ruoli.sh` | Crea i ruoli applicativi con le password dalle variabili d'ambiente |
| `002-schemi.sql` | Estensioni TimescaleDB e btree_gist, schemi |
| `003-anagrafica.sql` | Tabelle dell'anagrafica |
| `004-misure.sql` | Tabelle delle misure, hypertable, compressione, retention, aggregati continui |
| `005-attivita.sql` | Tabelle delle attività |
| `006-economico.sql` | Tabelle economiche |
| `007-analytics.sql` | Tabella delle previsioni |
| `008-viste.sql` | Energia condivisa oraria, controllo misure, consumi mensili dei soci |
| `009-permessi.sql` | Grant per ruolo e permessi di default |

Per aggiungere una migrazione, crea un nuovo file con il numero successivo, per esempio `010-nome.sql`. Su un volume nuovo parte da solo all'avvio. Su un volume esistente va applicata a mano come `admin`:

```sh
docker compose -f app-HelioS/compose.yaml exec -T postgres psql -v ON_ERROR_STOP=1 -1 -U admin -d helios < app-HelioS/postgres/migrazioni/010-nome.sql
```

## Importazione

La cartella [importa/](importa/) contiene gli script `psql` che leggono i CSV e lo script `aggiorna-aggregati.sql`. Comandi e ordine sono nella [guida di primo avvio](../../PLEASE_ENTER_HUMAN/primo-avvio.html).

## Backup

Il servizio `backup` esegue `pg_dump` come `admin` ogni 24 ore e salva i dump in `backup/` alla radice del progetto, tenendo le ultime 7 copie. La cartella è sul disco, quindi `down -v` non la cancella.

Ripristino: si ricrea il database vuoto e si carica il dump. I ruoli restano, perché appartengono al server e non al database. Fermare prima i servizi che scrivono (`worker-dati`, `python-dai`, `backend-csharp`).

```sh
docker compose -f app-HelioS/compose.yaml exec -T postgres psql -U admin -d postgres -c 'DROP DATABASE helios WITH (FORCE)' -c 'CREATE DATABASE helios'
docker compose -f app-HelioS/compose.yaml exec -T postgres psql -U admin -d helios -c 'SELECT timescaledb_pre_restore()'
docker compose -f app-HelioS/compose.yaml exec -T postgres pg_restore -U admin -d helios < backup/helios-AAAA-MM-GG.dump
docker compose -f app-HelioS/compose.yaml exec -T postgres psql -U admin -d helios -c 'SELECT timescaledb_post_restore()'
```

`pg_dump` e `pg_restore` scrivono alcuni avvisi sulle chiavi esterne circolari del catalogo di TimescaleDB: sono normali.

Unità: potenza in W, energia inverter in Wh, energia POD in kWh, istanti `timestamptz` in UTC, giorni e mesi in `Europe/Rome`.

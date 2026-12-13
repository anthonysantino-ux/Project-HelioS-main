-- Misure: letture grezze di inverter e POD, più gli aggregati orari, giornalieri e mensili.

-- Misure degli inverter: una riga per intervallo di campionamento.
CREATE TABLE misure.misure_inverter (
    id_inverter text NOT NULL,
    inizio timestamptz NOT NULL,
    fine timestamptz NOT NULL,
    id_impianto text NOT NULL,
    potenza_ac_w numeric NOT NULL CHECK (potenza_ac_w >= 0),
    energia_ac_totale_wh numeric NOT NULL CHECK (energia_ac_totale_wh >= 0),
    energia_ac_intervallo_wh numeric NOT NULL CHECK (energia_ac_intervallo_wh >= 0),
    PRIMARY KEY (id_inverter, inizio),
    CHECK (fine > inizio)
);

-- Hypertable: TimescaleDB divide la tabella in chunk di 30 giorni.
-- Una query su un periodo legge solo i chunk che servono, non tutta la tabella.
SELECT create_hypertable('misure.misure_inverter', by_range('inizio', INTERVAL '30 days'));

-- Compressione: i chunk più vecchi di 30 giorni vengono compressi.
-- Il segmento per id_inverter tiene insieme le letture di uno stesso inverter.
ALTER TABLE misure.misure_inverter SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'id_inverter',
    timescaledb.compress_orderby = 'inizio DESC'
);
SELECT add_compression_policy('misure.misure_inverter', INTERVAL '30 days');

-- Retention: i chunk più vecchi di 5 anni vengono cancellati automaticamente
SELECT add_retention_policy('misure.misure_inverter', INTERVAL '5 years');

-- Misure dei POD: prelievo e immissione per intervallo, come arrivano dal GSE.
CREATE TABLE misure.misure_pod (
    pod text NOT NULL,
    inizio timestamptz NOT NULL,
    fine timestamptz NOT NULL,
    id_cer text NOT NULL,
    id_cabina_primaria text NOT NULL,
    prelievo_kwh numeric NOT NULL CHECK (prelievo_kwh >= 0),
    immissione_kwh numeric NOT NULL CHECK (immissione_kwh >= 0),
    prelievo_totale_kwh numeric NOT NULL CHECK (prelievo_totale_kwh >= 0),
    immissione_totale_kwh numeric NOT NULL CHECK (immissione_totale_kwh >= 0),
    PRIMARY KEY (pod, inizio),
    CHECK (fine > inizio)
);

SELECT create_hypertable('misure.misure_pod', by_range('inizio', INTERVAL '30 days'));

ALTER TABLE misure.misure_pod SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'pod',
    timescaledb.compress_orderby = 'inizio DESC'
);
SELECT add_compression_policy('misure.misure_pod', INTERVAL '30 days');
SELECT add_retention_policy('misure.misure_pod', INTERVAL '5 years');

-- Aggregati degli inverter.
-- Sono gerarchici: il giornaliero parte dall'orario e il mensile dal giornaliero,
-- così ogni aggiornamento legge poche righe invece di tutte le misure grezze.
-- materialized_only = false: la vista unisce i risultati già calcolati con le misure
-- più recenti non ancora aggregate, così i dati sono in tempo reale.

CREATE MATERIALIZED VIEW misure.inverter_ora
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT id_inverter, id_impianto, time_bucket(INTERVAL '1 hour', inizio) AS ora,
       sum(energia_ac_intervallo_wh) AS energia_wh,
       avg(potenza_ac_w) AS potenza_media_w,
       count(*) AS letture
FROM misure.misure_inverter
GROUP BY id_inverter, id_impianto, ora
WITH NO DATA;

CREATE MATERIALIZED VIEW misure.inverter_giorno
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT id_inverter, id_impianto, time_bucket(INTERVAL '1 day', ora, 'Europe/Rome') AS giorno,
       sum(energia_wh) AS energia_wh,
       sum(letture) AS letture
FROM misure.inverter_ora
GROUP BY id_inverter, id_impianto, giorno
WITH NO DATA;

CREATE MATERIALIZED VIEW misure.inverter_mese
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT id_inverter, id_impianto, time_bucket(INTERVAL '1 month', giorno, 'Europe/Rome') AS mese,
       sum(energia_wh) AS energia_wh,
       sum(letture) AS letture
FROM misure.inverter_giorno
GROUP BY id_inverter, id_impianto, mese
WITH NO DATA;

-- Il refresh dell'orario gira ogni 15 minuti; i livelli superiori sono più lenti
SELECT add_continuous_aggregate_policy('misure.inverter_ora', start_offset => INTERVAL '3 days', end_offset => NULL, schedule_interval => INTERVAL '15 minutes');
SELECT add_continuous_aggregate_policy('misure.inverter_giorno', start_offset => INTERVAL '7 days', end_offset => NULL, schedule_interval => INTERVAL '1 hour');
SELECT add_continuous_aggregate_policy('misure.inverter_mese', start_offset => INTERVAL '3 months', end_offset => NULL, schedule_interval => INTERVAL '1 day');

-- Aggregati dei POD, stessa logica gerarchica: ora -> giorno -> mese
CREATE MATERIALIZED VIEW misure.pod_ora
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT pod, id_cer, id_cabina_primaria, time_bucket(INTERVAL '1 hour', inizio) AS ora,
       sum(prelievo_kwh) AS prelievo_kwh,
       sum(immissione_kwh) AS immissione_kwh,
       count(*) AS letture
FROM misure.misure_pod
GROUP BY pod, id_cer, id_cabina_primaria, ora
WITH NO DATA;

CREATE MATERIALIZED VIEW misure.pod_giorno
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT pod, id_cer, id_cabina_primaria, time_bucket(INTERVAL '1 day', ora, 'Europe/Rome') AS giorno,
       sum(prelievo_kwh) AS prelievo_kwh,
       sum(immissione_kwh) AS immissione_kwh,
       sum(letture) AS letture
FROM misure.pod_ora
GROUP BY pod, id_cer, id_cabina_primaria, giorno
WITH NO DATA;

CREATE MATERIALIZED VIEW misure.pod_mese
WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
SELECT pod, id_cer, id_cabina_primaria, time_bucket(INTERVAL '1 month', giorno, 'Europe/Rome') AS mese,
       sum(prelievo_kwh) AS prelievo_kwh,
       sum(immissione_kwh) AS immissione_kwh,
       sum(letture) AS letture
FROM misure.pod_giorno
GROUP BY pod, id_cer, id_cabina_primaria, mese
WITH NO DATA;

SELECT add_continuous_aggregate_policy('misure.pod_ora', start_offset => INTERVAL '3 days', end_offset => NULL, schedule_interval => INTERVAL '15 minutes');
SELECT add_continuous_aggregate_policy('misure.pod_giorno', start_offset => INTERVAL '7 days', end_offset => NULL, schedule_interval => INTERVAL '1 hour');
SELECT add_continuous_aggregate_policy('misure.pod_mese', start_offset => INTERVAL '3 months', end_offset => NULL, schedule_interval => INTERVAL '1 day');

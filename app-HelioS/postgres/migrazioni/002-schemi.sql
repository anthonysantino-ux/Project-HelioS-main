-- Estensioni: TimescaleDB per le serie temporali, btree_gist per i vincoli senza sovrapposizioni
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Lo schema public non è usato: nessun ruolo può crearvi oggetti
REVOKE ALL ON SCHEMA public FROM PUBLIC;

-- Uno schema per area del dominio
CREATE SCHEMA anagrafica;
COMMENT ON SCHEMA anagrafica IS 'Soci, dipendenti, cabine, configurazioni, impianti, inverter e POD';

CREATE SCHEMA misure;
COMMENT ON SCHEMA misure IS 'Misure degli inverter e dei POD, con aggregati orari, giornalieri e mensili';

CREATE SCHEMA attivita;
COMMENT ON SCHEMA attivita IS 'Segnalazioni dei soci, verbali delle assemblee e comunicazioni';

CREATE SCHEMA economico;
COMMENT ON SCHEMA economico IS 'Bollette, rendiconti mensili, rimborsi e incassi GSE';

CREATE SCHEMA analytics;
COMMENT ON SCHEMA analytics IS 'Previsioni di consumo e produzione calcolate dal modulo di analisi';

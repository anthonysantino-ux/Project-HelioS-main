-- Permessi: ogni ruolo vede e scrive solo ciò che gli serve.
-- Nessun ruolo ha DELETE né CREATE. Gli oggetti creati dall'amministratore in futuro
-- ereditano i permessi dello schema grazie a ALTER DEFAULT PRIVILEGES (in fondo al file).

-- Ingestione: scrive solo le misure grezze
GRANT USAGE ON SCHEMA misure TO ingestione_dati_produzione;
GRANT INSERT ON misure.misure_inverter, misure.misure_pod TO ingestione_dati_produzione;

-- Portale soci: anagrafica e attività in lettura; può inserire segnalazioni.
-- Sulle misure vede solo i dati di comunità degli inverter (art. 9): niente POD.
GRANT USAGE ON SCHEMA anagrafica, misure, attivita, economico, analytics TO portale_soci;
GRANT SELECT ON ALL TABLES IN SCHEMA anagrafica, economico, analytics TO portale_soci;
-- I soci non vedono i dati del personale (art. 9).
REVOKE SELECT ON anagrafica.dipendenti FROM portale_soci;
GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA attivita TO portale_soci;
GRANT SELECT ON misure.misure_inverter, misure.inverter_ora, misure.inverter_giorno, misure.inverter_mese TO portale_soci;

-- Portale interno: gestisce anagrafica e attività
GRANT USAGE ON SCHEMA anagrafica, misure, attivita, economico, analytics TO portale_interno;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA anagrafica, attivita TO portale_interno;
GRANT SELECT ON ALL TABLES IN SCHEMA misure, economico, analytics TO portale_interno;

-- Economico: legge anagrafica e misure, gestisce bollette, rendiconti, rimborsi e incassi
GRANT USAGE ON SCHEMA anagrafica, misure, economico TO economico_finanziario;
GRANT SELECT ON ALL TABLES IN SCHEMA anagrafica, misure TO economico_finanziario;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA economico TO economico_finanziario;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA economico TO economico_finanziario;

-- ML worker: legge misure e rendiconti, scrive solo le previsioni
GRANT USAGE ON SCHEMA misure, economico, analytics TO ml_worker;
GRANT SELECT ON ALL TABLES IN SCHEMA misure TO ml_worker;
GRANT SELECT ON economico.rendiconti_mensili TO ml_worker;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA analytics TO ml_worker;

-- Permessi di default: i nuovi oggetti creati dall'amministratore nello schema
-- ricevono gli stessi permessi di schema. Le grant per tabella (ingestione, portale_soci
-- sulle misure) non si estendono: vanno aggiunte a mano.
ALTER DEFAULT PRIVILEGES IN SCHEMA anagrafica GRANT SELECT ON TABLES TO portale_soci, economico_finanziario;
ALTER DEFAULT PRIVILEGES IN SCHEMA anagrafica GRANT SELECT, INSERT, UPDATE ON TABLES TO portale_interno;
ALTER DEFAULT PRIVILEGES IN SCHEMA misure GRANT SELECT ON TABLES TO portale_interno, economico_finanziario, ml_worker;
ALTER DEFAULT PRIVILEGES IN SCHEMA attivita GRANT SELECT, INSERT ON TABLES TO portale_soci;
ALTER DEFAULT PRIVILEGES IN SCHEMA attivita GRANT SELECT, INSERT, UPDATE ON TABLES TO portale_interno;
ALTER DEFAULT PRIVILEGES IN SCHEMA economico GRANT SELECT ON TABLES TO portale_soci, portale_interno;
ALTER DEFAULT PRIVILEGES IN SCHEMA economico GRANT SELECT, INSERT, UPDATE ON TABLES TO economico_finanziario;
ALTER DEFAULT PRIVILEGES IN SCHEMA economico GRANT USAGE ON SEQUENCES TO economico_finanziario;
ALTER DEFAULT PRIVILEGES IN SCHEMA analytics GRANT SELECT ON TABLES TO portale_soci, portale_interno;
ALTER DEFAULT PRIVILEGES IN SCHEMA analytics GRANT SELECT, INSERT, UPDATE ON TABLES TO ml_worker;

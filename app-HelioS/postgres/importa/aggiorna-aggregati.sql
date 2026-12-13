-- Aggiorna tutti gli aggregati (inverter e POD). Eseguire dopo aver importato lo storico.
-- Non va lanciato con psql -1: CALL refresh non può stare in una transazione.
-- L'ordine conta: ogni livello legge quello precedente (ora -> giorno -> mese).
\set ON_ERROR_STOP on
CALL refresh_continuous_aggregate('misure.inverter_ora', NULL, NULL);
CALL refresh_continuous_aggregate('misure.inverter_giorno', NULL, NULL);
CALL refresh_continuous_aggregate('misure.inverter_mese', NULL, NULL);
CALL refresh_continuous_aggregate('misure.pod_ora', NULL, NULL);
CALL refresh_continuous_aggregate('misure.pod_giorno', NULL, NULL);
CALL refresh_continuous_aggregate('misure.pod_mese', NULL, NULL);

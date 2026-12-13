-- Legge data/rendiconti-buby-mensili.csv. La coppia (pod, mese) già presente viene aggiornata.
-- Il mese nel CSV è YYYY-MM (ora italiana): diventa il primo giorno del mese.
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_rendiconti (
    mese text, id_socio text, pod text, id_configurazione text, prelievo_kwh numeric,
    condivisa_attribuita_kwh numeric, quota_condivisa_percento numeric, beneficio_stimato_eur numeric
) ON COMMIT DROP;
\copy ingresso_rendiconti FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO economico.rendiconti_mensili (mese, id_socio, pod, id_configurazione, prelievo_kwh,
    condivisa_attribuita_kwh, quota_condivisa_percento, beneficio_stimato_eur)
SELECT (mese || '-01')::date, id_socio, pod, id_configurazione, prelievo_kwh,
       condivisa_attribuita_kwh, quota_condivisa_percento, beneficio_stimato_eur
FROM ingresso_rendiconti
ON CONFLICT (pod, mese) DO UPDATE SET
    id_socio = EXCLUDED.id_socio,
    id_configurazione = EXCLUDED.id_configurazione,
    prelievo_kwh = EXCLUDED.prelievo_kwh,
    condivisa_attribuita_kwh = EXCLUDED.condivisa_attribuita_kwh,
    quota_condivisa_percento = EXCLUDED.quota_condivisa_percento,
    beneficio_stimato_eur = EXCLUDED.beneficio_stimato_eur;

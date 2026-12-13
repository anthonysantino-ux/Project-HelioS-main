-- Legge data/bollette-soci-trimestrali.csv. La bolletta già presente (stesso id) viene aggiornata.
-- Le colonne principali sono ricavate dal JSON; il JSON completo finisce in "dettaglio".
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_bollette (id text, id_socio text, bolletta jsonb) ON COMMIT DROP;
\copy ingresso_bollette FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO economico.bollette (id, id_socio, dal, fine_esclusa, consumo_fatturato_kwh,
    importo_finale_eur, data_emissione, dettaglio)
SELECT id, id_socio,
       (bolletta ->> 'dal')::date,
       (bolletta ->> 'fine_esclusa')::date,
       (bolletta ->> 'consumo_fatturato_kwh')::numeric,
       (bolletta ->> 'importo_finale_eur')::numeric,
       (bolletta ->> 'data_emissione')::date,
       bolletta
FROM ingresso_bollette
ON CONFLICT (id) DO UPDATE SET
    id_socio = EXCLUDED.id_socio,
    dal = EXCLUDED.dal,
    fine_esclusa = EXCLUDED.fine_esclusa,
    consumo_fatturato_kwh = EXCLUDED.consumo_fatturato_kwh,
    importo_finale_eur = EXCLUDED.importo_finale_eur,
    data_emissione = EXCLUDED.data_emissione,
    dettaglio = EXCLUDED.dettaglio;

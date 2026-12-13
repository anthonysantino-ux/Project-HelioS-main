-- Legge data/segnalazioni-soci.csv. Le segnalazioni già presenti (stesso id) non vengono toccate.
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_segnalazioni (id text, id_socio text, segnalazione jsonb) ON COMMIT DROP;
\copy ingresso_segnalazioni FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO attivita.segnalazioni (id, id_socio, segnalazione)
SELECT id, id_socio, segnalazione FROM ingresso_segnalazioni
ON CONFLICT (id) DO NOTHING;

-- Legge data/verbali-assemblee.csv. I verbali già presenti (stesso id) non vengono toccati.
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_verbali (id_verbale text, verbale jsonb) ON COMMIT DROP;
\copy ingresso_verbali FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO attivita.verbali_assemblee (id_verbale, verbale)
SELECT id_verbale, verbale FROM ingresso_verbali
ON CONFLICT (id_verbale) DO NOTHING;

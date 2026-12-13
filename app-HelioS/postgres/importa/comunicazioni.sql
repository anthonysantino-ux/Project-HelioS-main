-- Legge data/comunicazione-guasti.csv. Le comunicazioni già presenti (stesso id) non vengono toccate.
-- I destinatari (array JSON di id_socio) vanno nella tabella di collegamento.
\set ON_ERROR_STOP on
CREATE TEMP TABLE ingresso_comunicazioni (
    id_comunicazione text, comunicazione jsonb, destinatari jsonb
) ON COMMIT DROP;
\copy ingresso_comunicazioni FROM pstdin WITH (FORMAT csv, HEADER MATCH)

INSERT INTO attivita.comunicazione_guasti (id_comunicazione, comunicazione)
SELECT id_comunicazione, comunicazione FROM ingresso_comunicazioni
ON CONFLICT (id_comunicazione) DO NOTHING;

INSERT INTO attivita.destinatari_comunicazione_guasti (id_comunicazione, id_socio)
SELECT id_comunicazione, jsonb_array_elements_text(destinatari) FROM ingresso_comunicazioni
ON CONFLICT DO NOTHING;
